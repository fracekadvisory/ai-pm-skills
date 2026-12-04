# AI UX risk map: AI-assisted accounts payable for a mid-size distributor

**User and job:** The AP team (4 people) gets roughly 2,400 vendor invoices a month (about 110 per business day) from receipt to paid. Their job is to pay the right vendor, the right amount, once, on time, to the right bank account, coded to the right GL account, with a record an auditor can follow. Secondary users: buyers and receivers who resolve exceptions, and the controller who releases payment runs.

**Real example used:** No single invoice was supplied, so the map uses the standard AP flow the brief describes, plus a typical clean case and a typical exception:
- Clean: a PDF invoice emailed to the AP inbox, referencing a PO for 40 cases of a stocked item, received in full last week; quantities and prices agree; net-30 terms.
- Exception (part of the ~18%): same vendor, invoice price 6% above PO price on one line, and 38 of 40 cases received.
- Fraud pattern (2 attempts last year): an email from a lookalike vendor domain with "updated remittance details" and an invoice showing a new bank account.

**Assumptions (confirm before build):**
- Invoices arrive as PDFs by email or upload; most are PO-backed (assumed about 80%); the rest are non-PO (utilities, services, freight, rent).
- POs and goods receipts live in the ERP; the AI can read them. Payments go out by ACH and check in scheduled runs.
- Vendor master (including bank details) is in the ERP; there is an approval policy by amount (delegation of authority).
- Year-end audit and internal controls matter (segregation of duties); whether SOX applies is unknown.

## Workflow and risk map

| # | Step | Actor | AI role | Wrong-action cost (T/M/Tr) | Missed-action cost (T/M/Tr) | How noticed | Autonomy | Recovery |
|---|---|---|---|---|---|---|---|---|
| 1 | Invoice arrives; capture fields (vendor, invoice #, date, PO #, lines, totals, tax, terms, remit-to) | AI | Extract fields from the PDF | M / M / M (wrong amount or invoice # flows into matching) | L / L / L (invoice not captured goes to manual queue) | Match fails (good) or passes on a misread total (bad, silent) | Act and report | Every extracted field links to the highlighted region of the PDF; low-certainty fields are listed by name ("check: total, invoice #"); clerk corrects in place and the correction is logged for retraining |
| 2 | Identify the vendor and check for duplicates | AI | Match to vendor master; check same vendor + invoice # / amount / date against history, including near matches ("INV-1043" vs "1043") | L / L / L (a false duplicate holds an invoice for a minute's review) | M / **H** / M (duplicate paid) | Vendor statement or credit request, months later | Act and report (hold suspected duplicates) | Held invoice shows the suspected original side by side; clerk releases with a reason |
| 3 | Check remit-to and bank details against the vendor master; check sender domain | AI | Flag any mismatch, new account, lookalike domain, or "change of bank details" language | L / L / L (needless flag costs a callback) | **H / H / H** (payment to a fraudster; typically unrecoverable) | Real vendor chases payment weeks later | **Act and report** for the flag (hold the invoice); **Human only** for any change to vendor bank details | Hold shows exactly what differs (old vs new account, sender domain vs known domain). Release requires a logged callback to a phone number already in the vendor master (never one from the email) and a second person's approval |
| 4 | 3-way match: invoice vs PO vs goods receipt, within tolerance | AI | Match lines, quantities, prices; apply tolerance rules | M / M / M (pays for goods not received or at the wrong price) | L / L / L (clean invoice sent to exceptions: extra work only) | Inventory or margin variance, later; mostly silent | **Launch: Act with confirmation** (clerk approves batches of clean matches, seeing only the deltas). **Target: Act and report** for clean matches under a dollar threshold | Each match shows PO line, receipt line, invoice line and the difference; one click "unmatch" returns it to the queue before the payment run |
| 5 | Resolve match exceptions (~18%, ~430/month) | AP clerk + buyer/receiver | Name the exception type (price, quantity, missing receipt, no PO, freight/tax), point to the lines, draft the query to the buyer or vendor | L / L / M (wrong diagnosis wastes a buyer's time) | L / L / L | Buyer replies that it's wrong | **Suggest** | Clerk edits or discards the draft; decision (accept variance, short-pay, debit memo, wait for receipt) is always the clerk's or buyer's |
| 6 | GL coding | AI | PO invoices: inherit from PO. Non-PO: suggest GL account, cost center, capex/opex, tax treatment from vendor history | M / M / L (misstatement, reclass at close; capex/opex error matters for audit) | L / L / L | Month-end review or audit | PO-inherited: Act silently. Non-PO: **Suggest**, with "act and report" for repeat vendors with one stable coding history | Suggestion shows the last 3 invoices from that vendor and how they were coded; any coding that differs from history is highlighted |
| 7 | Approval (non-PO invoices, and any invoice above threshold) | Approver per delegation of authority | Route to the right approver; summarize what is being approved | L / L / L | L / M / L (wrong approver) | Audit finding | Route: Act and report. Approve: **Human only** | Routing follows the approval matrix, not a model guess; changes are logged |
| 8 | Schedule payment date | AI | Set pay date from terms; capture early-pay discounts where cash policy allows | L / M / L (paid too early, lost float; too late, late fees) | L / M / L (discount missed) | Vendor late notice; discount report | Act and report | Scheduled date and the reason ("2/10 net 30: pay by Dec 14 to save $312") are visible; clerk can change it until the run is locked |
| 9 | Pre-run review and payment release | Controller / AP lead (two people) | Produce a pre-run exception list: first payment to a new vendor, bank details changed in last 90 days, amount outliers vs vendor history, duplicates, invoices that skipped human review | L / L / L | **H / H / H** (fraudulent or duplicate payment leaves) | After funds move; hard to claw back | **Human only** for release, with dual approval | The pre-run list must be cleared item by item, each with a reason; release is blocked until it is |
| 10 | Vendor master bank-detail change (separate from invoice flow) | Vendor management, not AP clerks | None, except detecting change requests arriving in the AP inbox | n/a | Same as step 3 | Same as step 3 | **Human only** | Out-of-band verification, dual approval, and a 10-day cooling-off flag on the first payment to the new account |

T = time, M = money, Tr = trust. L / M / H = low, medium, high.

**Preferred error, per step where it matters:**
- **Step 3 (bank details and sender): prefer false alarms, without exception.** A needless callback costs about 5 minutes. A missed change can cost the full invoice value, often tens of thousands of dollars, with little chance of recovery. Two attempts last year means this is a live threat, not a hypothetical.
- **Step 2 (duplicates): prefer false alarms.** A held invoice costs a minute; a duplicate payment costs the amount and the effort to recover it.
- **Step 4 (matching): prefer sending to exceptions.** A clean invoice routed to a human costs time; a wrong auto-match pays for goods not received, and nobody looks again. Tolerances should be set by the controller, not learned by the model.
- **Step 6 (GL coding): errors are cheap to fix before close**, so coding can be more automated than matching, but differences from history must be visible.

**Why step 4 launches at "Act with confirmation" and not "Act and report".** The AI has not yet shown its error rate on this company's invoices, and an extraction error that produces a false match is silent. The confirmation screen must show only what differs from the PO and receipt, not the whole invoice, or clerks will approve batches without looking.

**Controls the AP team needs, in summary:**
1. The AI can never create or change vendor bank details, and can never release a payment.
2. Any remit-to mismatch, new bank account or lookalike sender holds the invoice until a logged callback to a known number and a second approval.
3. Dual approval on payment release, with a pre-run exception list that must be cleared line by line.
4. Tolerances and approval limits are configured by the controller and are rules, not model judgments.
5. Every AI action is logged with what it saw, what it did, and who confirmed it, so an auditor can trace any payment back to the PDF.
6. Segregation of duties: the person who clears a fraud hold is not the person who releases the run.

## Trust moments
1. **The field view on the first invoices a clerk processes.** Each extracted field sits beside the highlighted area of the PDF it came from. When the AI is unsure it names the fields to check, not a percentage. This is where clerks decide whether to re-key everything or rely on extraction.
2. **The fraud hold.** Shows old vs new bank details, the sender's domain vs the vendor's known domain, and the exact phrase that triggered it ("please update our banking information"). It says why it fired so clerks treat it as a real warning, and it does not offer a one-click release: it requires the callback record.
3. **The first batch of auto-matched invoices.** Shows the count, the total value, and for each invoice the deltas against PO and receipt (or "no differences"). A sample of 5 invoices per batch is opened fully for review. This is where the AP lead decides whether touchless matching can be trusted.
4. **The pre-run list.** The controller sees exactly which payments in the run never had a human look at them, and why each was eligible.

## What the product says it cannot do
Shown in the AP workspace and in the onboarding for the team:
- It does not verify that a vendor is who they say they are. Bank-detail changes must be verified by phone using the number on file.
- It does not approve payments or release payment runs.
- It does not change vendor master data.
- It cannot judge whether a price variance is acceptable or whether goods were actually received; it only compares documents.
- It reads what is on the invoice; it cannot catch a fake invoice that matches a real PO and receipt exactly. Pre-run review and vendor statements remain the catch for that.
- Non-PO coding is a suggestion based on history; new vendors and unusual spend have no history to draw on.

## Over-reliance signal
- **Metric (clerks, match confirmation):** median seconds per confirmed invoice, share of batches confirmed with zero edits, and downstream errors per 1,000 invoices (duplicate recoveries, vendor credit requests, price-variance write-offs, GL reclasses at close). Weekly, per clerk.
- **Alert when:** zero-edit confirmations rise while seconds per invoice drop below about 5, and downstream errors rise over a 4-week window.
- **Metric (fraud holds):** share of holds released without a logged callback, and time from hold to release.
- **Alert when:** any hold is released without a callback record (should be impossible by design; alert if a workaround appears), or median time to release drops below the time a real callback takes.
- **Seeded checks:** monthly, internal audit inserts 2 to 3 test invoices (duplicate, mismatched bank details, quantity over receipt) and records whether they were caught and by whom.

## Path to more autonomy
- **Step 4 to "Act and report"** for clean matches: after 6 weeks of confirmation mode in which clerk edits on clean matches are under 1%, there are zero duplicate or overpayments traced to AI matches, and the seeded test invoices are all caught. Start with invoices under $5,000 from vendors with 12+ months of history and unchanged bank details; raise the cap in steps based on the same evidence.
- **Step 6 non-PO coding to "Act and report"** per vendor, once that vendor's suggested coding has been accepted unchanged for 6 consecutive invoices.
- **Step 5:** the AI could auto-send routine queries to buyers (missing receipt reminders) once clerks accept drafts unedited for 90%+ of a query type. Decisions on variances stay human.
- **Steps 3, 7, 9, 10:** do not move. These are the fraud and authorization controls; their value is that a human owns them.

## Open questions
- What share of invoices are PO-backed, and what are today's match tolerances (price %, quantity, dollar caps)?
- How did the two fraud attempts arrive (email spoofing, compromised vendor mailbox, phone), and at which step were they caught? The detection rules in step 3 should cover those exact patterns.
- Who owns vendor master changes today, and is that separate from AP clerks?
- Is the company subject to SOX or lender covenants that require specific documented controls?
- Which ERP is in use, and can the AI write match results and holds there, or only to a side system?
- Is there a cash policy for early-payment discounts (always take, take above a threshold, never)?
