# Patient SMS Assistant: Risk Map, Autonomy Levels and Experience Design

**Scope:** AI assistant handling patient SMS across 14 outpatient PT clinics: booking, rescheduling, cancelling, insurance-coverage questions, reminders, and inbound clinical messages (e.g., "my pain is worse").

## 1. Assumptions

Stated because the request does not specify them; each one changes the design if wrong.

1. **EHR/PM system has a scheduling API** that exposes provider calendars, appointment types, and plan-of-care (POC) visit counts / authorization counts. If it is read-only, the AI can propose but staff must write every change, which changes the economics but not the risk map.
2. **Authorization data in the EHR is imperfect.** Visit counts lag (a visit completed today may not be posted), authorizations get extended by phone, and some payers count by date range, not visit number. I treat the auth count as "usually right, sometimes stale."
3. **Patients have consented to SMS** (TCPA consent for automated texts) and the vendor will sign a BAA. SMS is not a secure channel, so minimum-necessary PHI goes in texts.
4. **No clinician monitors the SMS inbox in real time.** Front desk is staffed during clinic hours (assume roughly 7am–7pm weekdays, partial Saturday). After hours, nobody reads texts until morning.
5. **Patients include older adults, post-surgical patients, workers' comp and auto-injury cases, and some minors** (guardian texts on their behalf). Some patients share phones or use a family member's number.
6. **Clinic policies exist** for late-cancel/no-show fees, minimum notice, and which visit types require a specific therapist (evals, re-evals, discharge visits).

## 2. The workflow, step by step

Using the colleague's own example ("need to move Thursday") as the main path, plus the other intents.

| # | Step | What happens today |
|---|------|--------------------|
| 1 | **Identify the sender** | Staff recognize the number or ask name/DOB. |
| 2 | **Classify intent** | Reschedule, book, cancel, coverage question, clinical concern, billing, other. |
| 3 | **Resolve the reference** | "Thursday" → which appointment (patients may have 2–3 per week, at different clinics). |
| 4 | **Check eligibility to schedule** | POC visit count, auth remaining, auth expiry date, POC expiry / re-eval due, referral/prescription validity. |
| 5 | **Find slots** | Same therapist preferred; visit type constraints; clinic location; patient availability. |
| 6 | **Offer and confirm** | Present 2–3 options; patient picks. |
| 7 | **Write to EHR** | Cancel old, book new, apply late-cancel policy if relevant. |
| 8 | **Out-of-visits handoff** | "You've used your authorized visits, call billing." |
| 9 | **Answer coverage questions** | "Does my insurance cover this?", "How many visits do I have left?", "What's my copay?" |
| 10 | **Reminders** | Outbound reminders, confirmations, no-show follow-up. |
| 11 | **Clinical messages** | "Pain is worse", "knee is swollen", "fell yesterday", "can I skip my exercises". |

## 3. Risk scoring

Each step is scored **twice**: the cost when the AI does the wrong thing (wrong action) and the cost when the AI fails to do something it should have (missed action). These are different failure modes with different mitigations, and lumping them hides the worst risk in this product (step 11, missed action).

Scale: **1** = minor annoyance, fixed in one message. **3** = real cost: lost visit, staff rework, patient frustration, small revenue loss. **5** = patient harm, regulatory/privacy breach, or significant financial/trust damage.

Reversibility and detectability modify the score: a mistake the patient notices immediately is cheaper than one discovered when they show up to a locked door.

| # | Step | Wrong action (example) | Score | Missed action (example) | Score | Notes |
|---|------|------------------------|:-----:|-------------------------|:-----:|-------|
| 1 | Identify sender | Treats a shared/family phone as the patient; discloses appointment or insurance info to wrong person | **5** | Fails to recognize a known patient; asks them to verify again | 1 | Wrong action = HIPAA disclosure. Dominant risk for steps 3, 4, 9. |
| 2 | Classify intent | Reads "I can't do Thursday, my knee is killing me" as reschedule only | **5** (when it hides a clinical signal) / 2 otherwise | Fails to recognize intent, asks to rephrase | 1–2 | The scheduling misclassification is cheap; misclassifying away a clinical signal is not. |
| 3 | Resolve reference | Moves the wrong appointment (Tue instead of Thu, or the other clinic) | 3 | Asks for clarification when unambiguous | 1 | Detectable if confirmation message is explicit. |
| 4 | Eligibility check | Books a visit beyond authorization → denied claim, patient balance-billed; or schedules past POC expiry without re-eval | 3–4 | Wrongly tells patient they're out of visits (stale count) → patient stops therapy | **4** | Missed/false-negative here causes care interruption. Data is known to be stale. |
| 5 | Find slots | Offers slot with wrong visit type or wrong therapist (e.g., eval with a PTA) | 3 | Offers no slots when slots exist | 2 | Rules are deterministic; should not be AI-judged. |
| 6 | Offer/confirm | Treats "ok" or "thanks" as a confirmation of an option | 3 | Patient intends to confirm, AI doesn't register it | 2 | Requires explicit selection. |
| 7 | Write to EHR | Double-books, cancels without rebooking, applies late-cancel fee incorrectly | 3–4 | Confirms to patient but write fails silently → patient arrives, no appointment | **4** | Silent write failure is the worst scheduling outcome: patient believes something false. |
| 8 | Out-of-visits handoff | Tells patient they're out when they aren't | 4 | Doesn't flag exhaustion; patient keeps attending uncovered | 3–4 | Should never be a dead end ("call billing") — route to a person. |
| 9 | Coverage questions | States coverage/copay/benefit as fact and it's wrong ("yes, covered, $20 copay") | **4–5** | Declines to answer anything, patient calls anyway | 2 | Confident wrong financial statements create disputes and trust loss; payer contracts are the source of truth, not the AI. |
| 10 | Reminders | Reminder for cancelled appt; wrong time/location; PHI in the text body; texts patient who opted out | 3 (5 for opt-out/PHI) | Reminder not sent → no-show | 2–3 | Templated and deterministic; low AI involvement needed. |
| 11 | Clinical messages | Gives clinical advice ("ice it and rest, skip exercises") or reassures ("that's normal") | **5** | **Fails to detect or escalate a red-flag symptom** (post-op calf pain/swelling → DVT; new numbness/weakness; bowel/bladder changes → cauda equina; fever at incision; fall with head strike; chest pain/shortness of breath) | **5** | Highest-severity cell. Missed action is the more likely failure because the signal is often buried in a scheduling message. |

### What this table says

- **The highest risks are not scheduling.** They are (a) missed clinical escalation, (b) disclosure to the wrong person, (c) confident wrong statements about coverage, and (d) confirming something to a patient that didn't actually happen in the EHR.
- **Scheduling itself is medium risk and highly reversible** as long as every change is confirmed back to the patient in explicit terms and staff can see and undo it.
- **Missed actions dominate in steps 4, 7 and 11.** These need active detection (monitoring, reconciliation, broad triggers), not just "the AI shouldn't do X" rules.

## 4. Autonomy levels by step

Levels used:

- **L0 – Never AI.** AI does not perform the step; it routes to a human.
- **L1 – Draft only.** AI prepares; human sends/does.
- **L2 – Act with human approval.** AI acts after a staff member approves (one click).
- **L3 – Act, human notified/audits.** AI acts; actions are logged in a staff queue and sampled.
- **L4 – Fully autonomous.** AI acts; only exceptions surface.

| Step | Launch autonomy | Target autonomy (after evidence) | Conditions / guardrails |
|------|:---:|:---:|-----|
| 1 Identify sender | L3 for known number + match; L0 for unknown or multiple matches | Same | Known mobile number tied to exactly one patient (or a guardian with documented authorization) → proceed. Unknown number, multiple patients on number, or number changed recently → verify (name + DOB) before *any* PHI; unresolved → staff. Never reveal whether someone is a patient to an unverified number. |
| 2 Intent classification | L3 | L3 | Clinical-signal check runs on **every** inbound message regardless of the primary intent (see step 11). |
| 3 Resolve reference | L4 if exactly one match; ask patient if ≥2 | L4 | Always echo back day, date, time, clinic and therapist before acting. |
| 4 Eligibility check | **Rules engine, not AI.** AI reads the result. If within limits with margin → proceed. If at/near limit (≤2 visits left), auth expiring within 7 days, POC/re-eval due, or data older than last visit → L0, staff queue | L3 near-limit once auth data reconciliation is proven | AI never tells a patient "you have no visits left." It says the team needs to confirm coverage before booking and a person will follow up. |
| 5 Find slots | L4 (deterministic slot search with visit-type/therapist rules) | L4 | Evals, re-evals, discharge visits, new-patient intake, and workers' comp/auto cases: offer slots only from rule-qualified providers; new evals start at L2. |
| 6 Offer/confirm | L4 with explicit selection required ("Reply 1, 2 or 3") | L4 | Ambiguous replies ("ok", "sure", "👍" with multiple options) → re-ask, never assume. |
| 7 Write to EHR | **Reschedule/cancel of existing follow-up visits: L3.** New patient bookings, evals: L2. Late-cancel fee application: L0 (staff decides) | Reschedules L4 after 60 days of clean audit; fees stay with staff | Write → read-back verification → only then send confirmation to patient. Failed write = patient gets "we're confirming this, you'll hear back within X" and the item goes to staff. |
| 8 Out-of-visits handoff | L0 decision; AI handles the message and warm handoff | L1 (AI drafts the note to billing) | Never a dead end: AI creates a billing task with context, tells the patient someone will contact them and by when, and offers a callback time. |
| 9 Coverage questions | **Answer from verified record only**, with source and date. No payer-rule interpretation, no copay/cost estimate, no "is X covered." Those → L0 to billing | Narrow L3 for factual lookups (visits remaining on file, auth end date) once data accuracy is measured | Template: "Our records as of [date] show [N] visits authorized through [date]. For coverage or cost questions, our billing team will text/call you by [time]." |
| 10 Reminders | L4 (templated, generated from EHR schedule at send time, not cached) | L4 | Minimum-necessary content (no diagnosis, no provider specialty that reveals condition beyond clinic name). Respect STOP/opt-out and quiet hours. |
| 11 Clinical messages | **L0 for any response content. AI's only jobs: detect, escalate, send fixed safety message.** | L0 permanently | See section 5.3. The AI never assesses, advises, reassures, or triages severity for the patient. |

**Rationale for the line:** the AI is trusted where the decision is rule-based and the mistake is visible and reversible (finding and moving routine follow-up visits). Staff remain involved wherever the AI would be interpreting something it can't verify (insurance rules, stale auth counts, clinical symptoms, ambiguous identity) or where the outcome is a money or care decision (fees, out-of-visit handling, new evals).

## 5. Experience design

### 5.1 Principles

1. **Say what it is.** First message in any thread and in the opt-in: "This is [Clinic]'s automated scheduling assistant. Staff review messages during clinic hours. If this is an emergency, call 911." No human persona, no name pretending to be staff.
2. **Confirm in concrete terms, after the system confirms.** Every change ends with a message that states exactly what is now true, sent only after the EHR read-back succeeds.
3. **Never a dead end.** Every "I can't do that" names who will do it and when.
4. **Show the limits where they matter**, not as a wall of text up front.
5. **Make it easy to reach a person.** "Reply STAFF at any time" (and natural-language equivalents like "can I talk to someone").

### 5.2 Scheduling: the happy path

> **Patient:** need to move thursday
>
> **AI:** Sure. Your appointment on Thu Dec 10 at 4:30pm with Dana at the Shadyside clinic, is that the one? Here are open times with Dana this week:
> 1) Fri Dec 11, 7:30am
> 2) Fri Dec 11, 5:00pm
> 3) Mon Dec 14, 4:30pm
> Reply 1, 2 or 3, or tell me another day/time that works.
>
> **Patient:** 2
>
> *(system: cancel Thu, book Fri 5pm, read back from EHR, success)*
>
> **AI:** Done. You're now booked Fri Dec 11 at 5:00pm with Dana at Shadyside. Your Thursday appointment is cancelled. Reply STAFF if anything looks wrong.

Design choices:
- **Echo the appointment being changed** (day, date, time, therapist, clinic), which catches step-3 errors before they happen.
- **Numbered options** make confirmation explicit (step 6 risk).
- **Confirmation only after read-back** (step 7 missed-action risk).
- **Late cancellation:** if the change is inside the late-cancel window, the AI does not apply or waive a fee. It says: "Since this is within 24 hours, the front desk will review whether our late-cancel policy applies. I've noted that you contacted us today at 9:12am." Then L0 to staff.

### 5.3 Clinical signals: detect, escalate, don't advise

**Detection:** runs on every inbound message, including scheduling ones, before intent handling. Tuned for **recall over precision**: a false alarm costs a staff minute; a miss can cost a patient's health. Triggers include pain/swelling/numbness/weakness/fever/redness/fall/bleeding/can't walk/bowel or bladder/chest/breath, plus phrases like "worse," "something's wrong," "is this normal." Combine keyword lists with the model's classifier; either one firing escalates.

**Two tiers:**

- **Red-flag tier** (emergency-pattern words: chest pain, trouble breathing, calf pain + swelling after surgery, new numbness in groin/saddle area, loss of bowel/bladder control, sudden weakness, head strike after a fall, fever with incision redness):
  > "Thank you for telling us. Some symptoms need urgent attention. If you have chest pain, trouble breathing, sudden weakness, or new numbness, call 911 or go to the nearest emergency room now. I've alerted our clinical team, and a therapist will contact you."
  Staff alert: page/push to clinic lead and on-call PT, not just a queue item. After hours: route to the clinic's on-call process or the answering service; if there is no clinical on-call, the patient message must say so honestly ("Our clinic is closed until 7am. Please don't wait for us if this is urgent: call 911 or your surgeon's office.").

- **Concern tier** (pain worse, soreness, unsure whether to continue exercises):
  > "Thanks for letting us know. I'm not able to give medical advice, so I've sent your message to your therapist's team. Someone will reach out by [time today / tomorrow morning]. If it gets much worse or you're worried, call your doctor or 911."
  The scheduling request in the same message is **held**, not completed, until staff review (the therapist may want to see them sooner, not later).

**Never:** reassure ("that's normal after surgery"), recommend (ice, rest, skip exercises), estimate severity to the patient, or continue a conversation about symptoms. Symptom content goes to staff verbatim.

### 5.4 Coverage questions: show the source and the date

> **Patient:** how many visits do I have left
>
> **AI:** Our records as of Dec 3 show 4 of 12 authorized visits remaining, with your authorization ending Jan 15. Visits from the last day or two may not be counted yet. For questions about what your plan covers or what you'll owe, I can have our billing team contact you. Want me to do that?

> **Patient:** will my insurance cover dry needling
>
> **AI:** I can't confirm what your plan covers, since that depends on your specific plan. I've asked our billing team to look into it. They'll text or call you by tomorrow at 5pm.

The "as of" date and the caveat about recent visits are how the product shows confidence and limits honestly: the patient learns the number is a record, not a guarantee.

### 5.5 Out-of-visits / near-limit

Instead of "call billing":

> "Before booking more visits, our team needs to check your insurance authorization. I've sent a note to our billing team with your request. They'll contact you by [time]. Your next scheduled visit on [date] is still on the calendar." (Never cancel an existing appointment because of auth status; that is a staff decision.)

### 5.6 Identity and privacy

- Unknown number: "To protect your privacy, please reply with your full name and date of birth." Max 2 attempts → staff.
- Verified sender who is not the patient (guardian, spouse): only if an authorized-representative record exists; otherwise generic responses only.
- Texts never include diagnosis, body part, surgery type, or balance amounts. Reminder template: "Reminder: [Clinic] appt [Day Date Time] at [Location]. Reply C to confirm, R to reschedule."
- Wrong-number replies ("who is this?") get a non-identifying response and the number gets flagged.

### 5.7 Staff-side experience

The staff console is as important as the patient side, because staff are the safety net for every L0–L3 step.

- **Unified queue** sorted by urgency: Red-flag clinical (with alert sound/push) → Concern clinical → Failed writes → Identity issues → Billing/auth → Fee review → Routine audit.
- **Each item shows:** full conversation, what the AI did and what it held back, the EHR state before/after, why it escalated (e.g., "auth: 2 visits left, data last updated Nov 28"), and the SLA promised to the patient.
- **One-click actions:** approve, edit-and-send, undo (revert the EHR change and notify patient with a template), take over thread (AI goes silent until released).
- **Promised-SLA tracking:** if the AI told a patient "by 5pm," the item turns red at 4pm. A missed promise is a trust failure that the AI caused and staff must close.
- **Daily digest per clinic:** count of AI-completed reschedules, escalations, overrides, and any undo actions.

### 5.8 Recovery

- **Patient-initiated:** "STAFF," "that's wrong," "I didn't ask for that" → AI stops acting, apologizes briefly, routes to staff with priority.
- **Staff undo:** reverts EHR change and sends a correction message drafted by the AI, approved by staff.
- **System failure:** if EHR is unreachable, the AI switches to "message-taking mode" ("Our scheduling system is temporarily unavailable. I've saved your request and staff will confirm by [time]."), and does not offer slots from a cached calendar.
- **Reconciliation job:** nightly, compare every AI-confirmed change in SMS logs against the EHR schedule. Any mismatch → staff queue and patient correction before the appointment date. This is the main defense against the silent-write-failure missed action.

## 6. Controls and monitoring

| Risk | Control | Metric / threshold |
|------|---------|--------------------|
| Missed clinical escalation | Recall-tuned detector + keyword backstop; weekly review of a sample of *non-escalated* messages by a PT | Target: zero known misses on red-flag tier; sample ≥200 non-escalated messages/week at launch. Any miss → incident review, detector update. |
| Clinical advice given | Output filter blocking advice/reassurance language; fixed templates for clinical responses | Zero tolerance; monitored in audit sample. |
| Wrong-person disclosure | Identity rules (section 5.6); no PHI before verification | Any incident → privacy officer; breach assessment per HIPAA. |
| Wrong coverage statement | Answer only from record fields with date; block free-text benefit claims | Audit 100% of coverage-related replies for first 30 days. |
| Silent EHR write failure | Read-back before confirm; nightly reconciliation | Mismatch rate <0.5%; all caught before appointment date. |
| Wrong appointment moved | Echo-back + numbered confirmation | Patient "that's wrong" rate; undo rate <2%. |
| Auth/booking past limit | Rules engine gate; near-limit to staff | Denied claims attributable to AI bookings: tracked monthly; target zero. |
| Opt-out / quiet hours | Hard system rules, not model judgment | Zero violations (TCPA exposure). |
| Unmet promises to patients | SLA timers in staff console | % of follow-ups met within promised time ≥95%. |

## 7. Rollout plan

1. **Shadow mode (2–4 weeks, 2 clinics):** AI reads every inbound text and drafts responses and actions; staff handle as today and rate the drafts. Measure intent accuracy, clinical-signal recall against staff judgement, identity edge cases, and how often auth data is stale.
2. **Assisted mode (4 weeks, same 2 clinics):** routine reminders at L4; reschedules/cancels at L2 (staff one-click approve). Clinical tier live as detect-and-escalate.
3. **Limited autonomy (expand to all 14):** reschedule/cancel of follow-up visits move to L3 once undo rate, reconciliation mismatch and patient "that's wrong" rate meet thresholds for 4 consecutive weeks.
4. **Per-clinic gates:** clinics with different EHR configurations or high workers' comp/auto volume enter later.
5. **Kill switch:** per-clinic and global toggle to drop back to message-taking mode, usable by clinic managers without engineering.

## 8. What stays with staff permanently

- Any response to symptoms or clinical questions.
- Insurance benefit interpretation, cost estimates, and anything that requires calling a payer.
- Decisions when visits/authorization are exhausted or near exhaustion.
- Late-cancel and no-show fee decisions.
- Identity resolution when the number is unknown, shared, or disputed.
- New-patient evaluations and visit types with clinical prerequisites (at least until the shadow data says otherwise).

## 9. Decisions this team needs to make before build

1. **After-hours clinical coverage:** does any clinician respond to red-flag escalations after hours? The patient-facing wording depends on the honest answer.
2. **Who owns the red-flag symptom list:** a PT clinical lead should sign off on it and review it quarterly.
3. **Late-cancel policy:** keep it with staff (recommended) or codify it so it can be applied consistently.
4. **Authorization data freshness:** what is the actual lag between a completed visit and the count updating? The shadow period should measure it; it determines when step 4 can move up a level.
5. **Guardian/representative records:** are they in the EHR in a form the system can read?
