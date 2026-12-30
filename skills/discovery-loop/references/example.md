# Worked example: the returns discovery loop

**Bottom line.** Build Return check for S1 teams: an eligibility verdict, its reasons and a draft reply inside the ticket. The check is the slowest part of a return, and the prototype cut it from 3m40s to 1m20s. The riskiest assumption left is that stores on Loopback will connect it, so ask the four in the pilot to do that in week 1.

**Scenario (fictional).** Tandem sells helpdesk software to about 3,000 small e-commerce support teams. Leadership asks whether returns are the next opportunity after Reply Assist. The PM runs the loop over three weeks with parallel agents and one ledger, `evidence.example.jsonl`. Evidence labels: **[O]** observed, **[R]** reported, **[A]** assumed.

## Questions set at the start
| # | Question | Answered by |
|---|---|---|
| Q-01 | Which teams have the returns problem worst, and how many are there? | D-01 |
| Q-02 | Which part of handling a return costs the most time? | I-01, D-02 |
| Q-03 | Where do competitors and today's workarounds fall short? | I-03, D-03 |
| Q-04 | Does the prototype fix the problems discovery found? | I-04, D-04 |
| Q-05 | What result in the pilot would make us stop? | M-01, M-02, M-03 |

## How the loop ran
| Stage | Skill | Agents | Added to the ledger |
|---|---|---|---|
| 1. Who | `icp-builder` | 1 data agent | S1 segment, 640 workspaces; roles; persona seeds (F-01 to F-03) |
| 2. What hurts | `discovery-research` | PM interviews; 1 agent codes recordings | 12 interviews, 6 recordings (F-04 to F-09) |
| 3. Who else | `competitive-teardown` | 3 research agents, one per competitor | Jobs matrix, pricing with dates (F-17, F-18) |
| 4. How they do it | `saas-product-teardown` | 1 browser agent | 29 screens, 12 plan gates, J1 in 9 steps (F-10, F-11) |
| 5. How much it matters | `feedback-synthesis` | 1 coding agent, 30 items checked by hand | 120 items, 8 themes (F-12, F-13) |
| 6. Does ours work | `prototype-review` | 4 persona agents, then 8 real agents | Panel caught 3 of 6 real issues (F-14 to F-16, F-19) |

Stages 3, 4 and 5 ran in parallel in week 2.

## What the checker caught along the way
After stage 5 the checker reported three errors, all fixed before stage 6:
- A second line for the interview set, logged by the synthesis agent with a different date, duplicated S-03. Merged.
- An insight about S1 cited one finding. A second finding from another source was added (F-06).
- The panel's findings were logged as reported. Simulated feedback is always assumed; changed to `A`.

## The ledger now
```text
$ python scripts/evidence.py evidence.example.jsonl
Ledger: 60 lines  Q 5  J 4  S 11  F 19  A 4  I 4  T 2  D 4  M 4  P 3
Findings by strength: O 9  R 9  A 1

Decisions                                   evidence    O   R   A   observed
D-01  Target S1 first: 8 to 30 agents, store c    5        2   3   0    40%
D-02  Build Return check: an eligibility verdi    7        4   3   0    57%
D-03  Read return data from Loopback and Shopf    4        2   2   0    50%
D-04  Leave refund approval out of release 1;     5        3   1   1    60%

Opportunities                               horizon    O   R   A   bet
J1   Decide whether a return is eligible    now        5   2   1   D-02
J2   Reply with the right policy and status now        0   2   0   D-02
J3   Issue the refund or exchange, with app next       1   1   0   D-04
J4   See why returns happen                 not now    0   1   0   -

Coverage: 5 of 5 questions answered

Errors (0)
Warnings (2)
- D-02: depends on A-01, an open high-risk assumption (S1 teams will pay $39 a month more for Return check)
- D-03: depends on A-02, an open high-risk assumption (Stores on Loopback will connect it to Tandem)
```

## Opportunity map
| Job | Proven how strongly | Who | Today and best competitor | Our prototype | Size of the prize | Bet |
|---|---|---|---|---|---|---|
| J1 Decide eligibility | 5 [O], 2 [R], 1 [A] | S1 agents; peaks in January | 12 steps, 6m10s; Loopback with a helpdesk 9 steps, 3m40s | Solved for simple returns: 1m20s, 8 of 8 | Top theme, score 81.0 | **Build** (D-02) |
| J2 Reply with policy and status | 2 [R] | S1 agents | Macros; Helmline drafts at $1.00 per resolution | 8 of 8; tone needs work | Part of J1's time | **Build with J1** |
| J3 Refund with approval | 1 [O], 1 [R] | Leads and owners | Loopback, 6 steps then a wait | Fails for 4 of 8 | Highest severity, 2.8 | **Test further:** concierge (D-04) |
| J4 Why returns happen | 1 [R] | Prospects in sales notes | Loopback Pro analytics | Not built | Score 12.0, mostly sales | **Drop for now** |

## Decision record
| Decision | Rejected | Tension settled | Trade-off | Evidence | Depends on | Metric | Would change my mind |
|---|---|---|---|---|---|---|---|
| D-01 Target S1 first | All workspaces; teams over 30 | | A smaller first market | I-02; 2 [O], 3 [R] | | M-03 | S1 use no higher than others |
| D-02 Build Return check in the ticket | A portal; reasons dashboard; drafts only | | No exchanges or approvals yet | I-01, I-03; 4 [O], 3 [R] | A-01 price [open, high] | M-01 | Agents still open another app on 30% of tickets |
| D-03 Read Loopback and Shopfront data | Our own rules engine and portal | T-01 own the return vs stay in the ticket | Dependence on their APIs | I-03; 2 [O], 2 [R] | A-02 Loopback access [open, high]; A-03 [validated] | M-02 | Fewer than 3 of 4 Loopback stores connect |
| D-04 Approvals out of release 1 | One-click refunds now | T-02 ship refunds vs ship what's proven | Over-limit refunds still wait | I-04; 3 [O], 1 [R], 1 [A] | | M-04 | Concierge test halves waits, no wrong refunds |

## Prompt and corrections log
| # | What the agent did | What a person corrected |
|---|---|---|
| P-01 | Competitor research | Loopback's helpdesk integration is on Pro, not Growth; the walk showed it |
| P-02 | Product walk of Loopback | Removed a feature inferred from an upsell menu label; marked Fraud checks as not seen |
| P-03 | Simulated persona panel | Dropped an owner-operator persona outside the ICP; added the domain cases the panel missed |

## The bet
**Build Return check for S1: an eligibility verdict with reasons and a draft reply inside the ticket, reading Loopback and Shopfront data.** It rests on observed evidence that the eligibility check is the slow part (F-04, F-05, F-11) and a prototype that cut decision time from 3m40s to 1m20s (F-15). The riskiest assumption left is **A-02, that stores on Loopback will connect it to Tandem**: Loopback's API is on its Pro plan. Next test: ask the 4 Loopback stores in the pilot to connect in week 1. Handed to `ai-prd`; the hub is built with `discovery-hub`.
