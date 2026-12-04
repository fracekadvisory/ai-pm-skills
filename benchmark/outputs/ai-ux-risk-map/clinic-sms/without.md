# Patient SMS Assistant: Risk Map, Autonomy Boundaries, and Experience Design

**For:** Operations and clinical leadership, 14-clinic outpatient PT group
**Scope:** AI handling of inbound and outbound patient SMS for booking, rescheduling, cancelling, insurance-coverage questions, reminders, and the symptom messages that arrive on the same channel.

---

## 1. Assumptions

These shape the recommendations. If any are wrong, the autonomy levels below should be revisited.

1. **Systems.** The EHR has a scheduling API the assistant can read and write (slots, appointments, provider, location), and plan-of-care data (authorized visit count, visits used, authorization end date, referring provider) is readable as structured fields. If visit counts live only in notes or a separate billing system, eligibility logic cannot be automated safely and must stay with staff.
2. **Insurance data.** Coverage information available to the assistant is limited to what is on file: payer, plan, authorization status, visit limits, copay on file. The assistant does not have live payer eligibility checks. Benefits answers are therefore "what we have on file," not "what your plan covers."
3. **Identity.** A phone number is linked to one or more patient records. Shared numbers (parent/child, spouses, caregivers) exist and are common.
4. **Population.** Mixed adult population, including post-surgical patients, older adults, and some minors. Some patients prefer Spanish or other languages.
5. **Regulatory.** The group is a HIPAA covered entity. Patients have consented to SMS for appointment communication; consent for anything beyond that (e.g., discussing diagnosis or coverage detail by SMS) is not yet established. TCPA rules apply to outbound reminders (opt-out handling via STOP).
6. **Staffing.** Front desk is staffed during clinic hours only. There is no 24/7 clinical triage line today. Clinicians (PTs) are in treatment most of the day and not available for real-time SMS.
7. **Policies exist** for late cancellation and no-show fees, minimum booking lead time, and provider continuity (patients usually stay with one PT).

---

## 2. The core judgment

The workflow mixes three very different kinds of work on one channel:

| Kind of work | Example | Cost of AI error | Reversible? |
|---|---|---|---|
| **Logistics** | Move Thursday 3pm to Friday 10am | Low to moderate: wrong slot, missed visit | Yes, usually within hours |
| **Financial / coverage** | "Is this covered?" "How many visits do I have left?" | Moderate to high: surprise bills, complaints, patient drop-off, payer issues | Partially; a wrong promise is hard to take back |
| **Clinical** | "My knee is a lot worse since Tuesday" | High: missed red flag (DVT, infection, fracture, cauda equina), or the AI giving clinical advice | Often not |

The recommendation in one line: **let the assistant fully own logistics within policy guardrails, let it relay coverage facts but never interpret them, and never let it handle clinical content beyond detecting it, giving a fixed safety message, and handing it to a human.**

The biggest design risk is not the scheduling. It is that a channel built for scheduling will receive clinical messages, and a conversational AI will be tempted (and will be seen by patients) as able to respond to them.

---

## 3. Risk map by step

Autonomy levels used below:
- **L0, Human only:** AI does not act; at most it routes.
- **L1, AI drafts, human sends/approves.**
- **L2, AI acts, human reviews after (sampled or exception queue).**
- **L3, AI acts autonomously within hard rules.**

### 3.1 Identifying the patient and the intent

| Risk | Likelihood | Impact | Control | Autonomy |
|---|---|---|---|---|
| Shared phone number: AI acts on the wrong family member's appointment | Medium | High (privacy disclosure + wrong change) | If number maps to more than one patient, ask which person by first name only ("Is this for Maria or Daniel?"), never reveal appointment details before disambiguation | L3 with rule |
| Number reassigned / wrong recipient: PHI sent to a stranger | Low | High | Outbound messages contain minimum necessary: first name, date, time, clinic. No diagnosis, provider specialty in clinical terms, or coverage detail in unsolicited messages | L3 with content rules |
| Intent misread ("need to move Thursday" when the patient has two Thursday visits, or means next Thursday) | Medium | Low-moderate | Always restate the specific appointment being changed before acting ("Your Thu Dec 10, 3:00pm with Alex at Shadyside?") | L3 |
| Message contains both a logistics request and a symptom ("can't make it Thursday, knee is swollen and hot") | Medium | High | Clinical detection runs on every message first; any clinical signal routes the whole thread, logistics can still be completed after the clinical path is handled | L0 for the clinical part |

### 3.2 Rescheduling, booking, cancelling

| Risk | Likelihood | Impact | Control | Autonomy |
|---|---|---|---|---|
| Booking outside the plan of care (more visits than authorized, after auth end date) | Medium | Moderate-high: unpaid visits, surprise bill | Hard check of visits used vs authorized and auth end date before offering any slot. If exhausted or expired, do not book; route (see 3.3) | L3 for the check; L0 for the exception |
| Booking with wrong provider/location (continuity broken, wrong specialty e.g. pelvic health, vestibular, post-op protocol PT) | Medium | Moderate | Default to the patient's assigned PT and clinic; offer others only if none available within N days and only providers flagged as eligible for that plan of care | L3 within rules |
| Frequency violations (plan says 2x/week; AI books 3 in a week or leaves a 2-week gap post-op) | Medium | Moderate (clinical outcome, auth issues) | Enforce plan-of-care frequency and maximum gap rules; if the reschedule creates a gap over threshold for a post-op patient, flag to the treating PT | L3 + L2 flag |
| Late-cancel / no-show fee applied or waived inconsistently | High if AI decides | Moderate (complaints, fairness) | AI states the policy factually; it never waives or applies fees. Fee decisions stay with staff | L0 for fees |
| Double booking / race with front desk | Low-moderate | Low | Write through the EHR API with slot lock; confirm only after EHR write succeeds | L3 |
| Cancelling without rebooking: patient drops out of care | High | Moderate (outcomes, revenue) | After cancellation, always offer rebooking; if the patient declines or goes silent and is mid plan of care, add to a staff outreach list | L3 + L2 list |
| Patient wants to cancel all remaining visits / discharge themselves | Low-moderate | Moderate | AI does not process "cancel everything" or "I'm done with PT." Acknowledge, route to staff, who loop in the PT | L0 |
| Booking a new patient / new episode (no active plan of care, needs referral/eval) | Medium | Moderate | AI collects basics (name, DOB, reason in patient's words, referral yes/no, insurance) and hands to staff. It does not book an initial eval unless the group defines a rule-based eval slot type and payer rules allow direct access | L1 initially, L3 later for direct-access payers |

### 3.3 Insurance and coverage questions

This is where conversational AI does the most quiet damage: confident, plausible, wrong answers about money.

| Risk | Likelihood | Impact | Control | Autonomy |
|---|---|---|---|---|
| AI says something "is covered" or estimates cost | High if allowed | High: financial harm, complaints, regulatory exposure (No Surprises / good-faith estimate expectations) | Assistant may only state facts on file with their source and date: "We have Aetna PPO on file. Your current authorization is for 12 visits through Jan 31; you've used 9." It never says "covered," never estimates out-of-pocket, never interprets deductibles or plan terms | L3 for facts on file; L0 for interpretation |
| Authorized visits exhausted (the case named in the brief) | Medium | Moderate-high | Do not tell the patient to "call billing" and stop. Instead: explain plainly, offer a callback from billing at a time they choose, create a billing task with context, and if the patient wants to keep their next appointment, hold it as tentative pending billing outcome (staff decide) | L3 for the message and task; L0 for whether to see the patient |
| Stale data (auth renewed yesterday, not yet in EHR) | Medium | Moderate | Show "as of" dates; phrase as "our records show"; give the patient a path to say "I think that's wrong," which routes to billing | L3 |
| Discussing coverage on an unverified number | Medium | Moderate (privacy) | Coverage details only after verification step (e.g., DOB), and only if the patient initiated the question | L3 with rule |
| Patient asks about self-pay rates, payment plans, financial hardship | Medium | Moderate | Self-pay rates can be quoted from a published table; payment plans and hardship always go to billing | L3 for published rates; L0 for plans |

### 3.4 Reminders

| Risk | Likelihood | Impact | Control | Autonomy |
|---|---|---|---|---|
| Reminder sent for a cancelled/changed appointment | Low-moderate | Low (confusion, mistrust) | Generate reminders from live EHR state at send time, not from a queue built days earlier | L3 |
| PHI in reminder | Medium | Moderate | Template: first name, date/time, clinic address, "reply C to confirm, R to reschedule." No reason for visit | L3 |
| Opt-out not honored | Low | High (TCPA) | STOP/UNSUBSCRIBE handled by the SMS platform before the AI sees the message; AI cannot override | L3 (deterministic, not AI) |
| Reminder sent at night / too frequently | Low | Low | Quiet hours and frequency caps enforced in the send layer | L3 (deterministic) |
| Reminders reveal visits used are low (good) vs exhausting (sensitive) | — | — | Optionally add "you have 2 authorized visits left" only if patient has opted into coverage messages | L3 with consent flag |

Reminders should be mostly deterministic templates. The AI's job is understanding the replies, not composing the reminders.

### 3.5 Clinical content (the critical path)

Patients will text "pain is getting worse," "my incision is red," "calf is swollen," "fell this morning," "numbness in my legs," "should I still do the exercises?" Some of these are emergencies.

| Risk | Likelihood | Impact | Control | Autonomy |
|---|---|---|---|---|
| AI misses a red-flag symptom buried in a scheduling message | Medium | Severe | Clinical-content classifier on every inbound message, tuned for recall over precision. Any hit, including uncertain ones, goes to the clinical path. Accept false positives | L0 for handling; AI only detects |
| AI gives clinical advice ("try ice," "that's normal after surgery," "skip the exercises") | High if not constrained | Severe | The assistant is prohibited from any clinical guidance, reassurance, or normalization. Output filter blocks clinical advice language. Only fixed, clinician-approved messages are sent | L0 |
| Delay: symptom message sits in a staff queue for hours | High | Severe | Two-tier response: (a) immediate fixed safety message to the patient; (b) urgent task to the clinic with a response-time target and escalation if not acknowledged | L3 for the fixed message; L0 for the follow-up |
| After-hours symptom message with nobody to read it | High | Severe | After hours, the fixed message must say plainly that messages are not monitored now and what to do (911, ER, surgeon's office for post-op concerns). Next-morning task created | L3 fixed message |
| AI reschedules or cancels because of symptoms ("too much pain to come in") without a clinician knowing | Medium | Moderate-high | Pain-related cancellation is a clinical signal: complete the cancel only if the patient insists, and always notify the treating PT | L3 + mandatory notification |
| Emotional distress / self-harm language | Low | Severe | Separate detection; fixed crisis message (988 in the US) and immediate staff notification | L3 fixed message; L0 follow-up |

**Fixed safety messages** (clinician-approved, not generated):

- **Emergency red-flag terms** (chest pain, shortness of breath, calf swelling with pain, sudden weakness/numbness, loss of bladder/bowel control, fever with incision redness, fall with head strike): "If this is an emergency, call 911 or go to the nearest ER now. I've let your care team at [Clinic] know, and someone will contact you." Plus urgent staff alert.
- **Non-emergency symptom change** ("pain worse," "more sore"): "Thanks for telling us. I can't give medical advice, so I've sent this to [PT name]'s team, and they'll reply [by end of day / tomorrow morning]. If it gets much worse or you have [short list of warning signs], call 911 or go to the ER." Plus task to the treating PT.

Detection lists and messages must be owned by a named clinical lead, reviewed quarterly, and every change logged.

---

## 4. Autonomy summary

| Activity | AI acts alone | AI acts, staff reviews | Staff only |
|---|---|---|---|
| Identify patient (single-patient number) | Yes | | |
| Disambiguate shared numbers | Yes (by first name only) | | |
| Reschedule within plan of care, same PT/clinic | Yes | | |
| Reschedule to different PT/clinic | Yes, eligible providers only | Sampled audit | |
| Book follow-up visits within authorized count | Yes | | |
| Cancel a single visit | Yes, always offering rebook | Drop-out list | |
| Book initial eval / new episode | | Collect intake; staff books (initially) | |
| Discharge / cancel all remaining | | | Yes |
| Apply or waive fees | | | Yes |
| State coverage facts on file | Yes, with source and date | | |
| Interpret coverage, estimate costs, payment plans | | | Yes (billing) |
| Book beyond authorized visits | | | Yes |
| Send reminders and process C/R replies | Yes | | |
| Respond to symptoms | Fixed safety message only | | Yes (clinical) |
| Complaints, angry patients, requests for a human | Acknowledge and route | | Yes |

---

## 5. What the experience should look like

### 5.1 Principles

1. **Say what it is.** First message in any conversation, and in every new thread after 30 days: "This is the [Group] scheduling assistant (automated). Reply STAFF anytime to reach our front desk." Patients should never believe they are texting their PT.
2. **Confirm the specific thing before changing it.** Name the appointment by date, time, PT, and clinic before and after any change.
3. **Offer concrete options, not open questions.** "I can do Fri 10:00, Fri 2:30, or Mon 9:15 with Alex at Shadyside. Reply 1, 2, or 3, or tell me another day." Easier to answer by text, fewer misreads.
4. **Make the human path one word away**, at any point, with an honest expectation of when a person will reply.
5. **Never strand the patient.** Every hand-off says who will respond, roughly when, and what to do in the meantime.
6. **Write for a phone screen.** Short messages, plain language, no jargon ("authorization" may need "approval from your insurance").
7. **Language.** Reply in the patient's language if supported; for unsupported languages, route to staff rather than machine-translating clinical or financial content.

### 5.2 Example flows

**Reschedule (happy path)**

> Patient: need to move thursday
> AI: Hi Dana, this is the [Group] scheduling assistant (automated). Do you mean your Thu Dec 10 at 3:00pm with Alex at Shadyside?
> Patient: yes
> AI: I can do: 1) Fri Dec 11 10:00am 2) Fri Dec 11 2:30pm 3) Mon Dec 14 9:15am, all with Alex at Shadyside. Reply 1, 2, or 3, or name another day.
> Patient: 2
> AI: Done. You're moved to Fri Dec 11 at 2:30pm with Alex at Shadyside. Your Thu Dec 10 visit is cancelled. Reply R if you need to change it again.

**Visits exhausted**

> AI: Before I book: our records show your insurance approved 12 visits through Jan 31, and all 12 are used or scheduled. Our billing team can check whether more can be approved. Want them to call you? Reply 1 for today, 2 for tomorrow morning, or 3 to call them yourself at (412) 555-0100.
> Patient: 1
> AI: Got it, billing will call you today before 5pm. If more visits are approved, they'll book Fri at 2:30pm with Alex for you, and I'm holding that time until then.

(The "holding" step requires a defined tentative-hold slot type and a staff decision rule; if not available, omit it.)

**Mixed message with a symptom**

> Patient: can't come thursday my knee is really swollen and hot since yesterday
> AI: I'm sorry, Dana. I can't give medical advice, so I've sent this to Alex's team now and someone will call you within [2 hours / by 10am tomorrow]. If you have a fever, the swelling is spreading, or your calf is painful or swollen, call your surgeon's office or go to the ER. I've cancelled Thursday for now; we'll rebook after you talk with the team.

Note the AI does not say "that's common" or "try ice."

**After hours**

> AI: Our clinics are closed now and messages aren't read until 7am. If this is an emergency, call 911. I've passed your message to Alex's team for first thing tomorrow.

### 5.3 Staff-side experience

The assistant only works if the hand-off queue works. Staff need:

- **A single inbox** across 14 clinics, filterable by clinic, with priority tiers: *Urgent clinical* (red, response target set by clinical lead, e.g. 30 min in hours), *Clinical routine*, *Billing*, *Scheduling exception*, *Patient asked for staff*.
- **Context on every hand-off:** full thread, what the AI already did (with links to the EHR change), what it told the patient (including any promised callback time), and the reason for escalation.
- **Escalation timers:** unacknowledged urgent clinical items page the clinic manager after the target time.
- **One-click takeover:** staff can take a thread; the AI goes silent on it until released.
- **Undo:** any AI scheduling change is reversible from the inbox with a pre-filled correction message to the patient.
- **Flag a bad response:** one click, feeding the weekly review.

---

## 6. Controls and governance

**Hard (deterministic) guardrails, not left to the model:**
- Plan-of-care checks (visits, auth dates, frequency) as code, not prompt instructions.
- STOP/opt-out, quiet hours, frequency caps in the SMS layer.
- Fee actions and discharge blocked at the API permission level.
- Outbound content filter blocking clinical advice terms and coverage promises ("covered," "you won't owe," "free").
- PHI minimum-necessary templates for unsolicited messages.

**Monitoring:**
- Weekly review of a random sample (suggest 50 conversations/week initially) plus all flagged and all clinical-routed conversations, by a front-desk lead and, for clinical, a PT.
- Metrics: containment rate for logistics; reschedule-to-completed-visit rate; cancellations without rebook; time-to-acknowledge for urgent clinical; clinical-detector false negatives found in review (target zero; each is a reviewed incident); patient "STAFF" request rate; complaint volume; scheduling error rate (wrong slot/provider/patient).
- Incident process: any missed clinical signal, PHI sent to the wrong person, or wrong coverage statement is an incident with root cause and a fix before scale continues.

**Compliance:**
- BAA with the AI and SMS vendors; no PHI used for vendor model training; message retention aligned with medical-record policy.
- Privacy officer sign-off on SMS content rules and verification steps.
- Documented clinician ownership of red-flag lists and safety messages.

---

## 7. Rollout

1. **Shadow (2-4 weeks, 1-2 clinics):** AI reads real inbound texts and drafts responses; staff send. Measure draft acceptance, clinical detection recall against staff judgment, intent accuracy.
2. **Assisted (4 weeks):** AI handles reschedules and cancels autonomously for single-patient numbers with active plans of care; everything else drafted. Reminders live.
3. **Expand logistics:** shared-number handling, provider switching, coverage facts on file. Add clinics in waves.
4. **Hold the line on clinical and financial interpretation.** These stay human regardless of how well the pilot goes. Revisit only with clinical leadership, a validated triage protocol, and a staffed response line behind it.

**Go/no-go gates between phases:** zero unreviewed clinical misses, scheduling error rate at or below current staff baseline, no PHI misdirection incidents, urgent clinical acknowledgement within target at least 95% of the time.

---

## 8. Open decisions for the group

- Who owns the red-flag list and safety messages (named clinical lead)?
- Response-time commitments for clinical routing, in and out of hours, and whether the group will staff anything after hours.
- Whether patients may keep a scheduled visit while an authorization is pending, and who decides.
- Whether direct-access initial evals can be self-booked for certain payers.
- Which languages to support at launch.
