# AI UX risk map: Patient SMS assistant for 14 outpatient PT clinics

**User and job.** There are two kinds of user. *Patients* want to book, move or cancel a visit, or find out what their insurance covers, without making a phone call. *Front-desk staff* at 14 clinics want the routine schedule traffic off their plate. They must keep the schedule, visit authorizations and billing correct, and they must not miss a patient who needs a clinician.

**Real example used.** This is the flow from the request: a patient texts "need to move Thursday". Staff check the calendar and the patient's plan-of-care (POC) visit count, offer slots, confirm, and update the EHR schedule. If every authorized visit has been used, staff tell the patient to call billing. Some patients text that their pain is getting worse. I have not seen real message logs. The volumes and the mix of intents below are assumptions to check against one week of real SMS traffic before build.

**Assumptions (to confirm):**
- The EHR exposes schedule read/write, therapist availability, visit types, POC visit counts, authorization end dates and POC certification dates through an API.
- Authorization and eligibility data in the EHR or practice-management system is current. It is normally updated by billing staff, not in real time.
- Patients have given consent to receive SMS, and the clinics have a BAA with the SMS and AI vendors. SMS is not encrypted end to end, so messages carry the minimum PHI possible.
- Most traffic is reschedules, cancellations and reminders. New-patient evaluations, coverage questions and clinical messages are a minority, but they carry most of the risk.

## Workflow and risk map

T = time, M = money, Tr = trust (including privacy and clinical safety). L / M / H = low, medium, high.

| # | Step | Actor | AI role | Wrong-action cost (T/M/Tr) | Missed-action cost (T/M/Tr) | How noticed | Autonomy | Recovery |
|---|---|---|---|---|---|---|---|---|
| 1 | Inbound text arrives; identify the patient | System + AI | Match phone number to patient record; if needed, ask a verification question (DOB) before revealing anything | L / L / **H** (wrong patient matched: appointment details of one patient sent to another, e.g. a shared family phone; a privacy breach) | L / L / L (no match: handed to staff) | Often not noticed; the recipient may say nothing | **Act silently only on a unique match plus verification**; with zero or several matches, hand to staff | Never reveal appointment details before verification. Multiple matches: ask "Which patient is this about?" without naming anyone. All identity failures go to the staff queue |
| 2 | Screen every inbound message for clinical or urgent content (worse pain, fall, new numbness or weakness, swelling or calf pain, chest pain, wound issues, self-harm) | AI + rules | Flag and route to the clinic's clinician queue; send a **fixed** safety message | L / L / L (needless flag costs a therapist about 2 minutes) | **H / M / H** (a patient reporting a red-flag symptom gets a booking reply; possible harm and liability) | Missed flags are silent until harm or a complaint | **Act and report** (flag, route and fixed reply happen automatically; no clinical content is ever generated) | Banner in the staff queue quotes the patient's words and says why the flag fired. The patient gets fixed text: "We've let your therapist's team know. If this is an emergency, call 911." Staff can clear a flag with a reason, and the reason feeds the eval set. Runs on every message, including mid-booking |
| 3 | Classify intent (book / reschedule / cancel / coverage / billing / other) | AI | Classify and choose the path | L / L / M (wrong path; the patient corrects or gets handed off) | L / L / L | Patient replies "no, I meant..."; the staff log | Act silently | Ambiguous or multi-intent messages ("can I move Thursday and why did I get a bill") are split, or handed off |
| 4 | Look up the appointment, POC visits used/authorized, auth end date, POC certification / re-eval due date | System (deterministic, not the LLM) | Read from EHR; apply rules | **M / H / M** (wrong count read as "visits remaining": a visit is booked outside authorization; denied claim or surprise patient bill) | M / **H** / M (exhausted authorization not caught: same outcome) | Claim denial, weeks later; silent at the time | Act silently for the lookup; its *outputs* gate steps 5–7 | Rules are code, not model judgment. The rule result ("6 of 12 authorized visits used, auth ends 3/14") is logged on the conversation for staff. If data is missing or stale (auth not updated in over N days), treat it as "not cleared" and hand off |
| 5 | Offer slots | AI | Propose 2–3 slots filtered by same therapist, same location, correct visit type and length, inside the auth date range | L / L / M (bad slot offered; the patient declines or a staff member fixes it) | L / L / L | Patient pushback | Act and report | Slots come only from live EHR availability. The AI never invents a time |
| 6 | Confirm and write the new or moved appointment to the EHR | AI | Book after the patient explicitly confirms a specific slot | M / M / M (double-booked, wrong visit type, wrong clinic; the patient arrives to no slot) | L / M / L (not booked: lost visit; the patient thinks it is done) | Patient arrives; schedule conflicts; read-back check | **Act and report** for routine follow-up visits that pass all step-4 rules. **Act with confirmation by staff** for everything else (below) | The patient's "yes" is to a message that spells out day, date, time, clinic address and therapist. The EHR write is read back before the confirmation goes out. A daily "booked by assistant" list per clinic, with one-click undo. A failed write hands off and tells the patient a person will confirm |
| 7 | Cancel an appointment | AI | Cancel one specific visit after explicit confirmation | M / M / M (wrong visit cancelled; the slot is lost and the patient no-shows unknowingly) | L / M / M (not cancelled: no-show fee charged wrongly) | Patient or therapist notices at the visit | Act and report for one visit. **Staff** for "cancel all", "I want to stop therapy", or a third cancellation in a POC | The confirmation names the exact visit. The assistant states the late-cancel policy text but never waives or charges fees. Repeat cancellations and "stop therapy" go to the therapist, because they can signal pain, cost or dissatisfaction |
| 8 | Authorization exhausted or expiring, re-eval / progress note due, POC recertification due | System + staff | Detect; stop self-service booking; tell the patient a person will follow up | L / L / M (told "please talk to billing" when visits remain: friction) | M / **H** / M (keeps booking past authorization: denied claims) | Claim denial | **Staff only** to resolve; the AI detects and hands off | The patient gets fixed text plus a billing task with context, rather than only "call billing". The handoff is logged |
| 9 | Coverage and cost questions ("Is PT covered?", "What will I owe?", "Do you take Aetna?") | AI drafts, billing staff answer | (a) In-network list from an approved, dated FAQ: answer. (b) Patient-specific coverage or cost: draft for billing staff | (a) L / M / M; (b) M / **H** / **H** (patient told "covered" or "$30 copay", then billed hundreds; reads as a promise) | L / L / L (the patient waits a few hours for billing) | The patient's bill, weeks later | (a) Act and report from the FAQ only. (b) **Suggest** (billing staff write or edit and send) | The assistant never states what a patient will owe or that a service "is covered". It shows the patient's own record facts with an as-of date ("Our records show 6 of 12 authorized visits used, as of 3/2") and says billing confirms costs. The draft shows billing which fields it used |
| 10 | Appointment reminders | System | Send templated reminders from the EHR schedule | L / L / **H** if sent to the wrong number (PHI) or for a cancelled visit | L / M / L (no-show) | Patient replies; staff log | Act silently (templated, not generated) | Minimum PHI: first name, date, time, clinic; no diagnosis, no therapist specialty. The schedule is re-checked just before send. STOP/opt-out is honored automatically and logged |
| 11 | Anything else (complaints, records requests, exercise questions, billing disputes, messages in another language if unsupported, abusive messages) | Staff | Hand off with a summary | L / L / M | L / M / **H** (complaint or dispute buried) | Staff queue ageing | Suggest (summary only) | "Talk to a person" works at any point in any conversation. The assistant tells the patient when a person will reply (clinic hours) |

**Everything outside routine follow-ups goes through staff (step 6):** initial evaluations and new referrals; re-evaluations and progress visits; changing therapist or clinic; visits beyond the auth date range or count; Medicare patients whose POC certification or progress-note interval is near due; minors and patients with a guardian contact; group or multi-visit series bookings. For these the AI collects preferences and proposes slots, and staff confirm in the EHR.

### Preferred error

- **Step 2 (clinical screening): prefer false alarms, strongly.** A needless flag costs a therapist a couple of minutes. A missed "my knee is hot and swollen since surgery" can cost a patient's health. Tune for recall. Measure it on a weekly sample of *unflagged* conversations, not only on flags.
- **Steps 4 and 8 (authorization): prefer stopping self-service.** Sending a patient with visits left to a person costs a few minutes. Booking past authorization costs a denied claim and an angry patient.
- **Step 1 (identity): prefer handing off.** An unverified patient waiting for staff is a small cost. Another patient's details sent to the wrong phone is a reportable privacy incident.
- **Step 5 (slot offers): the opposite.** A bad offer is cheap and visible, so the assistant offers freely within the rules.

**Why step 9b is "Suggest" and not "Act with confirmation".** A wrong coverage answer reads exactly like a right one ("Your plan covers 20 visits"). A busy billing person approving a queue of such drafts would click through. Billing staff should write or edit each patient-specific coverage answer themselves, at least until audits show the drafts are reliably right.

## What the experience looks like

**Patient side**
- First message in any new conversation: "This is the automated text assistant for [Clinic]. I can book, move or cancel your therapy visits and send reminders. I can't give medical advice or tell you what your insurance will pay. Text STAFF anytime to reach a person. If this is an emergency, call 911."
- Every confirmation spells out the details: "Done: your visit with Maria L. is moved to Tue, Mar 12 at 4:30 PM at our Shadyside clinic (address). Reply CHANGE to pick another time."
- A handoff is stated, not hidden: "I've passed this to our front desk. Someone will text you back by [time, based on clinic hours]."
- Out of hours, a clinical message gets the fixed safety text and the next-morning callback commitment, plus whatever after-hours clinical line the clinics already use.

**Staff side (one shared inbox per clinic)**
- Conversations are sorted by state: clinical flags first, then needs-staff (auth, evals, coverage), then a closed-by-assistant log.
- Each conversation shows the patient match and how it was verified, the rule results (visits used/authorized, auth end date), what the assistant did in the EHR, and a one-click undo for bookings and cancellations.
- Staff can take over a thread at any time. The assistant stays silent in a thread a person has taken.

## Trust moments

1. **Staff's first two weeks: the "booked by assistant" daily list.** It shows each booking with the rule results that cleared it. A booking that broke a rule is one click to undo, and the undo reason is logged. This is where staff decide whether to stop double-checking. Run the first 2–4 weeks in shadow mode: the AI proposes, staff execute. Then go live clinic by clinic.
2. **The clinical-flag banner.** It quotes the exact patient words and names the trigger ("mentions swelling after surgery"). Staff learn the flag is specific and act on it instead of dismissing it as noise. The banner never says "likely not urgent".
3. **The patient's first confirmation and first handoff.** A patient trusts the assistant when the confirmation is exact and the handoff happens when promised. Both are where the experience wins or loses patients.
4. **Billing's view of coverage drafts.** It shows which fields the draft used and when they were last updated, so stale authorization data is visible before anything is sent.

## What the product says it cannot do

Shown at first contact, in the help reply ("what can you do?"), and in the staff inbox:
- It does not give medical advice or judge whether a symptom is serious. It passes those messages to the care team.
- It does not tell you what you will owe or promise insurance coverage. Billing does.
- It does not book first evaluations, re-evaluations, or visits beyond what your plan of care allows.
- It does not waive or charge cancellation fees.
- It may not reply instantly after hours for anything that needs a person.

## Over-reliance signal

- **Staff side, per clinic, weekly:** the share of assistant bookings checked or undone falls while assistant-booked visits later found to be unauthorized or mis-typed rise. The source is billing denials and EHR schedule corrections, joined back to booking source.
- **Billing coverage drafts:** the share sent unedited and the median seconds from draft to send. Alert if the unedited share rises while time-to-send falls below about 20 seconds and coverage-related complaints or write-offs rise.
- **Clinical flags:** the share of flags cleared in under 30 seconds. A rising number means staff are dismissing flags unread. Pair it with the weekly recall audit of unflagged messages.
- **Patient side:** messages with clinical content that arrive *inside* booking flows ("move my visit, my back is way worse"). Rising volume is not bad in itself, but every one must show as flagged in the audit.

## Path to more autonomy

- Move initial evaluations to Act and report for a clinic only after 4+ weeks of routine-follow-up booking with an error rate (undo + denial + wrong type) at or below the staff baseline for the same period.
- Move patient-specific coverage facts (visits used, authorization end) from Suggest to Act and report once authorization data is shown to be updated within a set freshness window (e.g. 2 business days) and a 4-week audit of drafts finds no material errors. Cost estimates stay with billing.
- The clinical screen never gains autonomy beyond flag-and-route. The fixed safety reply is never replaced with generated text.
- Revisit each level quarterly, per clinic, with the error data. Clinics with different workflows or payer mixes may move at different speeds.

## Open questions

1. Who monitors the clinical-flag queue after hours and on weekends, and within what response time? The safety message must promise only what is staffed.
2. How fresh is authorization data in the EHR? Who updates it, and how often? The safety of step 6 depends on it.
3. What share of patients share a phone number with another patient (family accounts)? That sets how often verification will add friction.
4. What languages do patients text in, and should non-English messages go straight to staff in phase 1?
5. What are the late-cancel and no-show policies per clinic, and are they the same across all 14?
6. Do payer rules differ by clinic (state Medicaid, workers' comp, auto/PIP cases)? Workers' comp and PIP visits may need staff booking regardless of count.
7. Has compliance reviewed SMS consent, minimum-necessary content, and the vendor BAAs? This analysis is not legal advice on HIPAA or TCPA.
