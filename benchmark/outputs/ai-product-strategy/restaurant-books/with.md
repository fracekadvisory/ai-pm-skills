# AI Bookkeeping for Independent Restaurants: one-page strategy

Evidence labels: [O] observed, [R] reported, [A] assumed. The brief gives no user research or usage data, so nearly everything about users below is [A]. The first job of the pilot is to turn the load-bearing assumptions into [O].

**Recommendation in one line:** Build it, but not as "AI that replaces the accountant." Build **close-ready books that come out of the POS**: revenue, fees, tips and deposits reconciled exactly from data only we hold, AI to categorize the cost side and read invoices, and a monthly close that an owner or their accountant approves. The advantage is our POS data and our position in the restaurant's daily workflow, not the model.

---

**1. The user and the job.**
- *Who:* the owner or general manager of an independent restaurant with 1 to 3 locations, $0.5M to $3M revenue per location, no in-house finance staff [A]. Across 8,000 customers [O, from the brief], that is the bulk of the base [A].
- *Job:* know each month whether the restaurant made money and where it leaked (food cost, labor, card fees, comps), and hand clean books to whoever does taxes and loans.
- *How it's done today [A, to verify in discovery]:* (a) an outside bookkeeper at roughly $300 to $800 a month, with P&Ls arriving 3 to 6 weeks after month end; (b) the owner in QuickBooks on Sunday nights; or (c) a shoebox until tax time. Common failures: POS deposits that don't match sales because of fees, tips, refunds and batch timing; vendor invoices (food, beverage, paper goods) that sit on paper; and P&Ls in a generic chart of accounts that don't show prime cost (food plus labor as a share of sales), the number restaurant operators manage to.
- *Cost of the problem:* bookkeeping fees, owner hours, and late decisions: a food-cost drift of 2 to 3 points goes unnoticed for a quarter [A].
- *Discovery before building:* 25 owner interviews and 10 accountant interviews, plus a survey of the base asking who does their books, what they pay, and how late their P&L arrives. Target: label each bullet above [R] by end of January 2027.

**2. Why AI, and why now.**
Be honest about which parts need AI:
- *Not AI, rules and our own data:* matching POS settlements to bank deposits. We know each batch, its card fees, tips and refunds, so this is deterministic matching. It is also the hardest thing for QuickBooks or an outside bookkeeper to get right, and the core of our edge. Recurring vendors (rent, utilities, payroll provider) are handled by learned rules.
- *AI is needed for:* (1) categorizing the long tail of bank and card descriptions ("SQ *JOES PRODUCE 0423", "AMZN MKTP") into a restaurant chart of accounts; (2) reading vendor invoices from photos, emails and PDFs, including line items, so food cost can be split into categories (proteins, produce, beverage, alcohol); (3) proposing month-end accruals and flagging anomalies ("produce spend up 40% with sales flat"); (4) writing a plain-English monthly summary.
- *Why now:* models can now read messy invoice photos and short transaction strings reliably and cheaply enough to do this for a few dollars per restaurant per month, which makes a sub-$200 product with good margins possible. Five years ago this needed offshore data entry.

**3. What makes it ours.**
- *Domain data no one else has: the revenue side of the ledger.* Item-level sales, sales tax collected, tips owed, comps, voids, refunds, card fees and settlement batches come directly from our POS. An outside tool reconstructs these from bank deposits and gets them wrong; we start with them correct. Mechanism: revenue, tax and fee journal entries are generated, not inferred. Metric: share of bank deposits auto-matched to POS settlements (target 99% or more).
- *Workflow position.* The owner already opens our back office daily for sales and labor [A, check login frequency]. Invoices can be captured where receiving already happens (a tablet or phone in the kitchen), and menu costing ties to the same items we sell. Mechanism: the more of the cost side runs through us (invoice capture, inventory counts later), the more exact the P&L and the costlier to leave. Metric: share of monthly cost dollars that enter through our capture rather than bank-feed inference.
- *Data that feeds back.* Every correction by the owner or accountant (recategorized, split, marked personal) becomes (a) a per-restaurant rule and (b) a vote on a network-wide vendor-to-category map across 8,000 restaurants. Restaurants share vendors (broadline distributors, local produce houses, linen services), so a correction in one improves the next. Metric: auto-categorization rate *in a new restaurant's first month*, which should rise as the network grows; per restaurant, corrections per month should fall month over month for the first 3 closes. If neither moves in the pilot, we drop this claim.
- *Distribution.* 8,000 existing customers, an in-product upsell, an existing billing relationship and bank-connection flow (if we process payments) [A]. No new sales cycle.
- *Not a moat:* the categorization model, the prompts, or "AI bookkeeping" as a feature.

**4. Stress tests.**
- *Better model next year.* A generic model will categorize transactions as well as ours. It still won't have our settlement batches, tips, comps or item-level sales, and it won't sit in the kitchen when invoices arrive. Better models lower our cost and raise our invoice accuracy; we benefit. Implication: invest in integrations, POS-to-ledger logic and the restaurant chart of accounts, not in custom model training.
- *Incumbent copy.* Two incumbents matter:
  - *QuickBooks / Intuit* already ships AI categorization and is where most accountants work [A, verify current features]. It can pull our POS data only through whatever integration we expose. Choice: **we do not try to own the accountant's system.** We sync summarized, already-reconciled entries into QuickBooks and Xero for restaurants that keep them, and offer our ledger as the default for those that don't. If Intuit ships a better restaurant P&L, we still have the cleaner source data; we lose only if we fail to make the sync excellent.
  - *Large restaurant POS vendors* (Toast, Square) can build the same feature on their own POS data and some already offer adjacent invoice and back-office tools [A, verify]. They can't sell it to *our* customers without a POS switch. The real threat is that they use bookkeeping as a reason to switch. So this product is partly a **retention play**, and should be valued on reduced POS churn as well as add-on revenue.
- *Accountants:* treat them as a channel, not a target. Give them a free multi-client accountant view and let them sign off the monthly close. An accountant who reviews 20 restaurants' books in our product is distribution, and they are the human checkpoint.

**5. The product bet.**
*Building, in order:*
1. **Phase 1 (pilot):** POS-to-ledger auto-entries (sales, tax, tips, fees, deposits), bank and card feed with AI categorization into a restaurant chart of accounts, a review queue for low-confidence items, and a monthly P&L with prime cost, approved by the owner or accountant before it is final. QuickBooks and Xero sync.
2. **Phase 2:** invoice capture with line-item extraction and food cost by category; anomaly alerts; accountant multi-client view.
3. **Phase 3:** optional human-reviewed close (in-house or bookkeeper partners) as a premium tier.

*Not building:* tax filing, payroll processing, bill pay, lending, multi-entity consolidation for groups of 10+ locations, or audit-grade financial statements. We say clearly that we produce management books, and the accountant remains responsible for tax returns.

**6. Trade-offs.**
- *Accuracy over autonomy.* Every item below a confidence threshold goes to the review queue; no P&L is marked "closed" without a human approval. A wrong P&L that gets used for a bank loan or tax return is expensive and erodes trust in the POS too.
- *Accuracy on dollars over count.* We optimize for correct categorization weighted by dollars; a misfiled $12 Amazon order matters less than a misfiled $8,000 distributor invoice. Large transactions always get human confirmation in the first 3 months for each restaurant.
- *Cost over speed for invoices.* Invoice reading can run in batch overnight on a cheaper path, with a larger model only for low-confidence pages.
- *Speed of close is the headline benefit:* target P&L by day 5 of the following month versus weeks today.

**7. How it makes money.**
- *Unit:* per location per month. **$149** for AI books (includes up to 300 invoice pages/month, $0.10 per page above). **$349** for a human-reviewed close (phase 3).
- *Cost per location per month [A, modeled; verify in pilot]:*

| | Typical | Heavy |
|---|---|---|
| Bank/card transactions needing AI | 500 × 30% × $0.005 = $0.75 | 2,000 × 50% × $0.01 = $10 |
| Invoice pages read | 160 × $0.03 = $4.80 | 1,200 × $0.04 = $48 |
| Close checks, anomalies, summary | $3 | $15 |
| Bank feed aggregator fees | $2 | $4 |
| Support and exception handling (at $35/hr loaded) | 15 min = $8.75 | 90 min = $52.50 |
| **Total cost** | **≈ $19** | **≈ $130** |
| Revenue | $149 | $149 + 900 × $0.10 = $239 |
| **Gross margin** | **≈ 87%** | **≈ 46%** |

- The biggest cost line is human support and exception handling, not models. Without the invoice overage, a heavy location runs at about 13% margin, which is why the page cap is there. The margin also depends on the review queue shrinking over time (section 3).
- *As model prices fall,* model cost per typical location drops toward $3 to $4; margin rises a few points. The lever that matters more is support minutes per close.
- *Second line of value:* POS churn reduction. If bookkeeping customers churn even 1 to 2 points less a year, that may be worth more than the add-on revenue; measure it.
- *Market size check:* at 20% adoption of 8,000 locations at $149, that is about $2.9M annual recurring revenue [A]. That is meaningful, not transformative, which supports treating it partly as retention.

**8. How we will know.**
- *User outcome:* P&L approved by day 5 of the month; owner time on books under 30 minutes a month; owners who drop or reduce paid bookkeeping.
- *Business metric:* 15% of eligible locations on the add-on within 6 months of general release; 12-month POS churn for adopters at least 2 points below matched non-adopters.
- *Eval bar (before each release, on an accountant-labeled set of 50 restaurant-months):* 99% of POS deposits matched; 97% or more of cost dollars correctly categorized; prime cost on the P&L within 1 percentage point of the accountant-closed P&L; zero transactions silently dropped or double-counted. Invoice line-item extraction 95% field accuracy by dollar.
- *Advantage metrics:* first-month auto-categorization rate for new restaurants (network vendor map working); corrections per close falling per restaurant; share of cost dollars entering through our invoice capture; number of accountants with 3 or more clients in the product.

**9. Risks and kill criteria (decide by 30 June 2027, after a 50-restaurant pilot running three monthly closes, February to April 2027).**
- Accountant audit of pilot books shows cost dollars categorized correctly below 95%, or any material misstatement (prime cost off by more than 2 points) after owner approval → stop general release; fix or narrow scope to revenue-side automation and QuickBooks sync only.
- Median owner review time above 45 minutes per close by the third close → the review queue is too large; do not launch at $149.
- Fewer than 30% of pilot restaurants willing to pay after the free period → reposition as a free retention feature, or stop.
- Corrections per close not falling in at least 60% of pilot restaurants, and first-month auto-categorization not improving as restaurants are added → drop the data-advantage claim; compete on POS integration and price only.
- Accountants actively steering pilot clients away (more than 3 of 10 interviewed accountants opposed after seeing the accountant view) → redesign as a QuickBooks/Xero feeder rather than a ledger.
- Support minutes per close above 45 at month 3 → margin model fails at heavy use; raise price or cut scope.

*Other risks to watch:* liability if owners treat management books as tax-ready (mitigate with approval steps and clear terms); bank-feed reliability; a large POS rival bundling bookkeeping free to win switchers.

**Key assumptions to confirm first:** who does our customers' books today and what they pay; how often owners log into our back office; whether we process payments (which determines how exact the deposit matching is); and whether accountants will accept our ledger or insist on QuickBooks.
