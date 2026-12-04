# Case Study: AI Semantic Search for an Internal Knowledge Base

**Role:** Product Manager (lead), with 3 engineers and 1 designer
**Company:** Insurer, about 2,000 employees
**Scope:** Replace keyword search on the internal knowledge base with hybrid semantic search plus an LLM answer box with citations

---

## TL;DR

Employees at a 2,000-person insurer couldn't reliably find answers in the internal knowledge base using keyword search. I led a team of 3 engineers and a designer to replace it with hybrid search (keyword + semantic) and an LLM-generated answer box that cites its sources, which Legal required. In an 8-week, 50/50 A/B test, **search success rose from 41% to 63%**, a 22-point absolute gain (about 54% relative). The answer box received **78% thumbs-up** from users who rated it.

---

## 1. The Problem

- Employees searched an internal knowledge base (policies, procedures, product and process documentation) with keyword search.
- Keyword search fails when people use different words than the document does, for example searching "lost my laptop" when the page is titled "Device loss reporting procedure."
- **Baseline:** 41% search success.

**How "search success" was defined:** a search where the user clicked a result *and* did not search again within 2 minutes. This is a behavioral proxy for "found what they needed," chosen because it's observable for every search without asking users anything.

**Constraint:** Legal required that any AI-generated answer cite its sources. In a regulated insurer, an employee acting on an unsourced AI answer creates compliance risk.

---

## 2. What We Built

```
Query
  │
  ├─► Keyword retrieval (exact terms, policy numbers, acronyms)
  │
  ├─► Semantic retrieval (meaning, paraphrases)
  │
  └─► Merge + rank ──► Results list
                    └─► LLM answer box (grounded in top results, with citations)
                              └─► Thumbs up / down
```

- **Hybrid retrieval:** combines keyword and semantic search. Keyword search still wins on exact strings like form numbers, policy codes and internal acronyms, which are common in insurance. Semantic search handles paraphrases and natural-language questions.
- **LLM answer box:** generates a short answer from the top retrieved documents and links each claim to its source document.
- **Feedback:** thumbs up/down on every answer.

---

## 3. Key Decisions and Trade-offs

| Decision | Alternative | Why we chose it |
|---|---|---|
| Hybrid search | Pure semantic (vector) search | Pure semantic search tends to miss exact identifiers (policy numbers, form codes, acronyms). Keeping keyword retrieval protected the queries the old system already handled well. |
| Answer box *on top of* results | Replace results with a chat answer | Users can still go straight to the source. If the answer is wrong or incomplete, the results are right below it. |
| Citations required on every answer | Uncited answers | A Legal requirement, but also a product choice: citations let employees check the answer, make errors visible, and give a clear audit trail. |
| 50/50 A/B test over 8 weeks | Launch to everyone and compare before/after | An even split controls for seasonality and other changes. Eight weeks covers more than a full monthly business cycle and lets novelty effects fade. |
| Behavioral success metric | Surveys only | Measurable on every search, not just on the small share of users who answer surveys. |

---

## 4. Results

| Metric | Control (keyword) | Treatment (hybrid + answer box) | Change |
|---|---|---|---|
| Search success (click + no re-search within 2 min) | 41% | 63% | +22 pts (about +54% relative) |
| Answer box thumbs-up rate | n/a | 78% of rated answers | n/a |

**How to present these honestly:**
- **Search success** is the main result. It comes from a controlled A/B test, which is the strongest evidence available.
- **78% thumbs-up** counts only users who chose to rate an answer. People who rate tend to differ from those who don't, so this is a satisfaction signal, not an accuracy measure. Know the rating rate (what share of answers got a rating) before an interviewer asks.

**Facts to confirm before presenting:**
- Number of searches or users in each arm, and whether the result was statistically significant. With 2,000 employees over 8 weeks there were very likely thousands of searches per arm, which would make a 22-point gap clearly significant, but confirm the actual counts.
- Whether randomization was by user or by search. By user is cleaner, because one person doesn't see both versions.
- Whether 63% is the full 8-week average or the final reading.

---

## 5. Measurement Risks (and How to Address Them in an Interview)

Strong AI PM interviewers will press on these. Have an answer ready.

1. **The answer box could change the metric itself.** Success requires a click. If the answer box fully answers a question, the user might not click anything, which would count as a *failure*. That would mean 63% *understates* the improvement. Alternatively, citation clicks might count as result clicks. Know how answer-box interactions were counted.
2. **"No re-search in 2 minutes" is a proxy.** A user might give up instead of finding the answer. The proxy was the same in both arms, so the comparison between them is still fair, even if neither number is a perfect measure of true success.
3. **Thumbs-up is not correctness.** An answer can be confidently wrong and still rated up. The stronger evidence of answer quality is a labeled eval set (see "What I'd Do Next").

---

## 6. Guardrails

- **Citations on every answer:** each answer links to the documents it's based on, so users can check it (required by Legal).
- **Answers grounded in retrieved documents:** the LLM answers from the top search results, not from its general knowledge.
- **Results always visible:** the answer box never replaces the list of source documents.
- **User feedback loop:** thumbs up/down on every answer gives an ongoing quality signal.

*To strengthen this section, add from your own knowledge of the project:* what the answer box did when retrieval found nothing relevant (declined to answer, or showed no box), whether answers were checked to confirm each citation actually supports its claim, and how stale or superseded documents were handled.

---

## 7. What I'd Do Next

- **Build a labeled eval set:** a few hundred real queries with known correct documents and answers. Measure retrieval (did the right document appear in the top results?) separately from answer quality (was the answer correct and supported by its citations?). This separates "search found the wrong thing" from "the LLM misread the right thing."
- **Use thumbs-down for error analysis:** review the downvoted answers, group them by cause (wrong document found, outdated document, unsupported claim, question not covered by the knowledge base), and fix the largest group first.
- **Content gap reporting:** queries that consistently fail point to missing or outdated documentation. Send that list to content owners.
- **Track an answer-box-aware success metric** that counts "answered without a click" correctly.

---

## 8. Interview Version (about 90 seconds)

> "At a 2,000-person insurer, I led a team of three engineers and a designer to replace keyword search on our internal knowledge base. We defined search success as a click with no follow-up search within two minutes, and the baseline was 41%. We built hybrid search, keeping keyword retrieval because insurance is full of policy numbers and acronyms that semantic search handles poorly, and added an LLM answer box. Legal required citations, and I treated that as a product advantage: it made answers verifiable and kept the source documents one click away. We ran a 50/50 A/B test for eight weeks, and success went from 41% to 63%. The answer box got 78% thumbs-up from people who rated it, which I treat as a satisfaction signal, not proof of accuracy. If I did it again, I'd build a labeled eval set from day one so we could measure retrieval quality and answer correctness separately."

**Likely follow-up questions to prepare for:**
- How many users or searches were in each arm? Was it significant?
- How did you count success when the answer box answered the question without a click?
- How did you know answers were correct, not just liked?
- What did the answer box do when no good document existed?
- What did this cost per query, and what was the latency?
- How did you handle outdated or conflicting documents?
- Why hybrid and not pure semantic search?

---

## Assumptions Made in This Draft

- The knowledge base contained policies, procedures and process documentation. Adjust to match what it actually held.
- The answer box drew on the top documents from hybrid retrieval.
- The 41% and 63% figures are the control and treatment arms of the A/B test, measured over the same 8 weeks.
- The 78% thumbs-up rate is among answers that received a rating.
- The "lost my laptop" example is illustrative. Replace it with a real (anonymized) query if you have one.
