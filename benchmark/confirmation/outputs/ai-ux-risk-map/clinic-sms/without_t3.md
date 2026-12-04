# Patient SMS Assistant: AI Risk Map, Autonomy Levels and Experience Design

**For:** Operations and product leads, 14-clinic outpatient PT group
**Scope:** Inbound and outbound patient SMS covering booking, rescheduling, cancelling, insurance-coverage questions, reminders, and the messages that fall outside those (symptoms, complaints, billing disputes).

---

## 1. Bottom line

- **The AI can act alone when the patient is changing an appointment that already exists**, as long as the patient confirms the change, the slot fits the plan of care, enough authorized visits remain, and the change is written to the EHR and checked against it. That covers most of the front desk's text volume, and a mistake there is cheap to spot and to undo.
- **The AI must never decide anything clinical.** Any message about pain, symptoms, a fall, a wound, swelling, or "should I still come in" leaves the automated path. The AI sends a fixed safety message and hands the conversation to a person, with a deadline. Missing one of these messages does more harm than anything else in the system, so the design tunes this check to catch too much rather than too little.
- **The AI should explain coverage but never promise it.** It can tell a patient how many visits are authorized and used, according to the EHR. It must not say "you're covered" or "that will cost $X." Billing owns those answers.
- **When authorized visits run out, the AI does not book further visits.** It tells the patient, routes them to billing, and flags the case to the treating therapist, who may need to request more visits.
- **Reminders can be fully automated** if the content is kept to a minimum: no diagnosis, no body part, no therapist specialty in the text body.

---

## 2. Assumptions

I had no detail beyond the request, so these are assumptions. Each one changes the design if it's wrong.

1. All 14 clinics use one EHR/practice-management system, and its scheduling API supports reading availability, booking, cancelling and writing back. The plan-of-care visit count and the authorization count/expiry are stored as fields the AI can read, not only in free-text notes.
2. Each clinic's front desk staffs business hours. Nobody staffs SMS after hours.
3. Patients have already given SMS consent (TCPA/opt-in) at intake. STOP/HELP keywords are handled at the messaging-platform level.
4. The SMS vendor and the LLM provider will sign BAAs. PHI will flow through both.
5. Patients are mostly adults. Some are minors whose guardian texts on their behalf. Some patients share a phone number with family members.
6. The clinics have a late-cancel / no-show policy, which may include a fee.
7. New-patient booking (initial evaluation) requires a referral or a direct-access check and insurance verification. That work is heavier than rescheduling.
8. English is dominant, and there is a meaningful Spanish-speaking population. Clinics should confirm the language mix.

---

## 3. Workflow map

These are the front-desk steps behind a text like "need to move Thursday":

| # | Step | What staff do today | Data touched |
|---|------|---------------------|--------------|
| 1 | Receive & identify | Match phone number to patient; confirm it's the patient (or guardian) | Phone, name, DOB |
| 2 | Understand intent | Reschedule? Cancel? Question? Symptom? | Message text, history |
| 3 | Find the appointment | "Thursday" → which appointment, which clinic, which therapist | Schedule |
| 4 | Check eligibility to rebook | Plan-of-care visit count, frequency (e.g. 2x/week), authorization remaining and expiry, re-eval due | POC, auth record |
| 5 | Offer slots | Same therapist preferred; respect POC frequency and the patient's constraints | Availability |
| 6 | Confirm | Patient picks a slot | Thread |
| 7 | Write to EHR | Move appointment; cancel old slot | Schedule (write) |
| 8 | Handle edge outcomes | Auth exhausted → call billing; late cancel → policy; no slots → waitlist | Auth, policy |
| 9 | Coverage questions | Look up plan, visits used, copay info; often call payer or defer to billing | Insurance record |
| 10 | Reminders | Send 24–48h reminders, handle "C" to confirm / replies | Schedule |
| 11 | Clinical messages | "My knee is worse since Tuesday" → route to therapist, sometimes advise urgent care | Clinical context |

---

## 4. Risk scoring

The steps are scored on two separate failure types, because they need different controls:

- **Wrong action (commission):** the AI does something incorrect, such as booking the wrong slot, giving the wrong coverage answer, or texting PHI to the wrong person.
- **Missed action (omission):** the AI fails to do something it should have done, such as not escalating worsening pain, not catching an exhausted authorization, or letting a cancellation sit unprocessed.

Scale: **Severity 1–5** (1 = minor inconvenience, 3 = money lost or a visit missed, 5 = patient harm or a reportable privacy breach). **Detectability:** how likely the error is to be noticed before it does damage (H/M/L). **Reversibility:** how easily it can be undone once noticed (H/M/L).

| Step | Wrong-action example | Sev | Detect | Reverse | Missed-action example | Sev | Detect | Reverse |
|------|---------------------|-----|--------|---------|----------------------|-----|--------|---------|
| 1 Identify | Replies with appointment details to a shared/reassigned number or wrong family member | **4** (PHI disclosure) | L | L (can't unsend) | Fails to recognize a known patient → bounces to staff | 1 | H | H |
| 2 Intent | Treats "can't make it, knee is swollen and hot" as a simple cancel | **5** | L | M | Never flags the symptom at all | **5** | L | L |
| 3 Find appt | Moves the wrong Thursday (patient has two) or wrong clinic | 2 | M (patient sees confirm) | H | Doesn't find the appointment → bounces to staff | 1 | H | H |
| 4 Eligibility | Books past authorized visits or past POC end date → unpaid visit, surprise bill | **3** | L (found at claim denial) | M | Doesn't notice re-eval due / POC expiring → visits not billable | **3** | L | M |
| 5 Offer slots | Offers slots that break POC frequency, or with an unqualified therapist (e.g. pelvic-floor, vestibular, aquatic) | 2–3 | M | H | Offers nothing when slots existed → patient drops off care | 2 | L | M |
| 7 Write EHR | Writes a double-book, or confirms to the patient while the EHR write failed | **3** | L if no read-back | H | Cancellation never written → no-show recorded, slot wasted, fee charged wrongly | 3 | M | M |
| 8 Late-cancel | Tells patient a fee applies when it doesn't, or waives one it shouldn't | 2 | M | H | Never mentions the policy | 1 | M | H |
| 9 Coverage | "Yes, you're covered" when deductible/visit cap applies → financial harm, complaint | **4** | L | L (trust) | Doesn't route a billing dispute → complaint escalates | 3 | M | M |
| 10 Reminders | Reminder includes diagnosis/body part on a shared phone; reminder for a cancelled appt; wrong time zone/clinic address | 3 (PHI) / 2 | M | L / H | Reminder not sent → no-show | 2 | M | H |
| 11 Clinical | Gives medical advice ("ice it, you'll be fine") | **5** | L | L | Doesn't escalate red-flag symptoms (calf pain/swelling post-op, chest pain, new numbness/weakness, bowel/bladder change, fever with incision redness, fall with new pain) | **5** | L | L |

**What the scores mean:**

- **The two most dangerous failures are both misses at step 2/11 and step 1.** They are hard to detect and can't be reversed. These two steps get the strongest controls and the lowest autonomy.
- **Step 4 errors cost money, and nobody notices them until a claim is denied weeks later.** The AI needs hard gates here, not judgement. The EHR's own numbers decide.
- **Most scheduling errors (steps 3, 5, 7) are cheap.** The patient can see them, and they're easy to reverse. A confirmation step plus an EHR read-back makes these safe to automate.

---

## 5. Autonomy level by step

The autonomy levels used in the table:
- **A0:** Humans only. The AI can't act, and it doesn't draft anything clinical.
- **A1:** The AI drafts and a human sends or acts.
- **A2:** The AI acts after an explicit patient confirmation. Staff can see everything and audit samples.
- **A3:** The AI acts with no confirmation. Staff review after the fact.

| Step | Autonomy | Conditions / hard gates |
|------|----------|------------------------|
| Identity (known number, single patient on file) | A3 | Phone matches exactly one active patient. Replies use first name only until the patient confirms. |
| Identity (shared number, multiple patients, number not on file, guardian) | A2 | Ask for patient first name + DOB before discussing any appointment. If they don't match, give a generic reply ("Please call the clinic at …") and log it. |
| Reschedule existing appointment | **A2** | All gates must pass: (a) authorized visits remain *after* this booking, (b) the new date is before auth/POC expiry, (c) the slot respects POC frequency, (d) same therapist or same specialty qualification, (e) no symptom keywords anywhere in the thread, (f) the EHR write succeeds and is read back before the patient gets a confirmation. If any gate fails, go to A1. |
| Cancel existing appointment | A2 | Confirm which appointment. State the late-cancel policy if it applies. **Always offer a reschedule.** If the cancellation leaves the patient with no future visit while their POC is active, flag it to the therapist's queue (a dropout-risk signal). |
| Book follow-up visit (established patient, active POC) | A2 | Same gates as reschedule. |
| Book new patient / initial eval | A1 | The AI collects name, DOB, referral source, insurance, and preferred clinic/times, then hands off to staff. Insurance verification and referral checks stay with humans. |
| Authorization exhausted / POC expired | A1 (AI informs, staff act) | The AI tells the patient plainly and offers a billing callback. It creates a task for billing *and* the treating therapist. It does **not** book. |
| Late-cancel fee decisions (waive/charge) | A0 | The AI states the policy only. Staff decide on waivers. |
| Coverage: "how many visits do I have left?" | A3 | Read the auth record and state the numbers with their source and date ("Your record shows 8 of 12 authorized visits used, as of today"). |
| Coverage: "am I covered / what will I owe / why was I billed" | A1 | The AI acknowledges, says billing will answer, and routes the question with full context. It never gives a cost figure or a yes/no on coverage. |
| Reminders (standard) | A3 | Fixed templates only: date, time, clinic name/address, confirm/reschedule instructions. No diagnosis, body part, therapist specialty or visit purpose. The AI checks that the appointment still exists right before sending. |
| Reminder replies ("C", "can't come", "running late") | A2/A3 | "C" → mark confirmed (A3). "Running late" → notify the clinic desk (A3). Anything else follows the matching flow above. |
| **Any symptom, pain, injury, wound, medication, "should I come in"** | **A0 for the decision; the AI only sends a fixed safety message and routes** | See section 6. |
| Complaints, angry tone, legal language, requests for records | A1 | Route to the clinic manager queue. The AI sends a holding reply. |
| Message the AI can't classify with confidence | A1 | Route with a holding reply. Never guess. |

**Why rescheduling is A2 and not A3:** asking the patient to confirm costs one extra text. In return, the patient checks the AI's reading of "Thursday," and a wrong-appointment error becomes nearly impossible.

**Why clinical is A0 even for "minor" pain:** the AI can't tell expected soreness after exercise from a DVT or a failing post-op repair. Staff can't tell either over text, but they can call, and they can escalate to the therapist. When the AI judges a message to be low risk, that judgement is itself the miss this design must avoid.

---

## 6. The clinical-message path

The single most important part of the design.

**Detection: tune it to catch too much.**
- Run a symptom/clinical classifier on **every** inbound message, including ones inside a scheduling thread ("can we move to Friday, my back is killing me since the last session").
- Back it with a keyword/phrase list as a floor, so the classifier can only *add* flags, never remove them: pain, hurt, worse, swelling, swollen, numb, tingling, can't walk, fell, fall, bleeding, incision, red, hot, fever, chest, breath, calf, leg swollen, dizzy, and Spanish equivalents.
- **Target:** close to zero missed clinical messages. A high false-positive rate is acceptable at the start. Measure the cost of the extra staff reviews and tune *only* against a labeled set that shows recall holds.

**What the patient sees (fixed template, not generated):**
> "Thanks for letting us know. I'm an automated assistant and can't give medical advice. I've sent your message to your care team at [Clinic] and someone will contact you [today by X / first thing tomorrow]. **If you have chest pain, trouble breathing, sudden swelling or pain in your calf, or new weakness or numbness, call 911 or go to the nearest emergency room now.**"

- Send the template word for word. LLM wording can drift.
- If the message also asked to reschedule, the AI may still offer to hold the scheduling part ("I can still help move your appointment, reply YES"), but the clinical flag goes out first and doesn't depend on that answer.

**What staff see:**
- A **Clinical** queue that sits above all other work, colour-coded, with the full thread, the patient's POC summary (diagnosis, surgery date if post-op, treating therapist), and a timer.
- **Service-level target (to set with clinical leadership):** a human acknowledges within 30 minutes during business hours. If nobody acknowledges, the case escalates to the clinic manager, then to a designated on-call PT.
- **After hours:** the patient gets the same message, stating the actual next contact time. The case goes to a morning-first queue. If the group has an on-call clinician, red-flag keyword hits page them. If it doesn't, the 911/ER line in the template is the only safety net after hours, and leadership should make that choice explicitly.

**Closing the loop:** a clinical case can't be closed until a staff member records the outcome (called patient / therapist notified / advised urgent care / no action needed + reason).

---

## 7. Experience design

### 7.1 Patient-facing principles

1. **Say it's automated, once, up front, in every new conversation.** For example: "Hi Maria, this is the automated scheduling assistant for Riverside PT. Reply STAFF anytime to reach a person."
2. **"STAFF" (or "AGENT", "HUMAN", "PERSON") always works.** It hands the thread to the clinic queue straight away, with a stated response time.
3. **Always confirm in specifics before writing.** "Move your Thu Mar 12, 2:00pm visit with Dana at Riverside to Fri Mar 13, 10:30am? Reply YES to confirm." Use the full date, time, therapist and clinic. No relative dates in confirmations.
4. **Confirm the result from the EHR, not from the AI's intent.** "Done. You're booked Fri Mar 13, 10:30am with Dana at Riverside. Your Thursday visit is cancelled." Send this only after the read-back succeeds. If the write fails, say: "I couldn't complete that change. A staff member will text you by [time]," and create a task.
5. **Offer two or three slots, not one.** Show the same therapist first and say when it isn't the same therapist ("10:30am with Sam (Dana is out Friday)").
6. **State limits in plain words and give the next step.** Example for exhausted authorization: "Your insurance has authorized 12 visits and our records show all 12 have been used. Before we can book more, our billing team needs to check with your insurer. They'll call you by [date], or you can reach them at [number]. I've also let Dana know."
7. **Coverage answers show their source and limits.** "Our records show 8 of 12 visits used as of today. For costs, copays or what your plan covers, billing can give you an exact answer: [number]." Never "you're covered."
8. **Keep PHI out of the message body.** Reminders and confirmations name no diagnosis, body part or treatment type. Use first names only, and use none at all until identity is confirmed on shared or unknown numbers.
9. **Language:** detect it and reply in the same language from approved templates. If the language isn't supported, send a bilingual holding message and route to staff.

### 7.2 Staff-facing console

- **One unified inbox across all 14 clinics**, filterable by clinic, with queues in priority order: **Clinical → Failed/blocked actions → Billing/auth → Complaints → Unclassified → New patient**.
- **Each AI-handled thread shows:**
  - what the AI understood (intent, appointment identified)
  - which gates it checked, with the values it read (e.g. "Auth: 9/12 used, expires 4/30 ✔"; "POC freq 2x/wk ✔")
  - what it did, and the EHR read-back
  - a one-click **Undo** for any AI scheduling action within the same day, which restores the original slot if it's still open
- **Takeover:** staff can take a thread at any point. The AI stops replying in that thread until staff hand it back.
- **Daily audit sample:** each clinic reviews a random sample of AI-completed threads (start at 10%), marking each correct, incorrect or should-have-escalated. These labels feed the metrics in section 9.

### 7.3 Therapist touchpoints

- A therapist's queue gets an item when the patient reports a clinical symptom, cancels and leaves no future visit while the POC is active, or runs out of authorized visits.
- These three items are the misses the front desk catches informally today. The AI has to make them explicit, or they'll be lost.

---

## 8. Specific failure cases and how the design handles them

| Scenario | Handling |
|----------|----------|
| "need to move Thursday", but the patient has Thursday visits this week and next | AI asks: "Do you mean Thu Mar 12 at 2:00pm or Thu Mar 19 at 2:00pm?" |
| Rescheduled date falls after auth expiry | Gate fails. AI: "I can't book past Mar 31 because that's when your current authorization ends. I've asked billing to check on an extension; they'll contact you by [date]." Billing task created. |
| Text from a number shared by mother and son, both patients | AI asks for first name + DOB before giving appointment details. |
| Patient texts "cancel all my appointments, I'm done" | AI confirms the cancellations and doesn't argue. A task goes to the therapist (discharge/dropout) and to billing if any balance is owed. |
| "Running late 10 min" | Clinic desk notified. AI replies with an acknowledgement only and makes no promise about being seen. |
| Patient replies to a reminder: "is it ok to come if I have a fever?" | Clinical path. A symptom question is never handled as a scheduling question. |
| Message mentions suicidal thoughts or abuse | Fixed crisis template (988 / 911) and immediate clinic-manager alert. Same A0 rule. |
| EHR API down | AI stops booking. Replies: "Our scheduling system is temporarily unavailable; a staff member will text you by [time]." Staff queue fills. No confirmations go out for unconfirmed writes. |
| Patient says "STOP" | Handled by the platform. AI sends no further messages, including reminders, until they opt back in. Staff see a flag on the record. |

---

## 9. Metrics and rollout

### Measures (per clinic, weekly)

| Measure | Why | Starting target (to calibrate in pilot) |
|---------|-----|---------------------------|
| **Clinical-message recall** (on audited + labeled sample) | The most severe miss | ≥ 99%. Any confirmed miss triggers a review. |
| Clinical-queue time-to-human-acknowledge | Escalation only works if someone answers | Within SLA set by clinical lead |
| Scheduling action error rate (wrong appt/slot/write) | Wrong-action cost | < 1% of AI-completed actions |
| Bookings made past auth/POC limits | Financial wrong action | 0 (hard gate, so any occurrence is a bug) |
| PHI-to-wrong-recipient incidents | Privacy | 0 |
| Containment: % threads completed without staff | Value | Track, don't target early. Pushing this up too soon pushes escalation down. |
| Patient opt-out rate and "STAFF" request rate | Trust | Compare against pre-launch SMS opt-out baseline |
| No-show rate | Business outcome | Compare to the pre-launch baseline per clinic |

### Rollout

1. **Shadow (2–4 weeks, 2 clinics):** the AI classifies and drafts. Staff send everything. Measure clinical recall and intent accuracy on real traffic, and build the labeled set.
2. **Assisted (A1 everywhere):** staff approve AI drafts with one click. Track the edit rate per intent.
3. **Graduate intents one at a time to A2/A3,** in this order: reminders → "C" confirmations → visits-remaining questions → reschedule → cancel → follow-up booking. Each step needs its audit error rate under target for a set period at the earlier level.
4. **Expand clinic by clinic.** The clinical path stays at A0 permanently. That isn't a pilot setting to relax later.

**Roll back any intent to A1** if audited errors pass the threshold, after an EHR change or a model/prompt change, or after any clinical miss or PHI incident.

---

## 10. Decisions needed from the clinic group

1. Clinical escalation SLA, and who is on call after hours (or the explicit decision that there isn't anyone).
2. Wording of the safety template and the red-flag list, signed off by a clinical lead.
3. Whether the AI may cross-book to another therapist or another clinic location.
4. Late-cancel policy text, and who can waive fees.
5. Whether auth/POC data is reliable enough in the EHR to act as a hard gate. If it's often stale, rescheduling should stay at A1 until it's cleaned up.
