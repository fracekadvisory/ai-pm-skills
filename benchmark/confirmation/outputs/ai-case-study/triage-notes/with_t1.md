# AI Ticket Triage: routing support tickets to the right queue the first time

**At a glance**
- **Role:** Product manager; team of 2 engineers
- **Company:** Brightwave, a B2B SaaS company (confirm you may name it; otherwise "a B2B SaaS company")
- **Problem:** tier-1 agents routed every ticket by hand to one of 9 queues, and about 22% went to the wrong queue (QA sample of 300 tickets)
- **What I did:** scoped and shipped an LLM classifier with deterministic rules for VIP accounts, built a 400-ticket labeled eval set, and found and fixed the multi-issue routing failure
- **Result:** 94% accuracy on the held-out test set; production misroutes about 7% in a sample of 250 tickets one month after launch, against about 22% before
- **Status:** in production

---

## The problem

Every incoming ticket had to land in one of 9 queues. Tier-1 agents read each ticket and routed it by hand.

- **About 22% of tickets were misrouted** [observed: QA review of 300 manually routed tickets]. A misrouted ticket waits in the wrong queue, gets passed on, and starts again with a new team.
- **Routing used tier-1 time**, because someone had to read every ticket before anyone could work on it [observed: it was the existing process].

## What we built

A classifier that reads each new ticket and assigns its queue, with deterministic rules for VIP customers.

*(Diagram: new ticket → VIP rule check → LLM classifier returns one or more issue labels → priority rules pick the queue → ticket lands in 1 of 9 queues.)*

[Demo link or screenshot: a ticket arriving, the labels the model assigned, and the queue it was sent to]

**Why this design rather than a simpler one**
- **LLM rather than keyword rules alone:** customers describe the same problem in many ways, and 9 queues are too many to separate with keyword lists that someone has to maintain.
- **Rules for VIP accounts rather than leaving them to the model:** where a VIP ticket goes is a business commitment, not a judgment call, so it is decided by a rule that always gives the same answer and can be checked.
- **Multi-label output plus priority rules** (added after the first version failed; see Before and after): the model says what the ticket is about, and a short, readable rule table decides which queue owns that combination.

## How we measured quality

**Success criterion:** the ticket lands in the queue that should own it, judged against human labels.

**Eval set:** 400 tickets labeled with their correct queue, with a held-out test set used for the reported accuracy.

**Failure types found:** the clearest one was tickets that raise more than one issue. The first version sent every ticket that mentioned both billing and login to the billing queue, even when login was the actual problem.

| Measure | Data | Before | After |
|---|---|---|---|
| Routing accuracy, offline | Held-out test set from the 400 labeled tickets | n/a (no model) | 94% |
| Misrouted tickets, production | QA samples: 300 before launch, 250 one month after | ~22% (manual routing) | ~7% |
| Billing + login tickets routed correctly | Eval set, multi-issue tickets | [first version] | [after multi-label fix] |

Reading the table: the offline accuracy (94%) and the share of production tickets routed correctly (about 93%) are close. That suggests the test set reflected real traffic, though the two are measured on different tickets.

## Decisions and trade-offs

1. **Deterministic rules for VIP routing, not the model.**
   - *Options:* let the LLM route VIP tickets like any other, or decide VIP routing with rules before the model runs.
   - *Choice:* rules.
   - *Cost:* a second mechanism to maintain, and VIP rules have to be updated by hand when accounts or queues change.
   - *What would change my mind:* nothing on accuracy. This is about predictability for the most important customers, so it stays a rule.

2. **Multi-label classification with priority rules, not one label per ticket.**
   - *Options:* keep one label per ticket and try to fix it with prompt changes, or let the model return every issue it sees and let explicit rules choose the owning queue.
   - *Choice:* multi-label plus priority rules.
   - *Cost:* a rule table that product owns and must keep current as queues change, and one more step to test.
   - *Benefit:* routing for combined issues became a written policy the support team can read and challenge, instead of something buried in a prompt.
   - *What would change my mind:* if the priority table grew to many exceptions, I would revisit whether the queue structure itself is the problem.

## Before and after

- **Failure:** the first version sent every ticket that mentioned billing and login together to the billing queue, including tickets where the customer could not log in and only mentioned billing in passing.
- **Cause:** the design, not the model's reading of the ticket. A single label forced the model to pick one issue when the ticket had two, and there was no rule for which queue owns a combined issue.
- **Change:** the model now returns every issue it finds (multi-label), and priority rules decide which queue owns each combination.
- **Measured effect:** [billing + login routing accuracy on the eval set before and after the change]. Overall: 94% on the held-out test set; production misroutes about 7% (250-ticket sample, one month after launch) against about 22% before launch (300-ticket QA sample of manual routing).

## Guardrails

- **VIP tickets** are routed by deterministic rules, so they never depend on the model's output.
- **Combined issues** are resolved by a priority table the team can read, review and change without touching the prompt.
- **Quality checks after launch:** production routing is reviewed by QA sampling, the same way manual routing was audited before launch (a 250-ticket sample one month in).
- **Recovery:** a misrouted ticket can be moved by the agent who receives it, as before; the system routes, it does not close or answer tickets.

## What's next

**Track misroutes by issue combination, not just overall.** The first failure came from combined issues, so the next QA sample should break out misroutes by label combination to find the next combination that needs a priority rule before it shows up in volume.

---

## Placeholders still to fill
1. Demo link or screenshot
2. Billing + login routing accuracy on the eval set, before and after the multi-label fix
3. *(Optional)* Size of the held-out test set within the 400 labeled tickets

## Left out on purpose
- **CSAT up 6 points that quarter:** a company outcome with many causes, and the notes do not tie it to routing. If you mention it in an interview, say it rose in the same quarter, not that triage caused it.
- **Average first response time of 3.1 hours:** there is no before number, so it cannot show a change. Add it back only with the pre-launch figure and the period it covers.
- **Support cost down "maybe 15%":** an estimate, not a measurement. Leave it out unless finance can give you the actual figure and period.

## Check before publishing
- The two misroute samples (300 before, 250 after): confirm they were selected and judged the same way. If they were, you can say so in one line, and the 22% → 7% comparison gets stronger.
- The rationale in "Why this design" and in the trade-offs is written from standard practice; adjust it to the reasons the team actually used.
- The order of the VIP check (before the model) and the agent's ability to re-route a ticket are assumptions; correct the diagram and guardrails if they differ.
