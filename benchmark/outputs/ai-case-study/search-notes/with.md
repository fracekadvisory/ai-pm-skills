# AI Semantic Search for an Internal Knowledge Base

*Company generalized as "a 2,000-person insurer".*

**At a glance**
- **Role:** Product Manager (led the project); team of 3 engineers and 1 designer
- **Problem:** employees at a 2,000-person insurer couldn't reliably find answers in the internal knowledge base with keyword search
- **What I did:** replaced keyword search with hybrid search plus an LLM answer box that cites its sources, and ran a 50/50 A/B test over 8 weeks
- **Result:** search success rose from 41% (keyword search, control) to 63% (hybrid search + answer box, treatment) over the 8-week test (n = [searches or users per arm]); 78% of answer-box ratings were thumbs up (n = [ratings])
- **Status:** [rolled out to 100% / current status]

---

## The problem

- **Who:** employees at a 2,000-person insurer looking for answers in the internal knowledge base. [Fill: which teams used it most, e.g. claims, underwriting, customer service]
- **What it cost them:** under keyword search, 41% of searches succeeded **[observed: control arm of the A/B test]**. Success was defined as a click with no new search within 2 minutes, so most searches ended in a re-search or no click. [Fill: what employees did instead, e.g. asking colleagues or opening a ticket, labeled observed / reported]
- **How we knew:** [Fill: how the problem was found before the project, e.g. search logs, zero-result rate, interviews, with counts]

## What we built

**Hybrid search** (keyword plus semantic/vector retrieval) replaced keyword-only search, and an **LLM answer box** above the results answers the question in a few sentences and cites the documents it used. Users rate each answer with thumbs up or down.

*(Diagram: query → keyword retrieval + semantic retrieval → merge and rank → results list; top passages → LLM answer with citations → answer box with thumbs up/down)* **[Insert diagram image]**

**Why this design rather than a simpler one.**
- **Hybrid, not semantic only.** Insurance content is full of exact terms such as policy numbers, form codes and product names, where keyword matching works best. Semantic retrieval handles questions in plain language. Hybrid keeps both. [Confirm, or add the test that showed this]
- **Answer box on top of the results list, not in place of it.** The results stay available, so a weak answer still leaves the user a normal search page.
- **Citations on every answer.** Legal required them. They also let employees check the source before acting on an answer.

**Demo:** [link or short video]

## How we measured quality

- **Primary metric:** search success = a click and no re-search within 2 minutes. It counts searches that ended because the user found something, not just clicks.
- **Experiment:** A/B test, 50/50 split, 8 weeks. Control: keyword search. Treatment: hybrid search plus answer box. [Fill: unit of randomization (user or session), sample size per arm, confidence interval or p-value]
- **Answer box feedback:** 78% thumbs up [n = ratings; share of answers rated = [x]%].
- **Offline eval set:** [Fill: number of queries, categories (e.g. exact-term lookups, plain-language questions, questions with no answer in the KB), and how they were labeled]
- **Failure types from error analysis:** [Fill: the failure types found when reading answer-box traces or thumbs-down answers, with counts, e.g. answer from an outdated document, citation doesn't support the claim, answered when the KB had no answer]
- **LLM judge:** [Fill if used: what it checked (e.g. "is every claim supported by a cited passage") and how it was validated against human labels (TPR / TNR, n). If none, say answers were reviewed by hand and how many.]

## Decisions and trade-offs

1. **Citations required on every answer.**
   - *Options:* answer without sources; cite when available; always cite, and don't answer without a source.
   - *Choice:* always cite. Legal required it, and in insurance an uncited answer to a coverage or process question is a risk.
   - *Cost:* [fill, e.g. some questions get no answer box, extra latency, or more work in prompts and the UI]
   - *What would change my mind:* this one is a requirement, not a preference; the open question is how to show citations so users actually check them.

2. **Hybrid retrieval instead of semantic only.**
   - *Options:* keep keyword search and add semantic re-ranking; semantic only; hybrid.
   - *Choice:* hybrid.
   - *Cost:* two retrieval systems to tune and keep in step. [Fill: latency or cost difference if measured]
   - *What would change my mind:* [fill, e.g. if eval results showed semantic only matched hybrid on exact-term queries]

3. **Answer box shown alongside results, not as a chat replacement.** [Fill: options considered, why this one, cost, what would change your mind]

## Before and after

*[Required: one real failure. Pick one you can describe from the project; do not use a made-up one.]*

- **Failure:** [what went wrong, with a concrete example]
- **Cause:** [retrieval / reasoning / escalation / cost / UX]
- **Change:** [what you changed]
- **Measured effect:** [the number before and after, with n]

| Category | Bar | Before | After |
|---|---|---|---|
| Search success (A/B, 8 weeks) | [bar] | 41% (keyword, control) | 63% (hybrid + answer box, treatment) |
| Answer-box thumbs up | [bar] | — | 78% (n = [ratings]) |
| [Eval category, e.g. exact-term lookups] | [bar] | [before] | [after] |
| [Eval category, e.g. plain-language questions] | [bar] | [before] | [after] |
| [Eval category, e.g. no answer in KB: should decline] | [bar] | [before] | [after] |
| [Citation supports the answer] | [bar] | [before] | [after] |

## Guardrails

- **Autonomy:** read-only. The answer box answers questions; it takes no actions.
- **Citations:** every answer cites its sources, as Legal required. [Fill: what happens when no source is found, e.g. no answer box, only results]
- **Permissions:** [Fill: whether retrieval respects document access, so users only get answers from documents they are allowed to see]
- **Human checkpoint and feedback:** thumbs up/down on every answer. [Fill: who reviews thumbs-down answers and how often]
- **Recovery:** the normal results list is always shown, so a wrong or missing answer still leaves a working search.

## What's next

[Fill: the next test and why. One option: check citation accuracy on a labeled sample of thumbs-up answers, since a thumbs up shows the user liked the answer, not that the citation supports it.]

---

### Likely interview follow-ups to prepare
- Why "click with no re-search within 2 minutes"? What did it miss (e.g. a user who got the answer from the box and never clicked)?
- How much of the 41% → 63% came from hybrid search and how much from the answer box? (The test changed both at once; say so if there was no separate arm.)
- What share of answers got rated, and could thumbs up be biased toward happy users?
- How did you stop the answer box from answering when the knowledge base had no answer?
- What did Legal's citation requirement change in the design?

### Placeholders still to fill
- Current status
- Sample size per arm, unit of randomization, and confidence interval / p-value for 41% → 63%
- Number of answer-box ratings and share of answers rated
- How the problem was found before the project
- Offline eval set: size, categories, labeling
- Failure types from error analysis, with counts
- LLM judge and its validation (or a note that none was used)
- One real failure with cause, change and measured effect (required)
- Eval table categories and before/after numbers
- Cost of the citation requirement; third decision
- Permissions, no-source behavior, thumbs-down review process
- Diagram image and demo link
- What's next

### Assumptions
- 41% is the control arm (keyword search) and 63% is the treatment arm (hybrid search plus answer box), measured over the same 8 weeks, rather than a before-and-after across time.
- The treatment arm changed both retrieval and the answer box, so the 22-point gain is for the combination.
- The company name is left out to keep the employer anonymous.
