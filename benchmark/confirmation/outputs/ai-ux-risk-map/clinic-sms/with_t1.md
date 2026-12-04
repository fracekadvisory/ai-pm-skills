# AI UX risk map: Patient SMS assistant for 14 outpatient PT clinics

**User and job.** Two users. (1) Patients, who want to book, move or cancel a visit, get a reminder, or ask whether a visit is covered, by text, without calling. (2) Front-desk staff at 14 clinics, who today do all of this by phone and text and stay accountable for the schedule, the authorization count and anything clinical that comes in by text.

**Real example used.** The flow you described: patient texts "need to move Thursday"; staff checks the calendar and the patient's plan-of-care visit count, offers slots, confirms, updates the EHR schedule, and if all authorized visits are used, tells the patient to call billing. Plus the case you flagged: some patients text that their pain is getting worse.

**Assumptions (no answers were available, so these are stated rather than asked).**
- The EHR/practice-management system exposes the schedule, therapist availability, plan-of-care (POC) end date, authorized visit count and visits used through an API the assistant can read, and the schedule can be written through the same API.
- Patients are identified by the mobile number on file; some numbers are shared (parents of minors, spouses, caregivers).
- Insurance answers today come from staff reading the authorization record and the payer list; benefits details (copay, deductible, remaining benefit) are not reliably in the EHR.
- Clinics have business hours; after hours there is no staff member watching texts unless you set one up.
- The vendor will sign a BAA, and SMS content is kept to the minimum PHI needed.

## Workflow and risk map

T = time, M = money, Tr = trust. L / M / H = low, medium, high. Steps marked * are where the AI acts.

| # | Step | Actor | AI role | Wrong-action cost (T/M/Tr) | Missed-action cost (T/M/Tr) | How noticed | Autonomy | Recovery |
|---|---|---|---|---|---|---|---|---|
| 1* | Text arrives; identify the patient | AI + system | Match number to patient record; verify identity (DOB) before showing or changing anything | L / M / **H** (another person's appointments or visit count disclosed; a family member's visit cancelled) | L / L / M (patient asked to verify again, or routed to staff) | Usually not noticed by anyone; the wrong person just reads the reply | Act and report, with a hard rule: no PHI and no change until the number matches exactly one patient and DOB is confirmed; shared numbers ask "which patient?" | Staff-visible conversation log tagged with the matched patient; staff can re-link the thread; any change made under a wrong match is reversed from the log |
| 2* | Screen every inbound message for clinical or safety content (worsening pain, new numbness or weakness, fall, swelling/redness/fever after surgery, chest pain or shortness of breath, calf pain, bladder/bowel changes, self-harm language) | AI | Flag and route; never advise | L / L / L (a therapist reads a message that was fine) | **H / H / H** (a red-flag symptom gets a scheduling reply; patient harm, liability) | Often not noticed until the patient is harmed or complains | **Act and report** (the flag fires on its own; it does not wait for confirmation) | Patient gets a fixed, pre-approved reply (below); message goes to the clinic's urgent queue with the text highlighted; staff clear the flag with a reason |
| 3* | Classify the request (book, reschedule, cancel, coverage question, other) | AI | Classify and pick the flow | L / L / M (wrong flow; patient rephrases) | L / L / M (request stalls) | Patient says "no, that's not what I asked"; staff see it in the log | Act silently | Patient can type "staff" at any time; low-confidence or mixed requests go to staff |
| 4* | Check calendar and therapist availability | System (read) | Query schedule for the patient's clinic and usual therapist | L / L / L | L / L / L | Patient sees the slots | Act silently (read only) | n/a |
| 5* | Check plan of care: authorized visits remaining, POC end date, re-evaluation due, referral/authorization expiry | System (read) + AI (interpret) | Decide whether a booking is allowed without staff | M / **H** / M (visit booked beyond authorization or after POC end: denied claim, patient billed, or clinic writes it off) | M / M / M (patient told to call billing when they still had visits) | Denied claim weeks later; rarely traced back to the booking | Act and report for the read; **booking is blocked** (handed to staff) when remaining visits ≤ 1, POC ends before the new date, re-eval is due, or data is missing | Rule table maintained by billing, not by the model; every blocked booking creates a staff task with the reason |
| 6* | Offer slots to the patient | AI | Propose 2–3 slots within the rules from steps 4–5 | L / L / L (patient picks another) | L / L / L | Patient replies | Act and report | Patient asks for other times or "staff" |
| 7* | Book or reschedule in the EHR | AI | Write the appointment after the patient picks a slot | M / M / M (wrong time, wrong clinic, wrong therapist; patient arrives to no appointment; double booking) | L / L / M | Patient sees an explicit confirmation; staff see it on the daily AI-changes list | **Act with confirmation** (the patient is the confirmer: "Reply YES to book Thu Dec 10, 3:00 pm with Dana at the Shadyside clinic"). For reschedules the old slot is released only after the new one is written | Confirmation text restates date, time, clinic, therapist; "Reply CHANGE" reopens; staff can undo from the change list; failed EHR write tells the patient it did not book and routes to staff |
| 8* | Cancel | AI | Cancel after confirmation; state the late-cancellation policy if inside the window | M / M / M (wrong visit cancelled; slot given away) | L / L / L | Confirmation text; staff change list | Act with confirmation | Staff can restore within the day; third cancellation in a POC (or no rebooking within N days) is flagged to the treating therapist as an adherence signal |
| 9 | New-patient booking, initial evaluation, re-evaluation, referral or authorization paperwork | Staff | Collect the request and hand off | n/a | n/a | n/a | Human only | Patient told staff will text or call back, with the clinic's hours |
| 10* | Coverage questions | AI + staff | Answer only from two sources: (a) a billing-maintained, dated list of accepted plans per clinic; (b) the patient's own authorization record (visits used/remaining, POC end date). Anything about copay, deductible, cost, or "will my insurance pay for X" goes to billing | M / **H** / **H** (patient told something is covered, gets a bill; complaint; possible billing-practice exposure) | L / L / M (patient waits for billing) | Patient finds out from a bill, weeks later | **Suggest** for anything beyond (a) and (b): AI drafts the handoff to billing with the question and the record attached; Act and report for the two factual lookups, worded as "our records show", with "billing confirms coverage" | Billing replies in the same thread or calls; every coverage answer is logged with the source it came from |
| 11* | Authorizations used up | AI + billing | Tell the patient, create a billing task, do not book | L / M / M (patient wrongly told they're out of visits) | M / **H** / M (patient keeps coming, visits not covered) | Denied claim | Act and report | Billing task created with patient, payer and count; patient told billing will contact them (better than "call billing", which loses people) |
| 12* | Reminders | System | Send templated reminders from the EHR schedule (not model-written) | L / L / M (wrong time in a reminder; reminder for a cancelled visit) | L / M / L (no-show; lost revenue) | Patient replies or shows up at the wrong time | Act silently once the template and send rules are tested; replies to reminders enter the normal flow including step 2 | Reminder content comes only from the schedule; STOP/opt-out handled by deterministic rules, not the model |
| 13* | Anything else, or the patient asks for a person | AI | Summarize the thread and hand off | L / L / L | L / L / M (patient stuck in a loop) | Patient frustration in the thread | Act and report | "staff" keyword always works; after two failed turns the AI hands off by itself |

**Preferred error, per step where it matters.**
- **Step 2 (symptom screen): prefer false alarms, strongly.** A needless flag costs a staff member or therapist a minute; a missed one can mean a post-operative infection or DVT answered with "here are some times on Friday". The screen should be tuned for recall, run on every inbound message including replies to reminders, and use a keyword backstop in addition to the model so a model miss is not the only line.
- **Step 5 (authorization check): prefer blocking.** Sending a borderline booking to staff costs a few minutes; booking past authorization costs a denied claim and an unhappy patient.
- **Step 1 (identity): prefer asking again.** A repeated DOB prompt is friction; disclosing one patient's appointments to another is a privacy incident.
- **Steps 3 and 6: the reverse.** Misclassifying a request or offering a slot the patient does not want is cheap and immediately visible, so these act on their own.

**Why step 7 is "Act with confirmation" and the patient, not staff, confirms.** Requiring a staff approval on every reschedule would remove most of the value. The cost of a wrong booking is Medium and it is visible to the patient at once, because the confirmation text restates exactly what will be booked. What is High-cost and hard to notice (booking beyond authorization, step 5) is removed from the AI's discretion by rules, not by asking someone to read a confirmation.

**The fixed reply for step 2** (pre-approved by clinical leadership, not generated): "Thanks for letting us know. I'm an automated assistant and can't give medical advice. I've sent your message to the clinic team. If this is an emergency, call 911. [During hours: Someone from [clinic] will contact you today.] [After hours: Our clinic is closed until [time]; if you can't wait, contact your doctor or urgent care.]" The scheduling request in the same message is held, not answered, until staff have seen the flag.

## Trust moments

1. **The patient's first booking confirmation.** The message restates date, time, clinic address and therapist, says it was done by the automated assistant, and tells them how to change it or reach a person. This is where patients decide whether a text booking is "real". The EHR write must already have succeeded when this is sent.
2. **The patient who texts about pain.** The reply must not be cheerful scheduling. The fixed message above, plus a visible staff follow-up the same day, is what makes patients and therapists willing to keep using the channel.
3. **Staff's first week: the daily AI-changes list.** Per clinic: every booking, reschedule, cancellation and handoff the assistant made, with the patient's original text, the rule checks it passed (visits remaining, POC end date) and a one-click undo. Staff trust the assistant when they can see it applied the same checks they would.
4. **A coverage question.** The assistant shows where its answer came from ("Our records show 6 of 12 authorized visits used; plan of care through Jan 15") and says it cannot confirm what the insurer will pay. That keeps patients from treating it as a benefits quote.

## What the product says it cannot do

In the first message of each conversation (short form) and in a "help" reply:
- "I'm an automated assistant for [Practice]. I can book, move or cancel your visits and send reminders."
- "I can't give medical advice. If your symptoms are getting worse, I'll pass your message to the clinic team. For emergencies, call 911."
- "I can't tell you what your insurance will pay or what you'll owe. Billing can."
- "I can't book first visits or re-evaluations. A team member will help."
- "Text STAFF anytime to reach a person during clinic hours."

For staff, in the inbox: the assistant does not read clinical notes, does not change authorizations or POC dates, and does not answer after-hours clinical messages beyond the fixed reply.

## Over-reliance signal

Two places where people could start rubber-stamping:

- **Staff ignoring the urgent queue because most flags are false alarms.** Metric: median time from flag to first staff action, and share of flags cleared in under 10 seconds, per clinic, weekly. Alert when time-to-action rises above the agreed same-day target or quick-clear share rises while flag volume is steady. If false alarms are what drives this, fix precision with labeled data; do not loosen recall.
- **Staff no longer reviewing the AI-changes list.** Metric: share of AI changes opened by staff, staff corrections per 100 AI bookings, and denied claims or no-shows on AI-booked visits compared with staff-booked ones. Alert when review rate falls while corrections found by other means (patient complaints, denied claims) rise.
- **Missed symptom flags (the silent error).** Weekly, a clinical reviewer reads a random sample of non-flagged messages plus all non-flagged messages containing symptom words; any miss goes into the eval set and blocks further rollout until fixed.

## Path to more autonomy

- **Start:** one or two clinics; booking, rescheduling and cancelling for existing patients within authorization; reminders; coverage limited to the two factual lookups; symptom screen in Act and report.
- **Before launch and on every prompt or model change:** an eval set of real (de-identified) inbound texts, including red-flag symptom messages, shared-number cases, and authorization edge cases. Gate: 100% recall on the red-flag set; zero bookings that violate the step 5 rules.
- **Widen to all 14 clinics** after 4 weeks with no booking past authorization, no identity mix-up, no missed red flag in the weekly sample, and staff correction rate on AI bookings no worse than on staff bookings.
- **Things that should stay human regardless of evidence:** clinical responses to symptom messages, coverage and cost answers beyond the record lookup, initial evaluations, and any change to authorizations or POC.

## Open questions
- Who owns after-hours symptom flags? Today, presumably, nobody sees after-hours texts until morning; the assistant makes that gap more visible and arguably creates an expectation of response.
- Does each clinic's EHR reliably hold the authorized visit count and POC end date, or do some payers' authorizations live in a spreadsheet or the billing system?
- What is the late-cancellation policy, and do you charge a fee? If so, should the assistant state it before the patient confirms a cancellation?
- How are minors and caregiver-managed patients handled today, and who is allowed to change their appointments?
- Which red-flag symptoms do your clinical leads want on the list, and what is the same-day response standard once a flag fires?
- Can patients switch therapists or clinics by text, or should those changes go to staff (therapist continuity matters for outcomes and caseloads)?
- Do you have patient consent on file for SMS, and in which languages do patients text you?
