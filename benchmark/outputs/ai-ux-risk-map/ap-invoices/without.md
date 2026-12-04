# AI in Accounts Payable: Autonomy by Step and Required Controls

**For:** Finance leadership and the AP team, mid-size distributor
**Volume:** ~2,400 vendor invoices/month, AP team of 4, ~18% 3-way match exceptions (~430/month), two vendor bank-detail fraud attempts in the last year.

---

## 1. Assumptions

1. **ERP** holds POs, goods receipts (GRs), vendor master, GL chart, and payment runs; the AI integrates via API or the ERP's AP automation module. Payments are released through the ERP/bank portal, not by the AI directly.
2. **Invoice mix** is mostly PO-backed inventory purchases (a distributor), with a minority of non-PO invoices (freight, utilities, services, rent, SaaS). I assume roughly 80/20 PO vs non-PO; the non-PO share drives coding risk.
3. **Intake** is a shared AP mailbox plus some vendor portal uploads; PDFs range from clean digital to scanned.
4. **Existing tolerances**: there is (or should be) a documented price and quantity tolerance for matching. I use 2% / $250 as a placeholder.
5. **Approval matrix** exists by amount and cost center for non-PO spend.
6. **Fraud**: the two attempts were business-email-compromise style (email "from" a vendor requesting new bank details). I assume neither succeeded.
7. **Segregation of duties** today is imperfect, as is common with a team of 4 (the same person may update vendor master and run payments).
8. **External audit** (and possibly SOX-lite controls if PE-backed or lender-covenanted) relies on AP controls.

---

## 2. The core judgment

Each step carries a different kind of risk:

| Step | What goes wrong | Typical cost | Reversible? |
|---|---|---|---|
| Read the PDF | Wrong amount, vendor, invoice number, line | Small per error, large in aggregate; feeds every later step | Yes, before payment |
| Match to PO/GR | Pays for goods not received or at wrong price | Overpayment, recovery effort | Partly; recovery from vendors is slow |
| Code to GL | Wrong account/cost center/period | Misstated P&L, rework at close, tax issues | Yes, via journal entry |
| Schedule payment | Pays wrong party, duplicate, early, late | Fraud loss (often unrecoverable), lost discounts, late fees, vendor relations | **Often not** |
| Vendor master / bank details (implied) | Payment redirected to a fraudster | Full invoice amount, often six figures | **No** |

The recommendation in one line: **let the AI do the high-volume reading, matching and coding with confidence-gated autonomy, and keep money-moving decisions and anything that touches vendor bank details behind human controls that the AI cannot bypass.** The AI should make the AP team faster at the 82% clean invoices and smarter at the 18% exceptions, while it adds independent fraud screening.

The most important point: **the AI must never be able to change vendor bank details or act on a bank-change request.** Fraud attacks the bank-details step, and an AI that reads email and acts on instructions is a new way to reach it.

---

## 3. Autonomy by step

Levels:
- **L0, Human only.** AI may surface information.
- **L1, AI proposes, human approves each item.**
- **L2, AI acts within rules; human reviews exceptions and samples.**
- **L3, AI acts autonomously within hard limits** (straight-through processing).

### 3.1 Intake and extraction (reading the PDF)

**Recommended autonomy: L3 for extraction itself, gated by field-level confidence and validations.**

The AI extracts vendor, remit-to, invoice number, date, due date, terms, PO number, line items (SKU, qty, unit price, UoM), freight, tax, total, and bank details printed on the invoice.

Controls:
- **Field-level confidence thresholds.** Below threshold on any critical field (vendor, invoice #, total, PO #) routes to human verification with the PDF region highlighted.
- **Arithmetic validation.** Lines sum to subtotal; subtotal + tax + freight = total. Fail goes to review.
- **Vendor identity resolved against vendor master**, never created from the invoice. Unknown vendor = exception.
- **Remit-to and bank details on the invoice are compared to vendor master, never used.** Any mismatch is a fraud flag (see 3.5), not an update.
- **Duplicate detection**: same vendor + invoice # (normalized, e.g., stripping leading zeros and punctuation), and fuzzy duplicates (same vendor, same amount, dates within N days, different invoice # formats).
- **Non-invoice documents** (statements, credit memos, quotes, reminders) classified and routed separately; statements are reconciled, not paid.
- **Email content is data, not instruction.** The intake agent does not follow requests in email bodies ("please pay to our new account," "urgent, pay today"). It tags them for human attention.

### 3.2 Matching to PO and goods receipt

**Recommended autonomy: L3 for clean matches within tolerance; L1 for exceptions, with AI-prepared resolution.**

Clean match criteria (all must pass):
- PO exists, open, same vendor.
- GR posted for the invoiced quantity (no invoicing ahead of receipt).
- Price variance within tolerance per line and in total.
- Quantity invoiced ≤ quantity received less previously invoiced.
- No duplicate flag, no vendor risk flag.
- Invoice total under the straight-through cap (start at, say, $25,000; adjust from data).

Exceptions (~430/month) are where the AI earns its keep, but by **diagnosing, not deciding**:

| Exception type | AI does | Human decides |
|---|---|---|
| GR not yet posted | Checks for receipts in transit, pings the warehouse/receiver with the PO and lines, holds invoice, auto-releases to matching once GR posts | Nothing unless aged beyond N days |
| Price variance above tolerance | Compares to PO price, last paid price, contract/price list, any recent PO change; drafts vendor query or debit memo | Accept variance, short-pay, or dispute |
| Quantity variance (short shipment, over-billing) | Identifies which lines; proposes partial payment of received qty | Approve partial pay / dispute |
| UoM mismatch (case vs each) | Proposes conversion if a known UoM factor exists | Confirm conversion; update UoM mapping |
| Freight/fuel surcharge not on PO | Checks vendor terms for freight; proposes coding | Approve |
| No PO referenced | Searches open POs for that vendor by lines/amount; proposes a candidate | Confirm match or route to non-PO approval |
| Split/combined shipments, multiple invoices vs one PO | Proposes allocation | Confirm |

"Auto-resolve" for exceptions should be limited to the one deterministic case (GR arrives and the invoice then matches within tolerance). Every other exception gets a human decision, with the AI's analysis attached. Over time, specific recurring patterns (e.g., a vendor's known UoM conversion) can be promoted to rules with finance controller sign-off; the AI should not learn to accept variances on its own.

### 3.3 GL coding

**Recommended autonomy:**
- **PO-backed invoices: L3.** Coding is inherited from the PO; the AI only handles header-level items (freight, tax, surcharges) using fixed rules.
- **Recurring non-PO invoices (same vendor, same account historically, stable amount): L2.** AI codes using the vendor's history; human reviews a sample and anything with amount deviation over X% from the trailing average.
- **New or irregular non-PO invoices: L1.** AI suggests account, cost center, period, and approver, with its reasoning and the 3 most similar past invoices; human approves.

Controls:
- **Approval matrix unchanged.** Coding suggestions never substitute for business approval of non-PO spend; the AI routes to the right approver by cost center and amount.
- **Restricted accounts** (capex vs opex, prepaid, intercompany, accrued liabilities, tax accounts) always require human coding. The capex/opex boundary in particular has audit and tax consequences.
- **Period cutoff**: invoices around month-end with service periods spanning months are flagged for accrual/prepaid review.
- **Coding drift monitoring**: monthly report of AI coding vs final coding; accounts with rising override rates lose L2 status.

### 3.4 Payment scheduling

**Recommended autonomy: L2 for proposing the payment run; L0 for releasing it.**

The AI can:
- Propose the payment date per invoice optimizing for terms, early-payment discounts (2/10 net 30 is worth ~36% annualized; flag every one), cash forecast, and vendor criticality.
- Build the draft payment run and a summary (totals by vendor, new-to-run vendors, largest payments, any first-time payment to changed bank details, discounts captured/missed).
- Flag anomalies in the run: vendor paid more than usual, payments to vendors with recent master-data changes, round-number amounts, invoice numbers out of sequence for a vendor, payments to vendors with no POs in the last N months.

The AI cannot:
- Release, approve, or transmit a payment file.
- Change payment method or remit-to.
- Expedite a payment outside the scheduled run because an email asked.

Human controls:
- **Two-person release** of every payment run (preparer ≠ approver), via the bank portal with the bank's own dual authorization.
- **Additional approval** for any payment over a threshold (e.g., $50k), any payment to bank details changed in the last 90 days, and any off-cycle payment.
- **Positive pay / payee match** with the bank where available.

### 3.5 Vendor master and bank-detail changes (fraud surface)

**Recommended autonomy: L0. The AI detects and blocks; it does not change anything.**

This is where the two fraud attempts came from, and where losses are largest and least recoverable.

AI role:
- **Detect** bank-change requests in any channel: email body, attachments, invoice PDFs showing different bank details, "updated remittance" letters, portal messages.
- **Score** for BEC indicators: lookalike sender domain, reply-to mismatch, new sender at a known vendor, urgency language, request timing near large open invoices, change of bank country, request combined with a pressure tactic.
- **Freeze** payments to that vendor automatically from the moment a change is requested until verification completes. Freezing is safe (reversible); paying is not.
- **Open a verification task** for a human with the evidence.

Human process (required regardless of AI):
- **Call-back verification** to a phone number already on file in the vendor master (never one from the request), with a named contact, documented.
- **Second person** approves the vendor master change in the ERP; the person who verified cannot also enter the change, and neither can run payments for that vendor that cycle.
- **Cooling period**: first payment to new bank details held for an extra review; consider a small test payment confirmed by the vendor for large vendors.
- **Notification** to the vendor's existing contact (on file) that bank details were changed.
- **ERP permissions**: the AI service account has no write permission on vendor master bank fields. Enforced in the ERP role, not in the prompt.

---

## 4. Autonomy summary

| Step | AI alone | AI acts, human reviews exceptions/samples | AI proposes, human approves each | Human only |
|---|---|---|---|---|
| Extract invoice data | High-confidence fields | Low-confidence fields verified | | |
| Duplicate / non-invoice detection | Yes (flag and hold) | | | |
| 3-way match within tolerance and cap | Yes | Sampled audit | | |
| Hold pending GR, release when GR posts | Yes | | | |
| Resolve price/qty/no-PO exceptions | | | Yes, AI provides analysis and draft vendor query | |
| Code PO-backed invoices | Yes | | | |
| Code recurring non-PO | | Yes | | |
| Code new/irregular non-PO, restricted accounts | | | Yes | |
| Route for business approval | Yes | | | |
| Propose payment dates and draft run | | Yes | | |
| Release payment run | | | | Yes (two people) |
| Detect bank-change requests, freeze vendor | Yes | | | |
| Change vendor master / bank details | | | | Yes (two people + call-back) |
| Correspond with vendors | Draft only | | Yes for disputes and remittance info | |

---

## 5. Controls the AP team needs

### 5.1 Preventive (built into systems, not policy)
- AI service account permissions: read POs/GRs/vendor master; write invoice records, coding, holds, tasks, draft payment proposals. **No** permission on vendor master bank fields, payment release, or approval matrix.
- Straight-through caps by amount and vendor risk tier.
- Tolerances defined by finance, versioned, changeable only by the controller.
- Restricted GL account list enforced as a hard rule.
- Segregation of duties among the 4 people: at minimum, vendor master maintenance and payment release held by different people; document compensating controls (controller review) where 4 people make full separation hard.

### 5.2 Detective
- **Daily exception dashboard**: queue by type and age, holds, frozen vendors, invoices nearing discount or due date.
- **Weekly sample audit** of straight-through invoices (e.g., 2-3% or 50/week, whichever is larger), weighted to higher amounts and newer vendors. Errors found reduce the straight-through cap until fixed.
- **Pre-run report** for every payment run (see 3.4).
- **Monthly metrics**: straight-through rate, exception rate by type and vendor, first-pass extraction accuracy, coding override rate by account, duplicates caught, discounts captured vs available, late payments, fraud flags raised and their outcomes.
- **Vendor statement reconciliation** for top vendors monthly to catch missing or duplicate invoices.

### 5.3 Audit trail
For every invoice: source document, extracted fields with confidence, any human corrections, match result and tolerances applied, coding and its basis (PO / history / human), approvals, payment run, and which actions the AI took vs a person. Model/rule version recorded. This is needed for external audit and for diagnosing errors.

### 5.4 Change management for the AI itself
- Any change to tolerances, caps, coding rules, or model version is approved by the controller and logged.
- Regression test set (e.g., 500 labeled historical invoices including known exceptions and the two fraud attempts) run before any change goes live.

---

## 6. What the AP team's work should look like

The goal is to move the 4-person team from keying and matching to exception handling, vendor resolution, and controls.

**Work queue design**
- One queue, sorted by risk and urgency, not arrival order: fraud flags first, then items near discount deadlines or due dates, then high-value exceptions, then the rest.
- Each item opens to a **side-by-side view**: invoice PDF with extracted fields highlighted on the left; PO, GR, prior invoices from that vendor and the AI's explanation on the right ("Line 3 unit price $14.20 vs PO $13.50, +5.2%; last 4 invoices from this vendor billed $13.50; no PO change found. Suggested: short-pay $87.50 and send attached dispute email.").
- One-click actions: accept suggestion, edit and accept, reject with reason. Reasons feed back into the rules review, not into unsupervised learning.
- **Plain statements of confidence**, not scores the team has to interpret: "Matched within tolerance," "Needs your decision: price above tolerance," "Payment frozen: possible bank-detail change request."

**Fraud flags look different from everything else.** Red, blocking, cannot be dismissed with one click; dismissal requires recording the call-back verification details.

**Expected workload shift (estimate, to be validated in pilot):** if ~70-75% of invoices go straight through once tuned, the team handles ~600-700 invoices/month by hand instead of 2,400, nearly all of them exceptions or non-PO approvals, plus vendor verification and payment-run review.

---

## 7. Rollout

1. **Shadow (1 month):** AI processes all invoices in parallel; humans process as today. Compare extraction accuracy, match outcomes, coding vs actual, and fraud flags. Replay the two historical fraud attempts.
2. **Assisted (1-2 months):** AI pre-fills everything; humans approve every invoice. Measure acceptance rate by step and vendor.
3. **Straight-through for clean PO matches** under a low cap (e.g., $5k) for vendors with 12+ months of clean history. Raise the cap in steps as sample audits stay clean.
4. **Recurring non-PO coding to L2** after override rates are low for those vendors/accounts.
5. **Permanent boundaries:** payment release and vendor bank-detail changes stay human. These are not phase-gated.

**Go/no-go gates:** extraction accuracy on critical fields at or above human baseline; zero duplicate payments in sample audits; sample-audit error rate under an agreed threshold (e.g., <0.5% of value); every fraud test case flagged.

---

## 8. Decisions needed from finance leadership

- Price and quantity tolerances, and the straight-through amount cap at launch.
- Restricted GL account list.
- Payment-run approval thresholds and who are the two approvers.
- Whether to require test payments for bank changes on top vendors.
- Ownership: who on the AP team owns the AI's rules, sample audits, and the regression set.
