# Worked example: who else handles returns for S1 stores

**Bottom line.** Put the eligibility check inside the ticket, and read Loopback's data instead of competing with it. Competitors own the portal and the refund, but none of them brings the decision to the agent. Tandem loses on refunds and analytics, so leave both alone.

**Scenario (fictional).** Discovery found that the slow part of a return is the eligibility check. Before deciding what to build, the PM compares who already serves S1 stores on the returns jobs. Stage 3 of the discovery loop. Competitors are fictional. Evidence labels: **[O]** observed, **[R]** reported, **[A]** assumed.

## Frame
Segment S1. Jobs from the ICP and discovery:
- **J1** Decide whether a return is eligible
- **J2** Reply to the customer with the right policy and status
- **J3** Issue the refund or exchange, with approval when over the limit
- **J4** See why returns happen

## The field
| Option | What it is |
|---|---|
| Loopback Returns | A dedicated returns app: portal, rules, refunds |
| Helmline | A large helpdesk vendor with an AI reply tier |
| Shopfront native returns | The store platform's built-in returns |
| Spreadsheet and store admin | Today's workaround at 6 of 10 S1 stores [R, S-03] |
| Tandem today | Helpdesk with Reply Assist |

## Research
One research agent per competitor with the same brief (P-01): positioning, public pricing with dates, onboarding, integrations, releases, review themes. Prices checked against the listing pages on 2026-11-18 [S-07]. The agent placed Loopback's helpdesk integration on the Growth plan; the product walk showed it is on Pro [O, F-10]. Corrected.

## Jobs by option
| Job | Loopback | Helmline | Shopfront | Spreadsheet | Tandem today |
|---|---|---|---|---|---|
| J1 Decide eligibility | Strong, but outside the ticket [O, walk] | Missing | Partial: window only [R, docs] | Partial, manual | Missing |
| J2 Reply with policy and status | Missing [O] | Strong, generic [R, reviews] | Missing | Partial, macros | Partial: Reply Assist |
| J3 Refund or exchange with approval | Strong [O] | Partial | Strong, no approval step [R] | Manual | Missing |
| J4 See why returns happen | Strong, Pro only [O] | Partial | Missing | Missing | Missing |

## Packaging and price (as of 2026-11-18)
- **Loopback:** Starter, Growth and Pro; the helpdesk integration and the API are on Pro at $399 a month, and the integration only posts a read-only note [O, F-10].
- **Helmline:** AI replies at $1.00 per AI resolution [R, F-17], aimed at larger teams.
- **Shopfront:** returns included with the store plan; the returns API exposes the window and a final-sale flag [R, F-18].

## Switching
- **Off Loopback:** high. Rules, portal and customer emails live there. A store will not leave Loopback for a new tool; it might connect it.
- **Off the spreadsheet:** low. Nothing to migrate.
- **Off Helmline to Tandem:** high and irrelevant; S1 stores already use Tandem.

## Where Tandem wins and loses
| Job | Call | Why |
|---|---|---|
| J1 | **Win, if built** | Nobody brings the check into the ticket; 4 of 4 Loopback stores say it does not connect [R, F-09] |
| J2 | Parity | Reply Assist and Helmline both draft; ours knows the order |
| J3 | Lose | Loopback and Shopfront own refunds and the store's money flow |
| J4 | Lose | Loopback's analytics are better; requests for it come mostly from sales notes (F-13) |

Insight I-03: **competitors own the portal and the refund; nobody brings eligibility into the ticket** (F-09, F-10, F-11).

## Recommended moves
1. **Build the eligibility check in the ticket, reading Loopback and Shopfront data** rather than competing with them (D-03). Proven wrong if fewer than 3 of the 4 Loopback stores connect in the pilot.
2. **Stop saying "returns automation"** in marketing. We do not own the return; we make the agent's decision faster.
3. **Sales answer for "we already have Loopback":** "Keep it. Return check reads it, so agents stop switching tabs." Proven wrong if pilot agents still open Loopback on more than 30% of return tickets (M-02).
