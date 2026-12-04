# Case Study: AI Semantic Search for an Internal Knowledge Base

**Role:** Product Manager (lead) · **Team:** 3 engineers, 1 designer · **Company:** Insurer, ~2,000 employees
**One line:** Replaced keyword search with hybrid search plus a cited LLM answer box. Search success went from 41% to 63% in an 8-week, 50/50 A/B test.

---

## 1. The problem

Employees depended on the internal knowledge base for policy, process and product information, and keyword search failed them. Only **41% of searches succeeded**, where success means the user clicked a result and did not search again within 2 minutes. More than half of all searches ended in a re-search or nothing, which meant time lost, questions pushed to colleagues, or people acting on guesses in a regulated business.

**Why AI was a fit:** Employees describe what they need in their own words, while documents use formal insurance and policy language. Keyword matching can't bridge that vocabulary gap. Semantic retrieval can, and an LLM can turn the retrieved passages into a direct answer.

## 2. What we built

- **Hybrid search:** semantic (embedding) retrieval combined with keyword retrieval. Keyword matching still matters for exact terms such as form numbers, product codes and policy names. Semantic matching handles paraphrase and intent.
- **LLM answer box with citations:** a short generated answer above the results, with every answer linked to its source documents.
- **Thumbs up/down** on each answer to collect in-product quality feedback.

## 3. Results

| Metric | Control (keyword) | Treatment (hybrid + answer box) | Design |
|---|---|---|---|
| Search success (click + no re-search within 2 min) | 41% | 63% | 50/50 A/B, 8 weeks |
| Answer box rating | n/a | 78% thumbs up | Among answers that were rated |

**How to state the result:** +22 percentage points, or about a **54% relative improvement** in search success, measured in a randomized 50/50 test rather than a before/after comparison. The randomized design is the strongest part of this story. It rules out seasonality, content changes and other launches as explanations.

**Being precise about the thumbs-up rate:** 78% is the share of *rated* answers that got a thumbs up. People who rate are self-selected, so this is a quality signal, not an accuracy measurement. I report it next to the A/B result, not in place of it.

*Fill in if available:* the number of searches or users in each arm, the share of answers that got a rating, and whether 41% was the control arm's rate during the test or the pre-launch baseline. This write-up assumes it was the control arm's rate.

## 4. Key decisions and trade-offs

1. **Hybrid instead of pure semantic retrieval.** Pure embedding search tends to miss exact identifiers that insurance staff search for constantly. Keeping the keyword component protected those queries while semantic retrieval handled natural-language ones.
2. **Citations on every answer, as a hard requirement.** Legal required them. I treated that as a product principle, not a compliance tax: in an insurer, an uncited answer can't be checked, and an answer that can't be checked shouldn't be relied on. Citations also let users confirm the source themselves, which is how trust should be earned in a regulated setting.
3. **A/B test instead of a straight launch.** A 50/50 split over 8 weeks cost time to full rollout. In return we got a causal result, and that convinced stakeholders more than anecdotes would have.
4. **A behavioral success metric instead of only a satisfaction metric.** "Click and no re-search within 2 minutes" measures whether people found what they needed, which is harder to inflate than ratings.

## 5. Guardrails

- **Mandatory citations:** every generated answer links to the source documents it came from.
- **User feedback loop:** thumbs up/down on every answer to spot weak answers.
- **Search results stay visible:** the answer box adds to the ranked results instead of replacing them, so users can always go to the documents.

*If true, add:* the answer box abstains when retrieval confidence is low or no source supports an answer, and access controls keep the answer from drawing on documents the user isn't permitted to see.

## 6. Failure analysis (structure to complete)

AI PM interviewers will ask what went wrong. The notes don't record specific failures, so this section is a structure to fill in with real examples rather than invented ones:

| Failure type | What it looks like | Example from the project | How it was caught | Fix |
|---|---|---|---|---|
| Retrieval miss | The right document exists but isn't retrieved | _fill in_ | _fill in_ | _fill in_ |
| Ranking | The right document is retrieved but ranked too low | _fill in_ | | |
| Unsupported answer | The answer states something the cited source doesn't say | _fill in_ | | |
| Stale or conflicting content | Old and new versions of a policy both exist | _fill in_ | | |
| Coverage gap | No document answers the question | _fill in_ | | |

A good source of examples: thumbs-down answers and sessions that ended in a re-search.

## 7. A metric question to be ready for

The success metric requires a **click**. A good answer box can satisfy a user who then never clicks, which would count as a failure under this definition. If so, the 63% *understates* the treatment's real benefit, which strengthens the claim. Know how the project handled it: whether a citation click counted as a click, and whether answer-only sessions were tracked separately.

## 8. What I'd do next

- Build an offline eval set from real queries, with labeled relevant documents and graded answers, so retrieval quality and answer faithfulness are measured separately and every change can be gated on it.
- Check a sample of answers for **citation faithfulness**, meaning whether the cited source actually supports the claim, rather than relying on thumbs ratings.
- Break results down by query type (exact-identifier vs. natural-language) and by department to find where gains are smallest.

---

## Interview version (60 seconds)

"At a 2,000-person insurer, employees couldn't find things in the internal knowledge base: only 41% of keyword searches ended with a click and no re-search within two minutes. I led a team of three engineers and a designer to build hybrid search, combining semantic and keyword retrieval, plus an LLM answer box. Legal required citations on every answer, and I treated that as a design principle, because in insurance an answer you can't verify is a liability. We ran a 50/50 A/B test for eight weeks, and search success went from 41% to 63%, about a 54% relative lift, measured causally. Among rated answers, 78% were thumbs up. Next, I'd add an offline eval that scores retrieval and answer faithfulness separately, so we can ship changes safely."

---

### Assumptions and items to confirm before publishing
- 41% and 63% are the control and treatment arms of the same 8-week A/B test, and the result is statistically significant. Add the sample sizes and the significance result.
- 78% thumbs up is out of rated answers only. Add the rating rate.
- No specific failure cases, offline eval set or latency and cost figures were in the notes. Sections 6 and 8 hold their place without inventing data.
