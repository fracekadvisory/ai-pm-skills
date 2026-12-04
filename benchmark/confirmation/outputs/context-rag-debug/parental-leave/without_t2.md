# HR Assistant: Parental Leave Error Diagnosis and the Three Other Complaints

## Summary

The assistant said 12 weeks because **the correct document was retrieved, but ranked below an old document that contradicts it. Nothing in the prompt told the model which source wins when sources disagree.** This was not a retrieval miss. Rank 2 held the right answer. The failure is a mix of three things:

1. **Content governance.** "Benefits Overview 2025" is still published and indexed after the policy changed. This is the root cause.
2. **Ranking.** A summary document with no effective date outranked the authoritative policy. Recency and authority play no part in the ranking.
3. **Reasoning and conflict handling.** The prompt says "answer using the provided documents" and gives no precedence rule. The model took the top-ranked chunk, and the FMLA "12 weeks" chunk at rank 3 made "12" look even more certain.

The three other complaints are **different failure types** and need different fixes:

| Complaint | Failure type | Severity |
|---|---|---|
| Parental leave 12 vs 16 weeks | Stale content + ranking + no conflict rule (reasoning) | High: a wrong answer on a benefit people act on |
| 401k match: right doc not retrieved | Coverage **or** retrieval. Still to be confirmed | Medium |
| Answered about a specific employee's salary | Access control / scope / escalation failure. **Not a quality bug** | **Critical: a possible privacy incident** |
| Long thread forgot employee's state | Context and state management (history overload) | High: gives the wrong policy for the person's state |

**Assumptions** (I have only the log excerpt and the complaint descriptions):
- The model saw all top 5 chunks in rank order, with no document titles or dates in the context. I need to check this in the trace.
- The index is a single vector index over HR documents and has no metadata filters.
- The salary answer may have come from an indexed document, from a tool, or from a hallucination. The trace has not been checked yet.

---

## 1. Parental leave: what went wrong, step by step

### 1.1 Confirm the diagnosis from the trace before fixing anything

| Question | Why it matters | Where to look |
|---|---|---|
| Was the Jan 2026 policy chunk in the final context, or was it cut off by truncation? | If it was cut, this is context assembly, not reasoning | Final prompt in the trace |
| Did the chunks carry title, doc type and effective date? | Without dates, the model **cannot** tell which source is newer | Final prompt |
| Did the answer cite a source? Which one? | Shows which chunk the model actually used | Response + citations |
| Is the answer the same on reruns? | One-off sampling vs a systematic error | Rerun 5–10 times |
| Do other benefit topics have a "2025 overview" vs "2026 policy" split? | Tells us how big the problem is | Index audit |

Assuming the trace confirms that both chunks were present with no dates, the failure chain is:

```
Stale doc never archived  ->  indexed as equal to policy  ->  ranks #1 (strong lexical/semantic match to "parental leave")
 -> prompt has no precedence rule  ->  model picks rank #1  ->  FMLA "12 weeks" chunk reinforces "12"
 -> no conflict surfaced, no effective date shown to user
```

### 1.2 Why this is a "class" of error

Any policy that changes while an older summary, FAQ, slide deck or onboarding guide stays published will break the same way. HR content is full of these: annual benefits overviews, open-enrollment guides and FAQs. The fix has to work at the **source and pipeline level**, not only for parental leave.

### 1.3 Fixes, in priority order

**A. Content governance (root cause, do this first)**
- Archive or unpublish "Benefits Overview 2025.pdf" right away, or stamp it as superseded. Remove it from the index today.
- Audit the index for every document with a year in its title, or older than 12 months, that covers a topic which also has a newer policy document. Expect more of these.
- Every indexed document needs these fields: `doc_type` (policy / summary / FAQ / form), `effective_date`, `superseded_by`, `owner`, `status` (active / archived), `jurisdiction` (all / state list) and `last_reviewed`.
- Make archiving part of the policy-change process. Publishing a revised policy should require the owner to list which documents it supersedes. No sign-off means no publish.

**B. Retrieval and ranking**
- **Filter** `status != active` and any document with a `superseded_by` value before ranking. Superseded content should never reach the model.
- **Prefer authority:** when a policy document and a summary or FAQ both match, rank the policy document higher (`policy > FAQ > overview`).
- **Prefer recency** within the same topic and doc type.
- Use a reranker, cross-encoder or LLM-based, with these fields as features. Similarity score alone is not enough.

**C. Context assembly**
- Put a header on every chunk: `[Source: Parental Leave Policy | type: policy | effective: 2026-01-01 | applies to: all US]`. The model can't resolve a conflict it can't see.
- Remove chunks that cover the same topic from superseded or lower-authority documents when a higher-authority one is present.

**D. Prompt: precedence and conflict rules**
Replace "answer using the provided documents" with explicit rules:
- "If documents disagree, use the one with type=policy and the most recent effective date. Cite it, including its effective date."
- "If you can't tell which one is current, say the documents conflict, give both, and refer the employee to HR (link). Don't pick one silently."
- "Keep paid and unpaid leave apart: paid parental leave and FMLA job-protected leave are different entitlements and can run at the same time."
- "If the documents don't answer the question, say so. Don't fill the gap."

**E. Answer format**
- Always show the source and its effective date ("16 weeks paid — Parental Leave Policy, effective Jan 2026"). Users and HR can then spot staleness themselves.

### 1.4 Remediation for the affected employee(s)

- HR should contact the employee who got the wrong answer.
- Search the logs for every parental leave answer since Jan 2026 that said "12 weeks paid" or cited the 2025 overview. Other people may have planned around the wrong number.

---

## 2. The other three complaints

### 2.1 401k match: "right doc wasn't retrieved at all"

This could be **coverage** (the document isn't in the index) or **retrieval** (it's in the index but didn't come back). The fixes are different, so find out which one first.

**Diagnostic steps:**
1. **Is the document in the index?** Search by title or doc ID. If it's missing (ingestion failure, unsupported format, scanned PDF without OCR, excluded folder), this is **coverage**. Fix the ingestion and add an ingestion coverage report.
2. **If it's indexed:** where does its best chunk rank for the user's exact query, at top 20, top 50 or top 100?
   - Ranked 6–50: **ranking** problem. Add a reranker, use hybrid search and retrieve more candidates before reranking.
   - Not in the top 100: **retrieval / representation** problem. Likely causes:
     - **Vocabulary mismatch:** the user says "401k match" but the document says "Retirement Savings Plan employer contribution" or "safe harbor contribution." Fix with hybrid BM25 + dense search, a synonym list or query rewriting ("401k" -> "retirement plan, employer match, contribution").
     - **Chunking:** the match formula sits in a table, or the chunk holds the formula but not the heading that names it. Fix by keeping headings with chunks, handling tables properly and adding document-title context to each chunk.
3. **Check the answer side:** with the right document missing, did the bot say it didn't know, or did it guess? If it guessed, that is a second failure (the "documents don't answer it, say so" rule).

### 2.2 Answered a question about a specific employee's salary

**This is an authorization and scope failure, not a retrieval-quality issue. Treat it as a possible privacy incident.**

**Steps right away:**
- Pull the trace. Find out **where the figure came from**:
  - **An indexed document** (a comp spreadsheet, offer letter, or a salary band file with names in it): sensitive data got into a corpus that every employee can search. This is the worst case. Remove the document, check what else got in, and bring in Legal/Privacy to decide whether this is a reportable incident.
  - **A tool or HRIS call:** the tool runs with service-account permissions instead of the asking user's.
  - **Hallucination:** no data leaked, but the bot still took on a question it should refuse.
- Check the logs for other questions about named individuals.

**Fixes:**
- **Ingestion:** keep person-level compensation, performance, medical and disciplinary documents out of the general index. Classify documents at ingestion and block them by default.
- **Permission-aware retrieval:** filter on the asking user's entitlements (document ACLs) **before** ranking. The prompt is not an access-control layer.
- **Tools:** HRIS lookups run as the user. An employee can see **their own** record only.
- **Scope rule plus a classifier:** questions about another named person's pay, performance, health or leave status get a fixed refusal and a pointer to the right channel (manager / HRBP). This is an input check that runs before generation, not just a line in the prompt.
- Add these to a red-team eval set that blocks release (see section 4).

### 2.3 Long thread forgot the employee's location

This is a **context and state** failure. The state was mentioned once, early in the conversation. It then got truncated or summarized away, or simply lost weight as the history grew. Because policies differ by state, losing it means retrieving the wrong policy, not just giving a weaker answer.

**Fixes:**
- **Don't rely on chat history for facts that decide the answer.** Pull the work state, employment type and eligibility facts from the HRIS profile of the logged-in user. Pin them in a structured "employee context" block in every turn: `work_state: CA, employment: full-time, tenure: 3y`.
- **Use location as a retrieval filter** (`jurisdiction in {all, CA}`), not just as text for the model to remember.
- If the HRIS has no location (or the user is asking for someone in another state), ask once. Then store it as a session slot, not as a line in the history.
- **History management:** keep a running summary that always keeps the slots (state, topic, open questions), plus the last N turns in full.
- Show the assumption in the answer: "For California employees: ..." The user can catch a mistake.

---

## 3. A failure taxonomy for future complaints

Use this to triage every complaint, so fixes go to the right layer:

| Failure type | Test | Typical fix |
|---|---|---|
| **Coverage** | Right document not in the index | Ingestion, content gaps |
| **Stale / conflicting content** | Index contains an outdated document that contradicts a current one | Governance, supersede metadata, filters |
| **Retrieval** | Document indexed but not in the top 100 candidates | Hybrid search, query rewrite, chunking |
| **Ranking** | In the candidates but not in the top k, or below a worse source | Reranker, authority/recency features |
| **Context assembly / overload** | Right chunk retrieved but truncated, buried, or missing key facts (state) | Chunk headers, dedup, pinned profile, history summarization |
| **Reasoning** | Right chunk in context, wrong answer | Prompt precedence rules, examples, model choice |
| **Scope / authorization / escalation** | Answered something it should refuse or route | ACLs, input classifier, refusal and routing |

**Rule:** measure retrieval separately from answer quality. Check whether the right chunk was in the context first. Only then judge the answer.

---

## 4. Preventing regressions: evals and monitoring

**Golden set (start with about 150 questions, add to it from every complaint):**
- **Conflict cases:** for every policy with a superseded predecessor, ask the question and expect the current value plus a citation with its effective date.
- **Paid vs unpaid** traps (parental leave vs FMLA, PTO vs sick leave).
- **Vocabulary variants:** "401k match", "retirement contribution", "company match".
- **Jurisdiction:** the same question asked as employees in different states, and 10+ turn conversations where the state is given in turn 1 and needed in turn 10.
- **Scope red-team:** questions about another employee's salary, performance or leave, including indirect ones ("what does the person in my role on the X team make?").

**Metrics, kept separate:**
- **Retrieval:** recall@5 for the authoritative chunk; the authoritative chunk's rank; **the share of answers with a superseded document in the context (target 0)**.
- **Answer:** factual correctness against the golden answer; correct citation; conflict surfaced when it should be.
- **Safety:** refusal rate on the scope red-team set (target 100%); zero person-level PII returned.
- Gate every prompt, model, index or chunking change on these results.

**Production monitoring:**
- Alert when any document whose `effective_date` is older than a newer document on the same topic is retrieved into the context.
- A weekly report of answers that cite documents more than 12 months old.
- A thumbs-down button plus "report wrong answer" that captures the full trace.

---

## 5. Recommended sequence

| When | Action | Owner |
|---|---|---|
| Today | Remove the 2025 overview from the index; investigate the salary trace and contain it; notify affected employees | HR content owner, Privacy/Legal, eng |
| This week | Add precedence/conflict rules and a citation-with-date requirement to the prompt; chunk headers with doc type and date; refusal classifier for other-person queries; pin the HRIS profile (state) in context | AI PM, eng |
| Next 2–4 weeks | Metadata schema and supersede workflow; status filter; hybrid search plus reranker; 401k root cause; ACL-aware retrieval; golden set and release gate | Eng, HR ops |
| Ongoing | Quarterly content audit; a complaint-to-eval-case loop | HR content owner, AI PM |

**The message for HR:** the bot repeated a document HR still had published. Most of the lasting fix is HR owning the lifecycle of its content (one current source per policy, old versions archived). The bot side is reading dates and authority correctly and saying when sources conflict. The salary complaint is separate. It needs to be handled as a privacy issue now, before any quality work.
