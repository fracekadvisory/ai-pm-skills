# Worked example: 120 pieces of returns feedback

**Bottom line.** Fix eligibility checks first. They are the most common theme (33 of 120 items) and score highest. Approval waits hurt most per case, so test those next. Hold off on wrong-policy replies: 8 of the 14 come from one workspace.

**Scenario (fictional).** To size the returns problem beyond the interviews, the PM codes 120 items across four channels and scores the themes. Stage 5 of the discovery loop. Evidence labels: **[O]** observed, **[R]** reported, **[A]** assumed.

## Inputs
| Channel | Items | Source | Bias to remember |
|---|---|---|---|
| Support tickets about returns | 60 | 40 S1 workspaces, Sept to Nov [S-05] | Over-represents what breaks |
| Interview excerpts | 30 | 12 interviews [S-03] | What people say, not what they do |
| Public reviews of Loopback and Helmline | 20 | [S-06] | Extremes |
| Sales call notes | 10 | [S-11] | Missing features, prospects not users |

## Codebook
| Theme | Definition | Include | Exclude |
|---|---|---|---|
| eligibility-check | Working out whether a return is allowed | Window, condition, final sale, "is this returnable" | Refund timing |
| tool-switching | Moving between apps to handle one return | Copying order numbers, tabs | Integrations requested by name only |
| approval-wait | Refunds waiting on someone's sign-off | Owner, finance, limits | Customer waiting on shipping |
| wrong-policy-reply | Replies that cite the wrong policy | Wrong window, wrong section | Tone |
| exchanges | Wanting an exchange or credit instead of a refund | | |
| return-reasons | Wanting to know why items come back | | |
| returns-app-price | Cost of a returns app | | |
| portal-branding | The look of a returns portal | | |

Severity: 3 blocks the job or costs money, 2 slows it, 1 annoys. A coding agent coded all 120 items; the PM recoded 30 at random and agreed on 27 (90%). The three disagreements were all tool-switching vs eligibility-check; the include rule for tool-switching was tightened.

## Scores
```text
$ python scripts/theme_scores.py feedback_coded.csv
Items: 120   by channel: interview 30  reviews 20  sales 10  tickets 60

Theme                  items   sev  score       S1   other  unknown   channels
eligibility-check         33   2.5   81.0       29       1       3   tickets 22, interview 8, reviews 3
tool-switching            27   2.1   57.0       19       4       4   tickets 12, interview 9, reviews 4, sales 2
approval-wait             16   2.8   45.0       15       1       0   tickets 10, interview 6
wrong-policy-reply        14   2.5   35.0       14       0       0   tickets 14
exchanges                 12   1.8   22.0       11       1       0   tickets 8, interview 4
returns-app-price          8   1.6   13.0        1       1       6   reviews 6, sales 2
return-reasons             9   1.3   12.0        4       5       0   sales 6, interview 3
portal-branding            7   1.0    7.0        0       0       7   reviews 7

Concentration flags
- wrong-policy-reply: 14 of 14 items (100%) from tickets, which is 50% of all items
- wrong-policy-reply: 8 of 14 items (57%) from one account (W-17)
- returns-app-price: 6 of 8 items (75%) from reviews, which is 17% of all items
- return-reasons: 6 of 9 items (66%) from sales, which is 8% of all items
- portal-branding: 7 of 7 items (100%) from reviews, which is 17% of all items
```

## What it means
- **eligibility-check leads in every channel that has users in it** (tickets, interviews and reviews) and almost all of it is S1. It confirms discovery's main finding rather than adding a new one (F-12, I-01).
- **approval-wait has the highest severity (2.8).** Fewer items, but these cost money and customers. It matches F-08.
- **wrong-policy-reply is real but concentrated:** 8 of 14 items come from one workspace, W-17, which changed its policy in October. Fix that workspace's help center before treating it as a product theme.
- **return-reasons comes mostly from sales notes** and mostly from prospects outside S1 (F-13). It does not belong in the first release.
- **portal-branding and returns-app-price come only from reviews** of other products. They describe Loopback's market, not Tandem's users.

## Quotes
- eligibility-check: "Half my morning is checking whether the thing is still inside 30 days and not on the final-sale list." [R, FB-031, interview]
- approval-wait: "Anything over $150 waits for Dana. If she's off, the customer waits till Monday." [R, FB-041, interview]
- tool-switching: "Copy the order number, open the returns app, search, check, back to the ticket." [R, FB-012, ticket]

## Linked to jobs and the ledger
| Theme | Job | Ledger |
|---|---|---|
| eligibility-check | J1 | F-12 → I-01 → D-02 |
| tool-switching | J1 | supports F-05 |
| approval-wait | J3 | supports F-08 → I-04 → D-04 |
| return-reasons | J4 | F-13 → rejected in D-02 |
