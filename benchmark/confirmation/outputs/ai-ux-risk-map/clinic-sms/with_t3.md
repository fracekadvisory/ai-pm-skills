# AI UX risk map: patient SMS assistant for 14 outpatient PT clinics

**User and job.** Two users. (1) The patient, who wants to book, move or cancel a visit, or find out what their insurance covers, by text and without calling. (2) Front-desk staff across 14 clinics, who today handle these texts and calls by hand and who stay accountable for the schedule, the authorization count and anything clinical.

**Real example used.** The flow you described: a patient texts "need to move Thursday". Staff checks the calendar and the patient's plan-of-care visit count, offers slots, the patient picks one, staff confirms and updates the EHR schedule. If the patient has used all authorized visits, staff tells them to call billing. Some patients text that their pain is getting worse. I have not seen real message logs, so the step list below is built from that flow plus the other jobs you named (insurance questions, reminders).

**Assumptions** (to confirm; each one changes a score below):
- Patients have already given SMS consent, and the clinics have a way to process STOP/opt-out.
- The EHR exposes the schedule, therapist availability, visit type and the authorized vs used visit count by API, and allows a reschedule to be done as one transaction (book new, then release old).
- The authorization count in the EHR can lag (visits not yet posted, a renewed authorization not yet entered). I treat it as usually right, not always right.
- The AI vendor signs a BAA, and messages are logged in or alongside the EHR.
- Staff are not on shift around the clock; texts arrive after hours.

## Workflow and risk map

T = time, M = money, Tr = trust (including regulatory and patient safety). L / M / H = low, medium, high.

| # | Step | Actor | AI role | Wrong-action cost (T/M/Tr) | Missed-action cost (T/M/Tr) | How a mistake is noticed | Autonomy | Recovery |
|---|---|---|---|---|---|---|---|---|
| 1 | Text arrives; work out which patient it is | System + AI | Match phone number to a patient; ask a short check (first name + date of birth) when the number maps to more than one patient (families, caregivers) or none | L / L / **H** (another patient's appointment details sent by SMS: a privacy breach) | L / L / L (patient asked to verify, or handed to staff) | Rarely: the patient who got someone else's details may not report it | Act and report, with a hard rule: no appointment details are shown until the number maps to exactly one patient or the check passes | Unmatched or multi-match goes to the staff inbox; every disclosure logged with the identity basis used |
| 2 | Read the message: intent, plus a clinical and safety screen (worse pain, new numbness, swelling after surgery, a fall, chest pain, signs of crisis) | AI | Classify intent; flag any symptom or clinical question | L / L / L (a needless flag costs a staff member a minute) | **H / H / H** (worsening post-op symptom answered with "here are some slots") | Often not until the next visit, or never | Act and report: on any symptom mention, stop the booking flow, send a fixed safety message, alert staff | Fixed reply: "I can't give medical advice. If this is an emergency call 911. I've let your clinic know and someone will contact you." Staff alert names the phrase that triggered it. Patient can still book after staff clears it |
| 3 | Look up the current appointment, the plan of care and the authorized vs used visit count | System | Fetch; AI does not interpret beyond the rules | M / **H** / M (a lagging count lets a visit be booked that will not be paid) | M / M / M (a renewed authorization not entered, so a patient is wrongly stopped) | Denied claim weeks later; or a patient complaint | Act and report (internal lookup) | Lookup values are shown in the staff log for each conversation; when the count is within 1 visit of the limit, or authorization has an end date within the requested slot's week, the booking goes to staff |
| 4 | Offer slots | AI over scheduling engine | Offer only slots the engine returns, filtered to: same therapist (or same clinic if the patient asks), same visit type and length, inside the authorization window | L / M / M (offers a slot that is wrong for the visit type or with the wrong therapist) | L / L / L (offers too few; patient asks for more) | Patient notices wrong clinic or time; staff notices on the day | Act and report | The AI never composes a slot itself; it can only show engine results. "None of these work" hands off to staff |
| 5 | Patient picks; book the new slot, release the old one in the EHR | AI over EHR | Write the change after the patient's explicit yes to a summary ("Move Thu 3pm with Dana at Shadyside to Fri 10am with Dana at Shadyside? Reply YES") | M / M / M (wrong slot booked, or old slot released without the new one held) | M / M / L (change not written; patient shows up at the old time or not at all) | Patient arrives at the wrong time; staff sees a gap or a double-book | Act with confirmation (the patient's YES is the confirmation), then report to the clinic's daily change list | Reschedule is one transaction; on any write error the old slot is kept and the patient is told staff will confirm. Staff can reverse from the change list in one click |
| 6 | Cancel | AI over EHR | Cancel after an explicit yes; offer to rebook in the same thread | M / M / M (wrong appointment cancelled; late-cancel fee charged wrongly) | L / L / L | Patient or therapist notices the missing visit | Act with confirmation | Cancelled slot held for 30 minutes before release so a mistake can be undone; second cancellation within a plan of care is flagged to the treating therapist (missed visits slow recovery and can end the authorization window) |
| 7 | Authorization exhausted or about to be | AI drafts, staff decides | Detect from the count; do not tell the patient they are out of visits | M / M / **H** (patient told "no more visits" when a renewal is pending, and stops care) | M / **H** / M (visit booked past authorization; patient later billed) | Patient drops out silently; or denial and patient bill | Suggest. AI sends a neutral holding reply ("Before I book this one, our team needs to check your coverage. Someone will text you by [time]") and puts the case in a staff queue with the count and dates | Staff confirms with billing and replies; staff can then release the booking to the AI or book it themselves |
| 8 | Insurance and cost questions | AI (general) / billing staff (specific) | Answer only from an approved list for general questions (which plans the clinics accept, where to send a new card, what a referral is). Patient-specific questions (is my visit covered, what will I owe, deductible) go to billing | M / **H** / **H** (patient told "you're covered" and gets a bill; message is quoted back in a dispute) | L / L / L (patient waits for billing) | Billing dispute weeks later | Act and report for approved general answers; Suggest / hand off for patient-specific | Every general answer names its source ("from our accepted-plans list, updated [date]"); the list is owned by billing and reviewed monthly |
| 9 | Reminders | System | Template from the EHR schedule; no AI generation needed | L / M / M (reminder for a cancelled or moved visit) | L / M / L (no reminder; more no-shows) | Patient replies "I cancelled that"; no-show rate | Act silently | Reminder content is minimum necessary (day, time, clinic; no diagnosis). Replies to reminders go back into step 1 |
| 10 | Opt-out and messaging rules (STOP, quiet hours) | System | Deterministic handling, not the model | **H** regulatory if a message goes to someone who opted out | n/a | Complaint | Act silently, deterministic | STOP recorded in the EHR and enforced before any send, including staff sends |
| 11 | Anything else (complaints, records requests, billing disputes, "can I talk to someone") | Staff | Recognise and hand off with a one-line summary | L / L / L | M / L / M (patient stuck in a loop with a bot) | Patient frustration, repeated texts | Act and report (handoff) | "Talk to a person" works at any point; handoff tells the patient when to expect a reply |

**Preferred error, per step.**
- **Step 2 (symptoms):** prefer false alarms, strongly. A needless flag costs a staff member a minute. A missed one can mean a post-surgical complication handled as a scheduling request, with clinical, legal and trust cost. Tune the screen for recall, not precision, and accept that staff will see flags like "a bit sore after Tuesday".
- **Step 1 (identity):** prefer asking. One extra verification text is cheap; sending a schedule to a parent's phone for an adult child is a reportable privacy event.
- **Steps 7 and 8 (authorization and coverage):** prefer handing off. The AI saying nothing specific costs a few hours of waiting; the AI being wrong costs money and is quoted back in a dispute.
- **Steps 4 to 6 (scheduling):** errors in both directions are moderate and visible, so this is where the AI can act on its own.

**Where the AI acts on its own, and where staff stay involved.**
- AI acts (with the patient's YES and a daily change list to staff): reschedules and cancellations of existing appointments, same visit type, inside the authorization window, with the count not near the limit; bookings of follow-up visits already in the plan of care under the same conditions; general insurance FAQs from the approved list; reminders.
- Staff stay involved: any symptom or clinical question; identity mismatch; authorization at, near or past the limit; patient-specific coverage or cost; new evaluations and re-evaluations; changes of therapist or clinic outside the patient's request; anything the patient asks a person for.

**Why step 5 is "Act with confirmation" and the confirmation is the patient's, not staff's.** The patient is the best checker of whether Friday 10am works, and the summary they confirm is short and specific (day, time, therapist, clinic). This is different from a confirm button on a long draft: the thing being confirmed is four facts the patient knows. Staff review happens after the fact on the change list, which is a cheap undo, not a gate.

## Trust moments
1. **The first exchange a patient has with the assistant.** It says what it is and what it does: "I'm the clinic's automated assistant. I can book, move or cancel visits and answer general questions. I can't give medical advice or tell you what you'll owe; I'll pass those to our team." Text "AGENT" any time for a person. A patient who knows the limits will not take silence on a symptom as reassurance.
2. **The confirmation summary before any change.** Shows old and new: day, time, therapist, clinic. If the patient replies with anything other than a clear yes, the AI asks again rather than guessing.
3. **The safety reply when a patient mentions pain.** It must not look like a canned brush-off. It says plainly that the message has been passed to their clinic, by when they will hear back (office hours vs after hours), and the emergency line. The staff alert shows the patient's exact words, not a summary.
4. **For staff: the daily change list and the flag queue.** Each AI action shows what changed, the patient's confirming message, and the lookup values used (visit count, authorization end date). Staff trust grows or breaks here; if they find one silent error, they will start rechecking everything.

## What the product says it cannot do
In the patient channel:
- It cannot give medical advice or judge whether symptoms are serious.
- It cannot tell a patient whether a specific visit is covered or what they will owe.
- It cannot extend authorizations or add visits to a plan of care.
- It cannot book initial evaluations or change a plan of care.
For staff, in the admin view: it relies on the EHR visit count, which can lag behind posted visits and renewals; near-limit cases are routed to staff for this reason.

## Over-reliance signal
Two places where rubber-stamping would show up:
- **Staff clearing symptom flags.** Metric: median seconds from flag opened to flag cleared, and share cleared with no outreach to the patient, per clinic, weekly. Alert when clear time falls under about 20 seconds and no-outreach clears rise above roughly a third of flags. That pattern means staff have learned the flags are "usually nothing" and stopped reading. Pair it with a weekly clinician audit of a sample of conversations that were *not* flagged, to measure misses directly; a miss rate above zero on clear red-flag phrases is a stop-ship for the screen.
- **Staff treating the change list as done.** Metric: share of AI bookings later reversed by staff, denied-claim rate on AI-booked visits vs staff-booked, and wrong-time arrivals. Alert when AI-booked denials exceed the staff-booked baseline for two consecutive weeks.
On the patient side, track billing disputes that quote an assistant message; any count above zero gets reviewed.

## Path to more autonomy
- **Pilot:** 2 clinics, 4 weeks. Steps 5 and 6 run as Act with confirmation by patient; staff also approve each change before it is written (shadow gate) for the first 2 weeks to build an error baseline against staff-handled changes.
- **Remove the staff gate** on reschedules and cancels once AI changes have a reversal rate and wrong-time-arrival rate no higher than staff's over 2 weeks.
- **Widen booking rules** (for example, other therapists at the same clinic) after a further 4 weeks at that level.
- **Do not raise autonomy** on steps 2, 7 or 8. The symptom screen stays flag-and-handoff permanently; coverage answers stay general-only unless billing builds a verified benefits source the AI can quote.
- The symptom screen needs its own eval set built from real past messages (worse pain, post-op wording, falls, mental-health language), with 100% recall on the should-flag set required before launch and on every prompt or model change.

## Open questions
- Who answers a symptom flag after hours and on weekends, and within what time? The safety reply cannot promise a callback time the clinics cannot meet.
- How far behind is the EHR visit count, typically? This sets the "near the limit" margin in step 3.
- Are there late-cancellation fees, and should the AI ever apply them, or leave that to staff?
- How are minors and caregiver phone numbers handled today? Who is allowed to move a minor's appointment by text?
- Which languages do patients text in, and should the assistant reply in them?
- Does the EHR support a single-transaction reschedule, or will the integration need to hold the old slot until the new one is confirmed?
