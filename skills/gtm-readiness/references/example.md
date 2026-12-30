# Worked example: is Return check ready to launch?

**Bottom line.** Launch on February 17 for stores without Loopback, if three fixes land by February 10: pricing above 2,000 checks, a path for wrong verdicts, and the AI disclosure review. Stores on Loopback wait for the data agreement. A launch for everyone is not ready, with 5 blockers open.

**Scenario (fictional).** The Return check pilot met its targets. General availability for S1 workspaces is planned for February 17, 2027, three weeks out. The PM runs the readiness review from the hub. Ids refer to the shared ledger and the PRD.

## Point people
| Function | Point person | Owns |
|---|---|---|
| Product | PM | Scope, limits, eval gate, go/no-go |
| Sales | Sales lead | Pitch, objections, pricing questions |
| Customer success | CS lead | Training, Loopback setup, health signals |
| Support | Support lead | Help article, macros, wrong-verdict path |
| Marketing | PMM | Launch page, announcement, app store listing |
| Legal and ops | Ops lead | AI disclosure, data agreements, billing |

## Launch kit drafted from the hub
| Asset | Drafted from | Status |
|---|---|---|
| Positioning: "Know if a return is eligible without leaving the ticket" | ICP, I-01, competitive moves | Done |
| Pitch for S1 leads (January peak, three tools to one) | F-04, F-05, F-06 | Done |
| Objection sheet | Competitive teardown | Done |
| Help article: how Return check decides | PRD section 4 | Done |
| Macros: "could not check", "needs approval" | PRD R-07, R-10 | Done |
| Internal FAQ | Decisions D-01 to D-04 and what each rejected | Draft |
| AI disclosure text | Agent workflow design | Draft |
| Customer quote | — | Missing: no pilot store has approved one; not written |

**Objection sheet, top three**
- *"We already have Loopback."* Keep it. Return check reads it, so agents stop switching tabs. Needs Loopback's API access (see blockers).
- *"Can it approve refunds?"* Not yet. Over-limit refunds are flagged with the approver named; approvals are being tested (D-04).
- *"What if it's wrong?"* It shows its reasons and the policy section for every verdict, and never sends anything; the agent decides. Release passes 160 test cases, with final-sale and wrong-customer cases at 100%.

## Questions each function will be asked
| Function | Question | Answer from the hub |
|---|---|---|
| Sales | What does it cost for a store with 3,000 returns a month? | **Missing.** The $39 price covers 2,000 checks; nothing is set above that |
| Sales | Does it work with Helmline? | No. Tandem only |
| CS | How do we connect Loopback? | **Missing.** Depends on the data agreement (A-02) |
| CS | Which accounts should we push first? | S1 workspaces with Loopback or high January volume (D-01, F-06) |
| Support | A customer says the verdict was wrong. What now? | **Draft.** Escalation path exists for replies, not yet for verdicts |
| Marketing | Can we say it "automates returns"? | No. Competitive moves: we make the agent's decision faster; we do not own the return |
| Legal | Do customers know AI was involved? | **Draft.** Disclosure text written, not reviewed |

## Readiness
```text
$ python scripts/readiness.py readiness.example.json
Return check general availability  go/no-go 2027-02-17

Function           point person     items  done  draft  missing  ready  blockers open
Product            PM                   3     3      0        0   100%  0
Sales              Sales lead           4     2      1        1    62%  1
Customer success   CS lead              3     1      1        1    50%  1
Support            Support lead         3     2      1        0    83%  1
Marketing          PMM                  3     0      1        2    17%  0
Legal and ops      Ops lead             3     1      1        1    50%  2
Overall                                19                          61%

Blocking go/no-go
- [Sales] Pricing above 2,000 checks a month (missing, owner PM)
- [Customer success] Loopback connection guide (missing, owner CS lead)
- [Support] Escalation path for a wrong verdict (draft, owner Support lead)
- [Legal and ops] AI disclosure in the panel and help article (draft, owner Counsel)
- [Legal and ops] Loopback data access agreement (missing, owner BD lead)

Verdict: NOT READY
```

## Go/no-go call
Marketing is the least ready function, but none of its items block the launch. The blockers are pricing, the Loopback agreement and two drafts.
- **Fix by Feb 10:** overage pricing (PM; proposal: $0.02 a check above 2,000, from the cost model), the wrong-verdict escalation path (Support), AI disclosure review (Counsel).
- **Cut scope:** launch for stores without Loopback first. Loopback stores join when the agreement is signed, so the guide and the agreement stop blocking the date. CS gets a list of the Loopback stores to call when it lands.
- **Decision:** GO on February 17 for S1 workspaces without Loopback, if the three fixes are done by February 10. Recorded in the hub with the PM and the sales lead as deciders.
