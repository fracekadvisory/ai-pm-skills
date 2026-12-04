# Prototype Plan: Gong Call Transcript to Salesforce Opportunity Fields

## 1. What we are testing

**Bet:** If reps get a draft of their opportunity updates from the call they just finished, with the quote behind each value, they will update Salesforce more often and more accurately, in under 2 minutes per call.

**The prototype has to answer three questions:**
1. **Quality.** For each field, how often is the extracted value correct, and how often does the model fill in a value the call doesn't support?
2. **Adoption.** Will 5 reps use it on real calls without being chased, and which fields do they accept, edit or reject?
3. **Value.** Does it cut update time and leave the CRM more complete than the reps' current habit?

**Out of scope for the 3 days:** automatic writes with no rep review, forecasting or deal scoring, email or calendar data, multi-call deal summaries, coaching, and a production rollout.

## 2. Assumptions (stated, not confirmed)

- We have Gong API access (at least the call list and transcripts with speaker labels and affiliation) and a Salesforce **sandbox** plus API access. Production write access may take longer than 3 days to approve, so the plan has a fallback.
- Legal and security allow call transcripts to be sent to our approved model provider (Claude through our existing enterprise agreement, the API or Bedrock). **Confirm this on Day 1 morning. Nothing is sent until it is confirmed.**
- The opportunity fields that matter: Next Step, Next Step Date, Close Date, Competitors (picklist or multi-select), Pain Points (text), and MEDDICC: Metrics, Economic Buyer, Decision Criteria, Decision Process, Paper Process, Identify Pain, Champion, Competition. I map "Competitors" and MEDDICC "Competition" to the same extraction and write it to both if both fields exist.
- The calls are mostly English discovery, demo and negotiation calls of 30 to 60 minutes, with Gong speaker attribution that is mostly right.
- The 5 pilot reps are AEs with active pipelines, and each has roughly 5 to 15 relevant calls a week.

## 3. Simplest design that could work

No agents, no RAG, no fine-tuning. One structured-extraction call per transcript, a review screen, and a write that the rep approves.

```
Gong call (rep picks one, or a poll picks up new calls)
  -> fetch transcript + call metadata (date, participants, linked opp if Gong has it)
  -> fetch current Salesforce opp field values
  -> ONE model call: transcript + call date + current values + field definitions
       -> JSON: per field {proposed_value, evidence_quotes[], speaker, confidence, action: set|append|no_change|unclear}
  -> code-side validation (picklist mapping, date sanity, quotes actually appear in transcript)
  -> review screen: current value | proposed value | evidence quote (link to Gong timestamp) | accept / edit / reject
  -> accepted fields written to Salesforce (sandbox first) by the rep's own action
  -> everything logged
```

**Design decisions and why:**

- **Suggest, never auto-write.** Wrong close dates and invented champions damage the forecast and the reps' trust. The rep approves each field. This also gives us labeled data for free, because every accept, edit or reject is a judgment on that field.
- **Evidence is required for every value.** The model must return a verbatim quote and its speaker. Code checks that the quote really appears in the transcript (fuzzy match). A value without a matching quote is shown as "unsupported" and is not pre-checked. This is the cheapest guard against hallucination.
- **"Not discussed" is a valid answer.** The prompt and schema make `no_change` the default. Most calls touch only 3 to 5 of the fields. Filling every field is the failure we most expect.
- **Show the existing value and propose a diff.** Text fields such as Pain Points and Metrics default to **append** with a dated line ("[2026-12-03 call] ...") rather than overwrite. Single-value fields (Close Date, Economic Buyer) show old against new.
- **Resolve relative dates in code.** The model returns the phrase ("end of Q1", "two weeks from Friday") plus its interpretation, and code computes the date against the call date and our fiscal calendar. Close Date is proposed only when **the buyer** says something about timing. A rep's hope ("we'd love to get this done by the 31st") is labeled as rep-stated and is not pre-checked.
- **Map picklists in code.** The model names competitors freely. Code maps them to the Salesforce picklist through an alias table ("MSFT Dynamics" maps to "Microsoft"). Anything that doesn't map is shown as "new competitor?" instead of being dropped.
- **Use speaker roles.** Gong's internal/external labels go into the prompt. Champion and Economic Buyer must be external people, named as they appear in the participant list, with title if one is known.
- **Model.** Start with a strong model (Claude Sonnet-class) on the full transcript. A 60-minute call is roughly 10 to 15k tokens, which fits easily in context, so no chunking is needed. Optimize cost later. It doesn't matter at 5 reps.
- **UI.** A small web app (Streamlit or a single Next.js page) behind SSO, or a Slack message with a "Review updates" link sent after each call. Pick whichever is faster for us. Reps should not need to install anything.

## 4. Field spec (the most important artifact; write it on Day 1)

For each field, write: definition, what counts as evidence, who must say it, format, and the default action. Examples:

| Field | Counts as evidence | Must come from | Format / action |
|---|---|---|---|
| Next Step | A concrete action agreed on the call, with an owner | Either side, agreed by both | "Who does what by when", overwrite + Next Step Date |
| Close Date | Buyer statement about decision or signing timing | Buyer | Date computed in code; old vs new; never pre-checked if only the rep said it |
| Competitors / Competition | Named vendor being evaluated, used today, or "build in-house" | Buyer (rep mentions are noted separately) | Picklist via alias map; add only, never remove |
| Pain Points / Identify Pain | Problem stated by buyer, with impact if given | Buyer | Append dated bullet |
| Metrics | Quantified outcome or cost ("3 FTEs on manual reconciliation") | Buyer | Append; number must be in the quote |
| Economic Buyer | Person named as holding budget or final sign-off | Buyer | Name + title; flag if inferred from title only |
| Decision Criteria | Stated requirements used to choose | Buyer | Append |
| Decision Process | Steps, people and timeline to decide | Buyer | Append |
| Paper Process | Legal, procurement or security review steps | Buyer | Append |
| Champion | Person actively selling internally for us | Evidence of advocacy, not just friendliness | Name; confidence is usually low, never pre-checked in v1 |

Champion and Economic Buyer are judgment calls, so the prototype shows them as suggestions with low default confidence. We will learn from the reps' edits whether they are worth keeping.

## 5. Three-day build plan

### Day 1: Data, field spec, first extraction
- **Morning:** Confirm data permissions (transcripts to the model provider, Salesforce sandbox access, Gong API key). Get the Salesforce field API names and picklist values. Meet one pilot rep or the sales-ops lead for 30 minutes to agree on the field spec above and to hear which fields they actually care about.
- **Pull 30 historical transcripts** from the 5 pilot reps (a mix of discovery, demo and late-stage calls), plus the opportunity's field values and field history from Salesforce.
- **Build the extraction script** (Claude Code): fetch transcript, run one prompt, validate the JSON schema, verify quotes, resolve dates, map picklists. Log every run (see section 7).
- **Run it on all 30.** Do the first error analysis on 10 to 15 outputs yourself that evening (section 6).

### Day 2: Error analysis, golden set, fixes, review UI
- **Make a golden set of 20 calls.** You (and ideally a sales manager or sales-ops person for an hour) read each transcript and record the correct value or "not discussed" for each field. Do not use current Salesforce values as ground truth. Reps don't update them, which is the problem we are solving. Use them only as context.
- **Write down the failure types** you saw (section 6), fix the prompt or code for the top 2 or 3, and rerun. Keep the earlier results so you can compare.
- **Build the review screen**: list of the rep's recent calls, proposed changes with current value, evidence quote, Gong timestamp link, and accept / edit / reject per field. "Accept all pre-checked" button.
- **Write accepted fields to the Salesforce sandbox.** If production writes are approved, gate them behind the review screen and use a per-rep OAuth connection so the change history shows the rep as the editor. Fallback: a "copy to Salesforce" panel, and the rep pastes the values. Adoption is still measurable.

### Day 3: First eval run, dry run, launch to 5 reps
- **Run the first eval set** on the golden 20 (section 6) and record baseline numbers. Decide which fields are good enough to show pre-checked, which are shown but unchecked, and which are hidden. It is fine to launch with fewer fields.
- **Dry run with one rep** on a call they did this week. Watch them use it without helping. Note confusion.
- **Launch to all 5** with a 10-minute walkthrough: what it does, that nothing is written without their click, how to flag a bad suggestion (a thumbs-down plus an optional comment on each field).
- Set up a daily 10-minute log review for the pilot period.

**Pilot period after the build:** 2 weeks of real use (the 3 days are the build; one week of usage is too little to judge adoption).

## 6. Error analysis and first eval set

**Error analysis before metrics.** Read real outputs, write a short note on what went wrong in each, then group the notes into failure types. Expected types to look for (confirm against what actually shows up, don't assume):

1. **Invented or overreaching value**: a field filled when it wasn't discussed (for example, Economic Buyer guessed from a VP title).
2. **Wrong speaker**: a rep statement treated as a buyer commitment (most dangerous for Close Date and Next Step).
3. **Date errors**: relative dates resolved wrong, or fiscal and calendar quarters confused.
4. **Stale or contradicted info**: the call changed something said earlier ("actually, legal will take longer") and the model used the earlier statement.
5. **Picklist and name mismatch**: competitor nicknames, product names mistaken for competitors, people's names misspelled by transcription.
6. **Too vague to use**: "Next step: follow up" or pain points written as marketing language.
7. **Overwrite damage**: a good existing value replaced by a worse one.
8. **Missed info**: a field discussed clearly but returned as no_change.

**First eval set (golden 20 calls, roughly 200 field judgments):**
- Code checks (pass/fail per output): valid JSON; every proposed value has a quote that appears in the transcript; dates are real, after the call date and within a sane range; picklist values valid; no field overwritten without a diff.
- Per field, scored against the golden labels: **correct / wrong / invented (filled when the label is "not discussed") / missed**.
- Headline numbers to track by field: **invented rate** (the one that matters most for trust), correct-when-proposed (precision), and recall on fields that were discussed.
- Use human labels for everything in the first eval. If we later add an LLM judge for free-text fields (Pain Points, Decision Criteria), check it against these human labels first, and only rely on it if it agrees with them well.
- Rerun the whole set on every prompt or model change, and keep a results table by version.

**Starting bars for showing a field pre-checked (a judgment call, revisit after the pilot):** invented rate under 5% and precision of at least 85% on the golden set. Fields that miss go out unchecked or hidden.

**Second error analysis at the end of week 1 of the pilot:** use rep rejections and edits as new examples. Add 10 to 15 pilot calls to the golden set, especially ones where reps rejected suggestions.

## 7. Logging (from the first run)

Log every run with: call ID, opp ID, rep, timestamp, prompt version, model, input token count, full raw model output, validated output, quote-check results, current Salesforce values at the time, what was shown, the rep's action per field (accept / edit with final value / reject + comment), what was written, latency and cost. Store this somewhere the team can query (a Postgres table or even a SQLite file plus a notebook). Rep edits are the most valuable data the pilot produces.

## 8. Pilot success metrics and decision

| Metric | How measured | Target for "continue" |
|---|---|---|
| Weekly active use | Reps who reviewed at least 3 calls/week without a reminder | 4 of 5 reps in week 2 |
| Coverage | Share of each rep's eligible external calls reviewed | At least 60% |
| Field acceptance | Accepted unchanged / proposed, by field | At least 70% on pre-checked fields |
| Harmful errors | Accepted values later found wrong (spot-check 20 accepted updates/week against transcripts) | Close to zero on Close Date and Economic Buyer |
| Time per update | Time from opening the review to submitting (logged) + rep's own estimate of time before | Under 2 minutes, and lower than before |
| CRM completeness | MEDDICC fields filled on pilot opps vs similar opps from non-pilot reps | Clear improvement |
| Rep sentiment | 5 short interviews at the end of week 2 | They would be annoyed if it were taken away |

**Stop or rethink if:** reps stop using it by week 2 even with good accuracy (the problem may be the workflow, not the extraction); the invented rate on Close Date or Economic Buyer can't get below the bar; or sales leadership doesn't trust AI-filled MEDDICC fields in forecast reviews.

## 9. Risks and mitigations

- **Data privacy:** Customer conversations go to a model provider. Use only the approved enterprise provider with no training on our data, and keep data in our environment. Don't extract or store personal details that aren't needed for the fields.
- **Forecast contamination:** A wrong close date flows into the forecast. Mitigation: rep approval, buyer-stated rule, sandbox first, and a "source: AI-assisted" marker in the field history or a hidden checkbox field so sales ops can filter.
- **Rubber-stamping:** Reps click "accept all" without reading. Watch time-on-review and the spot-check error rate. If acceptance is near 100% with very short review times, the review isn't real.
- **Transcription errors:** Names and numbers can be misheard. Show the quote and the Gong timestamp so the rep can check in one click.
- **Wrong opportunity:** A call can link to the wrong or to no opportunity. The rep confirms the opportunity before reviewing.

## 10. Deliverables at the end of day 3

1. Working review tool used by 5 reps, writing to Salesforce (sandbox or production behind rep approval) or the copy-paste fallback.
2. Field spec document agreed with sales ops.
3. Golden set of 20 labeled calls and an eval script with baseline results by field.
4. Failure-type list from the first error analysis, with the fixes applied and their before/after numbers.
5. Trace log and a simple dashboard or notebook for the pilot metrics.
