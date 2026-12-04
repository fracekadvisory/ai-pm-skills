# POS Books (AI bookkeeping for independent restaurants): one-page strategy

Evidence labels: [O] observed in our data, [R] reported (by customers, or stated in the request), [A] assumed. No customer research or usage data came with the request, so most user claims below are [A] and the first job is to turn them into [O].

**Assumptions stated up front.** (1) "8,000 US independent restaurants" are mostly single-location, full- or quick-service, using our payments as well as our POS [R for the count, A for the mix]. (2) We hold card settlement, tips, fees, item-level sales and (for some) payroll and inventory data already [A, confirm with data team]. (3) Most of these owners pay a bookkeeper or accountant today, or do it themselves badly in QuickBooks or a spreadsheet [A]. (4) We do not file taxes and will not.

**Recommended positioning change.** Do not position as "replacing your accountant." Position as replacing the bookkeeping (the data entry and monthly close) and handing the CPA clean books. Accountants are also a referral channel and a trust signal; picking a fight with them costs both.

---

1. **The user and the job.**
   The owner or GM of an independent restaurant. The job: know whether the restaurant made money last month and why, mainly prime cost (food + beverage + labor as a share of sales), soon enough to act. Today: a bookkeeper closes the month 2 to 6 weeks late at roughly $300 to $800 per month [A, validate in interviews], or the owner does it on Sunday nights [A]. Cost of the delay: a food-cost drift of 2 to 3 points on $1.2M sales is $24K to $36K a year, found a month or more after it started [A, illustrative arithmetic]. The work itself is messy: bank lines like "SQ *JOES PRODUCE 0412", distributor invoices that mix food, paper and cleaning supplies, card deposits that arrive net of fees and tips across several days.

2. **Why AI, and why now.**
   Be precise about which parts need AI, because most of this product does not:
   - **Not AI: reconciling card deposits to sales.** We hold the POS batches, fees, tips and settlement records; matching them to bank deposits is deterministic. This is our biggest structural advantage and should be built as plain rules.
   - **Not AI: repeat vendors.** "Sysco to COGS-Food" is a lookup once learned. Rules and a vendor memory will cover most transaction volume [A, measure: share of lines matched by memory in month 2].
   - **AI: the long tail and the documents.** Unreadable bank descriptors, new vendors, splitting a distributor invoice into food / paper / chemicals line by line from a photo or PDF, spotting duplicates and miscoded owner draws, and a plain-language note on why prime cost moved. Models can now read invoices and classify ambiguous lines at a fraction of a cent per line, which makes per-line categorization of the tail practical without a person reading every one.
   If interviews show owners only want deposits reconciled and a sales export, that is a reporting feature, not an AI product; ship it as such and stop.

3. **What makes it ours.**
   - *Workflow position and domain data (strongest).* Half the P&L (sales, tips, card fees, comps, voids, and labor if they use our payroll/timeclock) is already in our system as structured data, so we can produce a sales-side P&L and a weekly prime cost without the owner doing anything. QuickBooks or an accountant has to import or re-key it. Metric: share of P&L dollars sourced from our own data with no manual entry (target over 60% [A]).
   - *Data that feeds back (cross-customer).* Every correction an owner or reviewer makes ("this vendor is produce, not supplies") is a labeled outcome. Per restaurant it updates that restaurant's vendor memory; across 8,000 restaurants it builds a shared vendor-to-category map for the distributors and local suppliers restaurants actually use. Mechanism: corrections write to the vendor memory immediately and into a weekly-refreshed shared map that is used as retrieval context and few-shot examples for the classifier. Metric: auto-categorization accuracy in a new customer's first month (cold-start accuracy), which should rise as the shared map grows; if it does not, this claim is dropped.
   - *Distribution.* 8,000 restaurants already logged into our back office, payments relationship in place, offer shown in-product [R for the base, A for conversion]. No new sales motion needed.
   - *Not a moat:* the categorization model, the prompts, or "AI bookkeeping" as a label.

4. **Stress tests.**
   - *Better model next year.* A better model categorizes better and reads invoices better. It still has no access to our settlement, tip and fee data, no place in the owner's daily workflow, and no accountability for a closed month. We benefit from it (lower human-review time, lower cost per line). Risk: categorization accuracy stops being a differentiator, so we should not market it as one; we market "books closed in 5 days, prime cost weekly."
   - *Incumbent copy.* Two incumbents matter. (a) **QuickBooks / Intuit** already ships AI categorization and bank reconciliation [A, check current state]. Owners stay with us because our books start from POS data QuickBooks has to import, and because we are restaurant-specific (prime cost, tip liability, 86'd items, distributor invoices). We should still export cleanly to QuickBooks, because many CPAs require it. (b) **The largest restaurant POS** shipping native bookkeeping is the real threat: same data advantage, more customers. We stay ahead only on execution speed, close quality and price; we are not structurally protected against them. This is why the plan below is built to show results within two quarters, not two years.

5. **The product bet.**
   *Building first (phase 1, single-location restaurants on our payments):* automatic deposit-to-sales reconciliation; vendor memory plus AI categorization of bank and card expense lines into a restaurant chart of accounts; invoice photo/email ingestion with line splitting; weekly prime cost; a monthly P&L that a person approves before it is marked closed; one-click export to QuickBooks/Xero and a CPA read-only login.
   *Phase 2:* multi-location roll-ups, accrual adjustments, budget vs actual.
   *Not building:* tax filing or tax advice, sales-tax remittance, payroll (beyond reading ours), bill pay, lending, or a general-ledger product for non-restaurant businesses.
   *Human checkpoint:* the monthly close. In the "Books + Close" tier, a bookkeeper on our team (or a partner CPA firm) reviews flagged items and approves the P&L. Low-confidence lines, anything over a dollar threshold (e.g. $1,000), owner draws, loan payments and possible duplicates always go to a person.

6. **Trade-offs.**
   - **Accuracy over autonomy.** A wrong category on a $40 produce run is cheap; a misclassified loan principal, owner draw or sales-tax liability changes taxes and can be expensive. The AI auto-posts only high-confidence, low-dollar, known-vendor lines; everything else is queued for review. Autonomy widens only when measured accuracy on a category clears the bar for two consecutive months.
   - **Cost over speed for invoices.** Invoice line splitting goes to the stronger, slower model in a nightly batch; bank-line categorization uses a small model in near real time.
   - **Speed of close over completeness of features.** "Closed in 5 business days" is the promise; we cut features before we slip it.

7. **How it makes money.** Pricing unit: per location per month, two tiers.
   - *Books* (software only, owner or their CPA reviews): **$99/location/month**.
   - *Books + Close* (our reviewer approves the monthly close): **$249/location/month**, priced under a typical restaurant bookkeeper [A].

   Cost model per location per month [A, all to be measured in pilot]:

   | | Typical (single location) | Heavy (high-volume, messy books) |
   |---|---|---|
   | Bank/card lines | 600 | 2,500 |
   | Lines sent to a model (after rules/memory) | 30% at $0.002 = $0.36 | 50% at $0.002 = $2.50 |
   | Invoices split by model | 60 at $0.03 = $1.80 | 300 at $0.03 = $9.00 |
   | Commentary, anomaly checks | $0.50 | $2.00 |
   | **Model cost** | **~$2.70** | **~$13.50** |
   | Bank-feed aggregator, infra, support | ~$15 | ~$25 |
   | Human review (Close tier only), at $45/hr loaded | 1.5 hr = $67 | 4 hr = $180 |

   Gross margin: *Books* typical ~82%, heavy ~61%. *Books + Close* typical ~66%, heavy ~12%. Model cost is not the margin risk; **human review time on messy books is.** Controls: price heavy or multi-entity books at a higher tier or with a per-line overage above 2,000 lines, and track review minutes per close as the core efficiency metric. As model prices fall, model cost (already ~1 to 5% of revenue) barely matters; margin improves mainly as review minutes fall through better auto-categorization.

8. **How we will know.**
   - *User outcome:* month closed within 5 business days of month end (vs. 2 to 6 weeks today [A]); owners check prime cost weekly (opened in at least 3 of 4 weeks).
   - *Business metric:* 8% of eligible restaurants (~640) on a paid tier 9 months after launch [A, target]; monthly logo churn under 2%; POS churn among Books customers lower than matched non-users.
   - *Eval bar:* on a held-out, accountant-labeled set of 5,000 restaurant transactions and 500 invoices: at least 95% correct category on auto-posted lines, 0 auto-posted errors on owner draws, loans or tax liabilities, invoice line-split accuracy at least 90% by dollar value; deposit reconciliation 99.5% matched automatically. No prompt or model change ships without passing it.
   - *Advantage metrics:* share of P&L dollars from our own data (target over 60%); cold-start categorization accuracy for new customers rising quarter over quarter; review minutes per close falling month over month.

9. **Risks and kill criteria** (pilot: 60 restaurants, January to April 2027; **decide by 2027-05-15**).
   - Review time per close still above 2 hours on median after 3 closes → the Close tier is a services business; drop it, sell *Books* only through partner CPAs.
   - Fewer than 25% of pilot restaurants willing to pay $99 or more after the free period → stop; ship deposit reconciliation and the sales-side P&L as a free retention feature instead.
   - Auto-posted accuracy below 95%, or any auto-posted error on a tax liability, loan or owner draw → pause auto-posting; every line goes to review until fixed.
   - Cold-start accuracy not improving between the first and last pilot cohort → drop the cross-customer data claim and compete on POS data and price only.
   - The largest restaurant POS launches native bookkeeping before our general launch → do not race on features; lean on price, CPA partnerships and close quality, and reassess whether to keep investing past phase 1.
   - Partner CPA firms refuse to accept our books (more than 1 in 3 decline in pilot) → fix exports and chart of accounts before any wider launch.
