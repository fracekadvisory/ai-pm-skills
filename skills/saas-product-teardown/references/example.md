# Worked example: a full map of Loopback Returns

**Bottom line.** Loopback takes an agent 9 steps across three tools (3m40s) to decide one return, because the answer never reaches the ticket. That is the opening. The catch is access: its helpdesk link and API come only with the $399 Pro plan.

**Scenario (fictional).** Four of the S1 stores Tandem interviewed pay for Loopback Returns, a fictional returns app. To see what agents actually go through, a browser agent walks Loopback the way a new S1 support lead would. Stage 4 of the discovery loop. Evidence labels: **[O]** observed on the walk, **[R]** from Loopback's docs or pricing page, **[A]** inferred.

## Access and scope
- **Access:** a 14-day Pro trial the PM started for this review, with a test store and made-up orders. The PM entered the sign-up details; the agent never created accounts or accepted terms.
- **Scope:** sign-up to first value, every menu, and the J1, J3 and J4 flows end to end. J2 (replying) is not something Loopback does.
- **Prompt:** P-02 in the ledger. The crawl log is `crawl_loopback.json`.

## Map output
```text
$ python scripts/teardown_map.py crawl_loopback.json
Loopback Returns  walked 2026-11-20 on 14-day Pro trial with a test store and made-up orders
Screens: 29   sections: 9   behind a higher plan: 12
Plan gates: Growth 6, Pro 6

Flow                                          job steps clicks fields    time
Sign-up to first value (first rule decides a TTFV     8     21     14  22m40s
Decide a return from a helpdesk ticket         J1     9     13      3   3m40s
Approve a refund over the store's limit        J3     6      7      1   2m10s
See why returns happen                         J4     3      5      1   1m15s
```

## Information architecture
| Section | Screens | Gated (plan) |
|---|---|---|
| Home | 1 | |
| Onboarding | Connect store, Import policy, First rule, Test return | |
| Returns | All returns, Return detail, Bulk actions, Approval queue | Bulk actions, Approval queue (Growth) |
| Exchanges | Exchange requests, Exchange settings | Exchange settings (Growth) |
| Rules | Rule list, Rule editor, Advanced conditions, Fraud checks | Advanced conditions (Growth), Fraud checks (Pro, not opened [A]) |
| Portal | Portal designer, Branding, Languages | Branding (Growth), Languages (Pro) |
| Analytics | Overview, Reason trends, Export | Overview (Growth), Reason trends and Export (Pro) |
| Integrations | Store platform, Shipping labels, Helpdesk, API keys | Helpdesk and API keys (Pro) |
| Settings | Policies, Team, Billing, Notifications | |

## Core flows
| Job | Flow | Steps | Clicks | Time | Friction |
|---|---|---|---|---|---|
| TTFV | Sign-up to a first rule deciding a test return | 8 | 21 | 22m40s | Policy must be pasted as text; the rule builder needs exact product tags, and final-sale items need their own tag |
| J1 | Decide a return that arrived as a helpdesk ticket | 9 | 13 | 3m40s | The rule's reason sits in a tooltip; the final-sale flag is not shown, so the agent opens the store admin |
| J3 | Approve a refund over the store's limit | 6 | 7 | 2m10s | The approver gets an email only, with no reminder or due time |
| J4 | See why returns happen | 3 | 5 | 1m15s | Pro plan only |

The J1 flow is the one that matters for S1 [O, F-11]: 9 steps across three tools, from copying the order number out of the ticket to writing the reply back in it.

## Feature inventory by plan
- **Starter:** portal, basic rules (up to 3 conditions), store and label integrations, return list and detail
- **Growth:** approvals, bulk actions, exchanges settings, branding, advanced rules, overview analytics
- **Pro ($399 a month [R, pricing page]):** helpdesk integration, API, reason trends, export, languages, fraud checks
- **Listed but not working as described:** the helpdesk integration posts a read-only note to the ticket; it does not show the rule result or let the agent act [O, F-10]

## Inferred data model [A]
Order → Return (one per request, with items) → Rule result (eligible, reason) → Refund or Exchange → Approval (when over the limit). Items carry tags that the rules read; final-sale status is a tag, not a field.

## Gaps and openings
| Gap | Job | Opening for Tandem |
|---|---|---|
| The decision happens outside the ticket | J1 | Show the verdict and reason in the ticket |
| Final-sale status needs the store admin | J1 | Read Shopfront's final-sale flag directly (F-18) |
| Helpdesk link only on Pro, read-only | J1 | Most S1 stores are not on Pro; reading via API needs their Pro or a partnership (A-02) |
| Approvals by email, no reminders | J3 | Later: approval inside the ticket (D-04 leaves it out of release 1) |

## Switching story
A store keeps Loopback for its portal, rules and refunds. Tandem asks for read access to return status and rule results. The hard part is plan access to Loopback's API, not migration.

## Corrections logged
- The agent listed a bulk-approve feature from a menu label; it was an upsell page. Removed (P-02).
- Fraud checks were never opened and are marked not seen.
