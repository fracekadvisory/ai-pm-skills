# Worked example: what makes a return slow

**Bottom line.** Build for the eligibility check, not the reply. Working out whether a return is allowed takes 55% of the time; writing the reply takes 23%. That comes from six recordings at one store, so time the check in 10 pilot workspaces before trusting the exact share.

**Scenario (fictional).** Tandem has defined its S1 segment (growing stores with a returns load, 640 workspaces). Before building anything for returns, the PM runs two weeks of discovery. Stage 2 of the discovery loop; ids refer to the shared ledger. Evidence labels: **[O]** observed, **[R]** reported, **[A]** assumed.

## Plan
- **Decision:** whether to build returns help for S1, and which part (Q-01, Q-02).
- **Riskiest assumption going in:** that writing the reply is the slow part, since Reply Assist already drafts replies.
- **What would push each way:** if the reply is the slow part, extend Reply Assist; if something else is, build for that; if returns are not slow for S1, stop.
- **Methods:** 12 interviews (10 S1, 2 poor fit on purpose) [S-03] and six screen recordings of real return tickets at Oakline [S-04].
- **Recruiting:** screener from the ICP's targeting rules; the two poor fits were stores with 3 and 4 agents.

## Guide (45 minutes)
Context, then "Tell me about the last return that took longer than it should have," walked step by step with screen share where possible; cost and workarounds; their words for the problem. No pitching, no "would you use".

## Findings
| # | Finding | Strength | Count | Job |
|---|---|---|---|---|
| F-04 | Checking eligibility (window, condition, final sale) takes 55% of return handle time | [O] | 6 of 6 recordings | J1 |
| F-05 | Agents use three tools per return: helpdesk, store admin, and a returns app or spreadsheet | [O] | 6 of 6 recordings | J1 |
| F-06 | January is the worst returns month | [R] | 8 of 10 S1 leads | |
| F-07 | Writing the reply is the slowest part | [R] | 3 of 10 S1 leads | J2 |
| F-08 | Refunds over the store's limit wait for owner or finance approval, often overnight | [R] | 7 of 10 S1 stores | J3 |
| F-09 | Stores paying for Loopback Returns say it does not connect to their helpdesk | [R] | 4 of 4 Loopback stores | |

The two poor-fit stores handled returns themselves in the store admin and described them as "a few a week" [R]. That supports the segment boundary.

## The surprise
The team believed the reply was the slow part. The recordings showed the reply took 23% of the time, finding the order 22%, and the eligibility check 55% [O, F-04]. Asked what was slowest, 3 of 10 leads still said the reply, 5 the eligibility check and 2 approvals [R, F-07]. What people do and what they say differ here, and the recordings are the stronger evidence. F-07 stays in the ledger as evidence against.

## Synthesis
Coded with `feedback-synthesis` together with tickets, reviews and sales notes: eligibility checks are the top theme there too (F-12). Insight I-01: **the slow part of a return is the eligibility check, not the reply** (F-04, F-05, F-12; against F-07).

## Persona seeds updated
- Seasonal agent: add "checks the window in the store admin, then the final-sale list in a spreadsheet" (F-05)
- Support lead: add "approves over-limit refunds by email, often the next morning" (F-08)

## Readout
- **Decision informed:** build for the eligibility check, not for the reply (Q-02 → D-02).
- **Strength:** the core finding is observed in 6 of 6 recordings and repeated in feedback; the time share comes from one store's recordings [O, one store].
- **Still assumed:** that other S1 stores spend a similar share of time on the check. Next test: time the check in the pilot across 10 workspaces (M-01).
- **Next step:** competitive and product teardowns on who already does eligibility checks, and how well.
