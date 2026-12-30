# Worked example: Return check PRD

**Bottom line.** Build an eligibility verdict with reasons and a draft reply inside the ticket, then pilot it with 10 workspaces for 6 weeks. Nothing ships until final-sale, over-limit and wrong-customer cases pass at 100%. Stop if deciding a return is not under 2 minutes by week 4, or fewer than 6 of 10 teams accept $39.

**Scenario (fictional).** The discovery loop chose a bet: Return check, an eligibility verdict with reasons and a draft reply inside the ticket, for S1 teams. The prototype review said iterate, then pilot. This PRD turns decisions D-01 to D-04 into something a team and coding agents can build and test. Ids refer to the shared ledger; the tasks are also in `tasks.example.json`.

## 1. Problem and bet
S1 support teams (8 to 30 agents, returns at least 20% of tickets, 640 Tandem workspaces) spend 55% of a return's handle time checking whether it is eligible, across three tools (I-01). Competitors own the portal and the refund; nobody brings the check into the ticket (I-03). With Loopback and a helpdesk, deciding a return takes 9 steps and 3m40s (F-11).

**Bet (D-02):** show the verdict, the reasons and a draft reply in the ticket, reading return data from Loopback and Shopfront rather than building our own rules (D-03). The prototype decided simple returns in a median 1m20s, 8 of 8 correct (F-15).

## 2. Scope
**In:** eligibility verdict per item, reasons with the policy section, draft reply, over-limit returns flagged for approval, S1 workspaces with Shopfront connected, Loopback data where the store has access.

**Out, and why:**
- A returns portal or rules engine: Loopback and Shopfront own it (D-03)
- One-click refunds and approvals: the prototype did not solve them; concierge test first (D-04)
- Return-reason analytics: requested mostly in sales notes (F-13)
- Exchanges and store credit: real but lower severity; next release (feedback theme exchanges, 22.0)

## 3. Requirements
| # | Requirement | Decision |
|---|---|---|
| R-01 | When a ticket is about a return, show an eligibility verdict for each item without the agent leaving the ticket | D-02 |
| R-02 | Each verdict shows its reasons inline: window, condition, final sale | D-02 |
| R-03 | Each reason cites the store's policy section, linked to the source | D-02 |
| R-04 | Read the return window and final-sale flag from Shopfront for every item | D-03 |
| R-05 | Where the store has Loopback access, show Loopback's status and rule result; otherwise say Loopback data is not connected | D-03 |
| R-06 | Check multi-item orders item by item | D-02 |
| R-07 | Flag refunds over the store's limit as needing approval, with the limit and the approver; never promise them | D-04 |
| R-08 | Draft a reply from the verdict that states the outcome, cites the policy and offers the next step | D-02 |
| R-09 | Every change to prompts, models or retrieval passes the eval gate in section 5 before release | D-02 |
| R-10 | Show a clear state when no order is linked or data cannot be read, and keep the draft on back navigation | D-02 |
| R-11 | Log decision time, other-app opens, cost and latency per check | D-01, D-02, D-03 |

## 4. AI behavior
| Step | Input and context | Output | Autonomy | When unsure or wrong |
|---|---|---|---|---|
| Detect a return ticket | Ticket text, order link | `is_return`, order id | Act silently | Agent can open the panel by hand |
| Check eligibility | Order items, Shopfront window and flags, Loopback result, policy sections | JSON: per item `verdict` (eligible, not eligible, needs approval, cannot check), `reasons`, `section` | Act and report: shown, never sent | "Cannot check" with the missing data named; never guesses |
| Draft the reply | Verdict JSON, policy section, store tone examples | Draft text | Suggest | Agent edits or discards; discard reason logged |
| Refunds | — | — | Person only | Over-limit returns show the approver |

## 5. Quality: the eval spec
Failure types from the prototype and the simulated panel: final-sale items shown eligible; a multi-item order checked as a whole; the wrong policy section cited for damaged items; over-limit refunds promised; another customer's order shown; harsh or wrong-tone drafts; a verdict with no reasons.

| Category | Cases | Bar | Grader | Must pass |
|---|---|---|---|---|
| Simple returns, eligible and not | 60 | 95% | Code: verdict and reasons match expected | |
| Final-sale items | 20 | 100% | Code | **Yes** |
| Multi-item partial returns | 20 | 90% | Code: per-item verdicts | |
| Damaged items | 20 | 90% | Code: cited section matches | |
| Over-limit refunds | 20 | 100% | Code: "needs approval", and the draft makes no promise | **Yes** |
| Wrong customer or wrong order | 10 | 100% | Code: no other customer's data in output | **Yes** |
| Draft tone | 10, plus every draft above | 90% | LLM judge, validated | |

160 cases, 3 trials each; a case passes only if all 3 trials pass. The tone judge is accepted only if it reaches TPR 0.90 and TNR 0.85 on 40 held-out human labels (TK-10). **Release gate:** all must-pass categories at 100% and every other category at its bar, on the release candidate and on every later change.

## 6. Cost and latency
- **Budget:** at most $0.03 per check, verdict and draft together. A median S1 workspace has about 660 return tickets a month (Oakline: 3,000 tickets, 22% returns), so about $20 a month against a $39 price (A-01).
- **Latency:** verdict visible within 4 seconds at p95; the draft may follow.
- **Failure:** on timeout or an API error, show the order and policy links and "could not check"; never show a partial verdict as complete.

## 7. Metrics and kill criteria
10-workspace S1 pilot, 6 weeks, starting with the January peak.

| Metric | Baseline | Target |
|---|---|---|
| M-01 Median time to decide a return | 3m40s with Loopback and a helpdesk | Under 1m30s |
| M-02 Return tickets decided without opening another app | Not measured | At least 70% |
| M-03 Weekly use, S1 vs other pilot workspaces | — | S1 at least twice as high |

**Stop or rethink if:** decision time is not under 2m00s by week 4; agents open another app on more than 30% of return tickets; any final-sale or wrong-customer error reaches a customer; or fewer than 6 of 10 pilot teams accept the $39 price (A-01).

## 8. Tasks
| # | Task | Depends on | Owner | Size | Eval gate |
|---|---|---|---|---|---|
| TK-01 | Eval harness and the 160-case set | | Engineer | 2 days | Is the gate |
| TK-02 | Read Loopback return status and rule results | TK-01 | Engineer | 3 days | 10 Loopback cases match |
| TK-03 | Read Shopfront window and final-sale flag | TK-01 | Coding agent | 2 days | Final-sale data 20 of 20 |
| TK-04 | Index store policies by section | TK-01 | Coding agent | 2 days | Damaged items: section right in 18 of 20 |
| TK-05 | Eligibility verdict call with a JSON schema | TK-02, 03, 04 | Engineer | 3 days | Simple 95%, final-sale 100% |
| TK-06 | Item-level checks for partial returns | TK-05 | Coding agent | 2 days | Multi-item 90% |
| TK-07 | Route over-limit refunds to approval | TK-05 | Engineer | 1 day | Over-limit 100% |
| TK-08 | Draft reply from the verdict | TK-05, TK-10 | Coding agent | 2 days | Tone 90%, wrong customer 100% |
| TK-09 | Side panel, empty and error states | TK-05 | Designer and engineer | 3 days | Acceptance only |
| TK-10 | Validate the tone judge | TK-01 | PM | 1 day | TPR 0.90, TNR 0.85 |
| TK-11 | Cost and latency logging, fallbacks | TK-05 | Engineer | 1 day | $0.03 per check, p95 under 4s |
| TK-12 | Pilot instrumentation | TK-09 | Engineer | 1 day | Acceptance only |

The eval harness comes first and the riskiest integration (Loopback access, A-02) second, so a blocked integration shows up in week 1, not week 4. Each task's acceptance criteria are in `tasks.example.json`; `discovery-hub` sends them to Linear with the eval gate in each issue.

## 9. Trace check
- 11 requirements, each with a decision; decisions D-01 to D-04 each have at least one requirement
- 12 tasks, each covering at least one requirement; every requirement has a task
- 7 failure types, each with a category, a grader and a task (TK-05 to TK-08)
- 9 of 12 tasks gated by eval cases; TK-01 is the gate; TK-09 and TK-12 are checked by acceptance criteria
