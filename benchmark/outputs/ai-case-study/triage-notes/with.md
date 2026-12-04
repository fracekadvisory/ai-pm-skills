# AI Ticket Triage at Brightwave

**At a glance**
- **Role:** Product Manager; team of 2 engineers
- **Company:** Brightwave, B2B SaaS
- **Problem:** tier-1 agents routed support tickets to 9 queues by hand, and about 22% went to the wrong queue (QA sample of 300 tickets)
- **What I did:** shipped a ticket classifier (LLM plus rules for VIP accounts), built a 400-ticket labeled eval set, and fixed a multi-intent routing failure found after the first version
- **Result:** production misroutes fell from ~22% (QA sample, n=300, manual routing) to ~7% (sample, n=250, one month after launch); 94% accuracy on the held-out test set
- **Status:** [in production / current status]

---

## The problem

- **Who:** tier-1 support agents, who read each incoming ticket and picked one of 9 queues by hand, and the customers whose tickets waited in the wrong queue.
- **What it cost:** about 22% of tickets were misrouted **[observed: QA review of 300 tickets, period: [dates]]**. A misrouted ticket has to be noticed, re-routed and picked up again, so it waits longer and touches more people. **[Time or cost per misroute: fill if measured; otherwise leave out]**
- **How we knew:** the misroute rate came from a QA sample, not from agent opinion. **[Any agent or customer feedback: label as reported, with counts]**

## What we built

A classifier that reads each new ticket and assigns it to one of the 9 queues, with deterministic rules on top for VIP accounts.

*(Diagram: new ticket → VIP rule check → LLM classifier (multi-label intents) → priority rules pick the queue → queue)* **[Insert diagram image]**

**Why this design rather than a simpler one.**
- **Rules for VIP, not the model.** Whether an account is VIP is a fact we already know, not a judgment, so a rule handles it exactly and is easy to audit. The model only does what rules can't: reading free text and working out what the customer needs.
- **LLM rather than keyword rules alone.** [Fill: why keyword rules or a simpler classifier weren't enough, e.g. results of any baseline tried]

**Demo:** [link or short video]

## How we measured quality

- **Success criterion:** the ticket lands in the queue that a trained agent would choose. Bar for launch: [fill target accuracy].
- **Eval set:** 400 labeled tickets. [Fill: who labeled them, how they were sampled, the train/test split size, and the category breakdown, e.g. single-intent, multi-intent, VIP]
- **Result:** 94% accuracy on the test set [n = test set size].
- **Failure types from error analysis:** the main one found was tickets with more than one problem (e.g. billing plus login) being sent to the wrong queue (see Before and after). [Fill: other failure types and counts from error analysis]
- **Production check:** misroute rate on a sample of 250 production tickets one month after launch, compared with the 300-ticket QA sample of manual routing before.
- **LLM judge:** none; accuracy was scored against human labels.

## Decisions and trade-offs

1. **Hybrid: rules for VIP, LLM for everything else.**
   - *Options:* all-LLM routing; all-rules routing; hybrid.
   - *Choice:* hybrid. VIP handling is a known fact, so it should never depend on a model getting it right.
   - *Cost:* two systems to maintain, and the rules have to be kept in step with the account list.
   - *What would change my mind:* [fill]

2. **Multi-label classification with priority rules instead of single-label.**
   - *Options:* keep one label per ticket and accept misroutes on multi-intent tickets; switch to multi-label and decide which intent wins.
   - *Choice:* multi-label. The model tags every intent in the ticket; explicit priority rules decide which queue gets it.
   - *Cost:* the priority order is a business decision that has to be agreed with support leads and updated as queues change.
   - *What would change my mind:* [fill, e.g. if the share of multi-intent tickets is too small to matter, or if priority rules start sending tickets to the wrong place]

3. [Optional third decision: e.g. which model was used and why, or the confidence threshold for sending a ticket back to manual routing]

## Before and after

- **Failure:** the first version sent every ticket that mentioned both billing and login to the billing queue, including tickets where login was the real blocker.
- **Cause:** reasoning and design. The classifier picked a single label, so a ticket with two intents was forced into one, and billing won by default.
- **Change:** switched to multi-label classification, so the model tags every intent, and added priority rules that decide which queue handles each combination.
- **Measured effect:** [fill: accuracy on billing+login / multi-intent tickets before vs after the fix, and how many such tickets were in the eval set]

| Category | Bar | Before | After |
|---|---|---|---|
| Overall test-set accuracy | [bar] | [v1 accuracy] | 94% (n = [test set size]) |
| Multi-intent tickets (e.g. billing + login) | [bar] | [v1] | [v2] |
| VIP tickets | [bar] | [v1] | [v2] |
| Production misroute rate | [bar] | ~22% (manual routing, QA sample, n=300) | ~7% (sample, n=250, 1 month after launch) |

## Guardrails

- **Autonomy:** the classifier assigns the queue; agents in the receiving queue can still re-route by hand. [Confirm]
- **VIP:** handled by deterministic rules, not the model.
- **Human checkpoint:** [fill: low-confidence tickets sent to manual routing? confidence threshold?]
- **Monitoring and recovery:** [fill: how misroutes are tracked after launch, e.g. re-route rate, and how routing falls back to manual if the model is down]

## What's next

[Fill: the next test and why. One option: track agent re-routes as a continuous misroute signal instead of periodic QA samples, and add re-routed tickets to the eval set each month.]

---

### Placeholders still to fill
- Current status
- Dates of the 300-ticket QA sample and the 250-ticket post-launch sample
- Test set size, labeling method, and category breakdown of the 400 labeled tickets
- Accuracy target / bar for launch
- Accuracy of v1 vs v2 overall and on multi-intent tickets
- Other failure types from error analysis, with counts
- Why a simpler approach was not enough
- Third decision (optional) and "what would change my mind" for each decision
- Human checkpoint, monitoring and fallback details
- Diagram image and demo link
- What's next

### What I left out, and why
- **CSAT up 6 points that quarter:** this is a company outcome with many causes, and the notes don't tie it to routing. Leave it out, or include it only as "support CSAT rose 6 points that quarter; routing was one of [n] changes" if you can name what else changed.
- **First response time 3.1h:** there is no before number, so it shows nothing about the change. Add it only if you can find the baseline for the same period length.
- **Support cost down "maybe 15%":** not measured. Leave it out unless there is a figure from finance, and then say what your part was.

### Assumptions
- "Accuracy 94% on test set" is a held-out portion of the 400 labeled tickets.
- The ~22% and ~7% misroute rates used the same definition of a misroute. If the two samples were judged differently, say so in the case study.
- The ~ marks are kept because the notes give them as approximate; replace with exact figures if you have them.
