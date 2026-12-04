# Case Study: AI Semantic Search for an Internal Knowledge Base

**Role:** Product Manager, leading a team of 3 engineers and 1 designer
**Company:** Insurance company, ~2,000 employees
**Scope:** Replace keyword search on the internal knowledge base with hybrid search plus an LLM answer box that cites its sources

---

## Draft notes: what I used, what I assumed, what is missing

**Numbers used (both have a baseline or a clear denominator):**
- Search success 41% → 63%, from a 50/50 A/B test over 8 weeks. This is the headline.
- Answer box feedback: 78% thumbs up. Used as a secondary signal, with its limits stated (see section 5).

**Assumptions I made (please check):**
1. 41% is the control arm (keyword search) and 63% is the treatment arm (new search) of the same A/B test, over the same 8 weeks. If instead 41% was a pre-launch baseline and 63% the end state, the story changes. "Over 8 weeks" in your notes could be read either way.
2. Randomization was by user, not by individual search (otherwise one person would see both systems).
3. "Search success" was defined before the test started.
4. The 78% is thumbs up as a share of all thumbs given, not of all answers shown.

**What an AI PM interviewer will ask that the notes do not answer yet. Get these before you use this in interviews:**
- **How many users or searches were in the test**, and whether the 22-point gain was statistically significant. With a typical internal KB at a 2,000-person company, it almost certainly was, but state the real numbers.
- **What share of answers got any feedback.** If 5% of answers were rated, 78% up describes the people who chose to vote, not all answers.
- **Failure types.** The notes contain no examples of what went wrong. A strong AI case study needs at least 2–3 real failure categories with counts (see the template in section 4). This is the biggest gap.
- **How citation accuracy was checked.** Legal required citations; the interviewer will ask whether anyone checked that the cited document actually supported the answer.
- **Whether the success metric can be fooled by the answer box.** If a user reads the answer box and leaves without clicking, does that count as success or failure? (See section 3.)
- Latency and cost per query, if you have them.

---

## 1. The problem

Employees at a 2,000-person insurer depended on an internal knowledge base for policies, procedures and product rules. Search was keyword-based: it returned results only when the user guessed the same words the document used. People searched, did not find what they needed, and searched again or gave up and asked a colleague.

We measured this with a **search success** metric: a search counts as successful when the user **clicks a result and does not search again within 2 minutes**. Under keyword search, **41%** of searches were successful.

**Constraint from Legal:** any AI-generated answer had to cite its sources. In insurance, an employee acting on an unsupported answer about a policy or procedure creates compliance risk, so every answer had to be traceable to an approved document.

## 2. What we built

1. **Hybrid search.** Keyword matching combined with semantic (meaning-based) retrieval. Keyword matching stays strong for exact terms such as policy numbers, form names and acronyms; semantic retrieval finds the right document when the user's wording differs from the document's.
2. **LLM answer box with citations.** Above the results, a short generated answer drawn from the retrieved documents, with links to the sources it used.
3. **Thumbs up / down** on each answer, to collect direct quality feedback.

**Why hybrid instead of semantic only:** an insurance knowledge base is full of exact identifiers. Pure semantic search tends to blur those; pure keyword search misses paraphrases. Combining them keeps the strengths of both.

**Why citations were a design input, not an add-on:** Legal's requirement shaped the architecture. The answer is generated only from retrieved documents, and the sources are shown with it, so a user can verify the answer and the company can trace where any answer came from.

## 3. How we measured it

- **Primary metric:** search success (click + no re-search within 2 minutes).
- **Method:** 50/50 A/B test over 8 weeks, keyword search (control) vs hybrid search + answer box (treatment).
- **Secondary signal:** thumbs up / down on answer box responses.

**A measurement issue I had to think through:** the answer box can resolve a question without a click. A user who reads the answer and leaves would count as a *failure* under the click-based definition. That means the metric probably *under*-counts the treatment's success, which makes the measured gain conservative rather than inflated. In an interview, raise this yourself before you're asked; it shows you understand how an AI feature can break an old metric.

*(If you tracked "answer viewed, no re-search" separately, add it here; it would complete the picture.)*

## 4. What failed and what changed

> **This section needs your real examples.** The notes do not describe any failures, and I have not invented any. Fill in 2–3 rows from what actually happened during the build or the test.

| Failure type | Example | How often (count / sample) | What we changed | Result after the change |
|---|---|---|---|---|
| *e.g. retrieval miss: right document exists but isn't retrieved* | | | | |
| *e.g. outdated document retrieved over the current version* | | | | |
| *e.g. answer not supported by the cited source* | | | | |
| *e.g. exact identifier (policy or form number) lost in semantic results* | | | | |

The categories above are common ones for this kind of system, offered as prompts for your memory, not as claims about your project. Keep only the ones that really happened.

If you have no counts, a qualitative "we saw X, changed Y, and success on those queries improved" is still far better than nothing, as long as it is true.

## 5. Results

| Metric | Control (keyword) | Treatment (hybrid + answer box) | Method |
|---|---|---|---|
| Search success | 41% | **63%** | 50/50 A/B test, 8 weeks |
| Answer box thumbs up | — | 78% of ratings | In-product feedback |

**Search success rose from 41% to 63%: +22 percentage points, a 54% relative improvement.** Put plainly: under keyword search, most searches failed; under the new system, nearly two out of three succeeded.

**On the 78%:** this is a useful signal that people who rated answers mostly found them helpful. It is not a measure of answer accuracy: people who vote are a self-selected group, and a user may give a thumbs up to a well-written answer that is subtly wrong. The A/B result is the evidence for impact; the thumbs rate supports it.

## 6. Decisions and trade-offs

| Decision | Alternative | Reasoning |
|---|---|---|
| Hybrid retrieval | Semantic only | Exact identifiers matter in insurance; keyword matching keeps them reliable. |
| Answer box grounded in retrieved documents, with citations | Free-form chatbot | Legal requirement, and the right design anyway: users can verify, and answers are traceable. |
| Keep the result list under the answer box | Answer only | Users can go straight to sources, and the click-based metric stays meaningful. |
| 50/50 A/B test over 8 weeks | Launch to everyone and compare before/after | Isolates the effect of the change from seasonal or organizational changes in what people search for. |
| Behavioral success metric (click + no re-search) | Survey satisfaction | Measures what users did, not what they said, and can be collected on every search. |

## 7. Guardrails

- **Citations required on every generated answer** (Legal requirement).
- **Answers drawn from retrieved knowledge base documents**, so sources are internal, approved content.
- **Source results shown alongside the answer**, so users can check the original rather than relying on the summary alone.
- **Thumbs feedback** gives an ongoing signal for spotting bad answers.

*(If you had any of the following, add them; they are strong interview material: what the answer box did when retrieval found nothing relevant; restrictions on documents by access level; a review process for thumbs-down answers.)*

## 8. What I would do next

- Build a labeled set of real queries with known correct documents, to measure retrieval quality separately from answer quality, and use it to test every change before release.
- Check a sample of answers for **citation faithfulness**: does the cited document actually support the statement?
- Add a success measure for answer-box-only sessions, so the metric stops penalizing the feature when it works.
- Review thumbs-down answers by failure type and fix the largest category first.

---

## Interview version (about 90 seconds)

"I led AI search for the internal knowledge base at a 2,000-person insurer: me as PM, three engineers, one designer. Keyword search only worked if you guessed the document's exact words, and only 41% of searches succeeded, which we defined as a click with no re-search within two minutes.

We built hybrid search, combining keyword and semantic retrieval because insurance content is full of exact identifiers like policy and form numbers that pure semantic search can blur. On top we added an LLM answer box. Legal required citations, and I treated that as a design input: answers are generated only from retrieved documents and always link to their sources.

We ran a 50/50 A/B test for eight weeks. Search success went from 41% to 63%. One thing I'd point out: our success metric needs a click, so a user who got their answer from the box and left counts as a failure. The real gain is probably larger than we measured. On the answer box itself, 78% of ratings were thumbs up, which I treat as supporting evidence, not as a measure of accuracy."

*(Add one real failure and fix here once you have it. It is the part interviewers remember.)*

## Questions to be ready for

- **"How many users and searches were in the test? Was it significant?"**
- **"How did you know the answers were correct, not just liked?"**
- **"What happened when retrieval found nothing relevant? Did the model still answer?"**
- **"How did you keep the knowledge base current, and what happened with outdated documents?"**
- **"Could employees see answers drawn from documents they weren't permitted to access?"**
- **"What did a query cost, and how fast was it?"**
- **"What was the hardest trade-off, and what would you do differently?"**
