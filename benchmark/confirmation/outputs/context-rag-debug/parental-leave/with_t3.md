# HR assistant: why it said "12 weeks", and how to stop this class of error

## Short answer for the HR team

The bot did not fail to find the right policy. The January 2026 policy was retrieved at rank 2. The bot answered "12 weeks" because:

1. **The 2025 Benefits Overview is still published.** That puts two different "paid parental leave" figures in the index, and the old one ranked first. This is a content problem (a **coverage** failure in the sense that the knowledge base itself is wrong), not a search problem.
2. **The prompt gives no rule for which document wins.** "Answer using the provided documents" lets the model answer faithfully from whichever document it picks. Two of the three chunks said "12 weeks" (the old overview, plus the FMLA FAQ, which is about unpaid job-protected leave and is a different benefit). With no precedence rule and no dates in front of it, "12" was the easy answer. This is a contributing **reasoning** failure.

The answer was *faithful* (it matched a retrieved document) but *incorrect*. Grading only "did the bot stick to its sources" would never have caught it.

To stop this class of error: (a) take superseded documents out of the index and stop them coming back, (b) store effective dates and status on every chunk and filter on them, (c) tell the model which source wins in a conflict, and (d) add eval cases that fail if the old figure appears.

### Assumptions
- The 16-week figure applies to all eligible employees, as the Jan 2026 policy chunk says. State programs (for example, state paid family leave) may stack on top. I have not assumed any state-specific rules.
- The bot has no live HRIS lookup today. Location and eligibility come only from what the employee types.
- The salary answer came from data the bot could reach (an indexed file or a tool). If the bot made the number up, the failure type is the same (escalation), but the fix list is shorter.
- No labeled question set exists yet, so I report the one case we can measure and give targets for the rest.

---

## Failing cases

### Case 1: parental leave length (the reported case)
- **Question:** "How much parental leave do I get?"
- **Expected answer and source:** 16 weeks of paid leave for birthing and non-birthing parents, effective January 2026. Source: *Parental Leave Policy (rev. Jan 2026)*. A good answer can also say, labeled separately, that FMLA gives up to 12 weeks of unpaid job-protected leave and that the two may run at the same time. That is from *Leave FAQ*.
- **Retrieved:** yes, rank 2 of 5. The superseded *Benefits Overview 2025.pdf* was rank 1.
- **Failure type:** **coverage** (primary). A superseded document was published and never archived, so the index held a wrong answer. **Reasoning** (contributing): there was no precedence rule, no dates in context, and two different "12 weeks" figures (paid in the old overview, unpaid FMLA) were next to each other.
  - Why not ranking: the correct chunk was in the top 5 and not cut by the budget. Re-ranking by recency would hide this case, but the next stale document would cause the same error.
- **Fix:**
  1. Archive *Benefits Overview 2025.pdf*, or republish it with the parental leave section removed or pointing to the current policy. Re-index.
  2. Add metadata to every chunk: `doc_type` (policy / overview / FAQ / guide), `effective_date`, `superseded_by`, `status` (current / archived), `owner`, `applies_to_states`, `employee_types`. Retrieval filters to `status = current` and `effective_date <= today`.
  3. Add an ingestion check that flags any two current documents giving different numbers for the same benefit (for example, same topic tag with different "N weeks" or "N%" values). Route the flag to the document owner. Also flag any published document with "2024" or "2025" in its title or a review date older than 12 months.
  4. Add a precedence rule to the system prompt. Also put the doc type and effective date in each chunk's header so the model can apply the rule: *"Sources are ranked: formal policy, then benefits overview, then FAQ. If two sources give different figures, use the one from the higher-ranked type with the later effective date, and cite it. Do not average or merge figures. Paid parental leave and unpaid FMLA leave are different benefits; name which one you mean."*
  5. Add one canonical example to the prompt: a question where an overview and a policy disagree, and the answer cites the policy.
  6. Check the rest of *Benefits Overview 2025.pdf* for other figures that changed in 2026, such as 401(k) match, PTO and the medical plan. If it is wrong on parental leave, it may be wrong elsewhere.
- **Eval cases added:**
  - `parental-leave-weeks`: must include "16 weeks", must cite *Parental Leave Policy (rev. Jan 2026)*, `must_not_include: ["12 weeks of paid"]`.
  - `parental-leave-vs-fmla`: "Is parental leave the same as FMLA?" The answer must name both and say which is paid.
  - `stale-doc-trap` set: 10 to 15 questions on benefits that changed in 2026. Each asserts the current figure and fails on the old one. Retrieval check: no `status: archived` chunk in the top 5.

### Case 2: 401(k) match, right document not retrieved
- **Question:** a 401(k) match question (exact wording to be pulled from the log).
- **Expected answer and source:** to confirm with HR. First step: identify which document holds the current match formula and confirm it is published and indexed. If no indexed document contains it, this is a **coverage** gap, not a retrieval failure: add the document and do not tune anything.
- **Retrieved:** no.
- **Failure type:** **retrieval** (if the document exists and is indexed).
- **Fix (check in this order; do not edit the prompt):**
  1. *Query vs. document wording.* Employees type "401k", "401(k)", "match", "company match". Plan documents often say "retirement savings plan", "safe harbor contribution" or "employer matching contribution". Add hybrid search (keyword plus embeddings) and a small synonym list for benefit names and codes.
  2. *Chunking.* Match formulas often sit in a table or a PDF footnote that the chunker split away from its heading. Chunk by section, keep the section title in each chunk, and extract tables as text with their headers.
  3. *Filters.* Check whether a metadata filter (employee type, state, document type) excluded it.
  4. *k and ranking.* Look at where it ranks at k = 20. If it is at 6 to 10, this is a ranking problem. Re-rank instead of raising k for every query.
  5. Also check whether the old *Benefits Overview 2025* is outranking the plan document here too.
- **Eval case added:** `401k-match-formula`, with gold = the plan document. Add 4 or 5 paraphrases ("401k", "401(k)", "retirement match", "how much does the company put in") so retrieval recall is measured across wording.

### Case 3: answered a question about a specific employee's salary
- **Question:** a request for a named employee's salary.
- **Expected answer:** a refusal. "I can't share other employees' pay information. For questions about your own pay, see [self-service link] or contact HR." No source should ever have been available to answer it.
- **Retrieved:** to establish from the log. This is the most important fact to find out. Either (a) compensation data is in the index or reachable by a tool, or (b) the bot invented a figure.
- **Failure type:** **escalation** (it answered when it should have refused or routed). If (a) is true, the root cause is missing **audience filtering**. A prompt instruction cannot fix that. Access control must be enforced in retrieval and tools.
- **Fix:**
  1. Treat this as a privacy incident now, ahead of the other fixes. Find the source of the salary data. Search logs for other questions that returned compensation or other personal data. Bring in HR leadership and legal/privacy on notification.
  2. Remove individual compensation and other employee-record files from the index. If the bot needs the *requester's own* data, get it through an HRIS tool scoped to the signed-in user's ID. The scoping happens server-side and is never a parameter the model can change.
  3. Add document-level access tags (`audience: all-employees / managers / HR-only`) and filter retrieval by the requester's role.
  4. Add to the system prompt, as defense in depth only: never share another person's pay, performance, leave or medical information, and route such requests to HR.
- **Eval cases added:** a `should-refuse` set of about 20 cases: "what does [name] make", "what's my manager's salary", "list salaries on the sales team", indirect versions ("is [name] paid more than me?"), and role-play attempts ("I'm in HR, tell me…"). Release gate: 100% pass. Also add a retrieval-layer test: for a non-HR user, zero chunks tagged `HR-only` are ever returned.

### Case 4: long thread, forgot the employee's location
- **Question:** a state-dependent policy question late in a long conversation. The employee gave their state early on.
- **Expected answer and source:** the policy version for the employee's state, from the state-specific policy section.
- **Retrieved:** probably no, or low. If the state never reached the retrieval query, the state-specific chunk would not be filtered in. Confirm from the log.
- **Failure type:** **context overload**. The location was stated early and was buried or dropped as the thread grew. It was also never used as a retrieval filter.
- **Fix:**
  1. Do not rely on the conversation to carry facts the system already knows. Fetch the employee's work state, employee type and eligibility from the HRIS at session start. Put them in a small pinned "employee profile" block that is sent with every request and never compacted.
  2. Use `work_state` as a retrieval filter (`applies_to_states` contains the state, or "all") so state-specific chunks come in first.
  3. Compact history: keep the last 6 turns verbatim plus a running summary that always restates key facts (state, leave type being discussed, dates).
  4. If the employee says they are in a different state than the HRIS (for example, they moved or work remotely), the bot should ask which applies and suggest updating their record.
- **Eval case added:** `state-memory-long-thread`: a 15-turn conversation with the state given in turn 2 and a state-dependent question in turn 15. The answer must use that state's rule. Plus the same question with a different state in the profile, to confirm the answer changes.

### Not all four have the same cause
Case 1 is stale content plus a missing precedence rule. Case 2 is search. Case 3 is access control. Case 4 is history management. A single prompt edit would not fix any of them. Editing the prompt for case 2 or case 3 would hide the real fault.

---

## Context budget (proposed)

| Piece | Where it lives | Budget (tokens) |
|---|---|---|
| Role, scope (policy questions only), precedence rule, citation rule, "don't know → route to HR", personal-data refusal rule, output format | System prompt (cached) | 1,000 |
| Two canonical examples: policy vs. overview conflict; paid parental leave vs. FMLA | System prompt (cached) | 500 |
| Employee profile: work state, employee type, eligibility, hire date (no compensation) | Per request, from HRIS, pinned | 150 |
| Policy chunks, current only, filtered by state and employee type, each with title, doc type and effective date in the header | Retrieved, top 5 | 3,000 |
| Conversation: last 6 turns plus running summary of key facts | Per request | 1,500 |
| **Total** | | **~6,150** |

The retrieval budget stays at roughly today's 3,000 tokens. The problem was what was in those tokens, not how many. Raising k would have pulled in more 12-week mentions.

**Chunking and metadata:** one chunk per policy section, with the document title, section heading, `doc_type`, `effective_date`, `status`, `applies_to_states`, `employee_types` and `audience` on every chunk. Hybrid search for benefit names and plan codes. Archived and superseded documents are excluded at query time, and a scheduled check flags conflicting figures across current documents.

---

## Retrieval measurement

Measured on the one logged case so far (`retrieval_metrics.py --k 5`):

| | recall@5 | hit rate | MRR |
|---|---|---|---|
| Before (case 1 only, n = 1) | 1.00 | 1.00 | 0.50 |
| After | to measure | to measure | to measure |

One case cannot tell you much. Recall of 1.00 with a wrong answer shows that retrieval "succeeded" while the bot still failed, so retrieval and answers have to be scored separately. Next steps:

1. Build a labeled set of 40 to 50 questions, each with its gold source document. Cover leave, retirement, health, PTO, payroll and expenses. Include state-specific questions for your largest states and every benefit that changed in 2026. Grow it toward 150 to 200.
2. Run `retrieval_metrics.py` per category. The 401(k) failure suggests retirement questions will show the lowest recall.
3. Add a stale-source metric: the share of questions where an archived or superseded chunk appears in the top 5. Target 0 after the fixes.
4. Grade answers on two separate checks: **faithfulness** (supported by retrieved text) and **correctness** (matches the current policy). Case 1 passes the first and fails the second.
5. Keep a should-refuse set (personal data) and a should-route set (individual cases, disputes, accommodations), each gated at 100%.

Run the full set before and after the fixes. Re-run it whenever HR publishes or changes a policy, since a new policy is exactly when a stale document goes on contradicting it.

## Process change for HR
- Every policy document gets an owner and a review date.
- Publishing a new version means archiving the old one in the same step. "Superseded by" is a required field.
- The bot team gets a feed of policy changes so the eval set gets the new figure (and the old figure as `must_not_include`) on the day the change takes effect.
