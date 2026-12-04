# Prototype: Call-to-CRM (Gong transcript → Salesforce opportunity fields)

This is a plan. Nothing has been built or run yet. The error analysis, user test and learning note sections say what will be done and how the results will be read; they hold no results.

## Assumptions
- "3 days" means three build days. The 5 reps then use it on their own calls for 5 working days. A 3-day build leaves no time for a meaningful test inside the same window.
- Gong already links calls to Salesforce opportunities, and we can pull transcripts with speaker labels through the Gong API.
- The company has an approved enterprise agreement with the model provider that covers customer call content (no training on our data, defined retention). If not, getting that is a day-0 blocker, because transcripts contain customer names, pricing and internal plans.
- A Salesforce admin will give us a scoped integration user (or per-rep OAuth) and the API names of the fields, including the MEDDICC fields, on day 1.
- MEDDICC here means Metrics, Economic Buyer, Decision Criteria, Decision Process, Paper Process, Identify Pain, Champion, Competition. Those fields already exist on the Opportunity object. If they don't, the prototype writes to a single "MEDDICC notes" long-text field, and the admin adds fields later.
- The 5 reps are AEs with active mid-funnel opportunities and at least 4 to 6 recorded calls a week each. That's roughly 20 to 30 calls in the pilot.

## Scope
- **User:** 5 AEs, after their recorded discovery, demo and negotiation calls on existing opportunities. No first calls without an opportunity, and no renewals.
- **Question:** After a call, will reps accept AI-proposed opportunity field updates, with light edits, instead of writing them by hand? Will that make their Salesforce updates faster and more complete?
- **Signals and threshold (yes if all three hold):**
  1. **Field acceptance:** share of proposed field values the rep accepts unchanged or with a light edit (under about 20% of characters changed). Yes if ≥ 70% overall, and no single field type falls below 50%.
  2. **Wrong-value rate:** share of accepted values that the rep or the sales manager later marks wrong, or that the rep reverts in Salesforce within 7 days. Yes if ≤ 5%, and **zero** fabricated close dates or competitors (a value with no supporting quote in the transcript).
  3. **Update time and completeness:** median time from call end to opportunity updated, plus the share of calls where next step and close date get touched. Compared against each rep's previous 4 weeks from Salesforce field history. Yes if median time falls by ≥ 50%, or the share of calls with an updated next step rises to ≥ 80%.
- **End to end (5 steps):**
  1. A call ends. The prototype pulls the transcript and the linked opportunity from Gong, about 15 minutes after the recording is processed.
  2. It reads the opportunity's current field values from Salesforce.
  3. One model call proposes updates per field. Each update has an evidence quote with timestamp and speaker, or `not_discussed`.
  4. The rep opens a review page from a Slack DM link. It shows current value, proposed value and evidence for each field, with accept, edit or reject.
  5. Accepted values are written to Salesforce. The write, the rep's choices and the full trace are logged.
- **Left out:** creating opportunities or contacts; stage changes; amount and forecast category (too consequential for a first test); writing anything without a rep click; emails and follow-up drafts; non-Gong calls; any Salesforce UI component (a Lightning component costs more than 3 days).
- **Simplest design, and why anything more:** one structured-output model call per call. Inputs are the speaker-labelled transcript, current field values, field definitions with picklist values, the call date, and the opportunity's existing close date. Output is one object per field with `proposed_value`, `change_type` (new / update / no_change / not_discussed), `evidence` [quote, timestamp, speaker], and `confidence`. Deterministic code handles everything around the model: call-to-opportunity matching, picklist validation, date sanity checks, and the Salesforce write. No chain and no agent. A long transcript (over about 60 minutes) still fits in one call with current context windows, so chunking is not needed. If error analysis shows the model misses late-call content, split extraction by MEDDICC versus logistics fields into two calls, and log the reason in the decision log.

### Field rules (in the prompt and enforced in code)
| Field | Rule |
|---|---|
| Next step | Must name an action, an owner, and a date if one was said. Comes from the last 10 minutes of the call or an explicit agreement. Replaces the old value; the old value goes into the trace. |
| Close date | Propose a change **only** if a buyer-side speaker states or confirms a timeline (signing, budget cycle, go-live). Never inferred from rep optimism. Code rejects dates in the past or more than 18 months out. If the evidence quote is from the rep, mark it low confidence. |
| Competitors | Only vendors named in the transcript, mapped to the existing picklist. Unknown names go to "Other" plus a note, never forced onto the nearest picklist value. Appended to existing values, never removing them. |
| Pain points / Identify Pain | Buyer's own words, summarised in 1 to 3 bullets with quotes. Appended with the call date. |
| Metrics, Economic Buyer, Decision Criteria, Decision Process, Paper Process, Champion | Update only with new evidence. Economic Buyer and Champion must be a person named in the call, with their role if stated. A person merely being present is not evidence of being the champion. |
| All fields | `not_discussed` is a correct, expected answer. An empty field beats a guess. |

## Task plan
Each task is something Claude Code can do and verify on its own. Tests run against 20 to 30 transcripts that the PM exports from Gong for the 5 reps' last month of calls (the "dev set"). These are stored in a restricted folder and never committed.

| # | Task | Acceptance criteria / test |
|---|---|---|
| 1 | **Gong ingestion:** fetch calls by rep and date, transcript with speaker names and affiliation (internal/external), and the linked opportunity id. Poll every 15 min. | For 20 dev-set calls, the transcript and opportunity id match what Gong's UI shows. Calls with 0 or more than 1 linked opportunity are routed to "rep picks opportunity" and never guessed. |
| 2 | **Salesforce read and write layer:** read current values; write only the allowlisted fields on opportunities owned by the 5 reps; record before and after values. Writes use the rep's OAuth token so field history shows the rep, or an integration user if the admin prefers, with a "via Call-to-CRM" note. | Unit tests: writes outside the allowlist or on another owner's opportunity are refused. Picklist values are validated before writing. A rollback script restores the before values for any trace id. Tested in a sandbox before production. |
| 3 | **Extraction call:** prompt v1 with field definitions, the rules above, and 3 short worked examples. Output is JSON validated against a schema, with one retry on invalid output. | Valid JSON on all dev-set transcripts. Every non-null proposed value has at least one evidence quote that string-matches the transcript (code check: fuzzy match ≥ 0.9). Values whose quote can't be found are dropped and logged as `unsupported`. |
| 4 | **Deterministic checks:** close-date sanity, competitor picklist mapping, no-change detection (proposed equals current), and a speaker check that close-date evidence comes from an external speaker. | Unit tests with crafted cases, including a past date, an unknown competitor, and a rep-only timeline quote. Each produces the expected flag. |
| 5 | **Review page plus Slack DM:** a minimal web page, one per call, showing field, current value, proposed value, evidence quote (with a link to the Gong timestamp), and accept / edit / reject buttons. There's an "Apply accepted" button, and a thumbs-down with a reason on any field (wrong value / wrong field / missing info / not discussed / other). | A rep can review and apply a 10-field update in under 60 seconds in a hallway test. Nothing is written until "Apply" is clicked. The Slack DM goes only to the call owner. |
| 6 | **Trace log:** one record per call. It holds call id, opportunity id, rep id, transcript hash and length, current values read, prompt version, model id, raw output, validation and check flags, per-field rep action (accept / edit with diff / reject), feedback reasons, write result, latency, tokens and cost. Stored in an internal database with the same access controls as Gong data. | Every proposed value on the review page can be traced to a record. A daily export produces the three signals per rep and per field. No transcript text in application logs, only in the access-controlled trace store. |
| 7 | **Escalation path:** if the call can't be matched to one opportunity, the transcript is under 5 minutes or mostly one speaker, or the output fails validation twice, the rep gets "Couldn't draft this one, update manually" with the reason. There is no partial guess. | Each condition is exercised by a dev-set or crafted case and produces the message. |
| 8 | **Baseline pull:** from Salesforce field history, each rep's time from call (Gong call time) to the first edit of next step and close date, over the previous 4 weeks. | A baseline table exists before the pilot starts. |

**Secrets and data:** API keys go in environment variables or a secrets manager, never in code, prompts or logs. Test fixtures committed to the repo are synthetic or redacted transcripts. Real transcripts stay in the access-controlled store. The model provider must be covered by the existing data agreement.

### 3-day schedule
- **Day 1:** Gong and Salesforce access confirmed; tasks 1, 2 (sandbox) and 3. Run v1 on the 20 to 30 dev-set transcripts by end of day.
- **Day 2:** Read every trace (see below); fix prompt and checks; tasks 4, 6 and 7; review page (task 5).
- **Day 3:** Write and run evals; production write test on one PM-owned test opportunity; baseline pull (task 8). 20-minute onboarding with the 5 reps at end of day, then the pilot starts.

## Decision log (starting entries)
- **Review page before writing, not auto-write.** A wrong close date flows into the forecast, so a human click is needed. The review step also makes accept / edit / reject measurable per field.
- **Evidence quote required for every value, checked in code.** It's the main defense against made-up competitors and dates, and it lets reps verify in seconds.
- **Amount, stage and forecast category left out.** These are high-consequence fields; we test trust on lower-stakes fields first.
- **Web page plus Slack DM, not a Salesforce component.** It fits in 3 days, and reps already live in Slack.
- **One call, not per-field calls.** That's cheaper and faster. We'll split only if error analysis shows systematic misses.
- **Append, not overwrite, for pain points, competitors and MEDDICC notes.** Losing a rep's earlier notes would destroy trust faster than a weak suggestion.

## Error analysis before the user test (planned)
- **Traces to read:** at least 30 dev-set calls (all 5 reps; a mix of discovery, demo and negotiation calls; at least 3 calls over 45 minutes; at least 3 where little was decided). The PM reads every trace. For each one, the PM notes the **first** failure next to what the rep actually wrote in Salesforce after that call.
- **Failure types to watch for** (expected; the real list comes from reading):
  - Close date inferred from rep talk or a vague "Q3"
  - Competitor hallucinated, or mentioned only as an example ("unlike tools such as X")
  - Champion or economic buyer assigned to whoever spoke most
  - Next step with no owner or date, or taken from mid-call before plans changed
  - Internal rep chatter treated as buyer evidence
  - Proposals that duplicate the current value in different words, which creates noise
  - Speaker misattribution coming from Gong itself
- **Fix before pilot:** anything that produces a wrong high-consequence value (close date, competitor, economic buyer) and any noise that floods the review page.
- **Eval cases:** 20 to 25, drawn from the remaining failure types and the dev set. Expected outputs are written by the PM with one rep. They must include:
  - At least 4 calls where close date should be `not_discussed`
  - 2 with a rep-only timeline
  - 2 naming a competitor as an example only
  - 2 calls with no linked or multiple linked opportunities (should escalate)
  - 1 very short call (should escalate)
  - 1 where the next step changed late in the call

  **Must-pass before day 1 of the pilot:** zero fabricated close dates or competitors, all escalation cases escalate, and ≥ 80% field-level match on the rest. Any new failure in the pilot becomes a new case.

## User test (planned: 5 reps, 5 working days)
- **Results against the signals:** a daily export of field acceptance by field type, the wrong-value rate (rep flags + reverts in Salesforce field history within 7 days + one sales manager spot-check of 10 applied updates), and update time and completeness against the 4-week baseline. With about 20 to 30 calls and around 200 field proposals, field-level rates are directional, not precise. Report counts, not just percentages.
- **Observed behavior:** sit in (or screen-share) on at least one post-call update per rep. Note where they hesitate, open the Gong link to check evidence, edit, reject, or skip the page and update Salesforce by hand. Watch for rubber-stamping: accepting all fields in a few seconds. That gets checked against the manager spot-check, because fast acceptance of wrong values is the failure that reps won't report. After the pilot, read every trace where a rep edited or rejected a value, and every value that was reverted later.

## Learning note (decision rules, set before the test)
- **Answer:** Yes if all three thresholds are met with zero fabricated close dates or competitors. If acceptance is high on logistics fields (next step, competitors) and low on MEDDICC, the answer is "yes for logistics." In that case, MEDDICC needs a different design, such as cumulative extraction across several calls rather than per call.
- **Changes to consider afterwards:** move into a Salesforce component; add amount and stage as suggestion-only fields; let reps' edits feed back in as examples; check for over-reliance per rep.
- **Next test:** 20 to 30 reps for 4 weeks. Do opportunity field completeness and forecast accuracy improve at the manager level, and does acceptance hold as novelty wears off?
