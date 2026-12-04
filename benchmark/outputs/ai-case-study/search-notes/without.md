# Case Study: AI Semantic Search for an Internal Knowledge Base

**Role:** Product Manager, leading a team of 3 engineers and 1 designer
**Company:** Insurance company, about 2,000 employees
**Problem space:** Internal knowledge retrieval: helping employees find policies, procedures and reference material

---

## TL;DR

Employees were failing to find what they needed with the internal knowledge base's keyword search. I led a team that replaced it with **hybrid search** (keyword plus semantic retrieval) and an **LLM answer box that cites its sources**, which Legal required. In an 8-week 50/50 A/B test, **search success rose from 41% to 63%**. Users rated the answer box **thumbs-up 78% of the time**.

---

## The problem

- The knowledge base relied on **keyword search**. Keyword search only works when the employee guesses the same words the document uses. In insurance, the official terms in policy and procedure documents often differ from how employees phrase questions.
- Only **41% of searches succeeded**. We defined success as the user clicking a result and **not searching again within 2 minutes**. Most searches ended in a reformulated query or no click.
- Each failed search costs employee time. It also pushes people to ask colleagues, or to act on memory or outdated documents, which is a real risk in a regulated business.

---

## Constraints that shaped the product

**Legal required citations.** In an insurer, an AI answer that states a policy position without a source is a compliance risk. We treated this as a design requirement from day one, not a feature to add later:
- Every answer in the answer box links to the source documents it is based on.
- Users can verify the answer, and the company can trace any answer back to its source document.
- It also gave users a quick way to judge whether to trust an answer, which matters for adoption.

---

## What we built

1. **Hybrid search.** Keyword (lexical) matching combined with semantic (embedding-based) retrieval.
   - *Why hybrid and not pure semantic:* insurance content is full of exact identifiers (policy form numbers, product codes, regulation references) that keyword matching handles best. Semantic retrieval handles natural-language questions where the wording doesn't match. Combining them covers both without giving up either.
2. **LLM answer box with citations.** A generated answer appears above the results, built from the retrieved documents, with links to its sources.
3. **Thumbs up/down feedback** on each answer, giving a continuous quality signal from real use.

### Key product decisions

| Decision | Why |
|---|---|
| Hybrid instead of semantic-only | Kept exact-match precision for identifiers while adding natural-language understanding |
| Answer grounded in retrieved documents, with citations | Met the Legal requirement, made answers checkable, and limited the model to company content |
| Answer box above results, not in place of them | Users can always fall back to the documents themselves. A wrong answer is never the only thing on screen. |
| Ship as a 50/50 A/B test | Gave a causal read on impact instead of a before/after comparison mixed up with other changes |
| Define one success metric up front | "Click + no re-search within 2 min" gave the team and stakeholders a single agreed bar |

---

## How we measured it

**Primary metric: search success.** A session counts as successful if the user clicks a result and does not search again within 2 minutes. This approximates "found what they needed," measured from behavior and not from surveys.

**Experiment design:** 50/50 A/B test over **8 weeks**. The control group kept keyword search. The treatment group got hybrid search plus the answer box.

**Secondary signal: answer quality.** Thumbs up/down on the answer box.

---

## Results

| Metric | Control (keyword) | Treatment (hybrid + answer box) |
|---|---|---|
| Search success | 41% | **63%** |
| Answer box rating | n/a | **78% thumbs up** |

- A **22-point** absolute increase, or **about 54% relative**. Users in the treatment group found what they needed about half again as often.
- Because this was a randomized A/B test, the lift is attributable to the new search experience, not to seasonality or other changes at the company.

---

## What I learned

- **Pick the metric before you build.** Agreeing on "click + no re-search" early ended debates over what "better search" meant and made the A/B result clear-cut.
- **Compliance requirements can improve the product.** Citations started as a Legal requirement. They also turned out to be what made the answers trustworthy and checkable.
- **Hybrid beats pure semantic for enterprise content.** In domains with exact identifiers, dropping keyword search would have made some queries worse.

---

## What I'd do next

- **Update the success metric for the answer box.** If the answer box fully answers a question, the user may never click a result. The current metric would count that as a failure, which understates the treatment's success. I'd add an "answered without click" signal (e.g., a thumbs-up with no re-search).
- **Build an offline eval set** of real queries with known correct documents and answers, so retrieval and answer changes can be tested before they reach users.
- **Monitor citation faithfulness.** Regularly check that the answer actually says what the cited documents say, not just that a citation is present.
- **Track content gaps.** Queries that fail in both systems usually point to missing or outdated documents. That's a backlog for content owners, not for the search team.

---

## Talking points for interviews

- **The headline:** "41% to 63% search success in an 8-week 50/50 A/B test, a 22-point causal lift."
- **The AI PM signal:** hybrid retrieval chosen for the domain, grounded generation with citations, a defined behavioral success metric, and an experiment instead of an anecdote.
- **The constraint story:** how a Legal requirement became a design principle and a trust feature.
- **Self-critique:** the success metric may undercount the answer box's value (see above). Raising this yourself shows you understand how the metric works and where it breaks.

---
---

## Notes for you (not part of the case study)

**Assumptions I made (check these):**
- **41% vs 63% are control vs treatment** over the 8-week test. Your note says "went 41% -> 63% over 8 weeks," which could also mean the treatment arm improved over time. If 41% was a pre-test baseline and not the control arm, the causal claim needs rewording.
- **The A/B test compared the full package** (hybrid search plus answer box) against keyword search. If you tested them separately, you can say which part drove the lift, which is a stronger story.
- **The insurance-specific details** (policy form numbers, why keyword search fails on insurer terminology, compliance risk) are reasonable domain framing, not facts from your notes. Keep only what matches what you actually saw, and swap in a real example query if you have one.
- **"Answer box above results, not in place of them"** is my assumption about the layout. Correct it if it was different.

**What I deliberately did not claim:**
- Statistical significance. The notes don't give sample size or a p-value. With a 2,000-person company over 8 weeks there is likely enough traffic for a 22-point gap to be significant, but confirm the number of sessions per arm before saying so.
- Time saved, cost savings, or business impact. None were in the notes.
- That 78% thumbs-up means 78% of answers were correct. Thumbs ratings come from the minority who click them and lean toward strong reactions. Know the response rate (what share of answers got any rating) before an interviewer asks.

**Questions to prepare for:**
- How did you combine keyword and semantic scores (e.g., reciprocal rank fusion, weighted blend), and how did you tune it?
- Which embedding model and LLM, and why? Latency and cost per query?
- How did you handle hallucination, and what happens when retrieval finds nothing relevant? Does the answer box decline to answer?
- How did you handle document permissions? Can a user get an answer drawn from a document they aren't allowed to see? (This is a very common enterprise RAG question.)
- How did you chunk and index the documents, and how do you keep the index fresh when documents change?
- What did you do with the thumbs-down feedback?
- How did you work with Legal? Did they review the design, sign off, or set ongoing audit requirements?
- What did the designer own, and which design choices mattered most?

**Worth adding if you have it:** number of documents and queries per week, adoption after rollout to 100%, a concrete before/after query example, how long it took to build, and anything on permission-aware retrieval.
