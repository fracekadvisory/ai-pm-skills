# AI UX risk map: Patient SMS assistant for 14 outpatient PT clinics

**User and job:** Two users. (1) Patients, who want to book, move or cancel a visit, ask what their insurance covers, and get reminders, by text, without calling. (2) Front-desk staff at 14 clinics, who today do all of this by phone and text and stay accountable for the schedule, the authorization count and anything clinical that comes in.

**Real example used:** The flow from the brief. Patient texts "need to move Thursday". Staff opens the calendar and the patient's plan of care, checks the authorized visit count, offers slots, gets a yes, updates the EHR schedule. If all authorized visits are used, staff tells the patient to call billing. Some patients text that their pain is getting worse.

**Assumptions (not in the brief; confirm before build):**
- The assistant reads the EHR schedule, the plan of care (frequency, end date, therapist) and the payer authorization (visits authorized, used, expiry). It writes appointments to the EHR schedule.
- Patients are matched by mobile number. Some numbers are shared (parent and child, spouses).
- Patients have consented to SMS. HIPAA applies; SMS content should carry the minimum PHI needed.
- Insurance "coverage" data available to the assistant is limited to what is on file: payer, authorization counts, copay on file. It cannot see full benefit details or deductibles met.
- Clinics run Monday to Saturday business hours; messages arrive 24/7.

## Workflow and risk map

| # | Step | Actor | AI role | Wrong-action cost (T/M/Tr) | Missed-action cost (T/M/Tr) | How noticed | Autonomy | Recovery |
|---|---|---|---|---|---|---|---|---|
| 1 | Text arrives; identify the patient | System + AI | Match number to patient; if more than one patient on the number, ask which one | L / M / **H** (another patient's appointment or visit count disclosed: HIPAA breach) | L / L / L (patient is asked to confirm identity again) | Patient may notice, may not report; breach otherwise silent | **Act and report** for single match; **ask** on multiple or no match | Before revealing any detail, confirm with first name or date of birth on shared/unknown numbers; staff see the match in the conversation header and can reassign in one click |
| 2 | Read the message for clinical or safety content (pain worse, fall, swelling, numbness, chest pain, distress, post-surgical problems) | AI | Flag and route to staff and treating therapist; send a fixed safety reply | L / L / L (a needless flag costs a staff member a minute) | **H / M / H** (worsening symptom handled as a scheduling request; possible harm, liability) | Not noticed until the patient comes in worse, or not at all | **Act and report** (the flag and fixed reply are automatic; nothing clinical is answered by the AI) | Flag shows in a red "clinical" queue with the patient's words highlighted; staff can clear it with a reason; reason feeds the eval set |
| 3 | Classify the request (book, reschedule, cancel, coverage question, other) | AI | Classify; route "other" and low-confidence messages to staff | L / L / L | M / L / M (a request sits unanswered) | Patient re-texts or calls; staff see an aging-queue count | Act silently | Staff retag in one click; any message unanswered for 30 minutes in business hours goes to the staff queue |
| 4 | Look up calendar, plan of care and authorization | System | Fetch therapist, location, frequency, visits used/authorized, auth expiry | M / **H** / M (stale or wrong count leads to booking unauthorized visits) | M / M / M | Billing denial weeks later | Act and report | Show the source data and its timestamp in the staff view of every conversation; if any field is missing or stale, the AI does not book and hands to staff |
| 5 | Offer slots | AI | Offer 2 to 3 slots that fit therapist, location, plan-of-care frequency and auth expiry | L / L / M (slot with the wrong therapist or clinic; patient goes to the wrong place) | L / L / L | Patient replies "that's not my clinic" or shows up at the wrong one | Act and report | Every offer names therapist, clinic and date in plain words; patient can reply "none work" and the AI hands to staff |
| 6 | Book or reschedule in the EHR | AI | Write the appointment after the patient's explicit yes | M / M / M (wrong time; no-show; double booking) | M / M / M (patient thinks they are booked and are not) | Confirmation text to patient; staff daily list of AI changes | **Act with confirmation** (the patient's "yes" to a specific slot is the confirmation), then report to staff | Confirmation text repeats day, time, therapist, clinic; staff see a change log with the old and new slot and can revert in one click, which texts the patient |
| 7 | Cancel | AI | Cancel after explicit yes; offer a new slot in the same message | L / M / L | L / M / L | Confirmation text; change log | Act with confirmation (patient's yes), then report | Same as 6. A second cancellation in 14 days, or a cancellation that breaks the plan-of-care frequency, is flagged to the therapist, not blocked |
| 8 | Check authorization before booking: visits remaining, auth expiry | AI | Block booking beyond the authorized count or past expiry; tell the patient billing will contact them; create a billing task | M / L / **H** (patient wrongly told they are out of visits; may stop care) | M / **H** / M (visit delivered without authorization; denied claim, patient balance) | Missed: claim denial weeks later. Wrong: patient complaint or drop-off | Act and report for the block when data is clear; **Suggest** (hand to staff) when the count is borderline (last visit, expiring this week, pending re-auth) | Billing task opened with the patient, count and dates; the message to the patient says "we'll confirm and call you", not "you have no coverage" |
| 9 | Answer coverage questions | AI | Answer only facts on file (visits used and remaining, copay on file, auth end date), word for word from the record; everything else goes to billing | M / **H** / **H** (patient told something is covered that is not; surprise bill) | L / L / L (patient waits for billing) | Patient finds out from a bill | Act and report for on-file facts; **refuse and route** for benefit interpretation (deductible, out-of-network, "will my plan pay for...") | Answer names its source ("Our records show 4 of 12 authorized visits remaining"); interpretation questions get "Our billing team will text or call you by [next business day]" and a billing task |
| 10 | Send reminders | System | Send templated reminders 48h and 2h before | L / L / M (reminder for a cancelled or moved appointment; patient arrives) | L / M / L (no-show) | Patient arrives; send-failure report | Act silently, with a daily failure report | Reminders read from the live schedule at send time, not at queue time; minimal PHI (no diagnosis, no therapist specialty); STOP honored immediately |
| 11 | Staff take over a conversation | Staff | Hand off with a summary | n/a | n/a | n/a | Human only | One click "take over" pauses the AI on that thread until staff release it |

T = time, M = money, Tr = trust. L / M / H = low, medium, high.

**Preferred error, per step where it matters:**
- **Step 2 (clinical content): prefer false alarms, strongly.** A needless flag costs a minute of staff time. A missed "my knee is hot and swollen since surgery" can mean harm. The detector should fire on any symptom word, any "worse", any post-op mention, and anything the model is unsure about.
- **Step 8 (authorization): prefer holding the booking for staff over booking blindly.** An unauthorized visit costs the clinic the claim and the patient trust when the bill arrives. But do not tell the patient "you are out of visits" unless the count is unambiguous; a wrong "no" can end care.
- **Step 9 (coverage): prefer routing to billing over answering.** A coverage answer that is wrong is expensive and reads exactly like a right one.
- **Step 1 (identity): prefer asking.** One extra question is cheap; disclosing another patient's details is a reportable breach.
- **Step 3 (classification): misrouting is cheap**, so it acts silently, with a 30-minute safety net.

**Why step 6 is "Act with confirmation" and the patient is the confirmer.** The patient knows best whether "Tue 4:30 with Dana at Shadyside" works, and the confirmation text restates every detail in plain words. Staff approval of every booking would rebuild the current workload. Staff instead see an exception-only view (changes that broke frequency, last authorized visit, a third cancellation) plus a full change log.

**Why the AI never answers clinical questions.** It cannot examine the patient and is not the treating therapist. Its only clinical behavior is to recognize, route and send a fixed safety message: "I've passed this to your care team; they'll reply today. If this is an emergency, call 911." Outside business hours the message gives the on-call or after-hours number the clinics already use.

## Trust moments
1. **The patient's first exchange.** The first message says what it is: "This is [Clinic]'s automated text assistant. I can book, move or cancel visits and tell you how many authorized visits you have left. For anything about your symptoms or treatment, I'll connect you with your care team." Patients decide here whether to treat it like a person; it must not pretend to be one.
2. **The booking confirmation.** The confirmation restates day, date, time, therapist and clinic address, and "Reply CHANGE to pick another time". This is where the patient decides to rely on the text instead of calling to double-check.
3. **The "pain is worse" message.** What the patient sees: an immediate human-handoff message with a time promise, then a reply from staff or the therapist within that time. What staff see: the message in a red queue with the patient's words, the next appointment, the therapist, and how long it has been waiting. If the promise is broken once, patients stop texting symptoms and staff stop trusting the queue.
4. **Staff's first week reviewing the change log.** Each AI action shows the data it used (visit count with timestamp, plan-of-care frequency) and the patient's exact "yes". This is where front-desk staff decide whether they still need to re-check every booking.

## What the product says it cannot do
Said to patients at first contact and when a request falls outside scope; said to staff in the console:
- It does not give medical advice or judge symptoms. It passes them to the care team.
- It does not tell you whether your plan will pay for something. It reports what is on file (visits authorized and used, copay on file) and routes anything else to billing.
- It cannot book past your authorized visits or authorization end date; billing will contact you.
- It cannot change your therapist, add a new plan of care, or book an evaluation for a new condition; staff will contact you.
- It will ask you to confirm who you are if more than one patient uses your number.

## Over-reliance signal
Two places, because two groups can over-rely.

- **Staff on AI bookings (step 6 and step 8 exceptions):**
  - Metric: share of exception items cleared, median seconds per cleared exception, and downstream errors (authorization denials, double bookings, wrong-clinic arrivals) per 1,000 AI bookings. Weekly, per clinic.
  - Alert when: clearance rises toward 100% while median review time drops under 10 seconds and denials or double bookings rise over the trailing 4 weeks.
- **Staff on the clinical queue (step 2):**
  - Metric: share of clinical flags cleared as "not clinical" and time to first human reply.
  - Alert when: "not clinical" clearances exceed 80% in a clinic (staff are tuning it out), or median time to reply exceeds the promise. Respond by sampling cleared flags with a clinician, not by loosening the detector.
- **Patients on coverage answers (step 9):** monthly count of billing disputes where the patient cites a text from the assistant. Any nonzero count gets a transcript review.

## Path to more autonomy
- **Step 8:** borderline authorization cases (last visit, expiring this week) can move from staff handoff to "Act and report" only after 8 weeks in which AI-booked visits show an authorization denial rate no higher than staff-booked visits, and billing agrees on the rules for pending re-authorizations.
- **Step 9:** allow answers to more coverage questions only if a real-time eligibility feed is added and billing signs off on the exact answer templates. Until then, interpretation stays with billing.
- **Step 2:** never moves above "flag and route". The detector can be tuned for fewer false alarms only if a clinician-reviewed sample of 500 flagged and 500 unflagged messages shows no missed clinical message.
- **New patient booking, therapist changes, new episodes of care:** stay with staff in phase 1; candidates for phase 2 once phase 1 metrics hold.

## Open questions
- What is the current after-hours path for clinical concerns, and what reply-time promise can each clinic keep for the clinical queue?
- Is the authorization count in the EHR updated in real time, or by billing on a lag? If on a lag, step 8 needs a buffer (for example, hand off when 2 or fewer visits remain).
- Do any payers require a new referral or prescription before booking past a date, separate from the visit count?
- What is the cancellation and no-show policy (fees, discharge after N no-shows), and should the assistant state it?
- How are shared phone numbers handled today, and do clinics have patients' consent to text them minimal appointment details?
- Do Medicare patients need plan-of-care recertification checks (progress notes, signed certification) before booking past a date?
