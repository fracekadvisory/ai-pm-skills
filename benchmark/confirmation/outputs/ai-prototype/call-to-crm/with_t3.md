# Prototype: Call-to-CRM (Gong transcript → Salesforce opportunity fields)

## Assumptions
- Build time is 3 days (one PM with Claude Code). The 5-rep test runs for the 2 weeks after the build; 3 days is not enough to both build and observe use.
- The 5 reps work deals in the same segment and sales process, so one field set and one MEDDICC definition apply. If they sell different motions, pick the 5 from one motion.
- Gong API access (calls, transcripts with speaker labels, call date, participants) and a Salesforce connected app with read access to Opportunity, Contact and Account plus write access to the target fields only. A RevOps admin can grant both within day 1. If write access is not granted in time, the prototype falls back to "copy per field" and the time signal is measured on copy-and-paste instead.
- The model is called through an API account with zero data retention and a data processing agreement that covers customer call content. If legal has not cleared this, day 1 uses only internal or test calls (demo calls with employees playing buyers), and real calls wait for clearance.
- MEDDICC fields already exist on the Opportunity (Metrics, Economic Buyer, Decision Criteria, Decision Process, Paper Process, Identified Pain, Champion, Competition). If they do not, the prototype writes them into a single structured "MEDDICC notes" field instead of adding fields for a test.

## Scope
- **User:** 5 account executives, after customer calls on open opportunities that already exist in Salesforce. One call → one opportunity.
- **Question:** After a customer call, will reps approve AI-proposed opportunity field updates with light edits, so the opportunity is updated the same day without the rep typing it?
- **Signals and threshold (yes if all three hold over the 2-week test):**
  1. **Acceptance:** at least 60% of proposed field values are approved unchanged or with a light edit (under 20% of characters changed, or a date moved by 7 days or less). Measured per field, and reported per field, because "next step" and "close date" will behave differently from MEDDICC text.
  2. **Coverage and speed:** at least 70% of eligible calls (customer calls on an open opportunity) get a reviewed update within 24 hours, and median rep time from opening the review to submitting is 2 minutes or less. Baseline: the share of the same reps' calls in the prior 4 weeks followed by an opportunity field change within 24 hours (from Salesforce field history), plus a timed baseline of 3 manual updates per rep.
  3. **Safety:** zero values written to Salesforce that the rep did not approve, and fewer than 1 in 20 approved values later reverted by the rep or their manager as wrong (from field history and "wrong" flags).
- **End to end:**
  1. Gong call ends → prototype pulls the transcript, call date and participants, and matches the call to the opportunity (Gong's linked opportunity, else the rep picks from their open opportunities on the account).
  2. One model call reads the transcript plus the opportunity's current field values and returns a proposed value per field with a quoted evidence line and timestamp, or "not discussed".
  3. Rep opens a review page: current value vs proposed value, evidence quote with a link to that moment in Gong, approve / edit / reject per field.
  4. On submit, approved fields are written to Salesforce; old values are stored in the trace for rollback.
  5. Every step and the rep's per-field decisions are logged.
- **Left out:** contacts and stage changes (stage drives forecast; too much risk for a test), opportunity amount, creating tasks or emails, calls with no existing opportunity, multi-call summarization across the deal, auto-writing without approval, any manager view, mobile.
- **Simplest design, and why anything more:** one model call per transcript with the current opportunity values in context and a strict JSON schema output. No retrieval (a 60-minute transcript is roughly 10 to 15k tokens and fits in context). No agent: the steps are fixed. Two deterministic pieces sit around the call, not extra model calls: (a) relative-date resolution and close-date guardrails in code, because "end of next quarter" must be anchored to the call date, and (b) a diff against current values so unchanged fields are not shown as proposals. A second model call is only added if error analysis shows a failure that one call cannot fix (for example, attributing the rep's pitch as customer pain); it is not planned.

## Field rules (part of the prompt and the schema)
| Field | Rule |
|---|---|
| Next step | Must be an action someone committed to on the call, with owner and date if said. "Not discussed" if none. Replaces the existing value. |
| Close date | Only proposed when the buyer states a timeline or decision date. Never inferred from rep optimism. Shown with the quote; flagged if it moves the date by more than 30 days or into a past or closed period. |
| Competitors | Only vendors the buyer says they are evaluating or currently use. Mentions by the rep, and passing references ("like Salesforce does"), do not count. Appended to the existing list, never removing one. |
| Pain points / Identified Pain | Buyer's words only, attributed to the buyer speaker. Appended as a dated line ("2026-12-03 call: ..."), not a replacement. |
| Metrics | Numbers the buyer states (cost, time, volume, targets). No numbers the rep proposed. |
| Economic Buyer, Champion | A named person and title. Champion only if the speaker acts for the deal (offers to sell internally, shares inside information), not merely friendly. Proposal is a Contact lookup; if the person is not a Contact, show the name and let the rep add it. |
| Decision Criteria, Decision Process, Paper Process | Buyer statements only; appended as dated lines. |

Output schema per field: `{field, proposed_value, action: replace|append|none, evidence: [{quote, speaker, timestamp}], confidence: high|low}`. A value without evidence fails validation and is dropped.

## Task plan
Each task is something Claude Code can build and test alone. Secrets in environment variables; no tokens in code, prompts or logs.

| # | Task | Acceptance criteria and test |
|---|---|---|
| 1 | Gong client: fetch transcript (speaker-labelled), call date, participants, linked opportunity id; mark rep vs buyer speakers from Gong's internal/external flag | For 20 sample calls, transcript and speaker roles match Gong's UI; calls under 5 minutes or with no external speaker are marked ineligible |
| 2 | Salesforce client: read the target opportunity's current fields and contacts; write only the allowlisted fields | Reads match Salesforce for 10 opportunities; a write to a non-allowlisted field raises an error in a unit test; all writes go first to a sandbox in tests |
| 3 | Model call: prompt (field rules above, call date, current values, transcript), JSON schema, validation, one retry on invalid output | Valid JSON on 30 sample transcripts; every non-"none" field has at least one evidence quote that appears verbatim in the transcript (checked in code) |
| 4 | Deterministic guardrails: relative-date resolution against call date; close-date flags; drop competitors said only by rep speakers; diff against current values | Unit tests: "end of next quarter" on a 2026-11-20 call resolves to 2027-03-31 under the company's fiscal calendar; a competitor named only by the rep is dropped; an unchanged value is not shown |
| 5 | Review page: list of the rep's recent eligible calls; per-field current vs proposed, evidence quote with Gong timestamp link, approve / edit / reject, "wrong" button with reason (wrong value, wrong person, not said, out of date, other) | A rep can review and submit a typical call in under 2 minutes in a dry run; nothing is written before submit |
| 6 | Write-back and rollback: write approved fields, store old values, one-click revert per submission | Revert restores all prior values in the sandbox; Salesforce field history shows the change under the rep's user (OAuth per rep, not a shared admin user) |
| 7 | Trace log | Every run stores: Gong call id, opportunity id, prompt version, model, input token count, output JSON, validation result, guardrail actions, latency, tokens, cost, and per field the rep's decision and edited value. Transcript text is not copied into the log; it is referenced by Gong call id. Logs readable only by the PM and RevOps admin |
| 8 | Escalation: return "no suggestions, review manually" with the reason when the call cannot be matched to one opportunity, the account has several open opportunities and the call does not say which, the transcript is ineligible, or validation fails twice | All 6 escalation eval cases return the manual path, none return field proposals |

## Build schedule (3 days)
- **Day 1:** Tasks 1, 2 (read only), 3. Pull 30 to 40 recent calls from the 5 reps (or test calls, pending legal). Run the bare model call on 15 of them and read every output before building any interface.
- **Day 2:** Tasks 4, 5, 7, 8. Fix the obvious failures from day 1 in the prompt and guardrails.
- **Day 3:** Task 6 against sandbox, then production with the reps' OAuth. Error analysis on all 30 to 40 calls, eval set written and run, dry run with one rep who is not in the 5 (or the sales manager).

## Decision log
- **Rep approval before any write, per field.** Acceptance per field is the signal; bulk "approve all" would hide it and would let a wrong close date into the forecast. "Approve all high-confidence" is a candidate for the next test, not this one.
- **Append, not replace, for MEDDICC text fields.** Overwriting a rep's earlier notes with what one call said loses history and would make reps distrust it after the first loss.
- **Stage and amount left out.** They drive forecast and commission; a wrong value costs more than a missed one, and reps will not judge the tool fairly if it touches them.
- **Evidence quotes are required and checked in code.** Reps will only trust a value they can verify in seconds; it also turns "not said on the call" into something the code catches.
- **Close date never inferred.** Close dates in Salesforce are forecast commitments, not transcript facts. The model proposes only what the buyer said; the rep decides.
- **No retrieval, no agent, no cross-call memory.** One call with current values in context answers the question; cross-call synthesis is a different product question.
- **Store references, not transcripts, in logs.** Gong already holds the transcript under its own access controls; duplicating it adds risk without helping inspection.

## Error analysis before the user test
Plan (to be filled in on day 3):
- **Traces read:** all 30 to 40 day-1 calls, at least 6 per rep, mixing discovery, demo, negotiation and a few internal or no-show calls. For each, note the first failure only.
- **Failure types to look for** (hypotheses; the real list comes from reading the traces):
  - Speaker attribution: the rep's pitch or suggested pain recorded as the buyer's pain or metric
  - Competitor over-capture: a passing mention or the rep's comparison recorded as an active competitor
  - Relative dates resolved wrong, or a hoped-for timeline turned into a close date
  - Champion or economic buyer inferred from tone or title, not from what the person did or said
  - Overwriting: a field proposed as empty or "not discussed" when the call did not cover it
  - Wrong opportunity: a call on an account with two open opportunities
  - Next step that no one committed to ("we should probably sync again")
  - Invented specifics: a number, name or date not in the transcript
- **Fixed before the test:** whatever is fixable in the prompt, the guardrails or the schema; record each fix with the prompt version.
- **Eval cases:** 20 to 25, from the remaining failure types, each with the expected value per field from a rep's or manager's labelling of the call. Must include:
  - 6 escalation cases (two open opportunities, internal call, under 5 minutes, no buyer speaker, transcript missing, call on a closed opportunity) — all must return the manual path
  - 3 cases where the close date must not change (rep says "so Q1 then?" and the buyer does not agree)
  - 3 competitor cases (named by buyer as evaluated; named by rep only; passing mention)
  - 2 cases where a field was not discussed and the existing value must stay
  - Must-pass gate before the reps start: all escalation and close-date cases pass, and zero evidence quotes fail the verbatim check. Field-level agreement with labels is recorded per field as the baseline, not gated.

## User test
Plan (2 weeks, 5 reps):
- **Week 1, first session per rep:** watch each rep (screen share, 20 minutes) review their own latest call. Do not explain fields; note where they hesitate, open the Gong link to check, edit, reject, or say "I'd never put that in Salesforce".
- **Daily:** reps use it on every eligible call. The PM reads every trace with an edit, reject or "wrong" flag the same day, and skims 5 approved ones per day for silent errors (approved values that are wrong).
- **Week 2:** second 15-minute watched session per rep; check for over-trust (approving all fields in seconds without opening evidence) as well as distrust.
- **Measure:** the three signals above, per rep and per field; failures found in traces that reps did not flag; each new failure becomes an eval case.

Results against the signals: (to record after the test, per field and per rep)
Observed behavior: (to record after the test)

## Learning note
Decision rules set before the test, so the result answers the question rather than being interpreted afterwards:
- **Answer:** yes if all three signals pass. If acceptance passes for next step and competitors but fails for MEDDICC fields, the answer is "yes for factual fields, no for judgement fields", and the next version ships only the fields that passed.
- **Changes** (decided by what fails): low acceptance on a field with high "not said" flags → evidence and attribution fixes; low acceptance with edits that add context → the field needs cross-call history, which is a bigger build; coverage fails while acceptance passes → the problem is the trigger (reps forget to open it), so test a Slack prompt after each call.
- **Next test:** with the field set that passed, does "approve all high-confidence fields" in one click keep the revert rate under 1 in 20 across a team of 15 to 20 reps for 4 weeks, and does forecast-call prep time for managers change?
