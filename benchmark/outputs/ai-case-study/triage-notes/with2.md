# AI ticket triage at Brightwave

**At a glance**
- **Role:** Product manager; team of 2 engineers
- **Problem:** Tier-1 agents routed every support ticket by hand into 9 queues, and about 22% landed in the wrong one (QA sample of 300 tickets)
- **What I did:** Led an LLM classifier with rule-based routing for VIP customers, a 400-ticket labeled eval set, and a fix for a multi-issue routing failure found after the first version
- **Result:** 94% accuracy on the held-out test set; production misroutes about 7% in a 250-ticket sample taken one month after launch, against about 22% in the earlier manual-routing sample
- **Status:** In production

**The problem.** Brightwave is a B2B SaaS company whose support tickets go to one of 9 queues. Before this project, tier-1 agents read each ticket and routed it by hand. A QA review of 300 manually routed tickets found about 22% misrouted [observed]. A misrouted ticket has to be noticed and moved before the right team can start on it, so the customer waits longer and tier-1 time goes into routing rather than answering [assumed; not measured in the QA sample].

**What we built.** Each incoming ticket goes to an LLM classifier that assigns it to queues. Tickets from VIP accounts follow deterministic rules instead of the model's call. The first version picked a single queue; the current version can tag a ticket with more than one issue, and priority rules decide which queue gets it first.

*(Diagram: incoming ticket → VIP check → [VIP: rule-based routing] / [all others: LLM multi-label classifier → priority rules] → one of 9 queues.)*

Why this design rather than something simpler:
- **Why not rules alone:** 9 queues and free-text tickets made keyword rules brittle; the manual process, which relies on people reading tickets, was still misrouting about 22%.
- **Why not the LLM alone:** VIP routing is a commitment to specific accounts, so it should be predictable and auditable rather than probabilistic.

Demo: [demo link or short video]

**How we measured quality.**
- **Success criterion:** fewer misrouted tickets than manual routing (about 22% in the QA sample).
- **Eval set:** 400 labeled tickets across the 9 queues; the classifier scored 94% accuracy on the held-out test set ([test-set size and per-queue results]).
- **Production check:** a 250-ticket sample one month after launch, reviewed for misroutes: about 7%.
- **Failure types:** the main failure found was tickets that raise more than one issue, most visibly billing and login together (see Before and after).
- **LLM judge:** none; routing was checked against human labels, so no judge needed validating.

| Measure | Sample | Before | After |
|---|---|---|---|
| Misrouted tickets in production | Before: QA sample of 300 manually routed tickets. After: 250 tickets, 1 month after launch | ~22% (manual routing) | ~7% (classifier) |
| Accuracy on labeled test set | Held-out part of 400 labeled tickets | n/a (no manual baseline on this set) | 94% |
| Billing + login tickets | Subset of the eval set | [billing + login result, single-label v1 vs multi-label] | |

The two misroute figures come from separate samples taken at different times. They show the direction of the change; I don't treat them as a controlled comparison.

**Decisions and trade-offs**
1. *LLM for most tickets, fixed rules for VIP accounts.* Options were a model for everything, rules for everything, or a split. We split: the model handles the variety of the general queue, and VIP tickets go exactly where the account commitments say. Cost: the VIP rules are maintained by hand and do not benefit from model improvements. I would revisit if VIP tickets started misrouting because the rules missed new issue types.
2. *Multi-label with priority rules instead of one label per ticket.* The single-label first version had to choose one queue for a ticket about two problems, and it consistently chose wrong for billing and login together. Multi-label lets the model report everything in the ticket; priority rules then pick the queue that should act first. Cost: the priority order is a product decision we now own and must keep current as queues change.

**Before and after**
- *Failure:* the first version sent every ticket that combined a billing issue and a login issue to the billing queue, which was the wrong place for them.
- *Cause:* design, not model quality. A single-label classifier must collapse a two-issue ticket into one answer, and with no rule for which issue comes first, it defaulted to billing.
- *Change:* moved to multi-label classification and added priority rules that decide which queue handles a ticket carrying more than one issue.
- *Measured effect:* [billing + login result, single-label v1 vs multi-label]. Across all tickets, the production misroute rate one month after launch was about 7% (n=250), against about 22% under manual routing (n=300).

**Guardrails.**
- **Autonomy:** the system routes tickets; it does not reply to customers or close tickets.
- **Fixed paths:** VIP tickets follow deterministic rules, not the model's call.
- **Conflict handling:** when a ticket carries more than one issue, written priority rules decide the queue, not the model.
- **Monitoring:** misroutes are checked by sampling production tickets, as in the 250-ticket review at one month.

**What's next.** Repeat the production misroute sample at the same size and with the same method as the original QA review, so before and after can be compared directly, and break the result down by queue. Misroutes are about 7% overall, but the billing-and-login failure showed that errors cluster in specific combinations; a per-queue breakdown shows where the next fix should go.

---

Placeholders still to fill:
1. `[demo link or short video]`
2. `[test-set size and per-queue results]`: how many of the 400 labeled tickets were held out for the 94%, and accuracy per queue if you have it
3. `[billing + login result, single-label v1 vs multi-label]`: the eval or production numbers for the billing-and-login fix. If this was never measured separately, delete the row and describe the fix without a number

Assumptions and what I left out:
- "In production" status, and that the system routes but does not reply to customers, are taken from the notes' description of a router with production measurements. Correct these if they're wrong.
- The 22% and 7% figures keep the "~" from your notes and are not rounded.
- **Company CSAT +6 points that quarter:** left out. It is a company result, and the notes don't tie it to triage. If you want it in, add it as "Support CSAT rose 6 points the quarter triage launched (company result)", without claiming the classifier caused it.
- **First response time 3.1h:** left out, because there is no before figure to compare it with. If you find the baseline, add both numbers with their periods.
- **Support cost "maybe 15%":** left out, because it is an estimate, not a measurement.
- The cost of each decision and the condition that would change it are my reading of the design. Change them if the team weighed different trade-offs.
