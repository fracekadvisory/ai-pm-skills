# AI search for an internal knowledge base at an insurer

**At a glance**
- **Role:** Product lead; team of 3 engineers and 1 designer
- **Problem:** employees at a 2,000-person insurer were searching an internal knowledge base with keyword search, and only 41% of searches ended in success
- **What I did:** replaced keyword search with hybrid search and an LLM answer box that cites its sources, and ran it as a 50/50 A/B test against the old search
- **Result:** search success 41% → 63% in an 8-week A/B test; 78% of thumbs votes on the answer box were positive
- **Status:** [shipped to all employees / still in test]

---

**The problem.** Employees used keyword search to find internal knowledge: policies, procedures and reference material. Keyword search only finds documents that use the same words as the query, so a question phrased in everyday language can miss the document that answers it [assumed: the notes do not record a study of why searches failed]. We defined a successful search as one where the person clicked a result and did not search again within 2 minutes. On keyword search, 41% of searches met that bar [observed, control arm of the A/B test]. Legal required that any generated answer cite its sources [reported: a requirement from Legal].

**What we built.** Two changes, shipped together:

1. **Hybrid search.** Keyword matching and semantic (meaning-based) matching are combined, so exact terms such as form numbers and policy codes still match, and plain-language questions also find the right documents.
2. **An answer box with citations.** Above the results, an LLM writes a short answer from the top retrieved documents and links each claim to the document it came from. Users can rate each answer with a thumbs up or down.

*(Diagram: query → keyword search + semantic search → merged ranking → top results list; top documents → LLM answer with citations → answer box above results → thumbs up/down.)*

**Why this design.** Hybrid rather than semantic-only, because an insurer's knowledge base is full of exact identifiers that semantic search alone can miss, and keyword search already handled those. An answer box rather than results alone, because many searches are a question with a short answer. Citations were a Legal requirement, and they also let employees check the answer against the source document instead of taking the model's word for it.

Demo: [link to demo video or screenshots]

**How we measured quality.**
- **Success criterion:** search success, defined as a click on a result with no new search within 2 minutes. Defined behaviorally so it could be measured on every search in both arms, not only on searches people chose to rate.
- **Online test:** 50/50 A/B test over 8 weeks. Keyword search (control) 41%, hybrid search plus answer box (treatment) 63%.
- **User rating of answers:** 78% of thumbs votes on the answer box were thumbs up.

| Measure | Bar | Control (keyword) | Treatment (hybrid + answer box) | Sample / period |
|---|---|---|---|---|
| Search success | higher than control | 41% | 63% | 50/50 A/B, 8 weeks, [number of searches per arm] |
| Answer box thumbs up | — | n/a | 78% of votes | [number of votes], same 8 weeks |

**How to read these numbers.**
- Hybrid search and the answer box shipped together in the treatment arm, so the 22-point gain belongs to the combination. The test does not show how much came from each.
- The thumbs rate covers only the people who chose to vote, so it describes those voters, not every answer shown.
- The success metric counts a click. An employee who got the full answer from the box and left without clicking is counted as a failure, so if anything this definition undercounts the answer box's value. [Assumption: citation clicks inside the answer box count as clicks. If they do not, say so.]

**Decisions and trade-offs**
1. *Hybrid search, not semantic-only.* Option: move entirely to embedding-based search. Choice: keep keyword matching alongside it. Cost: two retrieval paths to run and a ranking step to merge them. What would change my mind: query logs showing exact-identifier searches are rare and already served well by semantic search.
2. *Citations on every answer.* Legal required this, so the question was how, not whether. Cost: the answer can only say what the retrieved documents support, so some questions get a narrower answer or none. Benefit: every answer can be checked against its source, which matters in a regulated business where a wrong policy answer has real consequences.
3. *A behavioral success metric as the primary measure, thumbs as secondary.* Option: lead with answer ratings. Choice: lead with search success because it covers every search in both arms and can be compared across them; thumbs cover only voters and exist only in the treatment arm. Cost: the click-based definition does not capture answers that fully satisfied someone without a click (see above).

**Before and after**
- *Failure:* [one specific way the answer box or search got it wrong in testing or in the A/B: an example query and what it returned]
- *Cause:* [retrieval, ranking, reasoning or UX]
- *Change:* [what the team changed]
- *Measured effect:* [the number before and after, with sample size]

**Guardrails.**
- **Answers are grounded and cited.** The answer box writes from retrieved documents and links every claim to its source, as Legal required.
- **The source is always one click away.** Results stay on the page below the answer, so employees can go to the document itself.
- **Read-only.** The system searches and summarizes existing content; it does not change documents or take actions.
- **Feedback on every answer.** Thumbs up and down give a running signal on answer quality and a list of rated answers to review.

**What's next.** Separate the two changes: compare hybrid search alone against hybrid search with the answer box, to learn how much of the 22-point gain each one delivers and whether the answer box is worth its model cost. Add "answer read, no click" to the success definition, so answers that settle the question in the box count as successes.

---

### Assumptions I made
- 41% is the control arm and 63% the treatment arm of the same 8-week, 50/50 test, not a before-and-after across two periods.
- The thumbs votes were collected in the treatment arm during the same 8 weeks.
- You led the product work (role written as "Product lead"); adjust the title if needed.
- I did not name a model, embedding method or vendor because the notes do not.

### Placeholders still to fill
1. **One failure and its fix (Before and after).** This is the most important gap for AI PM interviews: interviewers will ask what went wrong, and a case study with no failure is hard to believe. A wrong or poorly cited answer, a query type hybrid search missed, or a problem with the success metric would all work, as long as you have a before and after number.
2. **Sample sizes:** number of searches in each A/B arm and number of thumbs votes, plus whether the 41% → 63% difference was statistically significant.
3. **Rollout status and demo link.**

If you also ran an offline eval (for example, a labeled set of queries checked for correct citations), add it to the quality section with its size and categories; interviewers will ask how you checked answer accuracy before the A/B test.
