# Worked example: reviewing the Return check prototype

**Bottom line.** Iterate, then pilot. Agents decided simple returns in a median 1m20s, all 8 correctly, against 3m40s with Loopback and a helpdesk. Fix multi-item and damaged-item returns first. Keep approvals out of release 1, because 4 of 8 agents got stuck there.

**Scenario (fictional).** Tandem built Return check, a side panel in the ticket that shows whether a return is eligible, why, and a draft reply, reading order data, the store's policy and Loopback or Shopfront return data. Before a pilot, the PM reviews it against the S1 jobs. Stage 6 of the discovery loop. Evidence labels: **[O]** observed, **[R]** reported, **[A]** assumed (including all simulated feedback).

## The bar
| Task (customer goal) | Job | Discovery problem it should solve | Today: workaround | Today: Loopback and helpdesk |
|---|---|---|---|---|
| "A customer wants to return a jacket. Can they?" | J1 | Eligibility check is slow (I-01) | 12 steps, 6m10s [O, S-04] | 9 steps, 3m40s [O, F-11] |
| "Reply to the customer with the outcome" | J2 | Reply must cite the right policy | Included above | Included above |
| "This refund is over the store's limit. Get it done." | J3 | Approvals wait overnight (F-08) | Email the owner | 6 steps, 2m10s, then waiting |

## Simulated panel
Four personas built from the ICP's persona seeds, each citing its ledger ids (P-03): senior agent (F-04, F-05), seasonal agent in their first January (F-06, F-05), support lead who approves exceptions (F-03, F-08), agent at a Loopback store (F-09). An owner-operator persona was dropped because S1 excludes stores under 8 agents (F-02). Each persona drove the prototype in a browser twice.

**On v1 the panel found 7 issues:** final-sale items shown as eligible (sev 3), the over-limit refund dead-ends (3), no exchange option (2), the back button loses the draft (2), blank panel when no order is linked (2), the verdict's reason hidden behind a click (1), the term "RMA" confusing new hires (1). Logged as F-14 [A].

**Fixed for v2:** final-sale handling, the back button, the empty state, the reason shown inline, plain wording. Exchanges and approvals were left out of scope.

**On v2 the panel found 4 issues:** the approval dead end, no exchange option, the verdict "Not eligible" reading as harsh when pasted to a customer, and no undo after marking a return eligible.

## Real sessions (v2)
Eight S1 agents, six at Oakline and two at another S1 store, one session each, no help given [S-10].

| Task | Completed | Median steps | Median time | Notes |
|---|---|---|---|---|
| J1 Decide eligibility | 8 of 8 | 4 | 1m20s | Correct verdict in all 8 [O, F-15] |
| J2 Reply | 8 of 8 | 2 | 0m40s | 3 agents softened "Not eligible" by hand |
| J3 Over-limit refund | 4 of 8 | 5 | 3m10s | The other 4 could not find a way to ask for approval [O, F-16] |

**Real issues found (6):**
| Issue | Severity | Kind |
|---|---|---|
| Over-limit refund dead-ends with no way to ask for approval | 3 | flow |
| Partial return of a multi-item order is checked as the whole order (3 of 8 sessions) [O, F-19] | 3 | domain |
| No exchange option on an eligible return | 2 | flow |
| Store credit not offered as an alternative to a refund | 2 | domain |
| Damaged-item returns cite the general policy section, not the damage section | 2 | domain |
| "Not eligible" reads as harsh when pasted to the customer | 1 | wording |

## Calibrating the panel
```text
$ python scripts/sim_calibration.py sim_issues.csv
Simulated issues 4   real issues 6
Real issues the panel caught: 3 of 6 (50%)
  severity 3: 1 of 2 (50%)
  severity 2: 1 of 3 (33%)
  severity 1: 1 of 1 (100%)
  domain: 0 of 3 (0%)
  flow: 2 of 2 (100%)
  wording: 1 of 1 (100%)
Panel issues that were false alarms: 1 of 4 (25%)
```

The panel caught every flow and wording problem and none of the domain problems. Partial returns, store credit and damaged items depend on how real stores set up their orders and policies, which the personas did not know. **Correction:** the three missed cases were added to the personas as findings with their ledger ids, and the next panel run will include a multi-item order, a store-credit policy and a damaged item. The panel's value so far: it removed five issues from v1 before any agent saw the prototype; it cannot yet be trusted on domain cases (A-04 stays open).

## Compared
| Task | Workaround | Loopback and helpdesk | Return check v2 |
|---|---|---|---|
| J1 + J2: decide and reply | 12 steps, 6m10s | 9 steps, 3m40s | **6 steps, 2m00s** |
| J3: over-limit refund | Email, then wait | 6 steps, then wait | Fails for 4 of 8 |

## Promise check
| Discovery problem | Result | Evidence |
|---|---|---|
| Eligibility check is slow (I-01) | **Solved for simple returns** | 8 of 8, median 1m20s [O, F-15] |
| Three tools per return (F-05) | **Solved for J1 and J2** | No agent opened another app on J1 [O] |
| Multi-item and damaged returns | **Not solved** | F-19, real sessions |
| Approvals wait (F-08) | **Not solved** | 4 of 8 dead-ended [O, F-16] |

Insight I-04: **Return check fixes the eligibility check for simple returns, but not approvals or multi-item returns.**

## Decision
**Iterate, then pilot.** Fix partial returns (sev 3) and damaged-item policy matching before the pilot; keep approvals out of release 1 and test them with a concierge (D-04). Write it up with `ai-prd`. Next test: 10-workspace pilot, decision time under 1m30s (M-01).
