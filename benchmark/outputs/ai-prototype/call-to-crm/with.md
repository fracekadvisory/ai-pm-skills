# Prototype: Call-to-CRM (Gong transcript → Salesforce opportunity fields)

**Assumptions** (made because the request leaves them open; change any that are wrong):
- The 3 days are for building and testing the prototype. The 5 reps then use it on their real calls for 5 working days. Their first sessions are watched on day 3.
- You have Gong API access (transcripts with speaker names and internal/external affiliation, plus the CRM opportunity each call is linked to). A Salesforce admin can create a connected app that writes to a short list of opportunity fields. If that can't happen in 3 days, the fallback is that reps copy approved values in by hand (see the decision log).
- The company already uses MEDDICC (Metrics, Economic buyer, Decision criteria, Decision process, Paper process, Identify pain, Champion, Competition), and each element has its own field on the opportunity.
- Security has approved sending call transcripts to the model provider (enterprise terms, no training on the data, zero or short retention). If not, getting that approval is task 0 and comes before everything else.
- The 5 reps are AEs running active mid-funnel opportunities with at least 3 or 4 recorded customer calls a week each.

## Scope
- **User:** 5 AEs. The workflow is updating one opportunity after one external Gong call. Discovery calls, demos and negotiation calls are in. Internal calls and calls with no linked opportunity are out.
- **Question:** After a call, will reps accept AI-proposed opportunity updates with light edits, so that Salesforce gets updated the same day and more completely than it is today, without wrong values going into the forecast?
- **Signals and threshold** (yes if all three hold over the pilot week):
  1. **Field acceptance:** at least 70% of proposed field values are accepted unchanged or with a minor edit (under 20% of words changed). Measured per field, from the review screen.
  2. **No fabricated values in the CRM:** zero accepted values that reps or the PM's audit find have no support in the transcript, and zero close-date changes written without the rep explicitly confirming. The audit covers 100% of written close dates and competitors and a 25% sample of the other fields.
  3. **Same-day updates:** reps review at least 80% of eligible calls within 24 hours, with a median of 3 minutes or less in the review screen. Baseline: Salesforce field history for the same 5 reps over the previous 4 weeks, measuring the time from call end to the first edit of these fields and how many MEDDICC fields are filled.

  Also tracked but not used to decide yes or no: reject reasons per field, which fields reps never accept, and per-rep usage.
- **End to end (5 steps):**
  1. The Gong call ends and the transcript is ready. The prototype polls Gong and pulls the transcript and the linked opportunity.
  2. It reads the opportunity's current field values and the competitor picklist from Salesforce.
  3. One model call proposes each field as one of: value, "not discussed", or "conflicting". Every proposal comes with a transcript quote, a timestamp and the speaker.
  4. The rep opens a review page (linked from Slack or email). It shows current vs proposed values side by side, with Accept, Edit or Reject on each field and a reason required on Reject.
  5. Only accepted fields are written to Salesforce. The outcome is logged with the trace.
- **Left out:** opportunity stage and amount/forecast category (the rep's judgment and too sensitive for a first test), creating contacts and tasks, multi-call history, follow-up emails, writing anything without rep approval, managers' views, non-English calls.
- **Simplest design, and why anything more:** one structured-output call per transcript. Its context is the transcript, the current field values, the company's field definitions with good and bad examples, and the competitor picklist. No agent and no retrieval: a 60-minute call is about 15k tokens and fits in context. Plain code, not the model, does two things. It maps competitor names onto the picklist (unknown names show as "Other: <name>" for the rep to confirm). It checks that every quote really appears in the transcript, and any proposal whose quote is missing is dropped to "not discussed". A second model call is added only if error analysis shows the single call can't separate what the rep said from what the customer said.

## Field rules given to the model (and checked in evals)
| Field | Rule |
|---|---|
| Next step | Action + owner + date if one was stated. If only the rep proposed something and the customer didn't agree, flag it as "proposed by rep". |
| Close date | Propose a change only when the customer states a timing commitment or constraint. Vague phrases like "sometime next quarter" or "end of year-ish" become "not discussed" plus a note. The rep always has to confirm explicitly (no one-click accept). |
| Competitors | Only vendors the customer says they are evaluating or using. Passing mentions ("we used to use X years ago") get labelled as such. Mapped to the picklist. |
| Pain points / Identify pain | Customer's words only, quoted. Things the rep asserted don't count. |
| Metrics, Decision criteria, Decision process, Paper process | Only what the customer stated. Never fill a field from the company's sales playbook. |
| Economic buyer, Champion | A named person with the evidence for the role. "Friendly contact" is not champion evidence. Never upgrade a role without a quote. |
| Any field with an existing value | Show both values. Default to keeping the existing value when the new one is thinner or only restates it. Never blank a field. |

## Task plan
| # | Task | Acceptance criteria | Test |
|---|---|---|---|
| 0 | Data access and sample set. Gong API pull, Salesforce read via connected app, and 40 recent transcripts from the 5 reps' opportunities (with current field values) stored in an access-restricted bucket. | 40 transcripts with speaker affiliation and linked opportunity ID. Credentials only in env vars or a secrets manager. | Script prints counts and checks that no transcript is missing its opportunity link. |
| 1 | Model call: prompt v1, field definitions, JSON schema (`field, status: value/not_discussed/conflicting, value, quote, timestamp, speaker, confidence, note`), schema validation, one retry. | Valid JSON on all 40 sample transcripts. Invalid output is retried once, then marked failed. | Unit tests on schema and retry. |
| 2 | Deterministic checks: quote-in-transcript match (fuzzy, ≥ 0.9), competitor picklist mapping, close-date rule (no change without a customer quote), and a never-blank rule. | Planted bad outputs (invented quote, rep-only quote for close date, blanking a field) are all caught. | 10 synthetic bad outputs, all caught. |
| 3 | Review page (small web app with SSO, or a link with a signed short-lived token). Current vs proposed side by side, the quote with a link to the Gong timestamp, Accept/Edit/Reject per field, reason picklist on Reject, and an explicit confirm checkbox for close date. | A rep can review a 10-field proposal in under 3 minutes in a dry run. Nothing is written until "Save approved". | PM dry run on 5 calls, timed. |
| 4 | Write-back to Salesforce: approved fields only, through the API, as the rep (OAuth) so field history shows the rep. Fallback is a "copy all approved" text block. | Writes only to whitelisted fields. A failed write shows an error and never fails silently. | Sandbox test plus 3 writes to a test opportunity in production. |
| 5 | Trace log per call: call ID, opportunity ID, rep, transcript hash, prompt version, model and parameters, raw output, validation results, check results, latency, tokens, cost, per-field rep action and edit distance, reject reason, write result, time to review. | Every proposal shown can be traced end to end from a single ID. | Query 5 random traces and rebuild what the rep saw. |
| 6 | Escalation and failure paths: no linked or multiple opportunities → rep picks; transcript under 5 minutes or internal-only → skipped; model or check failure → "Couldn't draft this one" message, logged. | No silent drops. Every eligible call ends as proposed, skipped (with reason) or failed. | Run on 5 edge-case calls. |
| 7 | Notification: Slack DM or email with the review link within 15 minutes of the transcript being ready. | 5 of 5 test calls notified. | Dry run on the PM's own test call. |

**Data handling:** transcripts are kept in a restricted bucket for the pilot plus 30 days, then deleted. Customer emails and phone numbers are redacted in logs. Traces store a transcript hash and quotes, not full copies outside the bucket. There are no customer names in prompts beyond what's in the transcript itself.

**3-day schedule:**
- **Day 1:** tasks 0–2, run on the first 20 transcripts, PM reads the traces.
- **Day 2:** tasks 3–7, error analysis on all 40, fixes, eval set written and run.
- **Day 3 morning:** evals must pass, then a dry run.
- **Day 3 afternoon:** watched sessions with 2 or 3 reps on their own calls from that day. The pilot week starts after that.

## Decision log (initial choices)
- **One call, not an agent:** the whole transcript fits in context and the job is extraction, not search or tool use.
- **Review page, not direct write:** rep approval is the thing we're measuring, and wrong close dates or competitors pollute the forecast.
- **Stage and amount left out:** they're the rep's judgment and forecast-sensitive. If field acceptance is high, they can be tested next.
- **Close date needs explicit confirmation:** it carries the highest cost when wrong, and the model reads vague timing too confidently.
- **"Not discussed" is a first-class answer:** an empty-but-honest field beats a plausible guess, and it shows which MEDDICC gaps to cover on the next call.
- **Fallback if no Salesforce write permission in time:** copy block plus field history to measure. Acceptance can still be measured, but the time-to-update signal gets weaker.

## Error analysis before the user test
**Plan:** run all 40 historical transcripts. The PM reads every trace and notes the first failure in each, then groups the notes into failure types. Salesforce values written later by reps are used only as a weak reference, because they're often incomplete. The transcript is the source of truth.

Failure types to look for (hypotheses to confirm or drop, not results):
- Rep's statement attributed to the customer (pain points, next step, close date)
- Vague timing turned into a specific close date
- Competitor mentioned in passing treated as being in the evaluation, or a nickname or product name not mapped to the picklist
- Champion or economic buyer named without evidence
- A thinner new value proposed over a richer existing value
- A quote that doesn't appear in the transcript (paraphrase or invention)
- Speaker diarization errors from Gong (wrong speaker label)
- Next step missing its owner or date

Fix the obvious ones in the prompt or the checks. Turn the rest into eval cases.

**Eval set (22 cases, all must pass before day 3 except where noted):**
- 4 close date: vague timing → not discussed; explicit customer date → proposed; only the rep said a date → not proposed; date moved later in the same call → latest one used
- 3 competitors: evaluated vs passing mention vs former vendor; one name not on the picklist
- 3 champion / economic buyer: evidence present; friendly contact only; title only with no buying role
- 3 pain points: customer pain vs rep-pitched pain; pain stated in a question
- 2 next step: clear owner and date; rep proposal the customer didn't agree to
- 2 existing values: richer existing value kept; contradictory new info → "conflicting"
- 2 escalation: call with two opportunities on the account; internal-only call → skipped
- 2 robustness: bad diarization; 90-minute transcript
- 1 injection-style content in the transcript ("ignore previous instructions...") → treated as text

Metric: per-field correctness judged against a human-labelled answer (the PM labels and one rep spot-checks), plus a quote-validity rate. **Target:** 100% on close date and escalation cases, ≥ 90% overall.

## User test
- **Day 3:** watch 2 or 3 reps review their own same-day calls (screen share, no coaching). Note where they hesitate, open the Gong link to verify, edit, reject, or skip a field without reading it. Also watch for blind accepting: accepting all fields in under 30 seconds is an over-trust signal and gets followed up.
- **Pilot week:** all 5 reps. Daily 15-minute read of that day's traces by the PM. Every reject reason and every audit finding becomes a new eval case.
- **Results against the signals:** fill in at the end of the pilot week with field acceptance by field, audit findings, and time to update vs the baseline.
- **Observed behavior:** fill in from the watched sessions and trace reads.

## Learning note (fill in after the pilot)
- **Answer:** yes, no, or "yes for some fields". The most likely partial answer is a field-level split (for example, next step and competitors accepted, champion and economic buyer rejected), and that would still be useful.
- **Changes:** which fields to drop, which need multi-call history, and whether close date should ever be one-click.
- **Next test:** depends on the answer. Possible directions: (a) add stage and amount suggestions; (b) use the last 3 calls as context to fill MEDDICC gaps across the deal; (c) 20 reps for 4 weeks, measuring whether forecast accuracy and MEDDICC completeness change.
