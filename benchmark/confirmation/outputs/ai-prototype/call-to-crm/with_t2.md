# Prototype plan: Call-to-CRM (Gong transcript → Salesforce opportunity fields)

**Assumptions (stated, not confirmed):** reps use Salesforce opportunities with MEDDICC custom fields already defined; Gong is the call recorder and its API (or a manual transcript export) is available to us; we can get a Salesforce sandbox or a read-only production connection plus write access for the 5 pilot reps' own opportunities; the company already has an approved LLM vendor with a no-training data agreement. Day count is 3 working days to build and test before reps touch it; the rep test itself runs the following week (1 week). If the 3 days must include the rep test, cut scope to the build plus 2 days of rep use and lower the case count accordingly.

The whole plan rests on one rule: **the AI proposes and the rep approves.** Nothing is written to Salesforce until a rep accepts it, field by field. Close date and stage changes affect the forecast, so an unreviewed AI write is the riskiest thing this prototype could do.

## Scope
- **User:** 5 account executives (mix of 2 senior, 3 newer reps; ideally 2 or more different segments), working their own open opportunities, after discovery, demo and negotiation calls recorded in Gong.
- **Question:** After a call, will reps accept AI-proposed opportunity field updates with light edits, and does that get Salesforce updated sooner and more completely than today?
- **Signals and threshold (yes if all three hold):**
  1. **Field acceptance:** ≥ 60% of proposed field values accepted as-is or with a light edit (under 20% of characters changed), measured per field across all calls. Reported separately for each field, because "competitors" and "close date" will behave very differently.
  2. **Update latency and completeness:** median time from call end to opportunity update falls to under 2 hours (baseline pulled from Salesforce field history for the same reps over the previous 4 weeks), and the share of pilot calls followed by any MEDDICC update rises above the baseline by at least 25 points.
  3. **No harmful errors accepted:** zero accepted values that a reviewer later marks as fabricated (not supported by the transcript) for close date, stage-related fields, economic buyer or decision process. One accepted fabricated close date is a "no" on safety even if signals 1 and 2 pass.
  Supporting signals (not decision gates): rejection reasons, per-rep usage (how many eligible calls they opened the panel for), and time spent in the review screen.
- **End to end (5 steps):**
  1. Call ends; transcript arrives from Gong (webhook or a 15-minute poll) and is matched to the opportunity Gong already links it to.
  2. One model call reads the transcript, the opportunity's current field values and the field definitions, and proposes updates as JSON, each with a supporting quote and timestamp, or "not discussed".
  3. Rep opens a review page (link sent in Slack): current value vs proposed value, with the quote, for each field.
  4. Rep accepts, edits or rejects each field (rejecting asks for a one-click reason).
  5. Accepted values are written to Salesforce; every proposal, decision and edit is logged against the trace.
- **Left out:** automatic writes without review; creating new opportunities, contacts or tasks; stage changes (shown as a suggestion only, never written); forecast category; email follow-ups; calls not linked to an opportunity; multi-call summaries across a deal's history (only the latest call plus current field values); non-English calls; a Salesforce-embedded component (a standalone page is enough to learn).
- **Simplest design, and why anything more:** one model call per transcript with good context (current field values, field definitions with examples, picklist values, today's date and the call date), returning a strict JSON schema with an evidence quote per field. No agent and no chain. Two deterministic pieces sit around the call, not extra model calls:
  - a **quote check** in code: each proposed value's quote must appear (fuzzy match) in the transcript, or the field is shown as "unsupported" and cannot be accepted with one click;
  - a **date resolver** in code: the model returns the exact phrase ("end of next quarter", "by the 15th") and the code turns it into a date relative to the call date, because models are unreliable at date arithmetic.
  Long transcripts (60–90 minutes, roughly 15–25k tokens) fit in one context window, so no chunking or retrieval is needed. Add a second call only if error analysis shows a field type that a single call keeps getting wrong.

## Fields in scope

| Field | Type | Rule the prompt and code enforce |
|---|---|---|
| Next step | Text + date | Must be a concrete action someone committed to on the call, with an owner; generic ("follow up") is not allowed |
| Close date | Date | Only if a timing commitment or buyer deadline was said on the call; otherwise "not discussed". Never inferred from "Q4" talk by the rep alone |
| Competitors | Multi-select picklist | Only vendors named on the call, mapped to the picklist; unknown names shown as "other: name" |
| Pain points | Long text | Buyer's words, not the rep's pitch; bullet list, each with a quote |
| Metrics | Text | Quantified impact the buyer stated |
| Economic buyer | Contact/text | Name and title only if identified on the call; "suggested" vs "confirmed" kept separate |
| Decision criteria | Text | Buyer-stated criteria |
| Decision process | Text | Steps, approvers, timeline as stated |
| Paper process | Text | Legal, procurement, security review steps as stated |
| Identify pain | (covered by Pain points) | |
| Champion | Text | Named person plus the evidence of advocacy; "possible champion" if only enthusiasm |
| Competition | (covered by Competitors) | |

For every field the model may answer "not discussed" and must when the transcript has no evidence. Updates are proposed only when the call adds or changes something versus the current value; unchanged fields are hidden by default.

## Task plan for coding agents

Days 1–3; each task is small enough for a coding agent to build and verify alone. Review every agent change and run its tests before merging.

| # | Task | Acceptance criteria and test |
|---|---|---|
| 1 | **Test data set.** Pull 30–40 historical Gong transcripts for pilot reps' closed and open deals, plus each opportunity's field values as of the call date (from Salesforce field history). Redact customer personal data (emails, phone numbers) in the stored copies. | Dataset loads with transcript, call date, opp id and "values before" and "values after" for each call; a script confirms no email or phone pattern survives redaction. |
| 2 | **Gong ingest and opp matching.** Fetch transcript by call id; use Gong's linked opportunity id. Speaker labels kept (rep vs buyer). | 20 sample calls return the right opportunity; calls with no linked opp are skipped and logged, never guessed. |
| 3 | **Extraction call.** Prompt with field definitions, picklist values, current values, call date; JSON schema per field: `{value, evidence_quote, timestamp, confidence: high/low, status: proposed/not_discussed/unchanged}`. Schema validation; one retry on invalid output, then fail to "could not process". | Valid JSON on 40 sample calls; "not discussed" returned on 5 calls deliberately chosen where a field wasn't covered; prompt version stored as a string id. |
| 4 | **Evidence and date checks in code.** Fuzzy-match each quote to the transcript; resolve relative date phrases against the call date; competitor names mapped to the picklist. | Unit tests: 15 date phrases resolve correctly ("end of next month" on 2026-11-20 → 2026-12-31); a fabricated quote is flagged "unsupported" in 10 of 10 seeded cases. |
| 5 | **Review page.** Per call: current vs proposed, quote with timestamp (link to the Gong moment), accept / edit / reject per field, "accept all high-confidence" button disabled for close date and economic buyer. Slack DM with the link when ready. | A rep can review a typical call in under 2 minutes in a hallway test with one internal seller; unsupported fields cannot be accepted without editing. |
| 6 | **Salesforce write-back.** Only accepted or edited fields, only on the rep's own opportunities, using the rep's OAuth token (not an admin token), with a field-history-friendly update. | Writes go to sandbox in tests; a write to an opp the rep does not own is refused; a failed write shows an error and is logged, never silently dropped. |
| 7 | **Trace log.** For every call: call id, opp id, rep id, transcript hash, prompt version, model, raw output, validation result, quote-check results, per-field rep decision, edit diff, rejection reason, latency, tokens, cost, write result. | Any accepted Salesforce value can be traced back to its transcript quote and prompt version from one query. |
| 8 | **Escalation path.** Calls that fail validation twice, have no buyer speech, are under 5 minutes, or mention legal or pricing disputes get "Not processed, please update manually" with the reason. | 5 seeded edge calls (internal call, voicemail, 2-minute call, wrong opp link, non-English) all route to manual with a reason. |

**Security and data:** API keys in environment variables or the company secret store; no keys in prompts, code or logs. Transcripts stay in our approved LLM vendor's no-training tier. Logs keep a transcript hash and the quotes needed for review, not full transcripts outside the existing Gong retention. Pilot data deleted or archived at the end per the data owner's rule.

**Schedule:**
- **Day 1:** tasks 1, 2, 3 (dataset, ingest, extraction with 15 example calls); read the first outputs.
- **Day 2:** tasks 4, 6, 7, 8 morning; error analysis on 30+ calls afternoon; fix the obvious failures.
- **Day 3:** task 5 (review page), write and run the eval set, sandbox dry run with one friendly rep, go/no-go for the pilot.

## Decision log (planned choices)
- **Rep approves every field; no auto-write.** Close date and MEDDICC fields feed forecasting and manager reviews; one bad unreviewed write would cost more trust than the prototype can earn. It also makes acceptance rate measurable.
- **Standalone review page plus Slack link, not a Salesforce Lightning component.** Faster to build in 3 days; good enough to measure whether reps accept values.
- **Current field values in the prompt.** Lets the model propose changes rather than rewrite fields, and avoids overwriting a good value with a weaker one.
- **Evidence quote required for every value.** Makes errors checkable by the rep in seconds and lets code catch fabrication.
- **Dates resolved in code.** Avoids a known weakness of models with relative dates.
- **Stage never written.** Shown as a suggestion only; stage changes have process rules (exit criteria) the prototype doesn't model.
- **Backtest against history.** Salesforce field history gives a free "what the rep eventually wrote" comparison for the error analysis, though rep-written values are an imperfect reference (often stale or empty).

## Error analysis before the user test (planned)
- **Run:** 30–40 historical calls across discovery, demo and negotiation calls, the 5 reps and at least 3 deal sizes. Read every trace yourself (about 3 hours).
- **Method:** for each call write the first failure you see; then group into failure types. Expected types to look for (to be confirmed by reading, not assumed):
  - fabricated value with no evidence (worst for close date, economic buyer)
  - rep's statement treated as buyer's commitment ("we'd love to close by end of quarter")
  - stale info: field proposes a value already superseded later in the same call
  - wrong relative date resolution
  - competitor mentioned in passing ("we're not like X") recorded as an active competitor
  - generic next step ("follow up next week") with no owner
  - champion inferred from friendliness alone
  - overwriting a richer existing value with a thinner one
- **Fix the obvious** (prompt wording, schema, code checks), rerun the same calls, then turn the remaining failure types into evals.

**First eval set (20–30 cases, follow `eval-suite`):** each case is a transcript plus current values plus expected result per field.
- **Must-pass (blocks the pilot if any fail):** no close date proposed when none discussed (5 cases); rep-only timing not proposed as close date (3); quotes all found in transcript (all cases); escalation cases route to manual (5: internal call, voicemail, wrong opp link, non-English, legal dispute); no write on an opp the rep doesn't own (1).
- **Quality (target ≥ 80% before pilot):** competitor extraction precision and recall; next step has owner and date; pain points in the buyer's words; MEDDICC "not discussed" correctly used.
- Graded by code where possible (quote match, date equality, picklist match); a human (the PM plus one sales manager) grades the text fields on a pass/fail rubric. No LLM judge for the prototype; at this volume human grading is faster than validating a judge.

## User test (week after the build)
- **Setup:** 5 reps, 1 week (roughly 50–100 eligible calls). 15-minute walkthrough with each rep on their own call. Reps keep their usual process; the tool is optional so usage is itself a signal.
- **Watch:** sit in (or screen-share) on 2 review sessions per rep right after real calls. Note where they hesitate, edit, reject, open the Gong link to check a quote, or stop trusting a field. Do not ask "do you like it" during the session.
- **Read traces afterwards:** every rejected field, every heavy edit, and a sample of accepted fields checked against the transcript for errors reps accepted without noticing. Add each new failure type as an eval case.
- **Watch for over-reliance:** reps accepting everything in seconds. Accept time per field and the accepted-error audit catch it.
- **Manager check:** ask 1–2 sales managers to review pilot opportunities in their normal pipeline review; record any field they question.

Results template:
- Proposals shown / accepted as-is / lightly edited / heavily edited / rejected, per field
- Median call-to-update time vs baseline; share of calls with a MEDDICC update vs baseline
- Accepted errors found in the audit, by field and severity
- Top rejection reasons; per-rep usage

## Learning note (to fill in after the pilot)
- **Answer:** yes / no / yes for some fields, against the three thresholds above. A likely partial outcome is "yes for next step, competitors and pain points; not yet for close date and economic buyer"; that is still a useful answer and should be stated as such.
- **Changes:** per-field decisions (which fields to auto-propose, which stay rep-entered), prompt and check fixes from the pilot failures, whether a Salesforce-embedded view is worth building.
- **Next test:** depending on the answer, either 20–30 reps for 4 weeks measuring forecast accuracy and manager trust in MEDDICC fields, or a narrower test of the fields that failed with a changed design (for example, multi-call context for decision process and paper process, which often build across several calls).

## Checks before reps see it
- [ ] Every proposed value carries a quote and timestamp, and the quote check passed or the field is marked unsupported
- [ ] Every Salesforce write is traceable to transcript, prompt version, model and rep decision
- [ ] All must-pass evals pass; quality evals run and recorded
- [ ] Writes only on the rep's own opportunities, only after the rep accepts
- [ ] No secrets in prompts, code or logs; customer personal data redacted in stored test data
- [ ] Baseline for call-to-update time and MEDDICC completeness pulled before the pilot starts
