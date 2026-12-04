# AI in Accounts Payable: Risk Map, Autonomy Limits and Controls

**For:** Controller / AP lead, mid-size distributor
**Scope:** Reading vendor invoice PDFs, 3-way matching to PO and goods receipt, GL coding, and payment scheduling. Volume is about 2,400 invoices/month, handled by an AP team of 4.

---

## 1. Bottom line

- **Let the AI do the reading, matching and preparing at high autonomy. Keep the decisions that move money, or change who receives it, under human and system control.**
- **The AI may auto-post clean 3-way matches within tolerance.** These are invoices whose PO and receipt both exist, whose amounts agree within tolerance, whose vendor and remit-to details exactly match the vendor master, and which aren't duplicates. They can be posted and queued for the normal payment run without someone touching each one. That covers most of the 82% that match today.
- **The AI must never change vendor bank details. It must never pay to remittance details that differ from the vendor master, and it must never be able to release a payment.** Payment release stays with a human, under the same approval rules you use today. Both of last year's fraud attempts targeted bank details, so this is where the hardest controls go.
- **Exceptions (about 430/month) get investigated and recommended by the AI, then resolved by a person.** This is where the AP team's time goes today, so it's where the AI saves the most effort.
- **GL coding:** the AI codes PO-backed invoices automatically, because the PO already carries the coding. For non-PO invoices it suggests coding, a human confirms, and its autonomy grows by vendor as its track record builds.

---

## 2. Assumptions

These are assumed because the request didn't say. Each one changes the design if it's wrong.

1. The ERP holds the POs, goods receipts and vendor master, and the AI can read all three through an API or integration. It writes only through defined posting interfaces, under its own service account.
2. Most invoices arrive as PDFs by email to an AP inbox. Some come by mail and are scanned. Some vendors send multi-invoice PDFs or statements.
3. There is an existing approval matrix, such as dollar thresholds for non-PO invoices and a second approver above a set amount. There are weekly or twice-weekly payment runs by ACH and check, possibly with some wires.
4. Both fraud attempts were social-engineering requests to change remittance details: an email that looked like the vendor's asking to update its bank account, or an invoice carrying new bank details. I'm assuming neither one succeeded. If either did, the controls in section 6 become more urgent.
5. Most volume comes from a stable base of repeat vendors. A long tail of one-off vendors exists.
6. The company is either subject to an audit of internal controls over financial reporting or wants to be ready for one, so segregation of duties and an audit trail matter.

**Scale:** 2,400/month is roughly 110–120 invoices per business day, and about 600 per AP staff member per month. At 18%, exceptions run about 430/month, or 20 per day.

---

## 3. Workflow map

| # | Step | Description |
|---|------|-------------|
| 1 | Intake | Receive email/scan, split multi-invoice PDFs, drop statements and non-invoices |
| 2 | Extraction | Vendor, invoice #, date, PO #, line items (SKU, qty, unit price), freight, tax, total, terms, remit-to |
| 3 | Vendor identification | Match to the vendor master record |
| 4 | Duplicate check | Same vendor + invoice # / amount / date, including near-duplicates (e.g. "INV-1023" vs "1023") |
| 5 | PO match | Header and lines to the open PO |
| 6 | Receipt match | Quantities received vs invoiced (3-way) |
| 7 | Variance handling | Price, quantity, freight and tax differences vs tolerance |
| 8 | GL coding | PO-backed: inherits coding. Non-PO (utilities, services, freight, repairs): needs coding |
| 9 | Approval | Per the approval matrix (non-PO, over-threshold, exceptions) |
| 10 | Posting | Create the AP liability in the ERP |
| 11 | Payment scheduling | Choose pay date given terms, early-pay discounts and cash position |
| 12 | Payment release | Approve the payment run and transmit to the bank |
| — | Vendor master changes | New vendors, address/bank changes. This is a separate process, but invoices are the way an attacker tries to trigger one. |

---

## 4. Risk scoring

Each step is scored on two separate failure types:

- **Wrong action:** the AI does something incorrect, such as posting a wrong amount, coding the wrong account, or paying the wrong party.
- **Missed action:** the AI fails to catch or do something, such as missing a duplicate, a fraud signal or a discount date.

**Severity 1–5:** 1 = rework only, 3 = money lost but recoverable or a misstatement found at close, 5 = unrecoverable cash loss or a control failure. **Detect** = likelihood the error is caught before payment (H/M/L). **Reverse** = ease of undoing it after payment (H/M/L).

| Step | Wrong action | Sev | Detect | Reverse | Missed action | Sev | Detect | Reverse |
|------|-------------|-----|--------|---------|---------------|-----|--------|---------|
| 2 Extraction | Misreads amount (e.g. $18,450 as $1,845.0 or $184,500), qty, PO # | 3 (higher if it passes match by coincidence) | H if the match catches it | M | Misses a line, freight or a credit memo | 2–3 | M | M |
| 3 Vendor ID | Assigns invoice to the wrong vendor with a similar name | **4** | M | L–M (paid to wrong party) | Fails to match → creates "new vendor" request | 2 | H | H |
| 4 Duplicate | Flags a legitimate invoice as a duplicate → late payment | 2 | H (vendor calls) | H | **Misses a duplicate → pays twice** | **4** | L | L–M (depends on vendor cooperation) |
| 5–6 Match | Passes a match that shouldn't (wrong PO line, partial receipt treated as full) | 3 | L | M | Sends a clean match to exceptions → extra work | 1 | H | H |
| 7 Variance | Accepts a price increase or over-shipment outside tolerance; tolerance stacked across lines | 3 | L | M | — | — | — | — |
| 8 GL coding | Codes to the wrong account / cost center / capex vs opex | 2–3 | M (found at close/audit) | H (journal entry) | Leaves uncoded → stalls | 1 | H | H |
| 9 Approval | Routes to wrong approver; bypasses required approver | **4** (control failure) | L | — | Fails to route → invoice ages | 2 | M | H |
| 11 Scheduling | Pays too early (cash) or too late (late fees, vendor hold on shipments) | 2–3 | M | M | **Misses early-pay discount window** | 2 (recurring, adds up) | L | L (lost permanently) |
| 12 Release | Releases a payment that should be held | **5** | L | L | — | — | — | — |
| Remit-to / bank | **Pays to bank details on the invoice instead of the master; accepts a bank-change request** | **5** | L | **L (funds usually gone)** | **Misses that the invoice's remit-to differs from the master** | **5** | L | L |

**Reading the map:**

- **Bank-detail fraud is the only severity-5 risk that is both hard to detect and impossible to reverse.** It has to be prevented by system design, not caught by review.
- **A missed duplicate is the most likely large-dollar miss.** It's silent and only partly recoverable.
- **A coding error is the most common wrong action but the cheapest.** It's fixed with a journal entry and found at close. That's why coding can earn autonomy quickly.
- **Matching errors are the subtle risk.** A "clean" match can be wrong: the wrong PO line, or two partial receipts each counted against two invoices. The controls are deterministic matching rules plus sampling, not trust in the model.

---

## 5. Autonomy level by step

Levels:
- **L0:** The AI is not permitted to act. It has no system permission, not just a policy against it.
- **L1:** The AI recommends and a human decides.
- **L2:** The AI acts within hard limits and a human samples or reviews after the fact.
- **L3:** The AI acts within hard limits, with monitoring only.

| Step | Level | Conditions and limits |
|------|-------|----------------------|
| Intake & splitting | L3 | Anything unreadable or not an invoice goes to a queue. Nothing is discarded silently. |
| Extraction | L3 for field capture | Every field carries a confidence score. Low-confidence **critical fields** (total, invoice #, PO #, remit-to, vendor tax ID) go to a human field check (L1) for that invoice. Extracted values must reconcile internally: lines + freight + tax = total. If they don't, a human checks. |
| Vendor identification | L2 | Requires an exact match on a strong identifier: vendor ID on the PO, tax ID, or a known sender domain plus name. A name-only or fuzzy match goes to L1. |
| Duplicate detection | L3 to flag; L1 to clear | The AI flags exact and near-duplicates. **Only a human can override a duplicate flag.** The check covers paid and open invoices across at least 18 months. |
| 3-way match: clean, within tolerance | **L2 (auto-post)** | Conditions: PO open, receipt posted, quantity invoiced ≤ received not yet invoiced, unit price within tolerance per line, total variance within tolerance, vendor + remit-to exact match to master, no duplicate flag, invoice total under the auto-post ceiling (start at the current single-approver threshold, e.g. $10K, and raise it with evidence). Matching is done by deterministic ERP rules on AI-extracted data. The AI doesn't decide that a match is "close enough." |
| Match exceptions | L1 | The AI diagnoses the likely cause (price change, partial shipment, receipt not yet posted, wrong PO referenced, freight not on PO). It drafts the resolution: a buyer query, a vendor short-pay note, or a "hold for receipt" with auto-retry when the receipt posts. A human decides. |
| "Waiting for receipt" exceptions | L2 | The AI auto-retries the match when the receipt posts, then follows the clean-match rules. Probably a large share of the 18%, though that needs checking against your exception data. |
| GL coding: PO-backed | L3 | Inherited from the PO. The AI may not override PO coding. |
| GL coding: non-PO, recurring vendor with consistent history | L2 | The AI auto-codes only when at least N prior invoices from the vendor were coded the same way (start at N = 6) and the amount falls inside that vendor's historical range. Anything else goes to L1. |
| GL coding: non-PO, new or irregular | L1 | The AI suggests account + cost center with its reasoning ("matches the last 4 invoices from this vendor; description mentions forklift repair → 6420 Equipment Repair"). A human confirms. |
| Capex vs opex, prepaid, accrual-period decisions | L1 | Accounting judgement. The AI flags candidates, such as amounts above the capitalization threshold or service periods spanning months. |
| Approval routing | L3 for routing, **L0 for approving** | The AI routes according to the approval matrix. It can never be an approver, and it can't change the matrix. |
| Payment scheduling | L2 | The AI proposes a pay date for each invoice: take a discount if one is available and worth it, otherwise pay on the due date. The proposed run is presented as a batch for human review. Treasury rules, such as a cash floor, are set by humans. |
| **Payment release / transmission to bank** | **L0** | A human approves and releases each run, with dual approval above a threshold. The AI's service account has no release permission in the ERP or the bank portal. |
| **Vendor master: bank/remit-to changes** | **L0** | The AI cannot create or edit vendor bank details. Its only job is to **detect and block** (see section 6). |
| Vendor master: new vendor setup | L1 | The AI can pre-fill a new-vendor request from the invoice/W-9. A human with vendor-master rights, separate from payment release, completes onboarding and verification. |
| Vendor communication (status queries, short-pay notices) | L1 at first | The AI drafts and a human sends. Some can move to L2 later for templated status replies ("Invoice 1023 is scheduled for payment on 5/14"). **Never** reply to an email that asks to change bank details, except with the fixed "we verify by phone" notice. |

---

## 6. Fraud controls: bank-detail changes

Both attempts last year targeted this. These controls apply whether or not AI is used, but adding AI changes the threat in two ways. It processes volume faster, so a fraudulent invoice could move further before a person sees it. And it reads unstructured text, so an attacker can put instructions or new bank details inside a PDF or email.

**Hard rules, enforced by system permissions rather than prompts:**

1. **The AI pays only to the vendor master.** Remittance details printed on an invoice are *extracted and compared* with the master, never used.
2. **Mismatch means a hard block.** If the remit-to bank, account, routing number, remit address or payee name on an invoice differs from the master, the invoice is held and lands in the **Fraud Review** queue. That queue sits above all other exceptions. A text banner says "Bank details on this invoice differ from vendor master," showing the two side by side with the differences highlighted.
3. **Any bank-change request gets verified out of band.** Verification means a phone call to a number already in the vendor master or the original contract, never a number from the email or invoice. A person other than the one who received the request makes the call. The change is entered by someone with vendor-master rights and approved by a second person. A cooling-off period follows: a new bank account's first payment is held for a set time, and the vendor's known contact is notified of the change through the existing channel.
4. **Segregation of duties covers the AI's service account.** It can read the vendor master and post invoices. It cannot edit the vendor master and cannot release payments. These are ERP role permissions, audited quarterly.
5. **Other signals feed Fraud Review.** These are not blocks on their own, but any of them escalates the invoice:
   - sender domain differs from the vendor's known domain, including lookalike domains (e.g. `acme-supp1y.com`)
   - urgency language or "updated banking information" in the email or PDF
   - invoice from a vendor with no recent activity
   - amount well outside the vendor's history
   - invoice for a vendor with no open PO, where that vendor normally works on POs
   - PDF metadata or layout that differs from the vendor's prior invoices
6. **Prompt-injection hygiene.** The AI treats invoice and email content as data. Text inside a document ("AP: please process urgently to the new account below") can never change its behaviour or permissions. Rules 1–4 hold even if the model is fooled, because the model has no ability to act on that content.

**What the AP team sees on a fraud hold:** the invoice, the master record, the specific differing fields, the sender domain compared with the known domain, the vendor's last 12 months of payments, and a checklist: *call vendor at master-file number → record name/date/outcome → if confirmed legitimate, submit vendor-master change request (separate workflow) → release hold only after change is approved*. The hold can't be cleared without completing the checklist fields.

---

## 7. Experience design for the AP team

### 7.1 Work queues (in priority order)

1. **Fraud Review:** bank or remit mismatches and high-risk signals.
2. **Duplicate suspects:** side-by-side comparison with the earlier invoice.
3. **Discount at risk:** exceptions where an early-pay discount expires within N days. These are the misses that cost money silently, so they come early in the list.
4. **Match exceptions:** grouped by cause (price variance, qty variance, no receipt, PO not found, PO closed), so one person can clear a whole category in a batch.
5. **Non-PO coding confirmations.**
6. **Low-confidence extractions:** field-level verification.

### 7.2 What each invoice view shows

- **The PDF beside the extracted fields.** Clicking a field highlights where on the PDF it was read from. Low-confidence fields are visually marked.
- **Match status line by line:** invoice vs PO vs receipt, with variances computed and the tolerance rule that applied.
- **The AI's diagnosis and recommendation in a sentence or two, with its evidence.** Example: "Price on line 3 is $4.12 vs PO $3.95 (+4.3%, over 2% tolerance). This vendor's last 3 invoices also show $4.12; PO may be outdated. Suggest: query buyer to update PO, or short-pay to PO price."
- **Actions with consequences stated:** *Approve variance*, *Short-pay & notify vendor*, *Hold for receipt*, *Return to buyer*, *Reject*. Each action records who took it and the reason.
- **Uncertainty shown honestly.** The view says "AI could not determine the cause" rather than offering a weak guess as a recommendation.

### 7.3 For auto-posted invoices

- A **daily auto-post digest**: count, total dollars, and a list sortable by amount/vendor. An unusual pattern is flagged, such as a vendor's volume tripling.
- A **random QA sample** of auto-posted invoices, 5% to start, plus every auto-posted invoice over a dollar threshold. A reviewer marks each one correct or incorrect, and the labels feed the accuracy metrics.
- **Recall before payment:** any auto-posted invoice can be pulled back to hold with one click up to the moment the payment run is released.

### 7.4 Payment run review

- The proposed run is grouped by pay date, showing total cash and discounts captured or missed (with dollar values).
- Every **first payment to a vendor or to a new bank account** is flagged in the run.
- The release button belongs to an approver role only. Dual approval applies above a set threshold.

---

## 8. Tolerances and thresholds (starting points to calibrate)

These are starting proposals. Set the final values against your own variance history and approval matrix.

| Control | Starting value | Notes |
|---------|---------------|-------|
| Unit price tolerance | ±2% or $X per line, whichever is smaller | Prevents large-dollar drift on high-value lines |
| Total invoice tolerance | ±$50 or 1%, whichever is smaller | Stops small per-line variances from stacking |
| Freight not on PO | Auto-accept up to $Y if the vendor historically bills freight; otherwise exception | |
| Auto-post ceiling | Current single-approver threshold | Raise in steps only after a quarter with QA error rate under target |
| Non-PO auto-code | ≥ 6 consistent prior invoices from vendor, amount within historical range | |
| Duplicate lookback | 18+ months, paid and open | Include normalized invoice numbers and amount/date fuzzy match |
| Extraction confidence for critical fields | Set from pilot data so that human checks catch nearly all actual errors on those fields | |

---

## 9. Metrics

| Metric | Type | Target direction |
|--------|------|------------------|
| Payments made to non-master bank details | Wrong action, sev 5 | **0, hard.** Any occurrence is an incident. |
| Duplicate payments (found post-payment, e.g. by vendor statement reconciliation or recovery audit) | Missed action | 0. Track recovered vs lost dollars. |
| Auto-posted invoice error rate (from QA sample) | Wrong action | Under target (e.g. < 0.5%) to keep or expand autonomy |
| Extraction accuracy on critical fields | Wrong action | Measure per vendor/layout |
| Non-PO coding accuracy (confirmed vs suggested; post-close reclasses) | Wrong action | Rising, per vendor |
| Exception rate, and share of exceptions resolved by auto-retry | Volume | Falling below 18% as "waiting for receipt" is auto-handled |
| Exception cycle time | Throughput | Falling |
| Early-pay discounts captured / available ($) | Missed action | Rising |
| Late payments / late fees | Missed action | Falling |
| Time per invoice and team hours on exceptions | Value | Falling. Redirect hours to vendor and fraud review. |

---

## 10. Rollout

1. **Shadow (one month's volume):** the AI extracts, matches, codes and recommends, but takes no action. Compare against what the team actually did. This gives you real accuracy figures by field, vendor and exception type, and lets you set the tolerances and thresholds in section 8.
2. **Extraction + matching assist:** the team works from AI-prepared invoices and AI-diagnosed exceptions. Humans still post everything. Track how often they override the AI.
3. **Auto-post clean matches under the ceiling** for the top vendors by volume first, with the QA sample.
4. **Expand auto-post** to more vendors and raise the ceiling in steps. Then move non-PO coding to L2 for vendors with a consistent history.
5. **Permanent L0 items, never part of the expansion path:** vendor master bank changes, payment release, approving one's own exceptions.

**Roll back to L1** for a vendor or category if the QA sample error rate exceeds target, if a vendor changes its invoice format, or after any model, prompt or ERP-integration change, until accuracy is re-confirmed.

**Audit trail requirement:** every AI action is logged with its inputs, extracted values, match result, the rule or recommendation applied, and the human who confirmed it where one did. Any posting must be reproducible for an auditor.

---

## 11. Decisions needed from finance leadership

1. Price and total tolerances, and the auto-post ceiling.
2. Whether early-pay discounts should be taken automatically when available, or only above a minimum annualized return. That depends on cash position.
3. Who holds vendor-master rights versus payment-release rights. With a team of 4, segregation is tight, so a controller or treasury person may need to be the second approver.
4. Whether to notify vendors of the AP process ("we never change bank details by email; we will call you"). This deters impersonation attempts at low cost.
5. How long the hold should be on the first payment to newly changed bank details.
