# Worked example: who needs returns help most

**Bottom line.** Sell returns help to growing stores: 8 to 30 support agents, the store integration connected, and returns at 20% or more of tickets. 640 workspaces match today, and 91% of them stay for 12 months against 68% elsewhere. Skip teams under 5 agents, which churn at twice the base rate.

**Scenario (fictional).** Tandem sells helpdesk software to about 3,000 small e-commerce support teams and already ships Reply Assist, which drafts replies. Leadership asks whether returns are the next opportunity and for whom. This ICP is stage 1 of the discovery loop; ids refer to the shared ledger. Evidence labels: **[O]** observed in data, **[R]** reported, **[A]** assumed.

## Best vs worst
Compared the top and bottom 20% of the 3,000 workspaces by 12-month retention and days to first value [O, S-02].

| Trait | Best 20% | Worst 20% | Separates them? |
|---|---|---|---|
| Support agents | 8 to 30 | Under 5, or over 40 | Yes |
| Store integration connected | 94% | 31% | Yes |
| Returns as a share of tickets | 20% or more in 71% | Under 10% in 64% | Yes |
| Industry | Apparel, home, footwear | Mixed | Weakly |
| Region | Mostly US and UK | Mostly US and UK | No |
| Helpdesk seats bought on annual plan | 58% | 49% | No |

Three traits separate them. Industry follows from return share, so it is not used as a rule.

## The segment: S1
**Growing stores with a returns load.** 8 to 30 support agents, store integration connected, returns at least 20% of tickets.
- **Size:** 640 of 3,000 workspaces match the rules today [O, S-02]. Reachable in-product, no sales cycle.
- **Retention:** 91% at 12 months vs 68% for all other workspaces [O, F-01].

## Roles
| Role | Who | Job in their words | Evidence |
|---|---|---|---|
| Buyer | Head of support or CX lead | "When returns spike, I want the team to keep up without hiring temps, so I can hold response times." | [R, 7 of 10 interviews, F-03] |
| Signer | Owner or finance | Signs anything over $300 a month | [R, F-03] |
| User | Support agent | "When a return request comes in, I want to know fast if it's eligible, so I can answer once and correctly." | [O, recordings, F-04] |
| Blocker | Owner or finance, for refunds over the limit | Approves refunds over the store's limit | [R, 7 of 10, F-08] |

## Triggers
- **January returns peak** after holiday sales: the worst month for 8 of 10 S1 leads [R, F-06]
- **A returns policy change** (new window, new final-sale rules) [R, 3 of 10 interviews]
- **A hiring freeze** during peak [A, from two interviews; test in the next round]

## Disqualifiers
- Under 5 agents: the owner answers tickets; these workspaces churn at twice the base rate [O, F-02]
- No store integration connected: no order data to check against [O, S-02]
- Marketplace-only sellers: the marketplace handles returns [A]

## Trait scores
| Trait | Strength | Rests on | Predicts success? |
|---|---|---|---|
| 8 to 30 agents | [O] | 3,000 workspaces | **High** |
| Store integration connected | [O] | 3,000 workspaces | **High** |
| Returns 20% or more of tickets | [O] | 3,000 workspaces | **High** |
| January trigger | [R] | 10 interviews | Medium |
| Hiring freeze trigger | [A] | 2 interviews | Unknown |

## Targeting rules
- CRM: `agents BETWEEN 8 AND 30 AND store_integration = connected`
- Product data: `share_of_tickets_tagged_return >= 0.20` over the last 90 days
- Research screener: "How many people answer customer emails?" (8 to 30) and "Roughly what share of tickets are returns or exchanges?" (a fifth or more)

## Persona seeds for the simulated panel
| Seed | Built from |
|---|---|
| Senior agent, 2+ years, handles the hard returns | F-04, F-05 |
| Seasonal agent in their first January | F-06, F-05 |
| Support lead who approves exceptions | F-03, F-08 |
| Agent at a store that pays for Loopback Returns | F-09 |

Left out: an owner-operator persona, because the segment excludes stores under 8 agents (F-02).

## What would change it
- If pilot use in S1 is no higher than in other workspaces (M-03), the returns load is not the driver; revisit the rules.
- If teams over 30 agents show the same pain, widen the agent range.
