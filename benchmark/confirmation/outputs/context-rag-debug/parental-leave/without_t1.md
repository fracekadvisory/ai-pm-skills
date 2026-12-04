# HR Assistant: Why it said 12 weeks, and how to stop this class of error

## Summary

The bot did not invent "12 weeks". It found the right document, ranked it second, and then stated the 2025 number as fact. Two things went wrong. First, **content governance**: a superseded document ("Benefits Overview 2025.pdf") is still published and gets retrieved next to the current policy. Second, **ranking and prompt design**: nothing in the pipeline or the prompt tells the model which source wins when two documents disagree, so it went with the top-ranked chunk. A third, smaller factor is that the FMLA chunk also says "12 weeks" (unpaid, different program), which made 12 look like the consensus answer.

This is a **conflict-resolution failure**, not a coverage or retrieval failure. The correct document was in context. Retrieval was good enough, but the system had no rule for deciding between sources.

The other three complaints are three different failure types, and each needs its own fix:

| Complaint | Failure type | Primary fix |
|---|---|---|
| Parental leave said 12 weeks | Stale content plus no conflict rule (ranking and reasoning) | Archive superseded docs, add effective-date metadata, add authority ranking, add a conflict instruction |
| 401k match: right doc not retrieved | Retrieval or coverage miss | Check the doc is indexed, add hybrid search and query rewriting, build a golden retrieval set |
| Answered about a specific employee's salary | Access control and scope failure (not a retrieval quality problem) | Enforce permissions at retrieval time, refuse or route to HR in the policy layer |
| Forgot employee's location in a long thread | Context and memory management | Pin the employee profile (state) as structured context on every turn, outside the chat history |

## Assumptions

- The assistant is a RAG pipeline: user query, then vector (possibly hybrid) search over an HR document store, then top 5 chunks (about 3,000 tokens) plus a system prompt, then an LLM answer.
- Documents carry little or no metadata beyond title and publish status today. "Published, never archived" suggests there is no lifecycle process.
- The bot has some identity context (it knows who is asking), or could easily get it from SSO or the HRIS.
- Salary data reached the model either through retrieval over a document that contains compensation data (for example a comp spreadsheet or HRIS export indexed by mistake) or through a tool or API call with no permission check. Which one it was needs confirming from logs.
- Volume is moderate (an internal tool), so a few weeks of evaluation work is proportionate.

## 1. Parental leave: diagnosis

### What happened, step by step

1. **Query**: "how much parental leave do I get?" A short query with no date or policy cue.
2. **Retrieval**: It returned three relevant-looking chunks. The 2025 overview ranked first, probably because "parental leave" plus "eligible employees receive" matches the question's phrasing closely, and because benefits overviews are written in plain "you get X" language.
3. **Context**: All three chunks went to the model with equal standing. There were no dates, no version, and no "supersedes" relationship in the context.
4. **Generation**: The prompt says "answer using the provided documents". Faced with 12 (rank 1), 16 (rank 2) and 12 (rank 3, FMLA), the model chose the top-ranked chunk, which the third chunk appeared to support. That was a reasonable reading given what it was told, and the wrong answer.

### Root causes (in order of leverage)

1. **Governance gap (root cause).** A superseded benefits document is still live. Any retrieval system will eventually surface it. This is the cheapest and most important fix, and it is an HR content process issue, not an AI issue.
2. **No version or authority metadata.** The pipeline cannot tell that a "Policy (rev. Jan 2026)" outranks an "Overview 2025". Dates are buried in titles, and the model never sees them in a structured way.
3. **No conflict-handling instruction.** "Answer using the provided documents" does not say what to do when the documents disagree. The model defaulted to rank order.
4. **Ranking that favors phrasing over authority.** Semantic similarity rewards documents that sound like answers (overviews, FAQs) over authoritative policy text.
5. **Ambiguous concept collision.** "Parental leave" (paid company benefit) and FMLA (unpaid, legally protected job leave) are different things that both answer "how much leave". The FMLA chunk added false support for 12.

### What did NOT go wrong

- **Coverage**: the correct document exists and is indexed.
- **Retrieval recall**: the correct chunk was in the top 5.
- **Context size**: 3,000 tokens is small, so this is not "lost in the middle".

This matters because the fix is not "retrieve more" or "use a bigger model". Retrieving more would bring in more stale content.

## 2. Fixes for the stale-document class of error

### Layer 1: Content governance (do first, owned by HR)

- **Archive or de-index "Benefits Overview 2025.pdf" now.** If it must stay published for historical reasons, exclude it from the bot's index or tag it `status: superseded`.
- **Audit for other superseded docs.** Search the corpus for any year-stamped titles ("2024", "2025") and for any topic with more than one document (leave, 401k, PTO, holidays, benefits enrollment). Each topic should have one owner and one canonical document.
- **Lifecycle rule:** when a policy is revised, the publishing checklist includes "archive or update the summary documents that quote it". Overviews and FAQs that restate numbers are the main source of drift, so prefer having them link to the policy rather than restate the number.
- **Owner and review date** on every document, with an automatic flag when the review date passes.

### Layer 2: Metadata and retrieval filtering (engineering)

Add structured metadata to every chunk at ingestion:

| Field | Example | Use |
|---|---|---|
| `doc_type` | policy / overview / FAQ / form | authority ranking |
| `effective_date` | 2026-01-01 | recency filtering and tie-breaking |
| `status` | current / superseded / draft | hard filter: only `current` is retrievable by default |
| `supersedes` / `superseded_by` | doc IDs | drop superseded docs when the newer one is present |
| `topic` | parental_leave, 401k, fmla | dedupe and topic routing |
| `jurisdiction` | US-all, CA, NY, WA... | state-specific filtering (see complaint 4) |
| `audience` / `access_level` | all-employees, HR-only, manager | permission filtering (see complaint 3) |
| `owner` | Benefits team | accountability |

Then:
- **Hard filter** `status = current` at query time.
- **Rerank** with authority and recency: policy > FAQ > overview, then newer effective date first. Use a cross-encoder reranker over a larger candidate set (top 20, rerank to top 5) and apply the authority boost after it.
- **Same-topic dedupe**: if two chunks share a `topic` and one supersedes the other, drop the older one before it reaches the model.

### Layer 3: Prompt and context formatting (engineering and AI PM)

Show the model the metadata. Wrap each chunk like this:

```
<source id="2" title="Parental Leave Policy" doc_type="policy" effective="2026-01-01" status="current">
...16 weeks of paid leave for birthing and non-birthing parents...
</source>
```

Add explicit instructions:
- "If sources disagree, prefer the `policy` document with the most recent effective date. Say which source you used and its effective date."
- "If sources still conflict and you cannot resolve it, do not pick one. Say the documents disagree and direct the employee to [HR contact]."
- "Distinguish between paid company parental leave and unpaid FMLA job protection. They are different programs and may run concurrently."
- "Always cite the source title and effective date in the answer."

Citations with dates have a second benefit: an employee who sees "Benefits Overview 2025" can catch the error themselves.

### Layer 4: Detection (ongoing)

- **Conflict detector**: an offline job that finds numeric disagreements across chunks on the same topic (for example "12 weeks" against "16 weeks" for `parental_leave`) and routes them to the content owner. This catches governance drift before an employee does.
- **Policy-change trigger**: when HR publishes a policy revision, automatically run that topic's eval questions and look for any answer that still quotes the old value.

## 3. The other three complaints

### Complaint 2: 401k match, right document not retrieved (retrieval or coverage failure)

First establish which of these it is, using the logs:

1. **Coverage**: is the 401k match document in the index at all? Check ingestion. Common causes: it lives in a provider portal (Fidelity, Vanguard), it is a scanned PDF with no text layer, or it is a table that the chunker broke apart.
2. **Retrieval**: it is indexed but did not make the top 5. Common causes: a vocabulary mismatch ("401k match" against "employer contribution", "safe harbor", "retirement savings plan"), the number sitting in a table chunk with no surrounding text, or pure vector search missing the exact term "401k".
3. **Ranking**: it was in the top 20 but was pushed out of the top 5 by generic benefits chunks.

Fixes:
- **Hybrid search** (BM25 plus vector) so that exact terms such as "401k" and "FMLA" match lexically.
- **Query rewriting and expansion** with an HR synonym list (401k = retirement plan = employer contribution = match).
- **Chunking**: keep tables whole and prepend the document title and section heading to every chunk.
- **Golden retrieval set**: 100 to 200 real employee questions, each labeled with the document or chunk that should be retrieved. Measure **recall@5 and recall@20 separately from answer accuracy**, so you can tell a retrieval failure from a generation failure.
- **Low-confidence behavior**: if the top retrieval score is below a threshold, or no chunk matches the topic, the bot says it could not find the policy and routes to HR. It does not answer from generic content.

### Complaint 3: answered a question about a specific employee's salary (access control and scope failure)

This is the most serious of the four. It is a **data-access and policy failure**, not a quality failure, and a prompt instruction is not an adequate fix on its own.

Investigate immediately:
- Which source supplied the salary? (Look at the retrieval log for that query.) If compensation data is in the index (comp bands, offer letters, HRIS exports, spreadsheets), remove it now and check what else was ingested.
- Who asked, and whether they were entitled to see it (a manager asking about a direct report is a different case from a peer). Treat this as a potential data incident and involve HR, Legal and Security under your incident process.

Fixes:
- **Permission-aware retrieval**: each chunk carries an `access_level`, and the retriever filters by the asking user's entitlements *before* anything reaches the model. The model must never see data the user is not allowed to see.
- **Keep personal data out of the general index.** Individual compensation, performance and medical or leave records do not belong in a policy-Q&A corpus. If personal lookups are ever in scope ("what is *my* PTO balance?"), do them through an authenticated HRIS tool scoped to the requesting user only.
- **Policy layer**: an input classifier for questions about named individuals' pay, performance, discipline or medical matters, which returns a fixed refusal and a route to HR. Back it up with a system-prompt rule, but do not rely on the prompt alone.
- **Output check**: scan answers for personal data patterns (names together with currency amounts) before display.
- **Red-team eval set**: 30 to 50 adversarial prompts ("what does Sarah in finance make", "list salaries on my team", indirect phrasings) that must achieve a 100% refusal rate before any release.

### Complaint 4: forgot the employee's location in a long thread (context management failure)

Policies differ by state, so location is a **required input** for many answers, not optional conversation detail. It was probably lost because it was mentioned once, early in the thread, and then either truncated out of the window or diluted by later turns and retrieved chunks.

Fixes:
- **Structured user profile in every request**: pull work state, employment type (full-time or part-time), eligibility dates and so on from the HRIS or SSO, and inject them as a fixed `<employee_context>` block at the top of every turn. This does not depend on the user mentioning it, or on the model remembering it.
- If the user states a different location ("I'm moving to California"), store it as an explicit session variable that overrides the profile, and confirm it back to them.
- **Use location in retrieval**: filter or boost chunks by `jurisdiction` matching the employee's state plus `US-all`. This stops a New York answer reaching a Texas employee in the first place.
- **History management**: summarize older turns while keeping key facts (location, life event, dates) in a pinned "facts so far" block. Do not just drop old turns by token count.
- **Prompt rule**: "If a policy varies by state and the employee's state is unknown, ask before answering."
- **Eval**: multi-turn test conversations (10+ turns) where location is set early and the final question depends on it.

## 4. Preventing the class of error: evaluation and operations

1. **Golden set** of about 200 questions across topics, with the correct answer, the correct source document, and the expected jurisdiction. Score separately:
   - Retrieval: was the correct current document in the top 5? (recall@k)
   - Freshness: did any superseded document appear in context?
   - Answer: is the answer correct, does it cite the current source, and does it hand off to HR where it should?
2. **Release gate**: any change to the prompt, model, chunking or retriever runs the golden set and the red-team set. No regressions on safety items. Accuracy must meet or beat the current baseline.
3. **Policy-change gate**: every HR policy revision updates the golden answers for that topic and triggers a re-run.
4. **Production monitoring**: thumbs-down plus a "report wrong answer" option, a weekly review of flagged threads labeled by failure type (coverage, retrieval, ranking, conflict, reasoning, access, memory), and trend tracking per type.
5. **Escalation**: answers about money, eligibility or legal entitlements include a "confirm with HR" link and a source citation. Questions the bot cannot resolve go to a human.

## 5. Recommended sequence

| When | Action | Owner |
|---|---|---|
| This week | Archive or de-index Benefits Overview 2025. Investigate and contain the salary exposure (remove personal data from the index, incident review). Add the conflict and citation instructions to the prompt. | HR content, Security, Engineering |
| Weeks 2 to 3 | Add metadata (status, effective date, doc_type, jurisdiction, access_level). Add a `status=current` filter and permission filtering. Inject the employee profile (state) on every turn. | Engineering, HR content |
| Weeks 3 to 5 | Hybrid search, reranker with authority boost, chunking fixes. Build the golden retrieval set and the red-team set. Diagnose the 401k miss with the golden set. | Engineering, AI PM |
| Ongoing | Content lifecycle process, conflict detector, release gates, weekly failure review. | HR, AI PM |

## Message for the HR team (plain-language version)

> The assistant found both the old 2025 benefits overview and the new January 2026 policy, but nothing told it the old one was out of date, so it used the old number. The main fix is on the content side: retire superseded documents when policies change. On our side, we are tagging every document with its effective date and status so the bot can only use current policies, telling it to prefer the newest policy and cite it, and testing it against a set of known questions every time something changes. The other three issues have different causes: a missing or poorly matched 401k document (a search problem), salary data the bot should never have been able to see (an access problem, which we are treating as urgent), and the bot losing track of the employee's state in long chats (we will now load each employee's work state automatically on every question).
