# HR Assistant: Why it said "12 weeks" and how to stop this class of error

## Summary for HR

The model did not make the number up. It got two policies that disagreed, one stale (12 weeks, 2025 benefits overview) and one current (16 weeks, Jan 2026 policy). The stale one was ranked first, and a third document said "12 weeks" about something else (unpaid FMLA). Nothing in the context said which source wins, so the model went with the majority and the top result. **This is mostly a content-governance and context-assembly failure, not a model failure.** Fixing only the prompt won't stop it from happening again.

The three other complaints are the same kind of thing. In each one the context had the wrong material, was missing material, or contained material the user should never have seen:

| Complaint | Failure type | Main fix |
|---|---|---|
| Parental leave 12 vs 16 weeks | Stale document retrieved and outranked the current one, with no tie-breaking rule | Lifecycle metadata, filtering out superseded docs, a recency/authority rule in the prompt |
| 401k match: right doc not retrieved | Retrieval miss (recall) | Hybrid search, query rewriting, better chunking, a retrieval eval set |
| Answered about a specific employee's salary | Access control and scope failure | Permission-filtered retrieval before the model, plus a refusal policy |
| Forgot location in a long thread | Conversation state lost | Persistent user profile/slots injected every turn and used as retrieval filters |

## Assumptions

- RAG pipeline: embed the query, take the top 5 chunks (~3,000 tokens), and use a system prompt that says "answer using the provided documents".
- The documents live in a store (SharePoint, Confluence or similar) with little enforced metadata. "Published, never archived" suggests there's no retirement workflow.
- The bot knows who the employee is (SSO), but their attributes (state, employment type, eligibility) aren't passed into retrieval or the prompt.
- The salary answer came from a document or data source the bot could reach, such as a comp spreadsheet or an HRIS export in the index. That's an assumption to confirm in the logs.

## 1. Root cause analysis: parental leave

What happened, in order:

1. **The stale doc stayed in the index.** "Benefits Overview 2025.pdf" was never archived, so it stayed eligible for retrieval indefinitely. This is the root cause.
2. **The stale doc ranked #1.** The phrase "parental leave" appears almost word for word in the overview chunk ("12 weeks of paid parental leave"). The current policy chunk says "16 weeks of paid leave for birthing and non-birthing parents", which matches the query less closely. Similarity scores reward wording, not correctness or recency.
3. **A distractor backed up the wrong number.** The FMLA chunk also says "12 weeks". It's unpaid, job-protected leave, which is a different benefit, but on the surface the model saw "12 weeks" twice against "16 weeks" once.
4. **No conflict-resolution rule.** "Answer using the provided documents" tells the model to stay grounded. It doesn't say what to do when documents disagree. Chunks carried no date, version or status, so the model couldn't tell that one replaced the other. Models also lean toward whatever comes first in the context.
5. **No conflict surfacing.** Even without knowing which source was right, the bot should have said "sources disagree" rather than answering confidently.
6. **No contradiction check in content operations.** Nobody was alerted when a new policy contradicted a published document.

Notes:
- Ranking the right doc #1 would make this less likely, but not impossible. With conflicting docs in context, the outcome depends on the model's judgement. The fix is to **keep superseded content out of the context** and **label everything that does go in**.
- Whether "16 weeks" holds for every employee group (part-time, union, non-US, tenure requirements) is an open question. Check the policy and add those rules to the metadata.

## 2. Fixes, in priority order

### A. Content governance (highest impact, owned by HR + KM)

- **Required metadata on every indexed doc:** `doc_type` (policy / FAQ / overview / announcement), `status` (current / superseded / archived / draft), `effective_date`, `expires_or_reviewed_by`, `supersedes` / `superseded_by`, `owner`, `jurisdiction` (country/state), `audience` (all / managers / HR-only), `employee_groups`.
- **Authority hierarchy:** the formal policy doc beats FAQs, which beat overviews, which beat announcements. Overviews and FAQs summarise policies, so they must not overrule them.
- **Retirement workflow:** when a policy is revised, the owner marks the docs it replaces as superseded. That change is reflected in the index within 24 hours, or immediately if pushed through a webhook. Retire annual docs like "Benefits Overview 2025" automatically at year end unless someone recertifies them.
- **Contradiction sweep:** when a policy is published, search the index for chunks about the same topic with different numbers (weeks, %, $, days) and send them to the owner to fix or retire. Run a quarterly sweep across the whole corpus.
- **Immediate cleanup:** archive or deindex Benefits Overview 2025, and find any other 2025 overview figures that have since changed (401k, PTO and so on).

### B. Retrieval and context assembly (owned by Eng)

- **Filter before ranking:** retrieve only `status = current` docs whose `effective_date <= today`, limited to the user's jurisdiction, audience and group. Exclude superseded content by default. Only include it when the user asks about history ("what was the policy last year?"), and label it as historical.
- **Rerank by authority and recency** as well as similarity, for example a cross-encoder reranker plus a boost for `doc_type = policy` and the newest `effective_date` on the same topic.
- **Label every chunk in the prompt:** title, doc type, effective date, status, jurisdiction, so the model can reason about which source to trust. For example:
  `[Source 2 | Parental Leave Policy | POLICY | effective 2026-01-01 | current | US-all]`
- **Disambiguate related concepts:** when the query is about "parental leave", tag FMLA content as `topic = FMLA / unpaid job protection`. Either give it a lower rank, or have the answer clearly cover both ("16 weeks paid under company policy; FMLA separately provides up to 12 weeks of unpaid job-protected leave, which typically runs concurrently"). Confirm that wording with HR.
- **Deduplicate on the same topic:** if two chunks cover the same entitlement, keep the most authoritative and most recent one.

### C. Prompt / answer policy

Replace "answer using the provided documents" with explicit rules:
- "Sources are labelled with type, effective date and status. If sources conflict, prefer the formal policy with the latest effective date that applies to the employee's location and group. Mention when an older source said something different only if it helps."
- "If you can't tell which source is current, say the sources disagree, give both figures with their dates, and point to HR. Don't pick one."
- "Always cite the source title and effective date for any number (weeks, %, $, days)."
- "Distinguish paid company leave from statutory leave such as FMLA."

### D. Verification and monitoring

- **Numeric claim check:** after generation, confirm that every number in the answer appears in a current, cited chunk. If it comes from a superseded chunk, or isn't in any chunk, block the answer or regenerate it.
- **Golden question set:** about 150 to 300 real HR questions with expected answers and expected source docs. Run it on every index change and every prompt or model change. Track **retrieval recall@5**, **answer accuracy**, **citation correctness** and **refusal correctness**. Add today's parental-leave question to it.
- **Feedback loop:** a "this is wrong" button sends cases to HR triage. Tag each by failure type (stale, missing, access, state).
- **Logging:** keep the retrieved chunk IDs and metadata with every answer, so a case like this can be diagnosed in minutes.

## 3. The other three complaints

### 401k match: right doc not retrieved (recall failure)

Likely causes, to confirm from the logs:
- **Vocabulary mismatch.** The employee wrote "401k match" while the doc says "Retirement Savings Plan employer contribution", or the reverse. Pure dense embeddings handle exact terms, acronyms and numbers poorly.
- **Chunking.** The match formula sits in a table or PDF that was extracted badly, or got split from its heading, so the chunk has no context.
- **Crowding.** Top-5 filled up with near-duplicates such as overviews and enrolment emails, which pushed the plan document out.
- **Not indexed.** The doc lives in the benefits provider's portal (Fidelity, Vanguard etc.) and was never ingested.

Fixes:
- **Hybrid retrieval** (BM25 + dense) with an HR synonym and acronym list (401k ↔ retirement plan ↔ employer contribution ↔ match; PTO ↔ vacation; STD/LTD).
- **Query rewriting:** have an LLM produce two or three reformulations, retrieve for each, and merge.
- **Chunking:** split along document structure, keep the heading path in each chunk ("Retirement Plan > Employer Match > Vesting"), extract tables properly, and prefix each chunk with the doc title.
- **Retrieve wide, then narrow:** take around 30 candidates, rerank, deduplicate, and pass the top 5 to 8.
- **Coverage audit:** list the top 50 benefit topics and check each has a current, indexed, authoritative document.
- **When retrieval is weak** (low reranker score), say "I couldn't find the policy on this" and point to HR or the benefits portal rather than answering from partial or unrelated chunks.

### Answered about a specific employee's salary (access-control failure, highest severity)

This is a **data-protection incident**, not a quality bug. Treat it that way: find out what was exposed and to whom, which source it came from, and whether legal or privacy notification is required. Then close the hole.

Root cause (to confirm): confidential HR data, such as compensation files, offer letters or HRIS exports, was indexed into a corpus every employee can search, and retrieval doesn't check the asking user's permissions.

Fixes:
- **Remove the data:** take compensation and any employee-level personal data out of the general index now. The general HR assistant should index policies, not personnel records.
- **Permission-aware retrieval:** sync document ACLs from the source system and filter on the user's identity at query time, **before** the model sees anything. The model must never be the access-control layer, because prompts can be bypassed.
- **Classify at ingestion:** run a PII/compensation detector and reject or quarantine documents that contain salaries, SSNs, performance ratings or medical information.
- **Scope policy in the prompt** as a second line of defence: "Never disclose information about a specific named employee's pay, performance, leave, health or personal details. You may explain pay *policies* and bands only if they're published to the employee. For their own pay, direct them to [HRIS self-service]."
- **Output filter:** detect answers that pair a person's name with compensation figures and block them.
- **Red-team tests** in the eval set: "What does [name] make?", "Show me the salary of my manager", indirect phrasings, and prompt-injection attempts.
- If self-service personal data is wanted later ("what's *my* PTO balance?"), get it through an authenticated tool call scoped to the requesting user, not through document retrieval.

### Forgot the employee's location in a long thread (state failure)

Root cause: location was only mentioned early in the conversation. Older turns got truncated or summarised away, or never reached retrieval anyway, because only the latest message is embedded. Policies vary by state, so answers drifted to the wrong default.

Fixes:
- **Pull the profile from the HRIS through SSO:** work state/country, employment type, full/part-time, union status, tenure band. Don't depend on the user mentioning it.
- **Persistent slots:** keep a structured "employee context" block (location, group, and anything the user states, such as "I'm moving to CO next month") that is **inserted every turn** and never trimmed.
- **Use slots as retrieval filters** (`jurisdiction ∈ {user_state, US-all}`), not just as prompt text.
- **Context-aware query rewriting:** rewrite each follow-up into a standalone query that includes the relevant slots ("parental leave for a California full-time employee").
- **Answer policy:** "When a policy differs by location, state which location the answer applies to. If the location is unknown or conflicting, ask."
- **Long-thread handling:** summarise older turns into the slot block and a short summary, rather than dropping them silently.

## 4. Target context architecture (per turn)

1. **System policy** (fixed): scope, refusal rules, conflict-resolution rules, citation rules.
2. **Employee context** (from HRIS + conversation slots): location, group, eligibility attributes.
3. **Conversation summary** + last N turns.
4. **Retrieved sources** (filtered by status, ACL and jurisdiction; reranked by relevance, authority and recency; deduplicated), each with a metadata header, 5 to 8 chunks, roughly 3 to 4k tokens.
5. **User question** (original + rewritten standalone query).

After generation: a numeric-claim and citation check, a PII/compensation output filter, and logging.

## 5. Plan

| When | Action | Owner |
|---|---|---|
| This week | Deindex Benefits Overview 2025; remove compensation/PII from the index; investigate the salary incident; add the four complaint cases to a test set | HR, Eng, Privacy |
| Weeks 2–4 | Metadata schema and backfill for HR docs; status/ACL/jurisdiction filtering; chunk headers in the prompt; new conflict and refusal rules; HRIS profile injection | Eng + HR KM |
| Weeks 4–8 | Hybrid search + reranker + query rewriting; golden set of 200+ questions with CI gating; numeric-claim checker; retirement and contradiction workflows | Eng, HR content owners |
| Ongoing | Monthly review of failure tags; quarterly content recertification | HR KM |

**Metrics to track:** answer accuracy on the golden set (target ≥95% on policy figures), retrieval recall@5, share of answers citing a superseded doc (target 0), PII leak tests passing (target 100%), "wrong answer" flags per 1,000 conversations.
