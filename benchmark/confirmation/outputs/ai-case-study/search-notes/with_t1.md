# Semantic Search for an Internal Knowledge Base: from keyword search to hybrid search with cited answers

**At a glance**
- **Role:** Product manager; team of 3 engineers and 1 designer
- **Company:** a 2,000-person insurer (internal tool for employees)
- **Problem:** keyword search over the internal knowledge base often failed to get employees to the right document; only 41% of searches succeeded in the control group
- **What I did:** led the replacement of keyword search with hybrid search plus an LLM answer box that cites its sources, defined the success metric, and ran a 50/50 A/B test over 8 weeks
- **Result:** search success 41% (control, keyword search) → 63% (treatment, new search) in the A/B test; 78% of answer-box ratings were thumbs up
- **Status:** [shipped to all employees / still in test]

---

## The problem

Employees at a 2,000-person insurer search an internal knowledge base for policies, procedures and reference material. Search was keyword-based.

- **Search failed more often than it worked:** under keyword search, 41% of searches met the success definition below [observed: A/B control group].
- **Keyword search needs the right words:** an employee has to guess the wording the document uses. Semantic retrieval matches meaning, so a question phrased differently from the document can still find it [assumed: the standard reason for the change; replace with what you saw in search logs if you have it].

## What we built

Two parts, on the same search page:

1. **Hybrid search:** keyword matching and semantic (embedding) retrieval run together and their results are combined, so exact terms still match and differently worded questions still find the right document.
2. **An LLM answer box:** above the results, a short answer written from the top retrieved documents, with citations to the documents it used, and thumbs up / down for feedback.

*(Diagram: employee query → keyword retrieval + semantic retrieval → combined result list → (a) ranked results shown to the employee; (b) top passages → LLM answer with citations → thumbs up/down.)*

[Demo link or screenshot: a query, the answer box with its citations, and the result list below it]

**Why this design rather than a simpler one**
- **Hybrid, not semantic-only:** an insurer's documents are full of exact terms, such as form numbers, product names and policy codes, that keyword matching gets right and embeddings can miss. Keeping keyword matching protects the searches that already worked.
- **Answer box on top of results, not a chatbot in place of search:** the employee still sees the result list, so a weak answer costs a glance rather than a dead end, and the citations lead straight to the source document.
- **Citations on every answer:** a requirement from Legal. In insurance, an employee acting on an internal answer needs to see the approved document it came from.

## How we measured quality

**Success criterion (online):** a search counts as a success if the employee clicks a result and does not search again within 2 minutes. This measures whether the search ended the hunt, not just whether something was clicked.

**A/B test:** 50/50 split, keyword search (control) against hybrid search plus answer box (treatment), over 8 weeks.

| Measure | Data | Control: keyword search | Treatment: hybrid + answer box |
|---|---|---|---|
| Search success (click, no re-search within 2 min) | 50/50 A/B test, 8 weeks, [searches or users per arm] | 41% | 63% |
| Answer-box thumbs up | Ratings on the answer box during the test | n/a | 78% up |

**Offline eval and failure types:** [the labeled query set (size and categories), retrieval and answer-quality results, and the failure types found by reading failed searches]

## Decisions and trade-offs

1. **Hybrid retrieval over semantic-only.**
   - *Options:* replace keyword search with embedding search, or run both and combine.
   - *Choice:* hybrid.
   - *Cost:* two retrieval systems to run and tune, and a merging step that has to be tested.
   - *What would change my mind:* if keyword results rarely changed the final ranking, semantic-only would be simpler to run.

2. **Citations required on every answer.**
   - *Options:* free-form answers, or answers that must cite the documents they come from.
   - *Choice:* citations, required by Legal.
   - *Cost:* the answer box can only say what retrieved documents support, so it is more constrained, and the citation format had to be built and tested.
   - *Benefit:* every answer can be checked in one click, which is what makes an AI answer usable for policy questions at an insurer.

3. **Defining success as "click with no re-search within 2 minutes".**
   - *Options:* click-through rate, or a stricter measure that also counts whether the employee had to search again.
   - *Choice:* the stricter one, because a click followed by another search is a failed search.
   - *Cost:* it needs session-level logging and a time window that is a judgment call.
   - *Watch-out:* an employee whose question is fully answered by the answer box may not click anything. If those searches count as failures, the 63% understates the treatment. [Confirm how no-click searches with an answer box were counted.]

## Before and after

[Failure: one specific thing the new search or the answer box got wrong during the build or the test.]
- **Cause:** retrieval, ranking, reasoning, citation, or UX
- **Change:** what you changed
- **Measured effect:** the number before and after, with the data it was measured on

## Guardrails

- **Citations on every answer** (Legal requirement), so employees can check the source before acting on it.
- **Results stay visible under the answer**, so the answer box adds to search rather than replacing it.
- **Feedback on every answer:** thumbs up / down gives a running quality signal and a queue of answers to review.

## What's next

**Use the thumbs-down answers as the next eval set.** The 22% of ratings that were negative are the most direct list of where the answer box fails. Reading them and grouping them by cause (missing document, wrong document retrieved, wrong answer from the right document) would show which part to fix next and give a labeled set to test each fix against.

---

## For interviews

**60-second version.** "At a 2,000-person insurer, employees couldn't find things in the internal knowledge base: only 41% of keyword searches ended in a click without a follow-up search. I led a team of three engineers and a designer to replace it with hybrid search, keyword plus semantic, and an LLM answer box that cites its sources, which Legal required. We ran a 50/50 A/B test for 8 weeks, and search success went from 41% to 63%. 78% of answer-box ratings were positive. [One sentence on the failure you found and fixed.]"

**Questions to expect, and what to have ready**
- *Why hybrid instead of pure vector search?* Exact terms such as form numbers and policy codes.
- *Why that success metric?* It counts re-searches as failures; know how no-click answer-box searches were scored.
- *How many searches were in the test, and was the lift significant?* Have the sample size and the confidence interval.
- *What went wrong?* Have the failure story with before and after numbers. This is the question that separates AI PM candidates.
- *How did you know answers were correct, beyond thumbs?* Have the offline eval, or say plainly that thumbs and the A/B test were the measures and what you would add.
- *What did the 22% thumbs-down answers have in common?*

---

## Placeholders still to fill
1. A/B sample size (searches or users per arm) and whether the difference was significant
2. One failure, with its cause, the change and the measured effect, plus any offline eval results
3. Demo link or screenshot (and status: shipped to everyone or still in test)

The notes have no failure and no offline eval. Those are the two things AI PM interviewers press on most, so get them before using this case study. Without them, it reads as a success claim.

## Check before publishing
- **41% → 63%** is read here as control against treatment in the A/B test. If it was instead the new search's success at the start and end of the 8 weeks, rewrite the table, because then it is not an A/B comparison.
- **78% thumbs up:** add the number of ratings and the share of answers that were rated; a small or self-selected group of raters makes the figure weaker.
- **The reasons in "Why this design"** (exact terms, keeping results visible) are written from standard practice; replace them with the team's actual reasons where they differ.
- Keep the insurer unnamed unless you have permission.
