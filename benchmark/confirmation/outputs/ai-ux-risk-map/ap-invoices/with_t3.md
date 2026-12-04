# AI UX risk map: invoice capture, matching, coding and payment scheduling

**User and job.** A 4-person AP team at a mid-size distributor that processes about 2,400 vendor invoices a month (about 600 per person, or roughly 30 per person per working day). Their job is to pay the right vendor the right amount on the right date, with a record that holds up at audit, and never to pay a fraudster. Secondary users: buyers and receivers who resolve exceptions, approvers under the delegation of authority, and the controller at month end.

**Real example used.** No single invoice was shared, so the map follows the flow described: a PDF invoice arrives, is matched to the purchase order and goods receipt, coded to GL, and scheduled for payment. Two facts anchor the scores: about 18% of invoices (about 430 a month) fail 3-way match today, and there were two attempts last year to change a vendor's bank details. The next step should be to walk a real recent exception and one of the fraud attempts through this map.

**Assumptions** (to confirm):
- Invoices arrive by email and vendor portal as PDFs, some scanned.
- Most volume is PO-backed inventory purchases; a minority is non-PO (freight, utilities, services, rent).
- The ERP holds the vendor master, POs and receipts; payment is by ACH/wire through a bank file, with some checks.
- Matching tolerances exist today (for example a percent or dollar tolerance on price and quantity).
- The two fraud attempts were caught; I do not know how. If either got through or was caught late, controls at step 4 matter even more.

## Workflow and risk map

T = time, M = money, Tr = trust (vendors, auditors, the team's confidence). L / M / H = low, medium, high.

| # | Step | Actor | AI role | Wrong-action cost (T/M/Tr) | Missed-action cost (T/M/Tr) | How a mistake is noticed | Autonomy | Recovery |
|---|---|---|---|---|---|---|---|---|
| 1 | Invoice received; check for duplicates | System + AI | Split multi-invoice PDFs, ignore non-invoices (statements, quotes), flag likely duplicates (same vendor + invoice number, or same amount and date with a variant invoice number) | L / M / M (a real invoice held as a duplicate; paid late) | L / **H** / M (a duplicate paid) | Duplicate: vendor statement reconciliation or audit, months later. False hold: vendor chases | Act and report | Held invoices sit in a visible "possible duplicate" queue showing both documents side by side; one click to release |
| 2 | Read the invoice: vendor, invoice number, dates, PO number, lines, tax, freight, totals, remit-to details | AI | Extract fields from the PDF | M / M / L (misread amount, quantity or invoice number) | L / L / L (field left blank, goes to review) | Amounts: caught by step 5 match. Invoice number: not caught, and it silently weakens step 1 | Act and report | Field-level highlight on the invoice image; low-confidence fields are named ("check invoice number and freight") rather than given a score. Corrections are logged per vendor template |
| 3 | Identify the vendor in the vendor master | AI | Match name, address, tax ID, PO's vendor | M / **H** / M (invoice posted to the wrong vendor, possibly paid to them) | L / L / L (unmatched; goes to review) | Wrong vendor's statement doesn't reconcile; often late | Act and report only when the PO's vendor and the extracted vendor agree; otherwise Suggest | Disagreement between PO vendor and invoice vendor is an exception, never auto-resolved |
| 4 | Compare remit-to and bank details on the invoice (and in the email) to the vendor master | AI + system | Flag any difference, and any change-request signal: new bank, "we've changed banks", urgent payment language, sender domain that differs from or resembles the vendor's | L / L / L (a false flag costs one callback) | **H / H / H** (payment redirected to a fraudster; usually unrecoverable) | Only when the real vendor chases payment, typically 30+ days later | Act and report: flag and **hard-hold** the invoice from payment. Changing the vendor master: **human only, AI has no write access** | Hold is lifted only by recording an out-of-band verification: a call to a phone number already in the vendor master (never one from the invoice or email), by someone other than the person who received the request, with a second person approving the vendor master change |
| 5 | 3-way match: invoice vs PO vs goods receipt | System rules + AI | Deterministic match on price and quantity within tolerance. AI proposes line pairings where descriptions, units of measure or partial receipts don't line up exactly | M / M / M (a wrong line pairing passes; overpayment within or near tolerance) | M / L / L (a good invoice sent to exceptions; more work) | Overpayment: vendor statement, margin review, audit. False exception: AP time | Clean deterministic match within tolerance: Act and report (after the shadow period below). AI-proposed line pairings: Suggest | Every auto-matched invoice shows the PO and receipt lines it matched and the variance used. Reversal before payment run is one click |
| 6 | Resolve exceptions (~430/month): price variance, short receipt, missing receipt, no PO, over-tolerance freight | AP + buyer/receiver | Classify the likely reason, show the evidence, draft the query to the buyer, receiver or vendor | L / M / M (wrong reason given; the team chases the wrong person) | L / L / L | AP notices when the reply doesn't fit | Suggest | AP sends or edits the query; the resolution chosen is recorded as a label for the classifier |
| 7 | Code to GL (and cost center, tax) | AI | PO invoices: inherit coding from the PO line. Non-PO invoices: suggest coding from that vendor's history and the invoice text | L / M / M (misstated expense; capex coded as expense; wrong tax treatment; reclasses at close) | n/a | Month-end review, reclasses, audit | PO-inherited: Act silently. Non-PO with a stable history (same coding on most recent invoices from that vendor, same amount band): Act and report. Everything else, and anything that may be capital, prepaid or intercompany: Suggest | Coding shows its basis ("same as last 6 invoices from this vendor"); one-click change; changes feed back into the suggestion |
| 8 | Approval under delegation of authority | Approvers | Route to the right approver; AI adds a one-line summary and any flags | M / L / M (routed to the wrong approver; delay) | L / M / M (an invoice skips a required approval) | Approver or audit | Act and report for routing; approving is **human only** | Routing rules are deterministic from the DOA matrix; the AI cannot mark an invoice approved |
| 9 | Schedule payment: pick the date per terms and early-pay discounts | AI | Propose the pay date; prefer discount capture where terms allow and cash policy permits | L / M / L (paid early, losing float; or late, with fees) | L / M / M (missed discount; late payment strains a supplier) | Discount-captured report, vendor calls | Act and report within a fixed policy (pay on due date, or on discount date where the discount beats the set threshold) | Scheduled dates visible and editable until the run is built |
| 10 | Build and release the payment run (bank file) | AP + controller | None, except a pre-release check: any invoice in the run with an open flag, a bank detail changed in the last N days, a vendor first paid in the last N days, or an amount far above that vendor's usual | n/a for the release itself; check false alarms L / L / L | **H / H / H** if a held or suspicious item slips into the file | Bank rejection; vendor chasing; fraud discovered late | **Human only**, two-person release (preparer and approver are different people). Pre-release check: Act and report | Items failing the check are pulled from the run automatically and listed; the releaser must clear each with a reason |
| 11 | After payment: statement reconciliation, duplicate audit, close | AP | Match vendor statements to paid invoices, surface unapplied credits and possible duplicates paid | L / L / L | M / M / L | Periodic | Suggest | Findings go to a queue; recovery is a human action with the vendor |

**Preferred error, per step.**
- **Step 4 (bank details) and step 10 (pre-release check):** prefer false alarms, by a wide margin. A false flag costs one callback, about 5 minutes. A miss costs the full payment, which in vendor bank-change fraud is often a large invoice or several, and is rarely recovered. Two attempts in a year means this is not hypothetical. Tune for catching every difference, not for low noise.
- **Step 1 (duplicates):** prefer false holds. A held real invoice is paid a few days late; a paid duplicate has to be clawed back.
- **Step 5 (matching):** prefer sending to exceptions over a wrong pass. The 18% exception rate is the cost the team already pays; the AI should cut it by making exceptions faster to resolve and by pairing lines better, not by loosening tolerances.
- **Step 7 (coding):** errors are cheap individually and caught at close, so the AI can act on recurring, stable vendors; the preference flips to suggesting wherever a wrong code changes the balance sheet (capex, prepaid) or tax.

## How much the AI should be allowed to do, in summary
- **Acts on its own (and reports):** splitting and classifying documents; field extraction; duplicate holds; vendor identification when the PO agrees; clean 3-way matches within existing tolerance (after the shadow period); GL coding inherited from POs or from a stable vendor history; routing to approvers; proposing pay dates within policy; pulling flagged items from a payment run.
- **Suggests, a person decides:** line pairings that are not exact; exception reasons and vendor or buyer queries; non-routine GL coding; anything possibly capital, prepaid or intercompany; post-payment recovery.
- **Never, at any phase:** changing vendor master data (bank details, remit-to, tax ID, new vendors); approving an invoice; releasing a payment run; lifting a bank-detail hold; loosening match tolerances.

## Controls the AP team needs
1. **Segregation of duties for the AI's own account.** The AI's service account can read the vendor master and write draft invoice records and holds. It cannot write vendor master fields, approve, or release payments. Treat it like a junior clerk with no signing authority.
2. **Vendor master change control, independent of the AI.** Any bank or remit-to change requires an out-of-band call to the number already on file, done by someone other than the person who received the request, plus a second approver. A recorded cooling-off period (for example, the first payment to new bank details is held for review) catches changes that slipped through.
3. **Invoices and emails are untrusted input.** A PDF or email can contain text written to steer the AI ("updated payment instructions below", or hidden text). The extraction step returns fields only and has no ability to take actions; any remit-to text on an invoice is compared to the master, never used to pay.
4. **Pre-release payment check** (step 10) with two-person release, and positive pay with the bank if not already in place.
5. **Audit trail per invoice:** what the AI extracted, matched and coded, the basis it showed, and who accepted or changed each item. Auditors will ask for this.
6. **Sampling of touchless invoices:** a weekly random sample of auto-matched, auto-coded invoices reviewed in full by AP, with the error rate tracked. This is the evidence that keeps autonomy where it is or raises it.
7. **Kill switch:** AP lead can turn any step back to Suggest in one setting, for all vendors or one vendor, without engineering help.

## Trust moments
1. **The review screen for an extracted invoice.** The invoice image beside the extracted fields, with each field highlighted where it came from, and the two or three fields the AI is unsure of named. If the team has to hunt for where a number came from, they will re-key everything and the product saves nothing.
2. **The bank-detail hold.** Shows the old and new details side by side, the signals that fired (new account, sender domain differs, urgent wording), and the verification steps required to lift it, with fields to record who called, which number, and when. The screen should make skipping the callback harder than doing it.
3. **The first month-end close.** The controller sees how many invoices were touchless, the sample-review error rate, reclasses traced to AI coding, and duplicates caught. This is where the AP lead decides whether to widen autonomy.
4. **An auto-matched invoice someone questions.** One click shows exactly which PO and receipt lines it matched and the tolerance applied. A match the team can't explain undermines every other auto-match.

## What the product says it cannot do
In the AP workspace, stated where the action happens:
- It does not verify that bank details are genuine; it only detects that they differ from the vendor master or that a request looks like a change. Verification is a phone call by a person.
- It cannot change vendor records, approve invoices or release payments.
- It reads what is on the invoice; it does not know about side agreements, verbal price changes or credits not yet issued.
- Its GL suggestions for non-PO invoices are based on past coding for that vendor; it does not decide capitalization or tax treatment.
- Scanned or handwritten invoices are read less reliably; the screen names the fields to check.

## Over-reliance signal
- **Exception and coding approvals:** per AP team member, weekly: acceptance rate of AI suggestions, median seconds spent on the review screen, and downstream errors (month-end reclasses traced to accepted AI coding, vendor statement discrepancies on AI-matched invoices). Alert when acceptance rises above roughly 95% while review time falls under about 15 seconds and reclasses or discrepancies rise in the same period. That combination means suggestions are being accepted without reading.
- **Bank-detail holds:** share of holds lifted without a recorded callback to a number on file, and median time from hold to release. Target for the first is zero; any instance is reviewed by the controller. A falling time to release with no change in callback records suggests the callback is being skipped or back-filled.
- **Touchless sample:** error rate in the weekly random sample of auto-processed invoices. A rising rate with no one noticing in the normal flow is the clearest sign the team has stopped looking.

## Path to more autonomy
1. **Shadow (4 to 6 weeks):** the AI extracts, matches and codes every invoice, but the team processes as today. Compare AI output to what the team did, by step and by vendor. This sets the error baseline without risk.
2. **Assisted:** AI output pre-fills the review screen; everything is confirmed by a person. Measure edit rate per field and per vendor.
3. **Touchless for clean PO matches:** turn on Act and report for invoices that are exact 3-way matches within tolerance, from vendors with no bank change in the last 90 days, under a dollar cap set by the controller. Condition: field error rate on amounts and invoice numbers at or below the human baseline in the shadow data, and no duplicate misses.
4. **Raise the cap and widen vendor coverage** in steps, each after 4 weeks of weekly sample error rate at or below baseline.
5. **What does not move:** step 4 and step 10 stay human-controlled permanently. Vendor master changes, approvals and payment release never become AI actions.

## Open questions
- How were last year's two fraud attempts caught, and at which step? This tells us whether the current control is a process or a person's instinct.
- What are the current match tolerances, and how much of the 18% is inside a reasonable tolerance vs genuine discrepancy (missing receipts, price changes not on the PO)? If most exceptions are missing receipts, the fix is upstream at the dock, not in AP.
- What share of volume is non-PO, and which vendors? That decides how much coding the AI can do on its own.
- Is the company subject to SOX or a lender audit with specific control requirements over AP?
- What dollar cap would the controller accept for touchless payment to start?
- Is positive pay already in place with the bank?
