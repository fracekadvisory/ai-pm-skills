# Worked example: the Return check hub in Notion

**Bottom line.** The hub is built, and every task can be traced back to the customer evidence behind it. The current bet is Return check. Two high-risk assumptions are still open: whether teams will pay $39, and whether Loopback stores will connect.

**Scenario (fictional).** The returns discovery loop produced a ledger of 60 lines, a PRD with 12 tasks and a launch checklist. The team decides in Notion and builds in Linear. The PM asks for the hub under the "Product" page in Notion.

## The plan
```text
$ python scripts/hub_plan.py evidence.example.jsonl --tasks tasks.example.json --tracker linear --out hub.json
Where it stands
11 sources (2 recording, 1 brief, 1 analytics, 1 interview, 1 tickets, 1 reviews, 1 listing, 1 walk, 1 simulation, 1 sales)
→ 19 evidence rows (9 observed, 9 reported, 1 assumed)
→ 4 insights
→ 4 opportunities (2 now, 1 next, 1 not now)
→ 4 decisions, 4 metrics, 3 open assumptions
→ 12 tasks in Linear, 9 with an eval gate

Plan: 11 databases, 60 rows, 75 relation links, 12 tasks
```

## What was built
**Returns discovery hub** (private page under Product)
- **Where it stands:** the funnel above; the bet (D-02); the two open high-risk assumptions (A-01 price, A-02 Loopback access); the checker's last result (0 errors, 2 warnings)
- **Databases**, each row keeping its ledger id:

| Database | Rows | Key properties | Linked to |
|---|---|---|---|
| Questions | 5 | Answered by | Decisions, Insights, Metrics |
| Sources | 11 | Kind, date, link | Evidence |
| Evidence | 19 | Strength, stage, segment, count | Sources, Insights, Opportunity, Assumptions, Decisions |
| Insights | 4 | | Evidence, Evidence against, Decisions |
| Opportunities | 4 | Job label, horizon | Evidence, Decision |
| Assumptions | 4 | Risk, status, test | Evidence, Decisions |
| Tensions | 2 | Reopen if | Decisions |
| Decisions | 4 | Rejected, why, trade-off, change mind | Insights, Evidence, Tensions, Assumptions, Metrics, Opportunities, PRD |
| Metrics | 4 | Baseline, target | Decision |
| Prompt log | 3 | Prompt, review, corrections | |
| Readiness (added later by `gtm-readiness`) | 19 | Function, owner, status, blocker | Decisions |

- **Views:** Evidence by strength; Opportunities board by horizon; Decisions with their metrics; Readiness by function, blockers first
- **PRD page:** "Return check PRD", linked to D-01 to D-04
- **Linear:** project "Return check", 12 issues TK-01 to TK-12 with dependencies, acceptance criteria and the eval gate in each description, labeled `eval-gate` where one applies

## One trace, clicked through
Linear issue **TK-05 Eligibility verdict call** → requirement R-01 → decision **D-02 Build Return check** → insight **I-01 The slow part of a return is the eligibility check** → evidence **F-04 Checking eligibility takes 55% of handle time [observed, 6 of 6 recordings]** → source **S-04 Six screen recordings, Oakline**. And back: S-04's row shows every insight and decision it supports.

## How the team uses it
- **Agents** read their context from the hub before a stage (the open assumptions and the opportunity they are working on) and append new rows with ids. The PM merges.
- **People** comment on rows, change an assumption's status, or move an opportunity's horizon. The next sync pulls those changes into the ledger and re-runs the checker.
- **Weekly:** the overview's funnel and warnings are the agenda for the discovery review.

## First sync after the build
A support lead changed A-03's status to "invalidated" in Notion after Shopfront changed its API. The sync pulled it, and the checker raised an error: D-03 depends on an invalidated assumption. The PM reopened T-01 (own the return vs stay in the ticket) on the overview page for the next review.
