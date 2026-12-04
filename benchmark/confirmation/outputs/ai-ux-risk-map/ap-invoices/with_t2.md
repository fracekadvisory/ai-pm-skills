# AI UX risk map: AI-assisted accounts payable (invoice capture, 3-way match, GL coding, payment scheduling)

**User and job.** A 4-person AP team at a mid-size distributor. Their job is to pay about 2,400 vendor invoices a month correctly, once, on time, to the real vendor's real account, and coded so the books close cleanly. The controller and treasury own payment release. Buyers and receiving own POs and goods receipts.

**Real example used.** No single invoice was provided, so the map uses the workflow given: invoice PDFs arrive, are matched to POs and goods receipts, coded to GL, and scheduled for payment. About 18% of invoices raise 3-way-match exceptions (~430 a month). There were two vendor bank-detail fraud attempts last year. Before build, walk through three real invoices end to end: one clean PO match, one exception, and one non-PO invoice. Mark where each one waited and who touched it.

**Assumptions (to confirm):**
- Invoices arrive mostly as PDF email attachments to a shared AP inbox, and some through a vendor portal.
- The ERP holds POs, goods receipts, the vendor master (including bank details) and the approval (DOA) matrix. Match tolerances (e.g. ±2% or $X price, quantity exact) are configured or can be.
- A meaningful share of invoices is non-PO (freight, utilities, services, rent), and these carry most of the GL coding judgment. The PO vs non-PO split is unknown.
- The AI vendor's service account can be given least-privilege ERP access: read POs, GRs and vendor master, and write draft invoices. It gets **no** vendor-master write and **no** payment release.
- Payments go out by ACH or check in scheduled payment runs.

## Workflow and risk map

T = time, M = money, Tr = trust (vendor relations, audit, internal confidence). L / M / H = low, medium, high.

| # | Step | Actor | AI role | Wrong-action cost (T/M/Tr) | Missed-action cost (T/M/Tr) | How noticed | Autonomy | Recovery |
|---|---|---|---|---|---|---|---|---|
| 1 | Intake: sort what arrives in the AP inbox (invoice, credit memo, statement, reminder/dunning, W-9, **bank-change request**, other) | AI | Classify the document and split multi-invoice PDFs | L / L / L (misfiled statement; a clerk re-sorts it) | **H / H / H** for a missed bank-change request or a missed credit memo (fraud path; overpayment) | Missed items surface only when the vendor chases, or after fraud | **Act and report**. Any bank, remit or payment-instruction content always routes to the vendor-master control (step 10) | Daily intake log by type. One-click reclassify, logged as a label. Unclassifiable documents go to the human queue |
| 2 | Extract header and line fields (vendor, invoice #, date, PO #, lines, qty, unit price, tax, freight, total, remit-to, bank details) | AI | Extract and validate arithmetic (lines sum to subtotal, tax, total) | M / M / L (misread amount or invoice #; usually caught by match or duplicate checks) | L / L / L | Match fails; arithmetic check fails | **Act and report** when arithmetic reconciles and key fields pass validation. Otherwise send to a human with specific fields highlighted | The PDF and the extracted fields sit side by side, with low-certainty fields highlighted ("check unit price, line 3"), never a % score. Corrections feed the extraction eval set. **Remit-to and bank fields on an invoice are never used for payment**; they are only compared against the vendor master |
| 3 | Identify the vendor in the vendor master | AI + rules | Match on vendor ID, tax ID, PO's vendor, sender domain | M / **H** / M (invoice attached to the wrong or a look-alike vendor; paid to the wrong party) | L / L / L (unmatched goes to a human) | Often silent until the real vendor chases | **Act and report** only when the PO's vendor and the document's identifiers agree. Otherwise **Suggest** | The vendor shown with the identifiers that matched. Look-alike names and domains (e.g. one-letter differences) and domains new for this vendor are flagged |
| 4 | Duplicate check (same vendor + invoice #, or same amount + date window, or re-sent PDF) | AI + rules | Hold suspected duplicates | L / L / L (a clerk releases a false hold in a minute) | M / **H** / M (duplicate payment; recovered slowly, if at all) | Silent until a vendor statement reconciliation or audit | **Act and report** (hold automatically) | The hold shows the earlier invoice side by side. Release needs a reason. **Prefer false alarms** |
| 5 | 3-way match: invoice vs PO vs goods receipt, within tolerances | ERP rules; AI maps lines | Deterministic match on clean lines. AI proposes line mapping where vendor SKU, description or unit of measure differs from the PO | M / **H** / M (AI-mapped line "matches" when it should not: paying for goods not received or at the wrong price; silent) | M / L / L (false exception: a clerk clears it) | Overpayment is silent until inventory variance or audit | Deterministic matches: **Act and report**. AI-inferred mappings (UoM conversion, fuzzy SKU): **Suggest**, until audits show they are reliable | The match view shows invoice, PO and GR lines side by side with differing cells highlighted. AI mappings are visibly marked as inferred. Tolerances are set by the controller, not the model |
| 6 | Resolve exceptions (~18%: price variance, qty short, GR not posted, freight or charges not on PO, PO closed) | AP clerk, with buyer or receiving | Diagnose the likely cause; draft the query to buyer or receiving; draft a short-pay or debit memo | L / M / M (wrong diagnosis sends the clerk down the wrong path) | M / L / L | Clerk sees it while working the exception | **Suggest** | The AI never edits a PO, posts a GR, accepts a variance or creates a debit memo. Its diagnosis cites the lines and records it used. The clerk picks the resolution and it is logged as an eval label |
| 7 | GL coding: PO invoices inherit PO coding; non-PO invoices need account, cost center, tax code | AI | Propose coding from vendor history and line descriptions | M / M / M (miscoding: misstated P&L or cost centers, capex expensed, use tax missed; found at close or audit) | L / L / L | Month-end review; audit; budget owner disputes | PO-inherited: Act silently. Non-PO recurring vendor whose coding has been the same for N months, under a $ threshold: **Act and report**. Everything else: **Suggest** | The coding shows its basis ("coded like this vendor's last 6 invoices"). Capex, 1099-reportable, use-tax and intercompany items always go to a human. Recoding is one click and logged |
| 8 | Route for approval (non-PO and over-tolerance invoices) per the DOA matrix | ERP workflow | Route to the right approver | L / L / M (wrong approver: delay; or an approver without authority) | L / M / M (approval skipped) | Approver queue; audit | **Act and report** using the DOA matrix as rules, not model judgment | The AI never approves. The approval record shows who approved what and when |
| 9 | Schedule payment (due date from terms, early-pay discounts, cash position) | AI proposes; AP builds the run; controller or treasury releases | Propose pay date and run membership | L / M / M (paid too early, lost float; paid late, lost discount or late fee, vendor friction) | L / M / M (invoice left out of a run: late) | Vendor chases; discount-capture report | Schedule proposal: **Act with confirmation** (AP reviews the run). **Release: human only, two people** | The run preview shows totals by vendor, and highlights first payments, vendors with bank details changed in the last 90 days, and payees with unusual amounts against history. Items can be pulled from the run before release |
| 10 | Vendor bank-detail changes and new vendors | Vendor master admin (not AP clerks), with treasury | **Detect only**: flag any document, email or invoice whose remit-to or bank details differ from the master, or that asks to change them; flag urgency and secrecy language and new or look-alike domains | L / L / L (a false flag costs a verification call) | **H / H / H** (payment to a fraudster; usually unrecoverable after a few days) | Discovered when the real vendor says it was never paid, often weeks later | **Human only** for any change. The AI may never edit vendor master data, and must never treat contact details in the request as a way to verify it | Mandatory call-back to a phone number already in the master or from an independent source, never one in the request. A second person approves the change. Payment hold on the first run after a change, plus notice to the vendor's previously known contact. **Prefer false alarms, strongly** |
| 11 | Post, pay and reconcile; review anomalies | AP / controller | Flag anomalies (vendor spend spike, round amounts, new vendor paid fast, invoice numbers out of sequence) | L / L / L | M / M / M | Review queue | Act and report (flags only) | Flags carry a reason. Clearing one needs a note. Positive pay with the bank, if not already in place |

### Preferred error

- **Steps 1, 4 and 10 (bank changes, duplicates, intake of payment instructions): prefer false alarms.** A false flag costs a verification call or a minute of review. A missed one costs the full invoice amount, often unrecoverable. The two fraud attempts last year are the reason. Tune for recall and measure misses on a sample of *unflagged* documents.
- **Step 5 (match): prefer false exceptions over false matches.** A false exception costs clerk time, which the AI is meant to save, but it is visible. A false match is a silent overpayment. Accept a higher exception rate on AI-inferred line mappings at first, rather than auto-passing them.
- **Step 7 (coding): prefer asking.** Miscoding is reversible but expensive to find at close. The AI codes alone only where history makes the answer close to certain.
- **Step 9 (scheduling): balanced.** Errors are visible in the run preview and cheap to fix before release.

**Why exception resolution (step 6) is "Suggest" and not "Act with confirmation".** A wrong diagnosis ("GR not posted, approve and wait") reads like a right one. With about 430 exceptions a month, a confirm button would be clicked through. The clerk choosing the resolution keeps the judgment, and the segregation of duties, with a person.

## Controls the AP team needs

1. **Least-privilege AI access.** The AI service account can read the PO, GR and vendor master and create draft invoices and holds. It cannot edit the vendor master, approve, change tolerances, or release payments. Enforce this in ERP roles, not in the prompt.
2. **Segregation of duties stays human.** The person who changes vendor bank details is not the person who builds or releases payment runs. Payment release needs two people.
3. **Out-of-band bank-change verification.** A call-back to a number already on file, a second approver, a hold on the first payment, and notice to the old contact. No exceptions for urgency.
4. **Tolerance and threshold settings owned by the controller.** Match tolerances, auto-code thresholds and "act and report" dollar limits are configuration with change logs.
5. **Full audit trail.** For every AI action, log what it saw, what it did, the model or version, and who later confirmed, overrode or undid it. Auditors will ask.
6. **Sampling audit of touchless invoices.** Each week, re-check a random sample (e.g. 3–5%) of invoices that went through with no human touch, plus every touchless invoice over a $ threshold. This is the check on everything set to Act and report.
7. **Shadow period.** Run 4–8 weeks with the AI proposing and the team doing the work as today. Compare outcomes before switching any step on.

## Trust moments

1. **The shadow-period scorecard.** Per step, AI vs team: extraction field accuracy, match agreement, coding agreement, duplicates and bank-change flags caught. The team decides here which steps to let the AI run. Show the disagreements, not just the agreement rate.
2. **The exception card.** Invoice, PO and GR side by side, the differing cells highlighted, the AI's proposed cause with the records it used, and inferred line mappings visibly marked. If this view is faster than today, clerks adopt it. If it hides the basis, they redo everything.
3. **The bank-detail flag.** It states exactly what differs ("Remit-to account on this invoice ends 4471; vendor master ends 0932; email domain registered 9 days ago") and blocks the invoice from any payment run until the step-10 process is complete. It never says "probably fine".
4. **The payment-run preview.** It is the last human checkpoint before money leaves, so it highlights changed-bank and first-time payees above everything else.

## What the product says it cannot do

Shown in the AP workspace and the onboarding guide:
- It does not change vendor bank details or verify that a change is real. People do, by phone, using numbers already on file.
- It does not release payments or approve invoices.
- It does not accept price or quantity variances, or edit POs or receipts.
- It does not code capex, 1099-reportable, use-tax or intercompany items on its own.
- It cannot detect fraud where a real vendor's email account has been taken over and the bank details on file have not changed in a way it can see. The call-back control covers that, not the AI.

## Over-reliance signal

- **Exceptions:** the share of AI-proposed resolutions accepted unchanged, and the median time per exception. Alert if acceptance rises and time per exception falls below about 30 seconds while downstream corrections rise (vendor credits, short-pay disputes, post-payment adjustments).
- **Extraction review:** the field-correction rate on human-reviewed invoices falls toward zero while the weekly touchless sample still finds errors. That means reviewers stopped looking.
- **Bank-change flags:** the share cleared without a logged call-back, or cleared in under 2 minutes. This should be zero. Any instance is a control failure, not a metric trend.
- **Coding:** the recode rate at month-end close on AI-coded invoices, compared with human-coded.

## Path to more autonomy

Increase one step at a time, per invoice segment, on evidence from the weekly sample and close results:
1. **After the shadow period:** touchless processing for PO invoices with deterministic 3-way matches under a $ threshold. Extraction and vendor ID on Act and report.
2. **After about 3 months of clean samples:** raise the touchless $ threshold. Move AI-inferred line mappings (UoM, SKU) to Act and report for vendors where they have been right in, for example, 98%+ of audited cases.
3. **Non-PO coding:** widen the recurring-vendor rule (fewer months of history, higher $ limit) only if AI-coded recode rates at close match or beat human-coded.
4. **Never moves:** vendor-master changes, payment release, variance acceptance and approvals stay human. The AI can get better at flagging them; it does not get to do them.

Expected effect, unknown until measured: if clean PO invoices are a large share of the 2,400, the team's time shifts from keying and matching to exceptions, vendor queries and controls. Measure touchless rate, cost per invoice, exception cycle time, discount capture and errors found in the sample.

## Open questions

1. What is the PO vs non-PO split, and what share of the 18% exceptions is each cause (price, quantity, missing GR, freight)? This decides where the AI saves the most time.
2. How did last year's two fraud attempts arrive (spoofed domain, compromised real vendor mailbox, phone)? Were they caught by a person or by luck? Design the step-1 and step-10 detection around those cases.
3. Who can edit the vendor master today, and is that separated from payment release?
4. What match tolerances are configured now, and are they applied the same way across buyers?
5. Is the company audited (lender covenants, PE owner, SOX-style controls)? If so, the auditors should review the AI's access and audit trail before go-live.
6. Does the ERP support draft invoices and holds through an API, or will the AI need to work through an intermediate AP automation layer?
