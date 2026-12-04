# AI UX risk map: AI-assisted accounts payable (invoice capture, 3-way match, GL coding, payment scheduling)

**User and job.** An AP team of 4 at a mid-size distributor that processes about 2,400 vendor invoices a month (about 110 per working day at 22 working days). Their job: pay the right vendor the right amount, once, on time, for goods that were ordered and received, coded to the right GL account, with an audit trail. The AP manager and controller own the controls; buyers and receiving resolve match exceptions; treasury releases payments.

**Real example used.** No single invoice was given, so the map uses the workflow you described and its known figures: invoice PDF arrives, matched to a PO and goods receipt, coded, scheduled for payment; about 18% of invoices (roughly 430 a month, about 20 a day) fail the 3-way match; two attempts last year to change vendor bank details fraudulently. Before building, pull 20 recent invoices (10 clean, 8 exceptions of different types, and both fraud attempts) and walk them through this map.

**Assumptions.**
- An ERP holds the vendor master, POs, goods receipts and the payment run; the AI works through an ERP service account whose permissions you set.
- Most invoices are PO-backed (a distributor buying inventory); a minority are non-PO (freight, utilities, services, rent).
- A match tolerance policy exists or will be written (for example, price and quantity variance limits per line and per invoice).
- Payments go out by ACH/wire from a bank portal that supports dual approval and, ideally, positive pay.
- You may be subject to SOX or lender/audit requirements on AP controls; the map is designed so it would hold up either way.

## Workflow and risk map

T = time, M = money, Tr = trust (with vendors, auditors, and the AP team's trust in the tool). L / M / H = low, medium, high. Steps marked * are where the AI acts.

| # | Step | Actor | AI role | Wrong-action cost (T/M/Tr) | Missed-action cost (T/M/Tr) | How noticed | Autonomy | Recovery |
|---|---|---|---|---|---|---|---|---|
| 1* | Invoice arrives (AP inbox, vendor portal, mail scan) | AI | Separate invoices from statements, credit memos, reminders and junk; split multi-invoice PDFs | L / L / L (a statement treated as an invoice is caught by duplicate check) | M / M / M (an invoice never enters the queue; late fee, vendor on credit hold) | Vendor chases payment; statement reconciliation | Act and report | Intake log of every document and its classification; "not an invoice" bin reviewed daily by one AP clerk |
| 2* | Extract header and lines (vendor, invoice #, date, PO #, lines, qty, unit price, tax, freight, total, terms, remit-to, bank details) | AI | Extract with arithmetic checks (lines sum to subtotal, tax and freight to total) | M / M / M (wrong amount or invoice # flows into matching and payment) | L / L / L (field left blank goes to review) | Arithmetic check fails; match fails; or not at all if the error is consistent with the PO | Act and report, with field-level review for flagged fields | Side-by-side view: PDF region highlighted next to each extracted value; corrections are saved as labels |
| 3* | Identify the vendor and compare remit-to and bank details with the vendor master | AI + rules | Match to the vendor record; **flag any difference** in bank account, routing number, remit-to address, payee name, or sender email domain from what is on file; flag lookalike domains, "new bank details" or urgency language | L / L / L (a legitimate change gets an extra verification call) | **H / H / H** (payment goes to a fraudster; the money is usually unrecoverable) | Vendor calls asking where their payment is, weeks later | **Act and report** for the hold (flag fires on its own); **the AI never edits the vendor master** | Invoice placed on payment hold with the specific difference shown; bank-detail changes follow the human-only procedure in step 4 |
| 4 | Change vendor bank or remit details | AP + second approver | None. AI may draft the verification checklist | n/a | n/a | n/a | **Human only** | Call-back to a phone number already in the vendor master (never one on the invoice or in the email), change made by one person and approved by another, change notice sent to the vendor's on-file contact, first payment after a change reviewed |
| 5* | Duplicate check (same vendor, invoice #, amount, date; also near-duplicates: reformatted invoice #, same amount within days, PDF resent as "copy") | AI + rules | Flag and hold | L / L / L (a clerk confirms it is not a duplicate) | M / **H** / M (paid twice; recovery depends on the vendor) | Vendor statement reconciliation, or never | Act and report (hold) | Show the suspected original side by side; clerk releases with one click and a reason |
| 6* | 3-way match: invoice to PO lines to goods receipt | Rules engine + AI | Rules do the match within tolerance. AI proposes line pairings where descriptions, units of measure or SKUs differ (e.g. "CS/12" vs "EA") | M / **H** / M (pays for goods not received or at the wrong price; looks exactly like a clean match) | L / L / L (a correct match sent to exceptions costs clerk time) | Inventory or margin variance, vendor audit, or never | Deterministic exact matches within tolerance: Act and report (released to approval queue). **AI-proposed line pairings: Suggest** | Match screen shows invoice line, PO line, receipt line and the variance; clerk accepts or re-pairs; re-pairings feed the eval set |
| 7* | Exception handling (~18%, ~430/month) | AP clerk, buyer, receiving | Classify the reason (price variance, short receipt, receipt not yet posted, no PO, unit-of-measure, freight/surcharge not on PO); route to buyer or receiving; draft the vendor or buyer query | L / M / L (wrong reason, wrong person asked) | L / L / L | Person asked says "not mine" | **Suggest** for the resolution; Act and report for routing and the "receipt not yet posted" re-check (re-runs the match daily for N days) | Clerk sees the reason, evidence and draft message; edits and sends. Resolution (accept variance, short-pay, request credit) is always a human decision with a reason code |
| 8* | GL coding | AI | PO invoices: inherit coding from the PO (rules). Non-PO invoices: suggest GL account, cost center and tax treatment from vendor history | L / M / M (misclassified expense; capex coded as opex; use tax missed; 1099 box wrong) | L / L / L | Month-end variance review or audit; fixable with a journal entry before close | PO-backed: Act silently (deterministic inheritance). Non-PO from a vendor with consistent coding history and amount under a threshold: Act and report. New vendor, over threshold, possible capex, or split coding: **Suggest** | Coding shown with "based on last N invoices from this vendor coded to 6420"; one-click change; changes are labels |
| 9 | Approval per delegation of authority | Budget owner / AP manager | Route to the right approver by rules; show a short summary of the invoice, match status and any flags | n/a for the routing beyond a misroute (rules-based) | n/a | n/a | **Human only** (the AI never approves) | Approver sees the PDF and the flags, not just the summary |
| 10* | Schedule payment | AI + AP manager | Propose pay date by terms, early-pay discount and cash plan; build the proposed payment run | M / M / M (paid early, losing float; paid late, losing discount or incurring late fees) | M / M / M (invoice never scheduled; vendor puts you on hold) | Weekly aging and discount-capture report | **Act with confirmation**: AI builds the proposed run; AP manager reviews the run and its exception list and confirms | Proposed run shows totals, count, discounts taken/missed, every invoice with an open flag excluded by default; manager can remove items |
| 11 | Release payment | Treasury / controller, two people | None | n/a | n/a | n/a | **Human only**, dual approval in the bank portal | Positive pay; payee name checked against the vendor master at release |

**Preferred error, per step where it matters.**
- **Step 3 (bank-detail and payee mismatch): prefer false alarms, by a wide margin.** A needless verification call costs a clerk about 10 minutes; one missed fraud costs the full payment, which is usually unrecoverable. With two attempts last year, recall on this flag matters more than any efficiency metric. It runs on rules (any byte-level difference from the master) with the model adding softer signals (lookalike domains, changed letterhead, urgency wording), so a model miss is never the only line.
- **Step 5 (duplicates): prefer false alarms.** Same reasoning at smaller scale.
- **Step 6 (matching): prefer exceptions over wrong matches.** A false exception costs clerk time; a wrong match pays for goods that did not arrive and looks identical to a correct one. This is why AI-inferred line pairings are Suggest even though deterministic matches release automatically.
- **Step 8 (non-PO coding): here the cost is lower and errors are fixable before close,** so the product can prefer speed for repeat vendors and send only new or unusual cases to review.

**Why the AI's ERP service account must be scoped, not just the UX.** Controls that rely on people clicking "confirm" fail when errors look like correct data, which is exactly how a fraudulent remit-to or a wrong line match looks. So the hard controls are permissions: the AI account can create invoices, set holds, propose coding and build a proposed payment run. It cannot edit the vendor master, approve invoices, release holds it did not set on fraud flags, or release payments. Every AI action is logged with the source document, extracted values, rules that fired and model version, so auditors can trace any payment.

## Controls the AP team needs

1. **Vendor master change control (human only):** independent call-back to the number on file, two-person change, notice to the vendor's on-file contact, and review of the first payment after any change. The AI only detects and holds.
2. **Fraud/bank-detail hold:** cannot be cleared by the same clerk who processes the invoice; clearing requires a reason and, for bank-detail flags, evidence of the call-back.
3. **Segregation of duties for the AI account:** as above. Review its permissions with the same rigor as a human user's.
4. **Match tolerance policy in rules,** owned by the controller, not learned by the model. The AI can suggest tolerance changes from data; people set them.
5. **Payment run review:** AP manager confirms the run; dual approval for release; positive pay.
6. **Sample audit:** each week, an AP lead reviews a random sample of auto-matched and auto-coded invoices (start with something like 5% and lower it as error rates prove low), plus 100% of invoices over a value threshold.
7. **Audit log** of every AI action and every human override, retained with the invoice.

## Trust moments

1. **The first fraud flag.** It must say exactly what differs ("Bank account on invoice ends 4471; vendor master ends 0932. Sender domain acme-supp1y.com, on file acme-supply.com") and what to do next (call-back checklist, with the on-file phone number). If the first flags are vague, the team learns to dismiss them.
2. **The field-review screen for extraction and matching.** Clerks decide whether to trust extraction by checking whether each value is tied to the highlighted spot on the PDF and whether the tool points them to the two fields worth checking, rather than showing a confidence percentage on every field.
3. **The first proposed payment run.** The AP manager needs to see what is in it, what is excluded and why, totals versus last week's run, and every invoice that was auto-matched rather than human-matched. That is the moment the team decides whether "touchless" is safe.

## What the product says it cannot do

Shown in the AP workspace and on the relevant screens:
- It does not change vendor bank or remit details and cannot verify that a change is legitimate; only a call-back to the number on file can.
- It does not approve invoices or release payments.
- It cannot tell whether goods were actually received beyond what receiving has posted in the ERP.
- It cannot judge whether a price variance is acceptable under a deal the buyer made by phone or email; it can only show the variance.
- On non-PO invoices from new vendors, its coding suggestion is a starting point with no history behind it, and the screen says so.

## Over-reliance signal

- **Fraud and duplicate flags being waved through.** Metric: share of bank-detail flags cleared without a logged call-back, and median seconds from opening a flag to clearing it, per clerk, weekly. Alert on any bank-detail flag cleared without call-back evidence (should be impossible by design), and when median time to clear drops below a minute.
- **Exceptions and AI-suggested pairings accepted without review.** Metric: acceptance rate of AI-suggested line pairings and coding, median review time per item, and errors found by the weekly sample audit or by month-end variance review on those items. Alert when acceptance rises and review time falls while audit-found errors rise. That combination means suggestions are being approved without reading.
- **Seeded checks:** keep an eval set that includes both real fraud attempts from last year and synthetic variants (lookalike domains, changed bank details, letterhead changes, near-duplicate invoice numbers). Run it on every model, prompt or rule change; release is blocked unless recall on the fraud and duplicate sets is 100%.

## Path to more autonomy

- **Phase 1 (shadow, about 4–6 weeks):** the AI extracts, matches, codes and proposes, but AP processes as today and compares. Measure field-level extraction accuracy, match agreement, coding agreement and flag recall against what the team actually did.
- **Phase 2:** turn on Act and report for deterministic 3-way matches within tolerance from vendors with a clean history (for example, no bank change in 12 months and at least N prior matched invoices), under a value threshold set by the controller. Approval and payment release stay human.
- **Phase 3:** raise the value threshold and extend auto-coding to more non-PO vendors only when the weekly sample audit shows auto-processed invoices have an error rate no higher than human-processed ones for 4 consecutive weeks.
- **Never automated, regardless of evidence:** vendor master bank changes, clearing fraud flags, invoice approval, payment release.

A reasonable target to measure against (not a forecast): most of the ~82% of invoices that match today become touchless up to approval, and AP time moves to the ~430 monthly exceptions and to vendor-master control.

## Open questions
- How were last year's two fraud attempts caught (by a person, the bank, or the vendor), and did either get as far as a payment run? That tells you which control actually worked.
- What does the 18% exception rate break down into? If much of it is "receipt not yet posted" or unit-of-measure differences, the AI's daily re-match and pairing suggestions will remove a large share; if it is real price disputes, it will not.
- Are you subject to SOX or a lender/auditor requirement that dictates evidence for automated controls?
- What value thresholds does the controller want for touchless matching and for non-PO auto-coding?
- Who in the team owns the vendor master today, and is that person separate from the people who process invoices?
- Do vendors submit through a portal, email, or both? A portal with authenticated vendor logins removes some of the spoofed-email risk at intake.
