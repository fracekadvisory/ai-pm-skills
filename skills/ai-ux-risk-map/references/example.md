# Worked example: Reply Assist risk map

**Bottom line.** Let Reply Assist draft, but never send. Its worst mistake looks right: a wrong return window reads exactly like a correct one, so agents send every reply themselves. Put the most care into escalation, where missing a chargeback costs far more than a false alarm.

**Scenario (fictional).** Tandem sells helpdesk software to about 3,000 small e-commerce support teams. It is building Reply Assist, which drafts replies inside the ticket from the customer's help center, macros, past resolved tickets and order data. The design partner is Oakline Furniture: 12 support agents, about 3,000 tickets a month, 45% about order status, returns and refunds.

**Real example used to map the workflow.** Ticket #48213: "My sofa was supposed to arrive Tuesday. Tracking hasn't moved in 5 days. If it's lost I want a refund, not a replacement." Handled by an Oakline agent in 11 minutes across two replies.

## Workflow and risk map

| # | Step | Actor | AI role | Wrong-action cost (T/M/Tr) | Missed-action cost (T/M/Tr) | How a mistake is noticed | Autonomy | Recovery |
|---|---|---|---|---|---|---|---|---|
| 1 | Ticket arrives, gets tagged by intent | System | Classify intent (6 types) | L / L / L | M / L / M (an urgent ticket sits in the wrong queue) | Agent sees tag on open | Act silently | Agent retags in one click; retag is logged as a label |
| 2 | Look up the order and carrier status | System | Fetch order by email or order number | M / M / H (wrong customer's order shown) | M / L / L | Agent compares name and order number | Act and report | Show order number and name in the draft header; one-click "wrong order" |
| 3 | Check for escalation signals (chargeback, legal threat, safety, VIP) | AI | Flag for a senior agent | L / L / L (needless escalation costs a few minutes) | H / H / H (a chargeback or legal threat answered with a template) | Often not noticed until the dispute arrives | Act and report | Flag banner; senior queue; agent can clear the flag with a reason |
| 4 | Draft the reply | AI | Draft from policy, macros, order data | M / M / H (wrong policy or promise sent to a customer) | L / L / L | Only if the agent reads closely | **Suggest** | Agent edits or discards; sources shown beside the draft |
| 5 | Decide the resolution (wait, replace, refund) | Agent | Recommend, with the policy line | M / H / M | M / M / H | Finance reconciliation, weeks later | Suggest | Recommendation never acts; agent chooses |
| 6 | Send the reply | Agent | None | n/a | n/a | n/a | Human only | n/a |
| 7 | Issue a refund | Agent | None in phase 1 | n/a | n/a | n/a | Human only (phase 2: see `agent-workflow-design`) | n/a |

T = time, M = money, Tr = trust. L / M / H = low, medium, high.

**Preferred error.** On step 3 the product prefers false alarms. A needless escalation costs a senior agent about 3 minutes; a missed chargeback costs the order value plus a dispute fee and can lose the customer. On step 1 the preference is the reverse: misrouting is cheap, so the classifier acts silently.

**Why step 4 is "Suggest" and not "Act with confirmation".** The draft's errors are rarely visible at a glance: a wrong return window reads exactly like a right one. A confirm button would invite approval without reading. Making the agent place the cursor in the draft and send it themselves keeps them in the loop.

## Trust moments
1. **The first five drafts an agent sees.** Show the sources used beside the draft (help-center article title and date, order record). Say in the panel what Reply Assist does not do: it does not see carrier claims, issue refunds, or know about promises made by phone.
2. **A draft that contradicts what the agent knows.** One-click "wrong" with a reason (wrong policy, wrong order, wrong tone, outdated). The reason goes into the eval set.
3. **Escalation banner.** Says why it fired ("Customer mentions a chargeback") so agents learn to trust it rather than dismiss it.

## Over-reliance signal
Watch per agent, weekly: share of drafts sent unedited, median seconds from draft to send, and complaint or reopen rate on tickets sent with an AI draft. Alert if unedited sends rise while time to send falls below 15 seconds and reopens rise. That combination means drafts are being sent without reading.

## Path to more autonomy
Step 4 could move to "Act with confirmation" for order-status replies only if, over 4 weeks, unedited drafts in that intent have a reopen rate no higher than human-written replies, and the eval suite holds 100% on should-escalate.

## Open questions
- Does Oakline want VIP customers always escalated, or only on refunds?
- Can Reply Assist read the carrier's claim status, or only tracking events?
