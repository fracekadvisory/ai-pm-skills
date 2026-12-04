# AI search for an insurer's internal knowledge base

**At a glance**
- **Role:** Product manager (lead); team of 3 engineers and 1 designer
- **Company:** a 2,000-person insurer (internal tool)
- **Problem:** keyword search over the internal knowledge base often failed to get employees to the right document
- **What I did:** led the replacement of keyword search with hybrid search and an LLM answer box that cites its sources, and ran a 50/50 A/B test over 8 weeks
- **Result:** search success 41% → 63% (keyword control vs. new search, 8-week 50/50 A/B test); answer box rated thumbs-up 78% of the time
- **Status:** [launched to all employees / still in test]

---

## The problem

Employees at a 2,000-person insurer searched an internal knowledge base with keyword search.

- **Search often failed [observed].** Search success, defined as a click on a result with no new search within 2 minutes, was 41% in the keyword-search arm of the A/B test.
- **Why keyword search falls short [assumed].** Keyword matching misses documents that use different words for the same thing, which is common when policy and process language differs from how employees phrase questions. The notes do not include direct evidence (query logs, interviews) for this cause.

## What we built

*(Diagram: employee query → hybrid retrieval (keyword + semantic) → ranked results, and → LLM answer box that answers from the top documents and cites them → employee reads the answer, opens a cited document, or rates the answer.)*

- **Hybrid search.** Keyword and semantic retrieval together, so exact terms (policy numbers, product names) still match while differently worded questions also find the right documents.
- **LLM answer box with citations.** A short answer above the results, with links to the documents it came from, and thumbs up/down on every answer.
- **Citations were a requirement from Legal.** Every answer had to point to its source documents.

Why this design rather than a simpler one: semantic search alone can lose exact-term matches that keyword search gets right, and an answer box without citations would not have met Legal's requirement or let employees check an answer against the source.

Demo: [link to demo or screenshots]

## How we measured quality

- **Primary metric: search success**, defined as a click plus no re-search within 2 minutes. Measured in a 50/50 A/B test over 8 weeks, keyword search vs. the new search.
- **Answer box: thumbs up/down** on each answer; 78% of ratings were thumbs-up.

| Measure | Keyword search (control) | Hybrid + answer box | Sample and period |
|---|---|---|---|
| Search success (click + no re-search within 2 min) | 41% | 63% | 50/50 A/B, 8 weeks, [number of searches or users per arm] |
| Answer box thumbs-up rate | n/a | 78% | [number of ratings] |

What these numbers do and do not show:
- The A/B test compares the whole new experience (hybrid search plus answer box) against keyword search. It does not separate how much of the gain came from retrieval and how much from the answer box.
- The thumbs-up rate covers only the answers people chose to rate, so it is a signal of satisfaction among raters, not a measure of how often answers were correct.

**Offline eval and error analysis:** [eval set: size, categories, pass rates; failure types found when reviewing answers]

## Decisions and trade-offs

1. **Hybrid search, not semantic only.** Keeps exact-term matching for things like policy numbers alongside meaning-based matching. *Cost:* two retrieval paths to tune and a ranking step to merge them. *Would change my mind:* if semantic-only retrieval matched hybrid on exact-term queries in testing.
2. **Every answer cites its sources.** Required by Legal, and it lets employees check the answer against the document. *Cost:* the answer box can only say what the retrieved documents support, and answers carry links that take space and attention. *Would change my mind:* this was a legal requirement, so not a trade-off we could undo; the open question is only how citations are shown.
3. **A success metric that requires a click.** Search success counts a click with no re-search within 2 minutes. *Cost:* an employee who gets the full answer from the answer box and does not click counts as a failure, so the metric may undercount the answer box's value. *Would change my mind:* if answer-box sessions with no click and no re-search turned out to be common, the metric should count them as successes, with a check that those answers were correct.

## Before and after

- **Failure:** [one thing that went wrong: e.g., an answer that cited the wrong document, an out-of-date policy surfaced, a query type the new search handled worse than keyword]
- **Cause:** [retrieval, ranking, reasoning, or UX]
- **Change:** [what the team changed]
- **Measured effect:** [the before and after numbers, with sample size]

| Category | Before | After |
|---|---|---|
| Search success (A/B, 8 weeks) | 41% (keyword) | 63% (hybrid + answer box) |
| [failure category] | [before] | [after] |

## Guardrails

- **Citations on every answer**, required by Legal, so employees can check any answer against its source.
- **Feedback on every answer** through thumbs up/down.
- **Results still shown** under the answer box, so employees are not limited to the generated answer.
- [What the answer box does when retrieval finds nothing relevant, and how wrong answers flagged with thumbs-down are reviewed]

## What's next

Split the 63% by path. Measure success separately for sessions that used the answer box and sessions that went straight to results, and add a no-click success signal for answer-box sessions. That would show how much of the gain the answer box earned and whether the current metric undercounts it.

---

### Interview notes (not for the portfolio page)

The numbers that hold up: a 22-point gain in search success (41% → 63%) in a 50/50 A/B test over 8 weeks, with a clear metric definition. Expect these questions and have answers ready:
- How many searches or users were in each arm, and was the difference significant?
- How do you know the answers were correct, not just liked? (78% thumbs-up is from people who chose to rate.)
- How much of the gain came from hybrid retrieval and how much from the answer box?
- What went wrong, and how did you find it? This is the question the page cannot yet answer.

**Assumption:** I read "41% → 63% over 8 weeks, A/B test 50/50" as keyword-search control at 41% and new search at 63% across the 8-week test. If 41% was instead a pre-launch baseline, change the table labels.

### Placeholders still to fill
This draft is not ready for interviews until the first two are filled; the notes contain no failure and no eval results.
1. One failure: what went wrong, its cause, the change, and the measured effect
2. Offline eval: eval set size and categories, pass rates, and the failure types found in error analysis
3. A/B sample size per arm (searches or users) and number of thumbs ratings
4. Demo link or screenshots; launch status; behavior when no relevant document is found
