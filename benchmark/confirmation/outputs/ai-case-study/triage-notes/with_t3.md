# AI ticket triage at Brightwave

**At a glance**
- **Role:** Product manager; team of 2 engineers
- **Company:** Brightwave, a B2B SaaS company
- **Problem:** tier-1 agents routed every support ticket to one of 9 queues by hand, and about 22% went to the wrong queue (QA sample of 300 tickets)
- **What I did:** led the build of an LLM classifier with rules for VIP accounts, a 400-ticket labeled eval set, and the fix for multi-issue tickets
- **Result:** 94% accuracy on the held-out test set; misroutes in production about 7% one month after launch (QA sample of 250), down from about 22% with manual routing
- **Status:** in production

---

## The problem

Every incoming ticket had to land in one of 9 queues. Tier-1 agents did that by hand.

- **Misrouting was common [observed].** A QA review of 300 manually routed tickets found about 22% in the wrong queue.
- **What a misroute costs [assumed].** A ticket in the wrong queue waits there, then has to be re-routed, so the customer waits longer for a first reply and tier-1 time goes on sorting rather than answering. The notes do not include a measured cost per misroute.

## What we built

A classifier that reads each new ticket and assigns its queue, with deterministic rules layered on top.

*(Diagram: new ticket → VIP rule check → LLM classifier (multi-label) → priority rules pick the queue → ticket lands in 1 of 9 queues.)*

- **LLM classifier** for the language-heavy work: working out what a ticket is about from free text.
- **Rules for VIP accounts**, so the routing of the most important customers depends on an explicit rule rather than on a model's judgment.
- **Multi-label output plus priority rules** (added after the first version, see Before and after): the model can say a ticket is about more than one thing, and a fixed priority order decides which queue gets it.

Why this design rather than a simpler one: keyword rules alone cannot read free-text tickets well enough across 9 queues, and an LLM alone puts routing decisions that must never be wrong (VIP handling) in the hands of a model. Splitting the job keeps the model on classification and keeps the business rules in code, where they can be read and changed.

Demo: [link to demo or screenshots]

## How we measured quality

- **Success criterion:** the ticket lands in the correct queue.
- **Eval set:** 400 labeled tickets. The classifier scored **94% accuracy on the test set**.
- **Production check:** a QA sample of 250 tickets one month after launch, with about 7% misrouted.
- **Judge:** no LLM judge; accuracy is measured against human labels.

| Measure | Sample | Result |
|---|---|---|
| Accuracy, held-out test set | from the 400 labeled tickets | 94% |
| Misroute rate, manual routing (before) | QA sample of 300 | ~22% |
| Misroute rate, production (1 month after launch) | QA sample of 250 | ~7% |

The two misroute rates come from separate QA samples of different sizes. The notes do not say whether the same reviewers and rubric were used for both, so I present them side by side rather than as a controlled comparison.

## Decisions and trade-offs

1. **LLM plus rules, not LLM alone.** VIP routing runs on explicit rules. *Cost:* two systems to maintain, and rules that can drift from how the queues are actually used. *Would change my mind:* if the rules started overriding correct model decisions often enough to cause misroutes of their own.
2. **Multi-label with a priority order, not one label per ticket.** A ticket about both billing and login is tagged with both, and a fixed rule decides where it goes. *Cost:* a priority order has to be agreed with the support leads and kept up to date as queues change. *Would change my mind:* if multi-issue tickets were better served by being split into two tickets than by picking one queue.

## Before and after

- **Failure:** the first version sent every ticket that mentioned both billing and login to the billing queue, including tickets that were really login problems.
- **Cause:** the decision design, not the model's reading of the ticket: the first version gave each ticket a single label, so a ticket with two issues was forced into one queue, and billing won every time. (Inferred from the fix; confirm.)
- **Change:** made the classifier multi-label and added priority rules that decide the queue when a ticket carries more than one label.
- **Measured effect:** [billing+login tickets routed correctly, before vs after the fix, and sample size]

| Category | Before | After |
|---|---|---|
| Overall routing (misroute rate, production QA samples) | ~22% misrouted (manual, n=300) | ~7% misrouted (1 month after launch, n=250) |
| Overall accuracy (held-out test set) | n/a | 94% |
| Billing + login tickets | all sent to billing | [result after multi-label fix] |

## Guardrails

- **Autonomy:** the classifier assigns the queue; VIP tickets follow explicit rules, not the model alone.
- **Human check:** QA sampling of routed tickets, which is how the ~7% production misroute rate was measured.
- **Recovery:** [how a misrouted ticket is caught and re-routed after launch]

## What's next

Break the production misroutes down by queue. The overall rate is now about 7%; the next question is whether those misroutes cluster in a few queue pairs (as billing and login did), because a cluster can be fixed with a targeted rule or more labeled examples, while an even spread would point to the label definitions themselves.

---

### Interview notes (not for the portfolio page)

- **CSAT and first response time.** Company CSAT rose 6 points that quarter, and average first response time is now 3.1 hours. I left both off the page: there is no first-response-time baseline, and the notes do not tie the CSAT change to triage. If asked, say what is true: "CSAT rose 6 points that quarter; routing was one of the changes in that period, and I don't claim the whole gain."
- **Support cost.** "Maybe 15%" is an estimate, so it is not in the case study. Add it only with a measured figure, its baseline and period.

### Placeholders still to fill
1. Demo link or screenshots
2. Measured effect of the multi-label fix on billing+login tickets (before vs after, sample size)
3. How misrouted tickets are caught and re-routed after launch (Guardrails)
4. (Optional, strengthens the page) Accuracy by queue or failure type from the 400-ticket eval set, and the size of the test split
