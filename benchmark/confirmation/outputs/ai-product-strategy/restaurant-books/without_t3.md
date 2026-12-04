# AI Bookkeeping for Independent Restaurants: Product Strategy

## Assumptions (stated, not verified)

- We have 8,000 active US independent restaurant locations on our POS. Most have one to three locations.
- The POS has clean, itemized data for sales, tax collected, tips, discounts, comps, refunds, card processing fees and payouts. Some customers also use our time clock or payroll. Those without them hold labor data somewhere else.
- Today most of these owners pay an outside bookkeeper ($300–$800/month), use QuickBooks Online (QBO) on their own and fall behind, or have nothing until tax season.
- We can connect bank and card feeds through an aggregator (Plaid, MX or similar), at an estimated $0.50–$2 per connected account per month.
- No accuracy data exists yet. Every accuracy target below is a goal to test, not a measured result.

## 1. The bet in one sentence

Independent restaurants run on 3–8% margins and find out whether last month made money three to six weeks after it ends. We already hold the most complex half of their books, the sales side, so we can give them a closed, reviewable P&L within days of month-end and a weekly prime-cost number (food cost plus labor cost). That should cost less than a bookkeeper and take less effort than QBO.

## 2. Why this is worth building

- **The pain is real and paid for.** Owners already spend money on bookkeeping or pay for not doing it: missed food-cost drift, surprise tax bills, and no figures for a lender or landlord. The job they want done is "tell me whether I'm making money and where it's leaking," not "categorize my transactions."
- **We start with an advantage no generic tool has.** QBO and accountants rebuild revenue from deposits. For us, daily sales journal entries (gross sales by category, tax payable, tips payable, fees, payouts) are deterministic and already correct. For a typical restaurant that is half or more of the reconciliation work.
- **Strategic value beyond revenue.** Once a restaurant's books run through our platform, the cost of switching POS goes up a lot. I expect the retention effect on the core POS to be worth more than the bookkeeping subscription itself (see section 5).

## 3. Why AI, and where not to use it

Use AI only where the input is ambiguous. Use deterministic logic everywhere else.

| Job | Approach | Why |
|---|---|---|
| Sales, tax, tips, fees and payout entries | Deterministic rules from POS data | It is exact data. A model can only add errors. |
| Matching POS payouts to bank deposits | Deterministic matching (amount, date window, processor) | It is a solved problem, and auditors expect it to be repeatable. |
| Categorizing bank and card expense transactions | AI with confidence scores, plus learned rules per merchant | Merchant strings are messy ("SQ *JOES PRODUCE 4421"). This is where models help. |
| Reading vendor invoices (Sysco, US Foods, local produce, liquor) | AI document extraction, split into COGS categories (food, beverage, paper) | Line-item splits drive food cost %. This is the highest-value AI use. |
| Month-end P&L and accruals | Deterministic report, plus AI-written variance notes ("food cost up 2.1 pts, driven by protein invoices") | Owners read the explanation. The numbers must not come from a model. |
| Exceptions and questions to the owner | AI drafts the question ("Was this $1,240 Home Depot charge a repair or equipment?") | Turns a bookkeeper's chase email into one tap. |

**Autonomy rule:** a transaction is posted automatically only above a confidence threshold. That threshold is set per category from evaluation data, not chosen in advance. Everything below it goes to a review queue. Nothing reaches a closed month without either passing the threshold or being reviewed by a person.

## 4. Positioning: do not try to replace the accountant

The brief says "compete with accountants and QuickBooks." I'd narrow that.

- **Compete with bookkeeping labor**, meaning the monthly categorize, reconcile and close work. That is what AI plus our data does cheaply.
- **Partner with CPAs** for tax returns, sales-tax filings, advice and sign-off. Restaurant owners trust their CPA, and the CPA can block adoption. Give CPAs a free accountant seat, a clean export, and a review queue they can approve. They become a channel instead of a veto.
- **Sync with QBO and Xero first; do not build a general ledger on day one.** Many CPAs will refuse to work outside QBO. Phase 1 posts clean, categorized entries into the customer's QBO or Xero file. We decide whether to build our own ledger only if usage data shows customers without an accountant want one.

## 5. What advantage survives better models and well-funded copycats

Better base models will make generic transaction categorization a commodity within 12–24 months. Intuit, Toast and Square can all ship that. So categorization quality is **not** the moat. These are the advantages that hold:

1. **Owning the sales side of the books.** Copycats outside the POS have to rebuild revenue from deposits and integrations. Toast and Square can match this for their own merchants, but not for ours.
2. **A restaurant-specific vendor and item map across 8,000 locations.** Each reviewed invoice line teaches us that a given Sysco item code is protein and goes to food COGS. A generic tool sees each restaurant on its own. We see the same vendors repeated across thousands of kitchens. This only compounds if we store reviewed labels as structured data from day one.
3. **Benchmarks no one else can produce.** Once several hundred restaurants close books through us, we can show "your food cost is 34%; similar pizza restaurants in your metro run 29–31%." Accountants and QBO cannot offer that.
4. **Distribution and billing we already have.** It's an upsell in an admin panel the owner already opens, billed on an existing invoice. Customer acquisition cost (CAC) is close to zero compared with a standalone startup.
5. **History.** After 12 months of closed books on our platform, moving to a new POS also means migrating the books. That raises retention for both products.

What is **not** defensible: the categorization model, the P&L template, the chat interface.

## 6. How it makes money after model costs

**Pricing assumption:** $199/month for Books (automated close, review queue, monthly P&L, weekly prime cost) and $349/month for Books + Review (a human bookkeeper reviews exceptions and signs off on the close). Both are well under a typical outside bookkeeper.

**Per-location monthly cost model (estimates to replace with pilot data):**

| Cost line | Low | High | Notes |
|---|---|---|---|
| Model calls for categorization (~800–2,000 bank/card lines) | $1 | $6 | Small model first, larger model only for low-confidence items |
| Invoice extraction (~60–200 pages) | $3 | $15 | The largest AI cost. Batch it and cache per vendor template. |
| Bank/card feed aggregator (2–4 accounts) | $2 | $8 | Contract-dependent |
| Human exception review (Books tier) | $10 | $60 | 15–90 min/month of in-house reviewer time at about $40/hr loaded |
| Human close review (Review tier, added) | $40 | $90 | 1–2 hours/month |
| Support and infrastructure | $5 | $15 | |
| **Total, Books tier** | **~$21** | **~$104** | Gross margin about 48–89% |
| **Total, Review tier** | **~$61** | **~$194** | Gross margin about 44–83% |

The main lever is **human minutes per location per month**, not model spend. If review time stays above about 90 minutes, this becomes a bookkeeping services business with software margins on paper and services margins in practice. That number goes on the weekly dashboard.

**Sizing, honestly:** a 10% attach rate in year one is 800 locations, roughly $1.9–2.5M ARR, depending on how many take the Review tier (0–40%). That is useful but not transformative on its own. The bigger case is retention. If Books customers churn from the POS at half the rate of non-Books customers, the protected POS revenue may be larger than the Books revenue. Measure that directly by comparing cohorts, keeping in mind that more engaged owners self-select into Books.

## 7. Sequencing

1. **Months 0–3, a free wedge:** automated daily sales journal entries pushed to the customer's QBO or Xero, plus a weekly prime-cost email. It is deterministic, carries little risk, and is useful immediately. It also tells us who uses QBO, who has an accountant, and who will connect bank feeds.
2. **Months 3–6, paid pilot with 50–100 design partners:** bank-feed categorization and invoice extraction with a review queue, staffed in-house. Build the labeled evaluation set from their reviewed transactions.
3. **Months 6–12, general availability:** both tiers, the CPA portal, monthly P&L with variance notes. Benchmarks launch once about 300 restaurants in a segment have closed books.
4. **Later, only if data supports it:** our own ledger, sales-tax filing, AP and bill pay, and lending signals. Each is a separate decision.

## 8. Main risks

- **Liability for wrong books.** A miscategorized expense becomes a wrong tax return. Mitigation: confidence thresholds, human sign-off on every closed month, clear terms saying we are not the tax preparer, and errors-and-omissions (E&O) insurance before GA.
- **Cash-heavy restaurants.** Cash purchases and cash wages never show up in feeds, so books look clean but are incomplete. Detect gaps (sales cash versus deposited cash) and flag them. Don't hide them.
- **Messy edge cases:** tip pooling and tip credits, multiple entities, owner draws mixed with business spending, third-party delivery payouts net of commission. Scope out multi-entity groups at launch.
- **Restaurant closure rates.** Customers churn because the business closes, not because of the product. Model LTV with that churn included.
- **A platform competitor bundles it free.** If Toast or Square give away a similar product, our customers will expect it at a low price. Our defense is the depth of the vendor map and the benchmarks, not price.

## 9. What success looks like and what would make us stop

**Evaluation before any paid launch:** a held-out set of at least 5,000 transactions reviewed by people and at least 500 invoice pages from design partners. Report precision at the auto-post threshold per category, the share of transactions auto-posted, and invoice line-split accuracy. Every prompt, model or rule change is gated on this set.

**Stop or rethink if, by the end of the paid pilot (about month 6):**
- precision on auto-posted transactions is below 98%, or under 60% of transactions can be auto-posted at that precision;
- median human review time is above 90 minutes per location per month with no downward trend;
- fewer than 40% of pilot restaurants convert to paid, or more than 25% of paid pilots cancel within 90 days;
- any closed month needs a material restatement (more than 2% of expenses misstated) that our review did not catch;
- the free wedge reaches less than 15% weekly use among the restaurants that turned it on. That would mean owners don't want this information from us.

**Signals to keep investing:** review minutes falling month over month, CPAs referring their other restaurant clients, and a measurable gap in POS churn between Books and non-Books cohorts.
