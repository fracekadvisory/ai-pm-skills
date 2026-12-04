# Prototype Plan: Gong Transcript to Salesforce Opportunity Fields

**Timebox:** 3 days, one PM with Claude Code
**Users:** 5 sales reps, using it on their own real calls
**Question the prototype answers:** Will reps accept AI-drafted opportunity updates from a call transcript, after a quick review, often enough that it saves real time? And which fields can the model get right, and which can it not?

---

## 1. Assumptions (stated, since I can't ask)

| # | Assumption | If wrong |
|---|---|---|
| A1 | Gong transcripts are available via API or export (speaker-labelled, timestamped). Gong API access exists or an admin can export JSON/text. | Day 1 becomes "reps paste the transcript" (Gong lets you copy the transcript). Still works. |
| A2 | Reps work in Salesforce opportunities with standard fields (Next Step, Close Date, Stage) plus custom MEDDICC fields (Metrics, Economic Buyer, Decision Criteria, Decision Process, Paper Process, Identify Pain, Champion, Competition). | Confirm field API names on Day 1 with a Salesforce admin; map to whatever exists. |
| A3 | We will **not** write to production Salesforce automatically during the prototype. The rep reviews a draft and either copies it in or clicks "apply" to a sandbox / writes via a narrow, rep-approved update. | If the business requires prod writes, do them only after explicit per-field rep approval, and log every write with before/after values. |
| A4 | Legal/security allow sending call transcripts to an LLM API under the company's existing vendor terms (no training on data, retention limits). | Stop and get approval before Day 1. This is the one blocker that can kill the timeline. |
| A5 | The 5 reps are a mix of AE seniority and are willing to use it on ~5 to 10 calls each over a week after the build. | Fewer calls means weaker evidence; say so in the readout. |
| A6 | "Close date" and "next step" are the fields reps care about most day to day; MEDDICC is what managers care about. | Ask reps on Day 1 in a 15-minute chat. |

---

## 2. Simplest design that could work

Do not build an agent. This is a single extraction call with structured output.

```
Gong transcript (+ call metadata, + current opp field values)
        │
        ▼
One LLM call with a JSON schema: for each field return
   { value, evidence_quote, timestamp, confidence: high|medium|low|not_discussed }
        │
        ▼
Review screen: current value | proposed value | quote from call
   Rep: Accept / Edit / Reject per field
        │
        ▼
Write accepted fields (sandbox or copy-to-clipboard) + log everything
```

Key design choices and why:

1. **Pass in the current opportunity values.** The model's job is to propose *changes* to the record, not invent a record from scratch. Without the current values it can't tell "close date unchanged" from "close date not discussed", and it will overwrite good data.
2. **Every proposed value must cite a quote from the transcript.** No quote, no proposal. This is the main defence against hallucinated competitors, invented budgets, and made-up champions. The UI shows the quote next to the value so the rep can check in two seconds.
3. **"Not discussed" is a first-class answer.** Most calls touch 2 to 4 MEDDICC elements, not all of them. The model must be rewarded for leaving fields blank. An empty field is cheap; a wrong one pollutes the forecast.
4. **Close date needs a date anchor.** Give the model the call date so "end of next quarter" or "before their fiscal year end in June" becomes an actual date, and show the source phrase. Flag any date that is inferred rather than stated.
5. **Separate what the customer said from what the rep said.** Use speaker labels. A rep saying "so you'd be looking to sign by March?" is not the buyer committing to March. The prompt must check whether the buyer agreed.
6. **No write without a human click.** In a prototype with 5 reps, the rep is the safety net and also the source of the most valuable data (their edits).

Stack (what Claude Code can build in a day): small web app (e.g. Next.js or a simple Python/FastAPI + HTMX page), one LLM call, SQLite or a JSON log for traces, Salesforce REST API via a connected app (sandbox) or copy-to-clipboard as fallback. Auth: a shared link per rep is fine for 5 internal users if security agrees; otherwise run it locally and screen-share.

---

## 3. Field-by-field extraction spec

| Field | What counts as evidence | Main failure to watch | Output rule |
|---|---|---|---|
| Next Step | An agreed action with an owner and, ideally, a date ("I'll send the security questionnaire by Friday") | Listing every action mentioned; capturing the rep's wish, not an agreement | One line: action, owner, date. Only if both sides agreed. |
| Close Date | Buyer-stated timing, budget cycle, contract end, go-live need | Rep-suggested dates treated as buyer commitment; relative dates resolved wrongly | Propose only if timing was discussed; show source phrase; mark "inferred" when converted from relative language |
| Competitors | Named vendors being evaluated or in use | Integrations/partners mistaken for competitors (e.g. "we use Salesforce" is not a competitor); incumbent vs evaluated confusion | List names with status: incumbent / evaluating / mentioned |
| Pain points | Buyer describing a problem and its effect | Rep's pitch language echoed back as buyer pain | Buyer's words, short, with quote |
| Metrics | Numbers the buyer attaches to the problem or success | Invented or rounded numbers | Only numbers present in the transcript |
| Economic Buyer | Named person with budget authority, or reference to one | Assuming the most senior attendee is the EB | Name + how we know; "unknown" is fine |
| Decision Criteria | What they will judge vendors on | Generic filler ("ease of use") | Only criteria stated by the buyer |
| Decision Process | Steps, people, timeline to decide | Confusing with paper process | Steps as stated |
| Paper Process | Legal, procurement, security review steps | Usually not discussed; model fills gaps | Default "not discussed" |
| Identify Pain | (same as pain points, MEDDICC-framed) | Duplication with Pain Points field | Decide on Day 1 whether these are one field or two |
| Champion | Person actively selling internally for us | Treating any friendly contact as champion | Only propose with explicit evidence; otherwise suggest "possible champion: X" as a note, not a field value |
| Stage (optional, likely out of scope) | | Stage changes affect forecast | Out of scope for the prototype. Show as a suggestion at most. |

Also: if the transcript contradicts the current value (e.g. close date was Q1, buyer now says Q3), surface that loudly. That is one of the most valuable outputs for managers and reps.

---

## 4. Logging and traces (built Day 1, not later)

Every run logs:
- transcript ID, rep, call date, opportunity ID
- current field values (input), full prompt, model, model version, settings
- raw model output, parsed proposals, latency, token cost
- rep action per field: accepted / edited (with final value) / rejected, plus optional one-click reason ("wrong", "not discussed", "wrong person", "already known", "too vague")
- time from opening the review screen to submit

Rep edits are the gold: an "edited" field shows the gap between model and truth, and it is labelled data for the eval set at no extra cost.

Privacy: transcripts contain customer data. Store logs in the company's approved environment, restrict access to the PM and an engineer, set a deletion date for after the readout.

---

## 5. Error analysis and first eval set (before reps see it)

**Before the rep test (Day 2):**
1. Pull 20 to 30 recent transcripts from these 5 reps' deals (mix of discovery, demo, negotiation calls; at least a few short or messy ones, a few with multiple buyers).
2. Run the prototype on all of them.
3. PM reads every output against the transcript and labels each field: correct / wrong value / hallucinated (no support) / missed (was discussed, not extracted) / should have been "not discussed" / correct but poorly worded.
4. Group the failures into types. Expect things like: rep statements attributed to buyer, relative-date errors, partner-as-competitor, over-filled MEDDICC, champion inflation, next step too long.
5. Fix the top two or three types in the prompt/schema, re-run, compare.

**First eval set (built from that work):**
- 20 to 30 transcripts with PM-labelled expected values per field (including "not discussed").
- Simple code checks, which need no judge:
  - every non-empty value has an evidence quote, and the quote actually appears in the transcript (string match)
  - close date is a valid date, after the call date, and inside a sane range (e.g. within 18 months)
  - competitor names are not in a list of known partners/integrations/our own company
  - numbers in Metrics appear in the transcript
  - output parses against the schema
- Per-field accuracy against the labels, reported separately for "should be filled" and "should be blank". Hallucination rate (a filled field where the label is blank) gets its own number.
- An LLM judge only for fuzzy fields (pain points, decision criteria wording), and only if time allows on Day 3; check it against 20 of my own labels before trusting it.

**After the rep test:** add every rep-rejected or rep-edited field to the eval set, re-label, re-run. That is the second iteration's baseline.

Rough bar for putting it in front of reps (my judgment, adjust on Day 2): no unsupported values on Close Date and Competitors in the eval set, and hallucinated values under ~5% across all fields. Missed fields are acceptable at prototype stage because the rep can fill them; wrong fields are not, because they get accepted without thought.

---

## 6. Three-day schedule

**Day 1: get data flowing and the first output**
- Morning: confirm A4 (data approval) and A1 (Gong access). Get field API names from Salesforce admin. 15-minute chat with 2 of the 5 reps: which fields do they skip today, what would make them trust a draft.
- Claude Code: Gong fetch (or paste box), the extraction prompt + JSON schema, trace logging, a bare review screen.
- Run on 5 transcripts end to end. Read the outputs.

**Day 2: error analysis and fixes**
- Pull 20 to 30 transcripts, run all, label every field (this is ~3 to 4 hours of reading, and it is the most important work in the plan).
- Write the failure taxonomy, fix the top issues, re-run, compare counts.
- Build the code checks into a script that runs the whole set in one command.
- Finish the review UI: current vs proposed vs quote, accept/edit/reject, reason chips.
- Salesforce write to sandbox, or copy-to-clipboard if sandbox access isn't ready.

**Day 3: rep onboarding and test**
- Morning: final eval run, record the baseline numbers. Dry-run with one friendly rep on a call from that morning.
- Afternoon: 20-minute walkthrough with all 5 reps. Ask each to use it on every call for the next 5 working days. Make clear they're the reviewers and nothing writes without their click.
- Set up a daily look at the trace log.

**The following week (outside the 3 days, but required to learn anything):** reps use it on real calls; PM reviews traces daily, labels new failures, does a 15-minute interview with each rep at the end.

---

## 7. What we measure in the rep test

| Measure | How | Why |
|---|---|---|
| Field acceptance rate (accepted as-is / proposed), per field | Log | Shows which fields are ready and which are not |
| Edit rate and rejection rate per field, with reasons | Log | Drives the next iteration |
| Hallucination rate in production (rejected as "wrong" or "not discussed") | Log + PM spot check | Trust killer; must be low |
| Time to complete the update | Review-screen timer vs reps' estimate of current time (ask in kickoff; ideally observe 2 or 3 manual updates for a baseline) | The actual value claim |
| Usage: share of eligible calls run through the tool | Log vs Gong call count | Adoption without nagging |
| Field completeness on these 5 reps' opps before vs during | Salesforce report | Manager-facing value |
| Rep verdict | End-of-week interview: "Would you be upset if we took this away?" + what they'd change | |

Five reps over one week is a small sample. Treat the numbers as directional and the traces and interviews as the main evidence.

---

## 8. Risks

- **Wrong values accepted without review.** The bigger risk than wrong values shown. Mitigations: quote next to every value, contradictions highlighted, sample traces where reps accepted everything in under 10 seconds and check accuracy.
- **Forecast pollution.** Close date and stage feed the forecast. Keep Stage out of scope; write to sandbox or keep the rep as the writer.
- **Customer data handling.** Get the approval before building, not after.
- **Long calls.** 60-minute transcripts fit in current context windows, but check quality on the longest ones; if needed, extract per section then merge.
- **Multi-call deals.** One call rarely tells the full MEDDICC story. Prototype handles one call against current values; cross-call synthesis is a later question.
- **Rep incentive mismatch.** Reps want less admin; managers want more complete MEDDICC. If reps feel it's a surveillance tool, usage drops. Frame it as "you approve everything".

---

## 9. Out of scope for the prototype

Auto-writing to production without review, Stage changes, deal scoring or forecasting, email/Slack summaries, cross-call memory, manager dashboards, fine-tuning, multiple CRM objects (contacts, activities).

---

## 10. Decision at the end

Readout after the rep week, with the eval numbers before and after, the per-field acceptance table, the failure types found, rep quotes, and a recommendation:
- **Continue** if reps used it on most calls, acceptance is high on at least next step, close date and competitors, and hallucination stayed low.
- **Narrow** if only some fields work: ship those, drop or rework the rest.
- **Stop** if reps didn't use it without being chased, or if they stopped trusting it after a few wrong values.
