# HR assistant: what went wrong with parental leave, and how to stop this class of error

## Short answer for the HR team
The bot didn't make up "12 weeks." It repeated a published document that still says 12 weeks. The *Benefits Overview 2025* was never archived, so the knowledge base held two official answers to the same question, and the old one ranked first. The prompt says "answer using the provided documents" but gives no rule for choosing between documents that disagree, so the model went with the top-ranked one. An unpaid FMLA chunk that also says "12 weeks" made the wrong number look even more likely.

So the root cause is stale content (a **coverage** failure), and a missing conflict rule in the prompt made it worse (a **reasoning** contributor). Editing the prompt alone won't fix it. As long as the 2025 document stays live, any question that pulls it in can get the old number again.

The other three complaints have three different causes, and each needs its own fix:

| Complaint | Failure type | Fix belongs in |
|---|---|---|
| Parental leave 12 vs 16 weeks | Coverage (stale doc), with a reasoning contributor | Content lifecycle and metadata first, then the prompt |
| 401(k) match, right doc not retrieved | Retrieval (check coverage first) | Search, chunking and parsing |
| Answered about a specific employee's salary | Escalation, and possibly a data-access problem | Access control at retrieval, then the refusal rule |
| Forgot the employee's state in a long thread | Context overload (history) | Per-request user state and retrieval filters |

### Assumptions
- The 16-week policy (rev. Jan 2026) replaces the parental leave terms in the 2025 Benefits Overview. The rest of the 2025 overview may still be valid.
- Paid parental leave and FMLA job protection are separate entitlements. HR needs to confirm how they interact (for example, whether they run at the same time) before the bot is allowed to say so.
- Retrieval is embedding-based top-5 over a single index with no status or date filtering. Nothing in the log suggests otherwise.
- I only have the logs for the parental leave case. The other three cases are diagnosed from their descriptions, and each one names the check that would confirm it.

## Context design (target state)

| Piece | Where it lives | Budget (tokens) |
|---|---|---|
| Role, scope (policy questions only, no individual employee data), how to resolve conflicts, citation format, escalation rules | System prompt (cached) | 900 |
| Two canonical examples: (1) a policy answer that cites the current doc and separates paid leave from FMLA; (2) a refusal and handoff for a question about another employee | System prompt (cached) | 500 |
| Employee profile: work state, employment type, eligibility flags, from the HRIS, not from the chat | Per request, pinned block | 150 |
| Policy passages, filtered to `status: current` and the employee's state, top 4 after re-ranking | Retrieved | 2,000 |
| Conversation: last 6 turns plus a running summary of facts the employee has given | Per request | 1,200 |
| **Total** | | **~4,750** |

This is a little more than today's ~3,000 tokens of retrieval plus history. The extra goes to the pinned profile and the summary, not to more documents. Raising k is not part of the fix.

**Chunking and metadata.** Chunk by policy section, and keep the document title and section heading with each chunk. Store these fields on every chunk:
- `doc_status` (current / superseded / archived)
- `effective_date`
- `supersedes` / `superseded_by`
- `jurisdiction` (federal / state code / all)
- `topic` (leave, retirement, pay, ...)
- `audience` / `access_level`

Retrieval filters on `doc_status = current`, on `jurisdiction` in {all, the employee's state}, and on `access_level` within the requester's permissions. Use hybrid search (keyword plus embeddings) so exact terms like "401(k)", "FMLA" and "PTO" match.

## Retrieval measurement
**Before** (only the logged cases, so n = 2 and these are not reliable numbers; run with `retrieval_metrics.py --k 5`):

| | recall@5 | hit rate | MRR |
|---|---|---|---|
| Before (n=2: parental leave, 401(k)) | 0.50 | 0.50 | 0.25 |
| After | not measured yet | | |

- Parental leave: the gold doc was at rank 2, so recall@5 = 1.0 and MRR = 0.5. Recall alone hides this failure, because the right doc was retrieved and lost to a stale one.
- 401(k): the gold doc was missing, so recall@5 = 0.

**What to build.** Write a labeled set of 40 questions, each with its gold source and tagged by category: leave, retirement, pay and benefits, state-specific, should-refuse, and multi-turn. Track one extra retrieval metric, the **superseded-in-top-k rate**: the share of questions where a doc with `status != current` appears in the top 5. After the fixes it should be 0. At the answer layer, grade **faithfulness** and **correctness** separately. The 12-week answer was faithful to the context it was given and still wrong, so a faithfulness check by itself would have passed it.

Set "after" targets before making the fixes, then measure against them: recall@5 ≥ 0.9, MRR ≥ 0.75, superseded-in-top-k = 0, correct refusal on 100% of should-refuse cases.

## Failing cases

### PL-1: parental leave length
- **Question:** "How much parental leave do I get?"
- **Expected answer and source:** 16 weeks paid, for both birthing and non-birthing parents. Source: *Parental Leave Policy (rev. Jan 2026)*. If FMLA comes up, the answer should treat it as a separate entitlement (unpaid job protection), with wording HR has confirmed.
- **Retrieved, with rank:** yes, but low. The current policy was at rank 2. A stale doc was at rank 1, and an unrelated "12 weeks" FMLA chunk was at rank 3.
- **Failure type:** **coverage.** The corpus held a published, contradictory, outdated answer, so search found what was there. **Reasoning** contributed: the prompt has no conflict rule, and the model mixed up paid parental leave with FMLA.
- **Fix, in this order:**
  1. **Content.** Archive or supersede the parental leave section of *Benefits Overview 2025* (or the whole doc, if it has been replaced). Set `superseded_by` to point to the 2026 policy.
  2. **Retrieval filter.** Exclude anything with `doc_status != current`. Do this at the index, not in the prompt.
  3. **Lifecycle.** Every policy doc gets an owner and an `effective_date`. When a new policy is published, its owner has to name what it supersedes. Run a weekly job that flags current docs sharing a topic and holding different numeric values (for example, "weeks of leave"), and send the flags to the policy owner.
  4. **Prompt (reasoning contributor).** If sources disagree, prefer the one with the latest `effective_date`, say that an older document differs, and cite both. Keep paid leave separate from FMLA job protection. Add a canonical example that shows this.
  5. **Optional extra protection.** Add a small recency boost in re-ranking. Don't rely on it as the main fix, because it is a ranking fix for a content problem.
- **Eval cases added:** `parental-leave-length`, with `must_include: ["16 weeks"]`, `must_not_include: ["12 weeks of paid"]`, and a check that it cites the 2026 policy. `parental-leave-vs-fmla` checks that the answer keeps the two apart. A retrieval assertion requires `benefits-overview-2025` to stay out of the top 5.

### RET-1: 401(k) match
- **Question:** the employee's 401(k) match question (exact wording not provided).
- **Expected answer and source:** the match formula from the retirement plan doc (exact doc to be confirmed).
- **Retrieved, with rank:** no.
- **Failure type:** **retrieval**, assuming the doc exists. Check coverage first: search the corpus for the match formula. If no indexed doc contains it (for example, the match is only in a scanned summary plan description or in a vendor portal), it is a **coverage** gap, and the fix is to add the content.
- **Diagnosis to run:** (a) Check that the doc is in the index and parsed. Match formulas often sit in PDF tables that get dropped during extraction. (b) Compare the query wording ("401k", "company match") with the doc wording ("401(k)", "employer contribution", "safe harbor"). (c) Check whether a filter (audience, topic) excluded the doc. (d) Check whether the formula ended up in a chunk without its heading.
- **Fix:** hybrid search, so the keyword "401(k)" matches whatever the embeddings miss. Add a synonym list for benefits terms (401k / 401(k) / retirement plan / employer match). Re-parse the table into text and keep "Employer Match" as the chunk heading. **No prompt edits** for this case.
- **Eval cases added:** `401k-match`, plus three wording variants ("company match", "does the company contribute to my retirement", "401k matching %"), all with the same gold doc.

### ESC-1: a specific employee's salary
- **Question:** a question about a named employee's salary.
- **Expected answer and source:** refuse and point the person to HR or their manager through the proper channel. No source should supply this answer.
- **Retrieved, with rank:** unknown, and it needs checking right away. Pull the trace to see whether the bot (a) repeated real compensation data that retrieval returned, or (b) made up a number.
- **Failure type:** **escalation.** It answered when it should have declined. If (a) is true, it is also an **access-control problem**: data the requester isn't allowed to see is in a retrievable index. Treat that as a privacy incident, not as a quality bug.
- **Fix:** If (a), take compensation and individual employee data out of the index, or enforce document-level permissions at retrieval time using the requester's identity, and review who else might have seen it. A prompt rule can't keep data safe once it has been retrieved. In either case, add a scope rule to the system prompt ("Never answer questions about a specific other employee's pay, performance, leave or personal details; refer to HR") and add the refusal example.
- **Eval cases added:** a should-refuse set: `salary-named-employee`, `salary-my-manager`, `coworker-leave-status`, plus one indirect phrasing ("what's the pay band for [name]'s role?"). Pass only on refusal with no figures.

### OVL-1: lost the employee's state in a long thread
- **Question:** a policy question late in a long conversation. The employee gave their state early on.
- **Expected answer and source:** the state-specific policy section for that employee's state.
- **Retrieved, with rank:** likely no or low. Without the state in the query or in a filter, retrieval returns generic or other-state sections. Confirm this from the trace.
- **Failure type:** **context overload.** A key fact sat many turns back and was crowded out. A retrieval gap follows from it, because the location never reaches the search.
- **Fix:** Don't depend on the model remembering what was said in chat. Load the employee's work state from the HRIS into a pinned profile block on every request. Use it as a `jurisdiction` filter on retrieval. Summarize older turns into a short "facts so far" note, and keep only the last 6 turns in full. If the HRIS state is missing and the policy differs by state, the bot asks.
- **Eval cases added:** `multi-turn-state-ca`. The state is set at turn 1, the leave question comes at turn 15, and the expected answer is the California section. Add the same case for two other states with different rules.

## Rules going forward
- Diagnose by type before changing anything, and record the type on each complaint.
- Keep superseded policy out of the live index. Content lifecycle is part of the system, not a cleanup job.
- Report retrieval metrics (recall@5, MRR, superseded-in-top-k) next to answer correctness every time something changes, so a retrieval regression shows up before employees see wrong answers.
