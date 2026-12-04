# AI Bookkeeping for restaurants on our POS: one-page strategy

Evidence labels: **[O]** observed in our data, **[R]** reported by customers, **[A]** assumed (to be tested). The brief gave the platform size and the intended scope; everything else marked [A] is my assumption and is listed so it can be checked before the pilot.

**Assumptions I am making.** We already process card payments and see item-level sales, tips, comps, refunds, payouts and (for some customers) payroll and third-party delivery orders [A, confirm per module]. A typical customer is one location, $1M to $2M yearly revenue, 300 to 800 non-POS bank and card transactions a month [A]. Most use an outside bookkeeper, a CPA once a year, or a shoebox [A].

---

**1. The user and the job.**
The user is the owner or general manager of an independent restaurant; the secondary user is their bookkeeper or CPA. The job: know each month whether the restaurant made money and where it leaked (food cost, labor, delivery commissions, card fees), and hand clean books to the accountant at tax time. Today owners either pay a bookkeeper (assumed $300 to $800 a month) and get a P&L 3 to 6 weeks after month end, or do it themselves late at night, or do not do it and learn their margin at tax time [A, validate in 20 owner interviews]. The hardest part is not categorizing the Sysco invoice; it is reconciling deposits: a card batch arrives net of fees, a delivery-app payout arrives net of commissions, promotions and refunds across many orders, and cash tips leave the drawer. Those mismatches are where bookkeepers spend time and where owners lose visibility [A, measure in bookkeeper time studies].

**2. Why AI, and why now.**
Be honest about the split: most of this product is not AI.
- *Rules and matching do most of it.* Our own POS deposits can be matched to bank lines exactly, because we know the batch, the fees and the payout date. That is deterministic code, and it should be.
- *AI earns its place on the long tail:* messy bank descriptors ("POS DEBIT 4471 RDK PROVISIONS"), splitting a mixed supplier invoice between food, beverage and supplies, matching third-party delivery payouts to orders when the platform's report format changes, and writing the plain-language "why your food cost went up 3 points" note on the P&L. Models now handle these reliably enough to propose an answer with a confidence score, at a cost of fractions of a cent per transaction.
- *Why now:* generic tools already auto-categorize, so "AI categorization" is table stakes, not the reason. The reason now is that customers expect it inside the systems they already use, and we are the system that already holds half of the ledger.

**3. What makes it ours.**
- *Data we hold that the competitor does not (domain asset).* QuickBooks sees a net deposit of $4,812.37. We see the 312 checks behind it, the card fees, the tips owed to staff, the comps and the refunds. Revenue, COGS-relevant sales mix, tips liability and fee expense can be booked at gross with no guesswork. Mechanism: the sales side of the P&L is generated, not inferred. Metric: share of revenue-side dollars booked with no human touch (target 99%+).
- *Data that feeds back.* Every owner or bookkeeper correction (recategorized, split, merged) is a labeled outcome. Corrections update a per-restaurant vendor memory immediately and, once the same vendor-to-category mapping is confirmed across enough restaurants, a shared restaurant vendor map ("RDK Provisions" = food COGS). Across 8,000 restaurants that map covers the regional suppliers that generic tools see rarely. Metric: correction rate per restaurant should fall month over month for the first 3 closes, and the share of transactions resolved by the shared map should rise as enrollment grows. If neither moves in the pilot, we drop this claim.
- *Workflow position.* The owner already opens our back office daily for sales and labor. The P&L sits next to those reports, and the monthly close is a task in the product they already use. Bank connection, permissions and an audit trail of every change are built once.
- *Distribution.* 8,000 restaurants reachable in-product with no sales cycle [O, the base is stated in the brief; attach rate is unknown].
- *Not a moat:* the model, the categorization prompt, or "AI bookkeeping" as a label.

**4. Stress tests.**
- *Better model next year.* A better model categorizes bank lines as well as we do, out of the box. Users still need what the model cannot see: our POS detail behind each deposit, the bank feed connection, the reconciliation logic, the audit trail and a P&L their accountant accepts. We benefit from better models (fewer exceptions, lower review cost). We should therefore spend little on prompt tuning and a lot on data plumbing, reconciliation and accountant-facing output.
- *Incumbent copy.* Two incumbents matter.
  - *QuickBooks/Intuit ships deeper AI bookkeeping.* Likely, and they have the accountant channel. They still see only net deposits unless we hand them the detail. Our edge is gross sales, fees and tips booked correctly with zero setup. Risk: if a restaurant's accountant insists on QuickBooks, we lose unless we sync to it. So we sync our journal entries into QuickBooks and Xero rather than forcing a choice.
  - *A competing POS ships the same thing.* This is the real threat [A: assume at least one large restaurant POS will within 12 to 18 months]. Then bookkeeping is no longer a reason to pick us; it becomes a reason not to leave. Conclusion: the strategic value of this product is retention and revenue per location for the POS, not a standalone bookkeeping business. The plan should be judged on that.

**5. The product bet.**
- *Building first (phase 1, single-location customers using our payments):* bank and card feed connection; automatic booking of all POS-originated revenue, fees, tips and payouts; AI categorization of other transactions with a review queue for low-confidence items; a monthly close checklist; a restaurant-shaped P&L (food cost %, labor %, prime cost) with a short written explanation of the biggest changes; an accountant seat with read access, comments and export or sync to QuickBooks and Xero.
- *Phase 2:* delivery-platform payout reconciliation, supplier invoice capture with line splitting, multi-location consolidation.
- *Phase 3, only if phase 1 retention holds:* an optional "reviewed close" tier where a partner bookkeeping firm signs off each month.
- *Not building:* tax filing, payroll tax remittance, sales-tax filing, audits, accrual-basis adjustments beyond what a restaurant needs, or anything that presents our books as CPA-certified. Accountants are a channel and a reviewer, not the enemy: we want the CPAs our customers already use to log in, not to be replaced.

**6. Trade-offs worth paying for.**
- *Accuracy over autonomy.* A wrong category is cheap to fix in month; a wrong P&L that feeds a tax return or a loan application is expensive and erodes trust in the POS. So: low-confidence items always go to a human queue; the month only closes when the owner or bookkeeper approves it; nothing posts to the external ledger without that approval; every automated entry is reversible and logged.
- *Cost over speed for the close, speed over cost for daily views.* Daily categorization runs on a small model; the month-end anomaly review and P&L explanation can use a larger, slower model because they run once a month.
- *Narrow over broad.* We favor doing restaurant books very well over supporting every entity type, because the restaurant-specific chart of accounts is what makes our P&L better than a generic one.

**7. How it makes money.**
- *Unit:* per location per month, with a transaction allowance. Proposed $149 per location per month including 1,000 non-POS transactions, $0.10 per transaction above that; the reviewed-close tier priced separately [A, test $99 / $149 / $199 in the pilot]. POS-originated entries are unlimited because they cost us almost nothing.
- *Cost model [A, all inputs to be replaced with pilot measurements]:*

| Cost per location per month | Typical (500 txns) | Heavy (2,500 txns) |
|---|---|---|
| Model calls (about 35% of txns need the model, ~$0.003 each; month-end review ~$0.50) | ~$1 | ~$3 |
| Bank/card feed aggregator | ~$4 | ~$12 (more accounts) |
| Exception handling by our support/ops staff (15 min vs 90 min at $40/hr loaded) | ~$10 | ~$60 |
| Support, storage, sync | ~$8 | ~$15 |
| **Total cost** | **~$23** | **~$90** |
| Revenue | $149 | $149 + $150 overage = $299 |
| **Gross margin** | **~85%** | **~70%** |

- *What this shows:* model cost is not the risk; human exception handling is. If exception time at the heavy end runs 3 hours instead of 90 minutes, heavy margin falls to about 50%, which is still positive but tells us to fix the exception queue before scaling. As model prices fall, the model line shrinks from small to negligible; the margin moves mainly with exception rate.
- *Strategic revenue:* the bigger effect may be lower POS churn. If AI Bookkeeping customers churn even 2 points a year less than matched non-users, that is worth more than the subscription. Measure it as a retention cohort, not as an assumption.

**8. How we will know.**
- *User outcome:* P&L available within 5 business days of month end (versus the assumed 3 to 6 weeks today); owner spends under 30 minutes a month on the close.
- *Business metric:* 10% of eligible locations paying within 9 months of general availability; 12-month logo churn of attached POS customers measurably lower than a matched control.
- *Eval bar (before each model or rule change ships):* categorization at least 97% correct by dollar value on a held-out set of accountant-reviewed months; 100% of bank accounts either reconciled or explicitly flagged (no silent plugs to a suspense account); pilot P&Ls within 1% of revenue of the same month prepared by the customer's existing bookkeeper or CPA.
- *Advantage metrics:* share of revenue-side dollars booked with no touch (target 99%+); correction rate per restaurant falling over the first 3 closes; share of transactions resolved by the shared vendor map; share of pilot customers whose accountant actively uses the accountant seat.

**9. Risks and kill criteria** (pilot: 50 single-location restaurants with paired accountants, January to April 2027; decide by **31 May 2027**).
- P&Ls differ from the accountant-prepared version by more than 1% of revenue in more than 20% of pilot months → stop the launch; fix reconciliation before adding features.
- Median owner close time above 60 minutes after the third close → the product is not saving work; rethink scope before general availability.
- Exception-handling time per location above 2 hours a month at month 3 → margin does not hold; pause expansion and invest in the review queue.
- Correction rate not falling in at least 30 of 50 restaurants → drop the data-advantage claim; compete on POS integration and price only.
- Fewer than 40% of pilot restaurants willing to pay the test price at the end of the pilot → reposition as a free retention feature bundled into a higher POS tier, or stop.
- Any incident where our books caused a customer filing error, a lender rejection or a tips-liability error → pause new enrollments until root cause is fixed; review liability terms with counsel before general availability.
- Signal from the accountant channel: if more than a quarter of paired accountants tell their clients not to use it, partner terms and the accountant seat get rebuilt before launch.
