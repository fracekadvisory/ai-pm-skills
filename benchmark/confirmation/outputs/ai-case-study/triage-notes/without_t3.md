# Case Study: AI Ticket Triage at Brightwave

**Role:** Product Manager (team: PM + 2 engineers)
**Company:** Brightwave, B2B SaaS
**Scope:** Automatic routing of inbound support tickets to 9 queues

---

## Draft notes: what I used and what I left out

I built the case study only from the numbers in your notes that have a baseline and a sample behind them. Three figures are kept out of the main story, and here is why:

| Figure in notes | Used? | Why |
|---|---|---|
| Misroutes ~22% → ~7% (QA samples of 300 and 250) | **Yes, headline result** | Before and after are both measured, both from QA samples, same metric. |
| 94% accuracy on test set (400 labeled tickets) | **Yes, as offline eval** | Real number with a defined test set. It is a different measurement from the production misroute rate, so I present the two separately. |
| CSAT +6 pts that quarter | **Only as context, not as a result** | Company-wide, whole quarter, no control group. Routing may have contributed, but the notes cannot show it caused the gain. Interviewers will ask "how do you know it was triage?" |
| First response time "? → 3.1h" | **No** | No baseline. A single after-number shows nothing. |
| Support cost "down maybe 15%?" | **No** | It is an estimate with a question mark. Do not publish a guess as a result. |

**Assumptions I made (please check):**
1. The 300-ticket and 250-ticket QA samples used the same definition of "misrouted" and the same reviewers or rubric. If not, the comparison is weaker and should say so.
2. "Accuracy 94% on test set" means exact match on the primary queue across a held-out part of the 400 labeled tickets. I do not know how the 400 were split between building and testing. If the 94% was measured on tickets that were also used to write the prompt or rules, it overstates performance.
3. The 94% was measured after the multi-label fix (the first version would have scored lower on billing + login tickets).
4. "Rules for VIP" means VIP customers' tickets were routed by fixed rules rather than the model.

**To make this stronger, find if you can:**
- The test-set accuracy of the first version, before the multi-label fix (gives a measured before/after for the fix itself).
- A per-queue breakdown (which queues improved most, which still misroute).
- First response time before launch, from the help desk's reporting history. Zendesk, Intercom, Freshdesk and similar tools usually keep this. If you can get it, this becomes your second headline metric.
- Tier-1 hours spent on routing before vs after (this is the honest way to build the cost story).

---

## 1. The problem

Every inbound ticket at Brightwave was read by a tier-1 agent and assigned by hand to one of 9 queues. A QA review of 300 tickets found that **about 22% were misrouted**. Each misroute meant a ticket sat in the wrong queue, was noticed, and was sent on again, adding delay for the customer and rework for the team. The routing step was also a fixed cost: tier-1 agents were reading tickets to sort them rather than to solve them.

**Goal:** route tickets to the right queue automatically, cut misroutes well below the manual rate, and keep high-value customers on a predictable path.

## 2. What we built

A hybrid classifier:

- **LLM classifier** reads the ticket and assigns it to one of the 9 queues.
- **Deterministic rules for VIP customers.** VIP tickets follow fixed rules instead of depending on the model. These accounts carry the most revenue risk, and the business wanted their handling to be predictable and explainable.
- **Multi-label output with priority rules** (added after launch testing, see section 4): the model can tag a ticket with more than one issue type, and an explicit priority order decides which queue owns it.

**Why LLM + rules rather than LLM alone:** the model handles the open-ended language of tickets well; rules handle the cases where the business already knows the answer and needs a guarantee. Keeping VIP routing in rules also limited the damage the model could do while it was new.

## 3. How we measured it

**Offline eval set:** 400 tickets labeled with the correct queue.
**Offline result:** **94% accuracy** on the test set.

**Production check:** a QA review of 250 production tickets after one month, using the same misroute measure as the original 300-ticket review.

The offline eval told us whether to ship. The production sample told us whether it worked on real traffic. They measure different things and I report them separately: the 94% is model accuracy on labeled data; the production misroute rate is what customers actually experienced.

## 4. What failed, and how we fixed it

**Failure: tickets with more than one issue were forced into one queue.**
The first version sent every ticket mentioning both billing and login problems to the billing queue. Many of these were really access problems (for example, a customer locked out who also mentioned their invoice), so they landed with the wrong team.

**Root cause:** the design assumed one ticket = one issue. Real tickets often mix issues, and the single-label model picked whichever topic looked strongest, which was billing.

**Fix:** two changes together:
1. **Multi-label classification.** The model tags every issue type present, instead of choosing one.
2. **Explicit priority rules** decide which queue owns a multi-issue ticket, so the choice is a business decision written down in one place, not something the model decides implicitly.

**What this taught me:** the error was not random noise; it was a whole category of tickets that the design did not account for. Looking at misroutes grouped by type, rather than at the overall accuracy number, is what exposed it. I would now build the eval set to include these mixed-issue tickets on purpose from day one.

## 5. Results

| Metric | Before | After | Source |
|---|---|---|---|
| Misrouted tickets | ~22% | ~7% | QA sample of 300 (manual routing) vs QA sample of 250 (one month after launch) |
| Offline routing accuracy | — | 94% | Test set from 400 labeled tickets |

**Misroutes fell from about 22% to about 7%, roughly a two-thirds reduction.** With samples of 300 and 250, the margin of error is about ±5 points on the before figure and about ±3 points on the after figure, so the drop is far larger than sampling noise.

**Context:** company CSAT rose 6 points in the same quarter. Several things change in a quarter, and we did not run a controlled comparison, so I do not claim the triage system caused that rise.

## 6. Decisions and trade-offs

| Decision | Alternative considered | Why we chose it |
|---|---|---|
| LLM + rules | LLM only | VIP tickets needed guaranteed, explainable handling. |
| Multi-label + priority rules | Keep single label and add more training examples | The problem was structural: tickets genuinely contain several issues. More examples would not fix a model that can only give one answer. |
| Priority order written as rules | Let the model choose the owning queue | Ownership is a business policy. Rules make it visible, reviewable and easy to change without retraining or re-prompting. |
| Measure in production with a QA sample | Trust the offline 94% | Offline sets do not capture everything in live traffic. The production sample used the same measure as the original baseline, so before and after are comparable. |

## 7. Guardrails

- **VIP tickets bypass the model** and follow fixed rules.
- **Priority rules** settle multi-issue tickets in a defined, auditable way.
- **Production QA sampling** checks real outcomes against the original baseline, not only the offline test score.

## 8. What I would do next

- Track misroute rate by queue and by ticket type on an ongoing schedule, not as a one-off sample.
- Re-run the 400-ticket eval on every prompt, model or rule change before shipping it.
- Add a confidence threshold that sends unclear tickets to a human instead of guessing.
- Measure first response time and tier-1 routing hours against a recorded baseline, so the next version can report time and cost effects with evidence.

---

## Interview version (about 90 seconds)

"At Brightwave I was the PM on AI ticket triage, with two engineers. Tier-1 agents were routing tickets by hand into nine queues, and a QA sample of 300 showed about 22% were misrouted. We built a hybrid: an LLM classifier for most tickets, with fixed rules for VIP customers so the riskiest accounts had predictable handling. We built a 400-ticket labeled eval set and reached 94% accuracy on the test set.

The interesting part was the first failure. We were sending every billing-plus-login ticket to billing, and a lot of those were really access issues. The cause was a design assumption: one ticket, one issue. We moved to multi-label classification with explicit priority rules for which queue owns a mixed ticket, which also made the ownership decision a visible business rule rather than something buried in the model.

A month after launch, a QA sample of 250 production tickets showed misroutes at about 7%, down from 22%. The lesson I carry forward: look at errors grouped by type, not only the overall accuracy number. That is where the design problems show up."

## Questions to be ready for

- **"Was 94% on data the model or prompt had seen?"** Know the split of the 400 tickets.
- **"Why does 94% offline become 93% (100 − 7) in production? Are those the same thing?"** They are close but measured differently; explain both.
- **"How do you know CSAT went up because of this?"** I don't claim it did; misroute rate is the direct measure.
- **"What happens when the model is unsure?"** Answer honestly with what was built; if there was no fallback, say what you would add.
- **"How were the 9 queues and VIP rules decided, and who owned them?"**
- **"What did it cost to run per ticket?"** Have the number if you can get it.
