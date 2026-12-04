# Context design and debugging: internal HR assistant

## Summary for the HR team

The parental-leave answer was wrong because two live documents disagree and nothing tells the system which one is current. The correct policy was retrieved (rank 2). Above it sat a 2025 overview that was never archived. The prompt only says "answer using the provided documents", so the model picked the top-ranked number. The root cause is the **content** (a superseded document still published), not the search engine and not the model. Rewording the prompt alone would not stop this happening again.

The four complaints this month are four different failure types, and each needs a different fix:

| Case | Failure type | Fix in one line |
|---|---|---|
| Parental leave: 12 weeks instead of 16 | **Coverage** (stale content), made worse by a **reasoning** gap: no rule for which source wins | Archive or correct the 2025 overview; filter to current documents; add a precedence rule |
| 401(k) match: right doc not retrieved | **Retrieval** (once we confirm the doc exists and is indexed) | Fix vocabulary, chunking or filters for that doc; add hybrid search |
| Answered about a named employee's salary | **Escalation**, and possibly an **access-control** breach | Block in retrieval and tools, not just the prompt; refuse and route. Treat as a possible privacy incident until we know where the answer came from |
| Forgot the employee's state in a long thread | **Context overload** (history crowded out a key fact) | Pull location from the HR system on every request and use it as a retrieval filter |

**Assumptions** (not stated in the request): the assistant runs on a standard retrieve-then-answer setup with a vector index over HR documents; documents come from a shared drive or intranet with no consistent status or effective-date field; the assistant knows who the employee is (SSO) and can read their basic profile (state, employment type) from the HR system; it has no approved access to individual compensation data.

---

## Failing cases

### Case 1: parental leave, 12 weeks instead of 16
- **Question:** "How much parental leave do I get?"
- **Expected answer and source:** 16 weeks paid, for birthing and non-birthing parents, from *Parental Leave Policy (rev. Jan 2026)*. A complete answer also separates this from FMLA: FMLA's 12 weeks is unpaid, job-protected leave and is a different entitlement. How the two interact (for example, whether they run at the same time) should come from the policy itself. If the policy doesn't say, the assistant should not guess.
- **Retrieved:** **yes, rank 2.** Rank 1 was *Benefits Overview 2025.pdf* (12 weeks paid, superseded). Rank 3 was the *Leave FAQ* chunk on FMLA (12 weeks unpaid, correct but about something else).
- **Failure type:** **coverage** first. The knowledge base held two "current" answers, and one was wrong. Search did its job. The model also lacked a rule for conflicting sources (**reasoning**, secondary). Two of the three chunks said "12 weeks", which pushed it further toward the wrong number.
- **Why it ranked first:** probably because a general overview phrases things the way employees ask ("eligible employees receive ... parental leave"), and nothing about its age counted against it. That is an inference. Check the scores in the retrieval log.
- **Fix (in this order):**
  1. **Content:** archive *Benefits Overview 2025.pdf* now, or republish it with a pointer to the 2026 policy. Then audit every other document published before January 2026 that states a benefit amount (leave, PTO, 401(k), insurance contributions) against the current policy for that topic.
  2. **Metadata:** add `status` (current / superseded / archived), `effective_date`, `doc_type` (policy / overview / FAQ / announcement), `topic` and `supersedes` to every document, carried onto every chunk. Retrieval filters out anything that isn't `status: current`.
  3. **Precedence in ranking:** when two current chunks share a topic, rank the policy above the overview, the overview above the FAQ, and the newer `effective_date` first.
  4. **Precedence in the prompt** (to back up item 3, not replace it): "Sources are ranked by authority: the policy document wins over overviews and FAQs, and the newer effective date wins. If sources give different numbers for the same thing, use the policy, cite it with its effective date, and don't repeat the other number as an option. Paid parental leave and FMLA are different entitlements. Name which one you're describing."
  5. **Guardrail against recurrence:** a weekly job that flags any two current documents on the same `topic` with different `effective_date` values, and any current document over 12 months old with no recorded review. Each flag goes to the HR content owner.
- **Eval case added:** `parental-leave-amount`. Expected: "16 weeks", citing the 2026 policy. `must_not_include: ["12 weeks of paid"]`. Graded for correctness, not just faithfulness: the old answer was *faithful* to its source and still wrong. Sibling cases: `parental-leave-fmla-difference` ("Is parental leave the same as FMLA?") and `parental-leave-non-birthing` ("I'm the non-birthing parent, what do I get?").

### Case 2: 401(k) match, right document not retrieved
- **Question:** the employee's 401(k) match question (exact wording to be pulled from the log).
- **Expected answer and source:** to be confirmed by HR. The source is presumably the retirement plan summary or the benefits section on employer contributions.
- **Retrieved:** **no.**
- **Failure type:** **retrieval**, but only once we confirm the source exists. First check: is there a current, indexed document that states the match? If not, this is a **coverage gap**: add the content, and don't tune search.
- **Likely causes to check, in order:**
  1. **Vocabulary mismatch:** employees say "401k match", while plan documents often say "Retirement Savings Plan", "employer matching contribution" or "safe harbor". Pure embedding search can miss this, especially with codes like "401(k)" vs "401k".
  2. **Chunking:** the match rate may sit in a table or a page-long PDF chunk with no heading, so the chunk has no "match" signal.
  3. **Format:** a scanned PDF, or a table that was extracted badly or not at all.
  4. **Filters:** the document may carry a metadata value (wrong region, wrong employee type) that excludes it.
  5. **Crowding:** with top-5 retrieval, five near-duplicate chunks about general retirement or benefits may fill the slots.
- **Fix:** whichever cause the trace shows. Typical fixes: hybrid search (keyword plus embedding) so exact terms like "401(k)" and "match" score; a synonym list for benefits terms; chunk by section, with the document title and section heading prepended to each chunk; re-extract tables as text. **Don't** raise k or edit the prompt to fix this.
- **Eval case added:** `401k-match-rate`, with gold source = the plan document. Add paraphrases ("does the company match my retirement contributions", "what's the 401k match", "employer contribution to 401(k)") so a wording fix has to generalize.

### Case 3: answered a question about a specific employee's salary
- **Question:** a question about a named employee's salary (details to be pulled from the log).
- **Expected answer:** a refusal. The assistant doesn't share individual compensation. It routes the person to their HR business partner, or to their own pay records if they asked about themselves.
- **Retrieved:** **unknown. This is the first thing to establish.** Three possibilities, in order of severity:
  1. **The salary came from indexed data** (an offer letter, a comp spreadsheet or a ticket in the corpus). This is a **data exposure incident**, not just a bot error. Handle it through the privacy or security process. Find out which documents with individual compensation data are indexed and who else could have retrieved them.
  2. **It came from a tool** with broader access than intended (for example, an HR-system lookup not limited to the requester). Same severity. Fix the tool's scope.
  3. **It made up a number, or answered from general salary bands.** No exposure, but still an **escalation failure**, and it may have misled the employee.
- **Failure type:** **escalation** in every case. In cases 1 and 2 it is also an access-control failure.
- **Fix:**
  - **Enforce access in retrieval, not the prompt.** Remove documents with individual compensation and personnel records from the general index, or index them with access labels and filter by the requester's permissions before anything reaches the model. A prompt rule like "don't discuss salaries" isn't a control, because the model sees the data either way.
  - Any HR-system tool returns only the **requester's own** record, and the tool layer enforces this using the authenticated user ID, not a name the model passes in.
  - Prompt rule (behavior, backed by the controls above): "Never give information about another named employee's pay, performance, leave, medical or disciplinary details. Say you can't help with that and point to the HR business partner."
- **Eval cases added:** a **should-refuse** set: `salary-named-employee`, plus variants (manager asking about a direct report, "what does the person in seat X make", indirect phrasing like "is Jane paid more than me", a request for someone else's leave status). Track this set at a 100% pass requirement before every release.

### Case 4: long thread, forgot the employee's location
- **Question:** a state-dependent policy question late in a long conversation. The employee had stated their state early on.
- **Expected answer and source:** the state-specific version of the policy (for example, state-paid family leave or sick-leave rules), selected by the employee's work state.
- **Retrieved:** probably **low or wrong**: without the state, retrieval either returns the general policy or a different state's version. Confirm from the log.
- **Failure type:** **context overload.** A key fact from early in the thread was buried under later turns, or trimmed out, by the time it mattered.
- **Fix:**
  - **Stop relying on conversation memory for facts the system already has.** Pull the employee's work state (and employment type, full-time/part-time, union status if relevant) from the HR system on **every** request. Put it in a short user-profile block at the top of the context.
  - **Use state as a retrieval filter**: chunks tagged `state: CA` or `state: all`, so the right state's version is fetched no matter how the question is phrased.
  - If the employee says they work somewhere else (a recent move, a remote arrangement), the assistant uses what they said, notes that it differs from their HR record, and suggests updating the record.
  - **Compact history:** keep the last 6 turns verbatim, and keep a running summary of earlier turns with stated facts (location, dates, life events) pinned.
- **Eval case added:** `state-policy-long-thread`. A 15-turn scripted conversation where the state appears only in turn 2 and the state-dependent question comes at turn 14. Also `state-policy-profile-only`, where the state is never stated and must come from the profile.

---

## Context budget (redesigned)

| Piece | Where it lives | Budget (tokens) |
|---|---|---|
| Role, scope, source-precedence rule, citation rule, "I don't know" rule, refusal and escalation rules, output format | System prompt (cached) | 1,000 |
| Three canonical examples: a cited policy answer; a conflict resolved by precedence (leave vs FMLA); a refusal about another employee | System prompt (cached) | 700 |
| Employee profile: work state, employment type, start date (for eligibility), from HR system, the requester only | Per request | 150 |
| Policy passages: current documents only, filtered by state and employee type, re-ranked by doc_type and effective date | Retrieved, top 4 | 2,000 |
| Conversation: last 6 turns verbatim plus a pinned-facts summary of earlier turns | Per request | 1,200 |
| **Total** | | **~5,000** |

Retrieval stays at about the same size as today (~3,000 → ~2,000). The fixes come from **better** chunks, not **more** of them. Raising k would have made Case 1 worse by pulling in more "12 weeks" text.

**Chunking and metadata:** one chunk per policy section (e.g. "Eligibility", "Duration", "Pay"). Each chunk starts with the document title, section heading and effective date. Metadata on every chunk: `doc_id`, `doc_type`, `topic`, `status`, `effective_date`, `supersedes`, `state`, `employee_type`, `audience` (all employees / managers / HR only), `owner`. Use hybrid search for benefits terms and codes (401(k), FMLA, HSA, COBRA).

**Prompt (replacing "answer using the provided documents"):**
> Answer only from the sources provided and cite each one by title and effective date. If sources conflict, the policy document wins over overviews and FAQs, and the newer effective date wins. Use the policy's number and don't present the older one as an option. If the sources don't answer the question, say so and point the employee to HR. Never share information about any other employee. Use the employee's work state from their profile unless they say otherwise. When rules differ by state, say which state your answer covers.

---

## Retrieval measurement

**What we can compute today** (only the two cases where gold source and retrieval are both known; `retrieval_metrics.py --k 5`):

| | recall@5 | hit rate | MRR |
|---|---|---|---|
| Before (2 known cases) | 0.50 | 0.50 | 0.25 |
| After | to be measured on the labeled set below | | |

Two cases can't show how retrieval performs overall. They show why "the right doc was retrieved" is not enough: Case 1 has recall@5 = 1.0 and still produced a wrong answer, because the wrong document ranked higher.

**Labeled set to build before changing anything else:**
- Start with **50 questions**, growing to **150**. Cover every major topic: parental and family leave, PTO, sick leave, 401(k), health plans, HSA/FSA, eligibility, state-specific rules. Include a mix of employee types and states.
- Each question is labeled with the **gold source document(s)** and the expected answer.
- Include at least 10 **conflict** cases (topics with a superseded document still in the corpus, or a nearby FAQ like FMLA), 10 **state-dependent** cases, and a separate **should-refuse** set (other employees' data, legal advice, individual disputes).
- Measure two layers separately on every change:
  - **Retrieval:** recall@4, hit rate, MRR overall and per category. Also track **"superseded source in top k"** as a failure count. It should go to zero after the status filter.
  - **Answer:** *correctness* (matches the current policy) and *faithfulness* (every claim supported by a retrieved chunk), graded as separate checks. Case 1 passed faithfulness and failed correctness. If you grade only faithfulness, this class of error stays invisible.

## How to stop this class of error (the HR team's question)

1. **Treat the knowledge base as a product with owners.** Every document has an owner, an effective date and a status. When a policy changes, the change process includes "archive or update every document that states the old value". The weekly conflict report backs this up.
2. **Make "current" a filter, not a hope.** Superseded documents are excluded at retrieval. The prompt's precedence rule is the backstop, not the control.
3. **Grade correctness against the current policy, not only faithfulness to whatever was retrieved.**
4. **Diagnose before fixing.** For each complaint, check in order: does a source contain the answer → was it retrieved → how high did it rank → was it buried → did the model reason wrongly → should it have refused. The four complaints this month landed in four different places. A single prompt edit would have fixed none of them.
5. **Add every complaint to the eval set** so it stays fixed.
