# Patient SMS Assistant: AI Risk Map and Autonomy Plan
14 outpatient PT clinics: booking, rescheduling, cancelling, coverage questions, reminders

## 1. Bottom line

- **The AI can act on its own** for schedule changes that stay inside rules the system can check: a verified patient moving or cancelling an existing follow-up visit, while the plan of care is active, authorized visits remain, and the slot is with the same clinician type at a clinic the patient already uses. It can also send reminders and confirmations, and answer factual questions about the patient's own record ("you have 4 of 12 authorized visits left") as long as it does not interpret them.
- **The AI drafts and staff approve** anything that depends on judgment or on a payer: new evaluations, the last authorized visit or past it, plan-of-care renewals, transfers between clinicians or clinics, and any coverage question beyond what is on file.
- **The AI never handles on its own**: clinical symptoms (pain getting worse, new symptoms, falls, signs of post-op complications), billing disputes, anything an unverified sender asks about, and anything from someone other than the patient (a parent, spouse or caregiver not on file).
- **The biggest risk is the AI missing something, not doing something wrong.** A wrongly booked slot costs a phone call. A message about a red-flag symptom that gets treated as a scheduling request, or not answered at all, can hurt a patient and expose the practice. So the symptom detector has to over-trigger on purpose, and every inbound message gets a guaranteed path to a human within a set time.

## 2. Assumptions

1. The EHR/PM system (e.g. WebPT, Raintree or similar) has an API for reading and writing the schedule, appointment types, the patient's plan of care (start date, recert or end date, authorized visits, visits used) and insurance on file. If authorization counts are only kept in notes or spreadsheets, the AI cannot rely on them, and every scheduling action falls back to "draft, staff approves" until that data is structured.
2. Each clinic has a front-desk team that can work a shared SMS queue during business hours. After hours there is no clinical staff on SMS.
3. The SMS vendor will sign a BAA, and patients have given written consent to receive texts (needed both for TCPA and for sending PHI by SMS).
4. Most patients are adults on a plan of care for 2 to 3 visits a week over 4 to 12 weeks. Some are post-surgical. Some are minors. A notable share are Medicare patients.
5. "Insurance-coverage questions" mostly mean "is this covered / how many visits do I have / what will I owe". The clinics do not want staff or AI to promise coverage that the payer decides.
6. The AI is a language model with tools (calendar read/write, patient lookup, plan-of-care read, message send, handoff to queue), not a decision tree. Its output is checked by code before any write.

## 3. Workflow map

The real flow today, broken into steps where a mistake can happen.

| # | Step | What staff do today | What the AI would do |
|---|------|---------------------|----------------------|
| 1 | Receive and identify | Recognise the number, or ask the patient's name and date of birth | Match the phone number to a patient; verify identity before sharing PHI |
| 2 | Understand the request | Read "need to move Thursday" and know which appointment | Classify intent (book, move, cancel, coverage, symptom, billing, other) and resolve which appointment |
| 3 | Screen for clinical content | Notice "my knee is way more swollen" and pass to the PT | Detect symptom language in every message, whatever else it asks |
| 4 | Check eligibility | Look at plan-of-care dates and visit count | Read POC end/recert date, authorized vs used visits, referral or Medicare cert status |
| 5 | Find slots | Look at the calendar for the patient's PT or an equivalent one | Search slots by appointment type, clinician, clinic, duration, equipment/room |
| 6 | Offer and confirm | Text options, wait for reply | Offer 2 to 3 slots, take explicit confirmation |
| 7 | Write to EHR | Move the appointment | Cancel old slot and book new one atomically |
| 8 | Handle limits | "You've used all your visits, call billing" | Explain the limit and route to billing |
| 9 | Answer coverage questions | Read benefits on file, or say "ask billing" | Give facts on file; route anything interpretive |
| 10 | Reminders | Automated or manual reminders | Send reminders, process replies (confirm, cancel, "running late") |
| 11 | Close the loop | Mark the conversation done | Log what happened, send confirmation, hand off anything open |

## 4. Risk scoring

Scored separately for **wrong action** (the AI does something it should not have, or does it wrong) and **missed action** (the AI fails to act, escalate or notice). Each is scored on Cost (1 to 5, combining harm to patient, money and trust), Likelihood (1 to 5, before mitigation) and Detectability (how soon someone notices: Fast / Slow / Never).

| # | Step | Wrong action: example | Cost | Lik. | Detect | Missed action: example | Cost | Lik. | Detect |
|---|------|-----------------------|------|------|--------|-------------------------|------|------|--------|
| 1 | Identify | Shares appointment or plan details with a family member using a shared phone, or a recycled number | 4 (HIPAA breach, trust) | 3 | Never, unless complained about | Fails to recognise a real patient, forces extra steps | 1 | 3 | Fast |
| 2 | Understand | Moves the wrong appointment ("Thursday" when there are two Thursdays booked) | 2 | 3 | Fast if confirmation is clear | Ignores a second request in the same text ("move Thursday and cancel next week") | 2 | 3 | Slow |
| 3 | Clinical screen | Gives medical advice ("ice it and rest, that's normal") | 5 | 2 | Never | Treats "pain is way worse since surgery, calf is swollen" as a reschedule; no clinician sees it | 5 | 3 | Never, or too late |
| 4 | Eligibility | Books past authorized visits or past POC/cert end date, visit later denied, patient billed or clinic writes off | 3 (money, trust) | 3 | Slow (at claim denial, weeks later) | Fails to flag that the POC needs re-evaluation, patient keeps coming without a valid plan | 3 | 3 | Slow |
| 5 | Find slots | Offers a slot with the wrong clinician type (PTA for a visit that needs a PT, or a non-specialist for pelvic health or vestibular), wrong duration, wrong clinic | 3 | 3 | Slow (at check-in) | Offers no slots when an equivalent clinician had openings; patient drops off | 2 | 3 | Never |
| 6 | Confirm | Books without explicit yes ("ok" was about something else) | 2 | 2 | Fast | Patient never replies; old slot is held or released wrongly | 2 | 3 | Slow |
| 7 | EHR write | Cancels old slot but new booking fails; patient has nothing | 3 | 2 | Slow | Write succeeds but confirmation not sent; patient no-shows | 2 | 2 | Slow |
| 8 | Limits | Tells patient they're out of visits when the count is wrong, patient stops treatment | 3 | 2 | Never | Doesn't tell patient they're on their last authorized visit; surprise bill | 3 | 3 | Slow |
| 9 | Coverage | States "yes, that's covered" or quotes a cost; payer denies | 4 (money, trust, possible complaint) | 4 | Slow | Doesn't route a billing dispute or financial hardship message | 2 | 3 | Slow |
| 10 | Reminders | Texts a patient who opted out, or texts PHI-rich content to a number that's not theirs | 3 (TCPA fines, privacy) | 2 | Slow | Reminder not sent, no-show | 1 | 2 | Slow |
| 10b | Reminder replies | Processes "cancel" for the wrong appointment | 2 | 2 | Fast | Misses "running late" or "can't come, I fell", nobody acts | 2 to 5 | 3 | Slow |
| 11 | Close the loop | Marks a thread resolved that still needs staff | 3 | 3 | Never | Handoff sits in a queue nobody watches (after hours, weekends) | 4 | 3 | Never |

**What the scores say**

- The highest-risk cells are **missed actions**: missed symptoms (3), missed handoffs (11), missed clinical content in reminder replies (10b). These are also the hardest to detect, because nothing visibly breaks. Normal accuracy metrics will not show them.
- The highest-risk **wrong actions** are coverage statements (9) and identity mistakes (1). Both are about what the AI says, not what it books.
- Schedule changes themselves (2, 5, 6, 7) are moderate cost and easy to undo if the patient is told clearly what happened. These are where autonomy pays off.

## 5. Autonomy by step

Levels used:
- **L3 Act**: AI acts and tells the patient; staff can review afterwards.
- **L2 Act with guardrail**: AI acts only when code-checked conditions all pass; otherwise drops to L1.
- **L1 Draft**: AI prepares the response or change; staff approve with one tap.
- **L0 Route**: AI only acknowledges and hands to a person; no substantive answer.

| Request | Level | Conditions / reason |
|---------|-------|---------------------|
| Reminders (standard templates) | L3 | Consent on file, not opted out, minimum-necessary content (date, time, clinic; no diagnosis or clinician specialty in the text). |
| Confirm attendance from reminder reply ("C", "yes") | L3 | Only when the reply is unambiguous and there is one upcoming appointment. |
| Reschedule an existing follow-up | L2 | All of: identity verified; plan of care active and not past recert date; new date is before POC end; visits remain *after* this one (i.e. not the last authorized visit); same clinician, or same clinician type with no specialty requirement; same clinic or a clinic the patient has attended; patient explicitly confirmed a specific slot. Any failure drops to L1. |
| Cancel an existing follow-up | L2 | Identity verified; outside the late-cancel window, or patient acknowledges the fee message if the clinic charges one. If the patient cancels 2 or more visits in a row, or says why in a way that suggests a problem ("it's not helping", "too much pain"), the cancellation goes through and a task is created for the treating PT. |
| Book a new follow-up visit (adding to series) | L2 | Same as reschedule, and the weekly frequency stays within the plan of care. |
| Book an initial evaluation | L1 | Needs referral/prescription checks (state direct-access rules, Medicare), insurance capture, intake. AI collects details and proposes slots; staff confirm. |
| Last authorized visit, or past it; POC expired; Medicare cert missing | L1 | AI explains the fact neutrally and drafts the message and booking; front desk or billing decides. |
| Change of clinician or clinic | L1 | Continuity of care is the PT's call. |
| "How many visits do I have left / when does my plan end" | L3 | Read-only facts from the record, with the as-of date. |
| "Is X covered / what will I owe / why did I get this bill" | L0 to L1 | AI may share what is on file (payer name, copay on file, visits authorized) with the words "on file", never "covered". Anything else goes to billing with a ticket. |
| Symptom language of any kind | L0 for the clinical part | AI does not assess, reassure or advise. See section 6.3. The scheduling part of the same message can still be handled if the symptom route allows it. |
| Unverified sender, third party, number not on file | L0 | No PHI. Generic reply and a path to call or verify. |
| Complaints, billing disputes, hardship, legal language | L0 | Route with summary. |
| Anything after hours that needs a human | L0 + timed promise | Tell the patient exactly when someone will reply, and give the after-hours option for urgent issues. |

Autonomy is set **per clinic and per rule**, so a clinic whose authorization data is messy can stay at L1 for reschedules while others move to L2.

## 6. What the experience should look like

### 6.1 Principles

1. **Tell the patient what the AI did, not what it thinks.** Confirmations name the appointment, the clinician, the clinic and how to undo. No "I believe", no confidence numbers to patients.
2. **Say who they are talking to.** First message in a thread: "This is the automated assistant for [Clinic]. A team member reviews anything I can't handle." Patients who know it's a bot write more clearly and are less hurt when it hands off.
3. **Every handoff has a time on it.** "A front desk team member will reply by 2:30 pm today" beats "someone will get back to you". If the queue cannot meet the time, the patient gets told before it is missed.
4. **Always one easy way out.** Every message accepts "call me" or "human" and puts the thread in the staff queue.
5. **Minimum PHI in SMS.** No diagnosis, body part, or specialty in texts. Plan-of-care counts only after verification.

### 6.2 Identity

- Number on file and matches one patient: proceed for scheduling; for visit counts and coverage info, ask for date of birth once per 30-day window.
- Number on file for multiple patients (family): ask "Is this about [first initial] or [first initial]?" after verifying DOB. Never list full names.
- Number not on file: "To help with appointments, please reply with your full name and date of birth" and match; if no match, route to staff. No PHI until matched.
- Guardians of minors: only if listed as the contact on file.

### 6.3 Symptoms and clinical content (the most important design)

- **Detector runs on every inbound message**, separately from intent classification, and is tuned for recall. A false alarm costs a staff glance. A miss can cost a patient's health. Target: at least 98% recall on a labelled set of symptom messages, accepting maybe 5 to 10% false positives.
- **Two tiers**, defined with the clinical director, not by the AI:
  - *Red flags* (examples to be confirmed by clinicians: chest pain, shortness of breath, calf pain and swelling after surgery, fever or wound redness/drainage after surgery, new numbness in the groin/saddle area, loss of bladder or bowel control, sudden severe weakness, a fall with injury): immediate scripted reply: "I can't help with this by text. If this is an emergency, call 911. If you can, call [clinic] now at [number]." The thread is flagged urgent, the treating PT and clinic lead are paged (not just queued), and the AI makes no booking or comment.
  - *Other symptoms* ("pain is worse", "sore after last visit", "knee is swollen"): reply "Thanks for letting us know. I've passed this to your therapist's team, who will reply by [time]. If it gets much worse or you're worried, call [number], or 911 in an emergency." Creates a task for the treating PT. The scheduling request in the same message is held for staff (L1) rather than completed, because the PT may want to see the patient sooner, not later.
- **The AI never** reassures ("that's normal"), advises (ice, rest, meds, exercises), or interprets.
- **Cancellation reasons** count as clinical content: "cancel, my back's too bad to drive" is a symptom message.
- After hours, red flags still get the scripted 911/clinic message instantly; the page goes to whoever the clinics designate (on-call PT or a manager), and the patient is told when the clinic will follow up.

### 6.4 Scheduling conversation

Example, the "need to move Thursday" flow at L2:

> **Patient:** need to move thursday
> **AI:** Sure. Your Thursday Dec 10, 4:00 pm visit with Dana at Shadyside. Here are open times with Dana this week:
> 1) Fri Dec 11, 7:30 am
> 2) Fri Dec 11, 5:00 pm
> 3) Mon Dec 14, 4:00 pm
> Reply 1, 2 or 3, or tell me another day.
> **Patient:** 2
> **AI:** Done. You're now booked Fri Dec 11, 5:00 pm with Dana at Shadyside. Your Thursday visit is cancelled. Reply UNDO within 1 hour to switch back, or call (412) xxx-xxxx.

Design details:
- Name the specific appointment being changed before offering slots, so "which Thursday" errors show up before anything is written.
- Hold the offered slots for a short time (e.g. 10 minutes) so the confirmation does not fail on a race.
- Write new booking first, then cancel old one; if either fails, revert and hand off.
- **UNDO** and a clear statement of what was cancelled are the recovery mechanism. Most scheduling errors become cheap if the patient sees them right away.
- When the patient is near the limit, say so as a fact at the moment it matters: "This will be visit 11 of 12 authorized on file." On the last one: "This is your last authorized visit on file. Our billing team will contact you about next steps by [time]." Do not say "you're not covered".
- When the AI drops from L2 to L1, say so plainly: "I need a team member to confirm this one because [your plan of care is due for review / this would be with a different therapist]. They'll reply by [time]." Saying *why* reduces repeat texts.

### 6.5 Coverage questions

- Allowed: "On file we have [payer], with [n] visits authorized through [date], [n] used. Your copay on file is $[x]."
- Not allowed: "covered", "not covered", "you won't owe anything", estimates, explanations of denials or EOBs.
- Template for everything else: "Our billing team can answer that. I've sent them your question and they'll text or call by [time]. Their direct line is [number]."

### 6.6 Staff console

Staff need one queue, not 14 inboxes and a bot log.

- Each item shows: patient, intent, why it's in the queue (the failing rule or "symptom detected"), the AI's draft reply and draft schedule change, and an Approve / Edit / Take over control.
- Sort by urgency: red flag, symptom, promised-time due soonest, then everything else.
- Show the AI's uncertainty to staff, not to patients: "Two Thursday appointments found; assumed the 4 pm one." Staff are the right audience for confidence, because they can act on it.
- Ability to **pause the AI** for one patient (e.g. a patient in a difficult situation), one clinic, or everywhere, in one click.
- Daily digest per clinic of L2/L3 actions the AI took, so staff can spot-check.

## 7. Controls

| Control | What it stops |
|---------|---------------|
| All writes go through a rules service in code (POC dates, visit counts, appointment type, clinician credential, frequency), not just the model's judgment | Booking outside the plan of care or with the wrong clinician type |
| Allow-list of tools per autonomy level; the model cannot call write tools on L1/L0 flows | AI acting where it should only draft |
| Symptom detector as a separate model or classifier, run before and independent of the conversational model | Symptoms hidden inside scheduling requests |
| Scripted, clinician-approved text for red-flag, symptom and coverage replies; the model does not improvise these | Medical advice, coverage promises |
| Handoff SLA timers with escalation to clinic lead when breached | Threads sitting unanswered |
| Opt-out (STOP) handled before the model, and consent checked before any outbound | TCPA and privacy issues |
| Full audit log: inbound text, classification, rules checked, action taken, message sent | Investigating complaints, payer audits |
| Kill switch per patient / clinic / global | Bad behaviour spreading |

## 8. Measuring whether it's working

**Before launch**
- Build a test set from real (de-identified) SMS threads, with a deliberately over-sampled set of symptom messages, ambiguous "which appointment" cases, last-visit cases and third-party senders. Label each with the right action and autonomy level.
- Gate launch on: red-flag recall at or near 100% on the test set; symptom recall at least 98%; zero coverage promises; zero PHI to unverified senders; wrong-appointment rate under 1% on L2 actions.

**In production**
| Metric | Why |
|--------|-----|
| Share of threads resolved without staff, by intent | The value |
| Undo / staff reversal rate on L2 actions | Wrong actions that were caught |
| Visits later denied for authorization or POC reasons, AI-booked vs staff-booked | Wrong actions caught slowly |
| Symptom messages found in weekly audit that were *not* flagged | Missed actions; sample at least 200 unflagged threads a week at first |
| Handoff SLA hit rate, especially after hours | Missed handoffs |
| Patient replies of "human" / "call me" / frustration | Trust |
| No-show and late-cancel rate | Business outcome |

## 9. Rollout

1. **Shadow (2 to 4 weeks, 1 to 2 clinics):** AI drafts everything; staff send. Measure agreement with staff and symptom recall on live traffic.
2. **L1 everywhere at pilot clinics:** staff approve with one tap. Measure approval-without-edit rate per intent.
3. **Turn on L2 per rule** once a rule's approve-without-edit rate is consistently high (e.g. above 97% over 300+ cases) and its reversal rate is low. Start with reminders and confirmations, then simple reschedules, then cancellations.
4. **Expand clinic by clinic**, checking that each clinic's plan-of-care and authorization data is clean enough before enabling L2 there.
5. Symptom and coverage handling **stay at L0 permanently**. Their success measure is speed and reliability of the handoff, not automation rate.

## 10. Open questions for the clinics

- Who is on call for red-flag messages after hours, and what is the agreed response time?
- Where exactly is authorized-visit data kept, and how current is it?
- Late-cancel fee policy, and whether the AI may mention it.
- Which clinicians have specialties that restrict who can see a patient (pelvic health, vestibular, pediatrics, post-op protocols)?
- Languages the patient population needs.
