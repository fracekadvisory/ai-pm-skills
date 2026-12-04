# AI Bookkeeping for Our Restaurants: Strategy

## Assumptions

- We process card payments for most of the 8,000 restaurants, not just take orders. If we don't, the advantage below gets much weaker (see "What our advantage depends on").
- Most customers are single-location independents with $500K to $3M in annual revenue, keeping cash-basis books in QuickBooks or with an outside bookkeeper.
- What they pay for bookkeeping today: roughly $300 to $800 a month to a bookkeeper, or the owner's own evenings. This is an estimate, and the pilot needs to check it.
- We have no accounting product, no bookkeeping staff and no accounting licenses today.

## Recommendation

Build it, but change the framing. **Don't compete with accountants. Replace the monthly bookkeeping work and hand the accountant clean books.** The CPA files the restaurant's taxes and strongly influences which software the owner trusts. If we treat CPAs as the enemy, every CPA becomes a reason to say no. If we save them cleanup time, they recommend us.

Our pitch is not "AI that categorizes transactions." QuickBooks, Xero and many startups already sell that. Our pitch is: **"Your books close themselves because we already know your sales to the penny. You see prime cost every week, not a P&L six weeks late."**

## Why this is worth building

1. **Restaurants have a real, recurring problem.** Margins are thin (often single digits), food and labor costs move every week, and most independents see their P&L weeks after the month ends, if at all. A late P&L can't change any decision.
2. **Our revenue data is the hard part of restaurant books.** Restaurant reconciliation is mostly revenue-side mess: deposits batched across days, card fees netted out, tips owed to staff, comps, refunds, third-party delivery payouts, cash. Generic tools have to guess how a bank deposit breaks down. We already know it, from the transaction itself.
3. **The value goes beyond the new product's revenue.** Clean books inside our platform make the POS harder to leave, and they open later options such as working-capital lending underwritten on real P&Ls. Those options are not part of the case below. They are extra upside.

## Why AI is the right tool, and where it isn't

| Job | Right tool | Why |
|---|---|---|
| Splitting deposits into sales, tips, fees, refunds | **Deterministic matching on our own data** | We have the exact numbers. Using a model here only adds errors. |
| Categorizing expense transactions (bank and card descriptors such as "SYSCO 4421", "SQ *JOES PRODUCE") | **Rules + a shared vendor dictionary + an LLM for the long tail** | Descriptors are messy, inconsistent text. LLMs handle new descriptors well. Rules and memory handle the 70–80% that repeat. |
| Reading vendor invoices to split food, beverage, paper and supplies | **LLM / document extraction** | Unstructured documents, and a single Sysco invoice can span several cost categories. |
| Spotting anomalies and explaining the month ("food cost up 3 pts: dairy invoices +22%") | **LLM over structured numbers** | The value is the narrative. The numbers come from the ledger, not the model. |
| Final sign-off on the books | **Human reviewer** | The books feed tax returns, sales tax and loan applications. A wrong category costs money and trust. |

Rule: **the model proposes, the ledger records, a person signs off on the close.** The model never invents a number.

## What advantage survives better models and well-funded copycats

Be honest: **the categorization model is not a moat.** Better base models make categorization a commodity, and QuickBooks will get better at it every year. Our defensible assets are:

1. **First-party revenue and payment data.** Revenue-side reconciliation is exact for us and inferred for anyone else. A competitor that integrates with our POS gets a summary feed with delays. We get every transaction.
2. **A vendor and category dictionary for restaurants, built across 8,000 locations.** Once one restaurant's reviewer maps "SYSCO PITTSBURGH" line items to Food COGS, every other restaurant gets that mapping. This compounds with the size of our customer base, and generic SMB tools can't build the restaurant version.
3. **Our position in the daily workflow.** The owner already opens our product every day. Weekly prime cost can sit next to sales and labor. A standalone tool has to win a new login.
4. **Switching cost from history.** Once a restaurant has 12+ months of books in our system, moving them is painful. This only holds if the books are good. Bad books cause churn, and the restaurant takes the POS with it.

**What copycats can do:** Toast and Square have the same data advantage and bigger customer bases. If they ship this well, our edge comes down to our existing customer relationships and how well we execute. That is why speed and accuracy matter more than features: we need to be the trusted books for our own base before a bigger POS player offers a bundle to switch.

## How it makes money after model and human costs

Illustrative unit economics per restaurant per month. All figures are assumptions to test in the pilot.

| Line | Estimate | Notes |
|---|---|---|
| Price | $199 | Positioned at about half the cost of a part-time bookkeeper. Test $149–$299. |
| Model costs (categorization, invoice extraction, month narrative) | $3–$10 | Most transactions are handled by rules and vendor memory. The LLM only sees new descriptors and documents. |
| Bank-feed aggregator fees | $1–$3 | Per connected account. |
| Human review at month-end close | $25–$60 | **This is the real cost line.** 45–90 minutes at a $30–40 loaded hourly rate in the first year. |
| Support | $10–$20 | Onboarding questions, "why is this in COGS?" |
| **Gross margin** | **~45–80%** | The spread is set almost entirely by review minutes, not tokens. |

**Most important metric: human review minutes per restaurant per month.** The business works if that falls below about 30 minutes by month 12. Model spend is a rounding error by comparison. Optimizing tokens before review minutes would be wrong.

**Revenue size:** a 15% attach rate in year one (1,200 restaurants) at $199 is about $2.9M ARR. A 40% attach rate (3,200) is about $7.6M ARR. That is a decent business, not a transformational one by itself. **The case gets much stronger if it measurably cuts POS churn.** Track churn for bookkeeping customers against matched non-customers from day one. That number may justify the investment more than the subscription revenue does.

## Scope for version 1

**In:** single-location restaurants that use our payments and connect their bank and card accounts. Cash-basis books with a restaurant chart of accounts. Automatic daily revenue entries from POS data. Expense categorization with owner confirmation of low-confidence items. Weekly prime cost. A monthly P&L reviewed by a person. A clean export and accountant access for the CPA.

**Out (for now):** payroll processing, tax filing, sales-tax remittance, inventory and accrual accounting, multi-entity groups, and restaurants that don't use our payments.

## Rollout

1. **Shadow mode (8 weeks):** run the engine on 12 months of history for about 50 restaurants whose books were already closed by their own CPAs. Compare our results to theirs. Measure dollar-weighted categorization accuracy and how many revenue deposits we reconcile exactly.
2. **Paid pilot (about 200 restaurants, 1 quarter):** a person reviews every close. Measure review minutes, owner-confirmation rate, CPA adjustments at year-end and retention.
3. **General availability:** only when the go criteria below are met. Recruit 10–20 restaurant-focused CPA firms as a referral channel before launch.

## Go / stop criteria

**Go to general availability when:**
- ≥99% of revenue deposits reconcile automatically to POS data
- ≥95% dollar-weighted expense categorization accuracy before human review
- Review time is ≤60 minutes per close and falling
- ≥10% of restaurants offered the pilot pay for it, and ≥85% are still paying at 90 days

**Stop or rethink if:**
- Review time is still above 60 minutes per close after two quarters. The product would then be a bookkeeping services firm with software margins it can't reach. In that case, partner with an outsourced bookkeeping firm instead of building review capacity in-house.
- Participating CPAs make material corrections in more than 1 in 10 closes
- A meaningful error (wrong tax figure, missed tips liability) reaches a customer's filing in the pilot and the root cause is in the design, not a one-off bug
- Bookkeeping customers show no churn reduction after 12 months and attach stays below 10%

## What our advantage depends on

- **Payments share.** For restaurants that use our POS but process payments elsewhere, we lose exact revenue reconciliation. Check what share of the 8,000 this applies to before committing.
- **Liability and trust.** Wrong books have real consequences. We need clear terms on who is responsible for what, error-correction commitments, and an audit trail for every automated entry (which rule or model made it, at what confidence, who approved it).
- **Organizational fit.** We are a POS company, and this is partly a services business. Decide early whether the review layer is in-house staff, a partner firm, or a hybrid. That choice sets the margin.
