# Payout Reconciliation and Seller Credit Agent: Workflow and Permissions

## 1. Summary

The agent runs a three-way match every day: Stripe payouts, bank deposits, and the general ledger. It explains what doesn't match and proposes fixes. Its access is **read-only to money and the ledger by default**. It gets exactly one write power that moves value, issuing seller account credits, and that power is bounded by tiered limits, deterministic eligibility rules, and approvals.

**Short answer to "credits up to what?"**: the agent should never have a single "up to $X" limit. It needs a stack of limits that all have to pass:

| Limit | Autonomous (no human) | Proposed starting value |
|---|---|---|
| Per credit | Yes, if eligibility rules pass | **≤ $50** |
| Per seller, rolling 30 days | Yes | **≤ $150** cumulative auto-credits |
| Daily aggregate, all sellers | Yes | **≤ $2,500** or 0.01% of daily payout volume, whichever is lower |
| Monthly aggregate | Yes | **≤ $25,000** |
| $50–$500 per credit | 1 approver (Finance Ops analyst) | — |
| $500–$5,000 | 2 approvers (analyst + Finance Ops manager) | — |
| > $5,000, or any credit to a seller under risk review | Controller | — |

These start at **$0 autonomous** during shadow mode and move up to the values above only after the agent shows measured accuracy (section 9). The exact dollar values are placeholders to calibrate against our actual distribution of owed amounts. The structure is the recommendation. If most legitimate small discrepancies are, say, under $20, the per-credit cap should sit just above that cluster rather than at a round number.

## 2. Assumptions

- Marketplace uses Stripe Connect. Platform receives payouts from Stripe to an operating bank account. Sellers are paid out via Stripe Connect from their connected account balances.
- "Account credit" means a positive adjustment to a seller's marketplace balance (paid out in their next payout cycle, or applied against fees), recorded as a liability. It isn't an immediate cash transfer. If credits can be withdrawn as cash, treat them as cash disbursements, which makes the limits more important.
- Bank data arrives via a bank feed (BAI2/CAMT.053, or an aggregator API) with at least daily granularity.
- Ledger is an ERP/GL (NetSuite, QuickBooks, or an internal subledger) with a payouts clearing account.
- Company is subject to financial-statement audit and possibly SOX-style controls (or will be). Segregation of duties matters.
- Volume: thousands to tens of thousands of transactions/day, tens to hundreds of payouts/day across currencies.

## 3. Systems and Permissions

| System | Agent permission | Explicitly not allowed |
|---|---|---|
| Stripe (platform) | Restricted API key: read balance transactions, payouts, charges, refunds, disputes, transfers, application fees, Connect account balances | Creating payouts, refunds, transfers. Editing account settings. Reading full card data (never needed) |
| Stripe Connect (seller credits) | Executes credits **only through the internal Credits Service** (below), never directly | Direct transfers, payout creation, debits to sellers |
| Bank | Read-only statement/feed access | Any payment initiation |
| General ledger | Read entries and balances. **Create draft journal entries** in a "Proposed – Agent" status | Posting entries, editing posted entries, closing periods, changing chart of accounts |
| Internal Credits Service | Call `issue_credit` with idempotency key, reason code, evidence bundle | Bypassing limits. Credits without a linked reconciliation case |
| Seller data / CRM | Read seller profile, payout history, risk flags, open support tickets | Editing seller bank details, KYC status |
| Ticketing (Jira/Linear) & Slack | Create/update cases, post to #finance-recon | DMing sellers |
| Seller email | **None in v1**. Credit notices go out as system-generated templated notifications triggered by the Credits Service | Free-form seller correspondence |

**The Credits Service enforces the limits, not the agent's prompt.** It's a small deterministic service that holds the limit table, checks approvals, applies idempotency, writes the ledger entry, and calls Stripe. The LLM can request a credit. It can't raise a limit, approve its own request, or reach Stripe's transfer API directly. Limit changes need a two-person change request from Finance (Controller + one other), and the change is logged.

## 4. Daily Reconciliation Workflow

### 4.1 Schedule
Runs after the bank feed lands (e.g., 07:00 local), with a re-run at 14:00 for late-posting items. Produces a daily recon report by 08:00.

### 4.2 Three-way match
1. **Stripe payout ↔ its components.** For each Stripe payout, pull every balance transaction it includes (charges, refunds, disputes, fees, transfers to connected accounts, adjustments). Confirm the components sum to the payout amount. This is the payout reconciliation report, and it should be exact.
2. **Stripe payout ↔ bank deposit.** Match on amount + expected arrival date (±2 business days) + bank reference/trace ID where available. Rules: exact amount match first, then one-to-many and many-to-one (batched deposits), then fuzzy date match.
3. **Stripe components ↔ ledger.** Compare the agent's computed expected journal (gross sales, platform fees, seller payables, refunds, dispute losses, Stripe fees, FX) to what's booked in the GL clearing and payable accounts.
4. **Seller level.** For each connected account: what we owe them (orders – fees – refunds ± adjustments) vs. what they were actually paid or credited. Seller-owed discrepancies come from this step.

The matching itself is **deterministic code**. The LLM's job is investigating exceptions, classifying root causes, writing explanations, and assembling evidence. This keeps the bulk of the reconciliation reproducible and auditable.

### 4.3 Exception classification
Each unmatched or mismatched item gets a case with a category, a confidence level, and an evidence bundle (API object IDs, bank lines, GL entry IDs, calculation).

| Category | Typical cause | Agent action |
|---|---|---|
| Timing | Payout in transit, bank holiday, weekend | Auto-carry forward; auto-resolve when deposit lands. Escalate if > 3 business days late |
| Stripe fee / FX variance | Fee changes, FX rate differences | Propose draft JE to fee/FX expense if within tolerance (e.g., ≤ $25 or ≤ 0.1%); else analyst |
| Refund/dispute not booked | Ledger missed a refund or chargeback | Draft JE, analyst approves posting |
| Duplicate or missing ledger entry | Integration bug | Draft correcting JE + engineering ticket; analyst approves |
| Failed / returned payout | Bank rejected payout | Escalate to analyst immediately; no auto-action |
| Reserve / balance hold | Stripe reserve applied | Annotate; analyst review if new or > threshold |
| **Seller underpaid** | Fee overcharged, refund double-deducted, promo not applied, dispute won but not returned | **Credit workflow (section 5)** |
| Seller overpaid | Platform paid too much | **Escalate only.** Agent never debits sellers or claws back |
| Unexplained | Doesn't fit a known pattern | Analyst with agent's investigation notes |

### 4.4 Outputs
- Daily report: % matched by count and value, open exceptions by category and age, totals of draft JEs and credits proposed/issued.
- Draft JEs queued in the GL for an accountant to review and post.
- Cases in the ticketing system, each with evidence and the agent's recommended resolution.

## 5. Seller Credit Workflow

### 5.1 Eligibility for autonomous credit (all must be true)
1. Root cause is in an **allowlisted category** with a deterministic computation: e.g., fee charged at the wrong rate vs. the seller's contracted rate, a refund deducted twice, a won dispute whose funds weren't returned to the seller, a promotion the platform funded but deducted from the seller.
2. The amount owed is **computed by code from system records** and matches to the cent. The LLM doesn't estimate it.
3. The underlying transaction is ≤ 90 days old and in a closed, final state (no open dispute or pending refund on it).
4. Seller is in good standing: no risk/fraud flag, no open collections, not in KYC review, account not restricted.
5. No prior credit exists for the same transaction (idempotency key = category + source transaction ID).
6. Within all limits in the section 1 table.
7. Not requested by the seller through a support ticket the agent is reading. Seller-initiated claims go to a human, because seller-written text is untrusted input and a social-engineering vector.

If any condition fails, the credit becomes a **proposed credit** routed to the approval tier for its amount.

### 5.2 Execution
1. Agent submits `issue_credit(seller_id, amount, currency, reason_code, case_id, evidence)` to the Credits Service.
2. Service validates limits, eligibility flags, and idempotency. It writes the GL entry (Dr. relevant expense/contra-revenue, Cr. seller payable), then credits the seller's balance in Stripe Connect.
3. Seller gets a templated notification: amount, short reason category, and a reference ID.
4. Case is closed with links to the ledger entry and Stripe object.
5. Every auto-credit enters a **next-business-day review queue**. An analyst samples 100% for the first 60 days, then a risk-based sample (e.g., 20% plus every credit above $25).

### 5.3 Approval routing
- Approval requests show the evidence bundle, the computation, the seller's credit history, and the agent's confidence. Approve or reject in one action. Rejections need a reason, which feeds back into evaluation.
- The approver can't be the person who configured the rule that generated the case. The agent can never be an approver.
- Pending approvals older than 5 business days escalate to the manager, so sellers aren't left waiting indefinitely.

### 5.4 Systemic issues
If the same root cause affects more than 10 sellers or more than $5,000 total in a run, the agent **stops issuing individual credits for that category** and opens a single incident. A systemic bug (e.g., a fee misconfiguration) calls for a decision about a bulk remediation, communication, and a root-cause fix, not hundreds of drip credits.

## 6. Controls and Safeguards

- **Segregation of duties:** agent proposes, humans post JEs and approve credits above the autonomous tier. The Credits Service, not the model, enforces limits.
- **Circuit breakers:** auto-credits pause automatically if daily or monthly aggregates hit 80% of cap, if the post-review error rate exceeds 2% over a rolling window, if Stripe or bank data is stale or incomplete, or if match rate falls sharply vs. the 30-day baseline (which suggests a data problem, not real mismatches).
- **Kill switch:** Finance Ops manager can disable auto-credits or the entire agent from an admin toggle.
- **Untrusted input:** bank memo fields, seller names, and ticket text are treated as data. The model that reads them can't call the Credits Service. Calls are generated from structured, code-computed case data.
- **Audit trail:** every action logs inputs, data snapshot IDs, model/prompt version, the decision, and who approved. Logs are immutable and retained per the record-retention policy (typically 7 years for financial records).
- **Period close:** agent activity freezes for a closed period. Corrections to closed periods go to the controller.
- **Access:** agent credentials are scoped, rotated, and monitored. Stripe restricted key has no write scopes. Credits Service holds the only write-capable Stripe credential.

## 7. Human Roles

| Role | Responsibilities |
|---|---|
| Finance Ops analyst | Works exception queue, approves credits $50–$500, reviews auto-credit samples, approves draft JEs for posting (if they have posting rights) |
| Finance Ops manager | Second approver $500–$5,000, owns kill switch, weekly review of agent metrics |
| Controller | Approves > $5,000, systemic remediations, limit changes (with one other), closed-period corrections |
| Engineering owner | Fixes integration bugs found by the agent, maintains Credits Service and matching code |
| Internal audit | Quarterly review of controls, samples of credits, and limit-change log |

## 8. Metrics

- **Reconciliation:** auto-match rate (count and value), time to close daily recon, aged exceptions (> 3 / > 7 / > 30 days), unexplained variance $.
- **Credits:** count and $ by tier, auto-credit precision (credits later judged correct by review ÷ total), reversals, time from discrepancy detected to seller made whole.
- **Agent quality:** root-cause classification accuracy vs. analyst label, draft JE acceptance rate, false-positive exceptions.
- **Control health:** circuit-breaker trips, limit-breach attempts blocked, approvals breaching SLA.

## 9. Rollout and Limit Calibration

| Phase | Duration | Agent can | Gate to next phase |
|---|---|---|---|
| 0. Shadow | 4–6 weeks | Run recon, classify, propose credits; humans do everything | Classification accuracy ≥ 95% on analyst-labeled sample; computed owed amounts correct on 100% of sampled credit proposals |
| 1. Assisted | 4–8 weeks | Draft JEs; all credits go to 1-click human approval at any amount | Approval rate ≥ 98% on allowlisted categories; no incorrect credits approved |
| 2. Limited autonomy | Ongoing | Auto-credits ≤ $25 per credit, $1,000/day, 100% next-day review | Precision ≥ 99.5% over ≥ 200 auto-credits; zero duplicates |
| 3. Target autonomy | Ongoing | Limits in section 1 table; risk-based sampling | Quarterly re-review of limits against error rate and $ exposure |

**How to set the numbers:** pull the last 6–12 months of manual seller adjustments. Find the amount below which most (~80%) legitimate, deterministic-cause credits fall, and set the autonomous per-credit cap near that. Set the daily aggregate so that the worst case (every auto-credit that day was wrong and unrecoverable) is a loss the business accepts without escalation. That's a risk-appetite number for the Controller/CFO to sign, not a number engineering should pick.

## 10. Open Questions

1. Can seller credits be withdrawn as cash, or are they only applied against future fees/payouts? (Changes the risk profile and the right caps.)
2. Which entity books seller payables (one ledger or multiple entities/currencies)? Multi-currency needs per-currency caps.
3. What is the historical distribution and volume of manual seller adjustments? This is needed to calibrate limits.
4. Do we have, or need, formal SOX controls documentation for this process?
5. Who owns seller communication when a credit is issued or denied: Finance Ops or Seller Support?
