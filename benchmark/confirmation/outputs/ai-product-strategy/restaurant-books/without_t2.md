# AI Bookkeeping for Independent Restaurants: Strategy

## Bottom line

Build it, but not as a general ledger that competes head-on with QuickBooks and accountants. Build it as **restaurant-specific books that close themselves from the POS outward**: we already hold the most error-prone half of a restaurant's books (sales, tips, sales tax, card fees, deposits) as clean, structured data. Lead with that, add expense categorization and invoice capture with a human review layer, and sync into QuickBooks/Xero so CPAs keep their tools. Compete with the **monthly bookkeeper** (the $300-800/month line item), partner with the **CPA** (tax, advisory, sign-off). Success means a monthly P&L that is accurate, on time (by day 7), and shows prime cost, which almost no independent gets today.

## Assumptions (stated, not verified)

- 8,000 US independents on our POS; typical customer is 1-3 locations, $0.8-3M annual revenue.
- Roughly a third use an outside bookkeeper, a third do it themselves in QuickBooks or spreadsheets, a third are months behind or only see books at tax time.
- We have daily sales, payment, tip, refund, comp/void, payout and processing-fee data per location. We may or may not run payroll; the plan works either way but is stronger if we do.
- We can get bank and card feeds through an aggregator (Plaid, MX or similar).
- We have no accounting staff today and would need to hire a small review team.

## The problem worth solving

Independent restaurants run on 3-6% net margins. The number that decides whether they survive is **prime cost** (food, beverage and labor as a share of sales), and they usually learn it weeks late, if at all, because:

1. **Sales-side entries are tedious and error-prone.** Card deposits arrive net of fees, batched across days, mixed with third-party delivery payouts and tips owed to staff. Bookkeepers spend hours each month tying deposits back to sales. This is where we have an unfair advantage: we generated those numbers.
2. **Expense-side categorization is messy.** Bank descriptors ("SYSCO 0472 ...", "COSTCO WHSE", "AMZN MKTP") don't say whether a charge is food, liquor, paper goods, smallwares or a repair. Vendor invoices mix categories on one bill.
3. **Monthly close is slow and expensive.** Bookkeepers batch work; owners get a P&L 3-6 weeks after month end, too late to fix a food-cost problem.

The job to be done is not "do my accounting." It is "tell me by the first week of the month whether I made money and where it leaked, with books my CPA will accept."

## Why AI, and where not to use it

Use the right tool for each part; most of this product is not a language model.

| Component | Approach | Why |
|---|---|---|
| Sales, tips, tax, fees, deposits from our POS | **Deterministic** journal entries | We own the source data. An LLM here only adds error. |
| Deposit-to-sales reconciliation | **Rules and matching algorithms** (amount, date window, processor batch IDs) | Exact matching is solvable; AI only for explaining leftovers. |
| Bank/card transaction categorization | **ML classifier plus LLM for the long tail**, using a cross-customer vendor map | Descriptors are messy and vary; learned mappings generalize across 8,000 restaurants buying from the same vendors. |
| Vendor invoice line items | **Document extraction plus classification** | Splitting a Sysco invoice into food, paper and chemicals is a genuine extraction problem. |
| Anomalies and month-end commentary | **LLM summarization over computed numbers** | Plain-language "food cost rose 3 points, driven by protein prices at vendor X." The model narrates; it never computes the figures. |
| Ambiguous items | **Ask the owner one short question** or route to a human reviewer | Some things only the owner knows (personal charge on the business card, owner draw). |

A rule we hold: **no number on a P&L is produced by a generative model.** Models assign categories and draft explanations; arithmetic and posting are deterministic and auditable.

## Who we compete with, and how we win

- **Outside bookkeepers and small firms.** Our main target. We win on price (roughly half), speed (close by day 5-7 instead of week 4-6) and restaurant-specific reporting (prime cost, sales mix, delivery-platform net margin).
- **CPAs.** Do not compete. They do tax returns, entity work and advisory, and they influence the owner's choices. Give them free accountant access, clean books in the format they already use, and a referral program. A CPA who refers 20 clients is a better channel than any ad.
- **QuickBooks/Xero with built-in AI.** Generic tools categorize generically; they do not know our sales data, delivery payouts or tip liabilities. **Sync into them in Phase 1** instead of replacing them. Making owners and CPAs abandon QuickBooks on day one adds switching cost to our own launch. An owned ledger can come later if sync proves limiting.
- **Restaurant back-office tools** (invoice capture, inventory and food-cost products, restaurant accounting suites, and competing POS vendors with their own back-office add-ons). These are the real competitors. Our edge is that the bookkeeping comes from the system already capturing every sale, at no setup cost to the owner.

## What advantage survives better models and well-funded copycats

Better base models will make generic categorization cheap and good for everyone, so categorization quality alone is not a moat. What lasts:

1. **First-party sales data.** Nobody else gets our POS data at the source without an integration we control. Half the books are correct by construction.
2. **Cross-customer vendor and category graph.** Every correction across 8,000 restaurants teaches the system that a given descriptor from a given distributor in a given region maps to a given category. A newcomer starts at zero; a generic tool sees restaurants as a small slice.
3. **Peer benchmarks.** With consent and aggregation, "your food cost is 34%; similar-format restaurants in your metro run 29%" is something only a platform with thousands of restaurants' closed books can provide. This is the feature owners will talk about.
4. **Distribution and billing.** We already have the relationship, the contract and the payment method. CAC for an add-on is a fraction of a standalone product's.
5. **Switching cost after a year of closed books.** Historical periods, accountant workflows and benchmarks are sticky.

Copycat risk is real from other POS vendors, who have the same structural advantage on their own customers. That makes this partly a **defensive** product: it raises the cost of switching POS. Weigh it on POS retention as well as on standalone revenue.

## Product phases

**Phase 1 (months 0-4): Sales-side autopilot plus weekly prime cost.**
Daily summarized sales entries, deposit reconciliation, delivery-platform payout matching and tip liability tracking, synced to QuickBooks/Xero. A weekly prime-cost email using our sales, labor (if we have it) and a light expense feed. Low risk, high value to bookkeepers and CPAs too, and it gives us the bank-feed connections and the labeled data we need for Phase 2.

**Phase 2 (months 4-9): Expense categorization and invoice capture, with human review.**
Bank and card categorization, invoice line-item extraction, an owner question queue ("Was the $412 at Costco food or supplies?"), and an internal reviewer queue for low-confidence items. Pilot with 50-100 restaurants, ideally ones whose bookkeeper or CPA will label ground truth.

**Phase 3 (months 9-15): Managed monthly close.**
Monthly P&L and balance sheet by day 7, reviewed and signed off by our staff (or partner accountants), with plain-language commentary, accountant access, locked periods and an audit trail. This is the tier that replaces the bookkeeper.

## Pricing and unit economics

Illustrative, to be validated in the pilot:

| Tier | Price/month per location | Contents |
|---|---|---|
| Sales Sync | $49 | Phase 1 only; also sold to restaurants that keep their bookkeeper |
| Books | $199 | Full categorization, reconciliation, monthly P&L, owner question queue |
| Books + Review | $349 | Human-reviewed close, CPA package, priority support |

Cost per restaurant per month (assumptions: 400-800 bank/card transactions, 40-150 invoice pages):

| Cost line | Estimate | Note |
|---|---|---|
| Model inference (classification, extraction, narration) | $2-10 | Falls over time; not the deciding cost |
| Document extraction | $2-8 | Per-page pricing |
| Bank feed aggregator | $1-3 | Per connected account |
| **Human review time** | **$15-60** | **The cost that decides the business.** 30 min at ~$35/hr loaded is ~$18; 90 min is ~$53 |
| Support, infrastructure, compliance | $10-20 | |

At $199 with 30 minutes of human time, gross margin is roughly 65-75%. At 90 minutes it is roughly 40%, a services business. **Human minutes per restaurant per month is the north-star cost metric**, and the automation roadmap exists to push it down.

Revenue view: 10% attach on 8,000 at a blended ~$180 is ~$1.7M ARR. Modest on its own. The stronger case is POS churn: if books cut annual POS churn by even 2-3 points among attached customers, the retained subscription and payments revenue may exceed bookkeeping revenue. Measure both from the pilot.

## Quality bar and how we measure it

- **Dollar-weighted categorization accuracy** against bookkeeper-labeled ground truth: at least 97% before a restaurant's books are released without human review. Count-weighted accuracy hides the $9,000 misfiled invoice.
- **Material P&L error rate**: share of closed months where a later correction moves any top-level line (sales, COGS, labor, operating expenses) by more than 1% of revenue. Target under 2%.
- **Reconciliation completeness**: share of deposits auto-matched to sales. Target 98%+ for card, 90%+ for delivery platforms.
- **Close time**: median days after month end to a delivered P&L. Target 7.
- **Owner question load**: questions per month per restaurant. Target under 10; more than that and we have turned their bookkeeper into homework.
- **CPA acceptance**: share of partner CPAs who accept our books for tax prep without rework.

Every model or prompt change is gated on a frozen, labeled evaluation set drawn from pilot restaurants, broken out by vendor type and transaction size.

## Trust, risk and compliance

- **Confidence thresholds** decide what auto-posts, what goes to the owner and what goes to a reviewer. Show the reason for each category ("matched 214 prior Sysco charges").
- **Locked periods and a full audit trail**: who or what categorized each item, when, and every change.
- **Scope.** Bookkeeping, not tax advice or filing. Sales tax reporting is a candidate add-on only after the core is trusted.
- **Liability.** Errors can affect tax filings, loan covenants and PPP-style program audits. Carry E&O coverage, write correction obligations into the terms, and keep humans signing off on the reviewed tier.
- **Security.** Bank credentials and financial data raise the bar: SOC 2 Type II before broad launch, least-privilege access for reviewers.
- **Benchmark privacy.** Opt-in, aggregated, minimum cohort sizes, no identifiable peer data.

## Risks that could sink it

1. **Review cost doesn't fall.** Restaurants have high cash usage, personal charges on business cards and messy vendors. If human time stays above ~60 minutes, margins don't work at the price owners will pay.
2. **Owners don't trust the numbers** after one visible error, and go back to their bookkeeper.
3. **CPAs see us as a threat** and steer clients away. Mitigation: the partner program and accountant access from Phase 1.
4. **Competing POS vendors bundle a cheaper version**, turning it into table stakes. Then the value is retention, not revenue, and investment should be sized to match.
5. **Multi-location and franchise complexity** (intercompany, shared vendors, management fees) pulls the team into custom work. Exclude more than 5 locations from the first release.

## Stop or pivot criteria

Review at the end of the Phase 2 pilot (about month 9):

- Dollar-weighted auto-categorization (no human touch) below 90% on the pilot set, with no clear path to 97% with review: **stop full books; keep Sales Sync.**
- Median human review time above 60 minutes per restaurant per month and not falling month over month: **reprice to a services tier or stop.**
- Fewer than 25% of pilot restaurants convert to paid at $199, or paid churn above 3% per month: **narrow to Sales Sync and prime-cost reporting.**
- Fewer than half of participating CPAs accept the books without rework: **stop and fix quality before any scale-up.**
- No measurable POS retention difference between attached and matched non-attached customers after 12 months: **treat as a standalone business and size investment to its standalone ARR.**

## First 90 days

1. Interview 30 owners and 10 CPAs/bookkeepers who serve our customers; confirm the price ceiling and the top three reports they want.
2. Ship Sales Sync to 100 restaurants that already use QuickBooks/Xero; measure reconciliation completeness and bookkeeper time saved.
3. Recruit 50 Phase 2 pilot restaurants with a bookkeeper or CPA willing to label a year of history; build the frozen eval set.
4. Hire a restaurant-experienced accounting lead to own the review process and the quality bar.
5. Model POS retention for customers who use any back-office feature today, to establish the baseline the retention case rests on.
