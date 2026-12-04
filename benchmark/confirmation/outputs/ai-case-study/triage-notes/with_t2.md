# AI ticket triage at Brightwave

**At a glance**
- **Role:** Product manager; team of 2 engineers
- **Problem:** tier-1 agents routed support tickets to 9 queues by hand, and about 22% went to the wrong queue (QA sample of 300 tickets)
- **What I did:** scoped and shipped an LLM classifier with rules for VIP customers, built a 400-ticket labeled eval set, and fixed a routing failure on tickets that touched both billing and login
- **Result:** 94% accuracy on the held-out test set; misroutes in production about 7% (sample of 250 tickets, one month after launch), against about 22% before
- **Status:** in production

---

**The problem.** Brightwave is a B2B SaaS company. Every incoming support ticket had to go to one of 9 queues, and tier-1 agents did that routing by hand. A QA review of 300 manually routed tickets found about 22% in the wrong queue [observed]. A misrouted ticket has to be noticed, sent back and picked up again before anyone starts on it, so the customer waits longer and specialists spend time on tickets that are not theirs [assumed: the notes give no measured cost per misroute].

**What we built.** A classifier that reads each new ticket and assigns its queue before a person sees it.

*(Diagram: new ticket → VIP rules check → LLM classifier (multi-label) → priority rules pick the queue → ticket lands in queue.)*

- **VIP rules run as fixed rules, not through the model.** VIP routing is a business commitment with a known answer, so it is handled by deterministic rules that can be read and audited, rather than left to a model that is right most of the time.
- **The LLM handles everything else.** The 9-queue decision depends on what the customer wrote, in their own words, which is where rules alone break down.
- **Multi-label plus priority rules (added after launch, see Before and after).** The model can say a ticket is about more than one thing; explicit priority rules then decide which queue owns it.

Demo: [link to demo video or screenshots]

**How we measured quality.**
- **Success criterion:** fewer tickets in the wrong queue than manual routing produced (about 22%).
- **Eval set:** 400 tickets labeled with their correct queue. The model scored 94% accuracy on the test set.
- **No LLM judge was needed:** each ticket has one correct queue in the labels, so the output is checked by exact match against the label.
- **Production check:** after one month, a sample of 250 tickets routed by the system was reviewed; about 7% were misrouted.
- **Failure type found:** tickets that mentioned both a billing problem and a login problem were all sent to billing, even when login was the real issue (details below).

| Measure | Sample | Period | Result |
|---|---|---|---|
| Manual misroute rate (baseline) | 300 tickets, QA sample | before launch | ~22% |
| Classifier accuracy, offline | test set from 400 labeled tickets | before launch | 94% |
| Production misroute rate | 250 tickets | 1 month after launch | ~7% |

The baseline and the production figure come from two separate samples (300 and 250 tickets) taken at different times; they show the direction and rough size of the change rather than a controlled comparison.

**Decisions and trade-offs**
1. *Rules for VIP, model for the rest.* Option: let the model route VIP tickets too, with VIP status as an input. Choice: keep VIP routing in rules. Cost: two systems to maintain, and VIP rules have to be updated by hand when the VIP list or queues change. Would change if VIP routing needed judgment about ticket content that rules cannot express.
2. *Multi-label with priority rules instead of a single label.* Option: keep one label per ticket and add training examples for mixed tickets. Choice: let the model return every topic it sees and make the "which queue wins" decision an explicit rule. Cost: the priority order has to be agreed with support leads and kept current. Benefit: when routing is wrong, it is clear whether the model misread the ticket or the rule picked the wrong owner.

**Before and after**
- *Failure:* the first version sent every ticket that mentioned both billing and login to the billing queue, including ones where the customer could not log in and only mentioned billing in passing.
- *Cause:* reasoning and design. A single-label classifier had to pick one topic, and on these combined tickets it consistently picked billing. There was no way to express "this ticket is about two things; send it to whoever owns the blocking one."
- *Change:* made the classifier multi-label and added priority rules that decide which queue owns a ticket when more than one label applies.
- *Measured effect:* [billing+login tickets routed correctly, before vs after the fix, with sample size]

**Guardrails.**
- **Autonomy:** the system assigns the queue on its own; agents in the receiving queue can still reassign a ticket they think is misrouted.
- **Fixed rules where the answer is known:** VIP routing never depends on the model.
- **Explicit ownership:** when a ticket carries more than one label, a written priority rule, not the model, decides the owner.
- **Monitoring:** misroutes are checked by sampling routed tickets, as in the one-month review of 250.

**What's next.** Repeat the production sample on a regular schedule, and break misroutes down by queue. The aim is to find the next mixed-topic pattern like billing+login before it shows up as a cluster of reassigned tickets.

---

### What I left out and why

- **CSAT up 6 points that quarter.** This is a company-wide result, and nothing in the notes ties it to routing. If you use it in an interview, say it as context ("CSAT rose 6 points that quarter; routing was one of several changes") and do not claim it.
- **Average first response time of 3.1 hours.** There is no before number, so it cannot show a change. You can mention it as the current level, but not as an improvement.
- **Support cost "down maybe 15%".** This is a guess, not a measurement, so it is not in the case study. If finance has a real figure and your part in it is clear, add it with its baseline and period.

### Assumptions I made
- The 94% accuracy was measured on a held-out portion of the 400 labeled tickets.
- The ~22% and ~7% were both found by people reviewing whether tickets sat in the right queue. If the two reviews used different definitions of "misrouted", say so next to the numbers.
- Agents could reassign tickets after automated routing. Change the Guardrails section if they could not.
- The system is still in production.

### Placeholders still to fill
1. Demo link or screenshots.
2. Measured effect of the billing+login fix: how many of these tickets were routed correctly before and after (from the eval set or a production sample), with the sample size. This is the strongest number for the interview story if you have it.
