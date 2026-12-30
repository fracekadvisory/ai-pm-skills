# Discovery hub: {product or area}

**Bottom line.** {the recommendation, and the one or two numbers behind it}

**Decisions needed:** {what the reader must decide, and by when; delete if none}

## Overview page: where it stands
- Funnel (from scripts/hub_plan.py)
- The current bet
- Open high-risk assumptions
- Last checker result
- Links to each database view

## Databases (every row keeps its ledger id)
| Database | Title | Properties | Relations |
|---|---|---|---|
| Questions | Question | Answered by | Decisions, Insights, Metrics |
| Sources | Title | Kind, date, link | Evidence |
| Evidence | Claim | Strength, stage, segment, job, count | Sources, Insights, Opportunity, Assumptions, Decisions |
| Insights | Statement | | Evidence, Evidence against, Decisions |
| Opportunities | Job | Label, horizon | Evidence, Decision |
| Assumptions | Statement | Risk, status, test | Evidence, Decisions |
| Tensions | Pulls | Reopen if | Decisions |
| Decisions | Call | Rejected, why, trade-off, change mind | Insights, Evidence, Tensions, Assumptions, Metrics, PRD |
| Metrics | Name | Baseline, target | Decision |
| Prompt log | Purpose | Prompt, review, corrections | |
| Tasks (or Linear) | Title | Owner, depends on, size, eval gate | Decisions |
| Readiness | Item | Function, owner, status, blocker | Decisions |

## Views
- Evidence by strength
- Opportunities by horizon
- Decisions with metrics
- Readiness, blockers first

## Sync log
| Date | Pulled | Pushed | Checker result |
|---|---|---|---|
