# Prototype Plan: Gong Transcript to Salesforce Opportunity Fields

## 1. What we're testing

**Hypothesis:** If a rep gets suggested opportunity field updates from the call transcript, with a supporting quote for each, they'll accept or lightly edit most of them. That should cut post-call CRM time a lot without putting wrong data into Salesforce.

**The prototype answers three questions:**
1. **Accuracy.** For each field, how often is the suggested value correct, and how often does it fill a field that wasn't discussed?
2. **Usefulness.** Do reps accept the suggestions, and does it save them time compared with updating Salesforce by hand?
3. **Trust.** Will reps let it write to Salesforce after reviewing it, and which fields would they never trust it with?

**Out of scope for 3 days:** auto-writing to Salesforce without review, multi-call deal history, forecasting, manager dashboards, coaching, and production security hardening.

## 2. Assumptions

- Gong transcripts are available, either from the Gong API (`/v2/calls/transcript`) or as a manual export. Transcripts carry speaker labels and the internal/external affiliation of each speaker.
- Security or legal will approve sending call transcripts to the LLM provider the company already uses, under existing data terms. **This is the Day 0 blocker. Start the approval before Day 1.**
- A Salesforce sandbox (or a dev org with a copy of the opportunity schema) is available. MEDDICC fields already exist as custom fields, or we will add them in the sandbox.
- The 5 reps work similar deal types (same segment and sales motion), so a single prompt can fit all of them.
- MEDDICC here means Metrics, Economic Buyer, Decision Criteria, Decision Process, Paper Process, Identify Pain, Champion and Competition.

## 3. Simplest design that could work

No agent, no RAG and no fine-tuning. Start with **one structured LLM call per transcript**.

```
Gong transcript (+ current opp field values, opp name, account, rep name, call date)
   -> single LLM call with JSON schema output
   -> for each field: {value, evidence_quote, speaker, timestamp, confidence, status}
   -> review screen (rep accepts / edits / rejects each field)
   -> on "Save": write accepted fields to Salesforce sandbox (or copy-paste block)
   -> log everything
```

**Key design decisions:**

| Decision | Choice | Why |
|---|---|---|
| Output per field | Value, plus a verbatim quote and the speaker, or `not_discussed` | Rule out "plausible but invented". Every value has to point to the transcript, and the reviewer can check it in 2 seconds. |
| Existing values | Pass current Salesforce values in. The model returns `no_change`, `update`, `add` or `conflict`. | The main risk is overwriting good data with weaker data. A diff view is also what reps want to see. |
| Close date | Suggest only when the call states a date or timeline explicitly. Show the quote and the existing date side by side. | This is the riskiest field, because it feeds the forecast. The model must never infer a date from tone. |
| Next step | Write as action + owner + date ("Send security questionnaire to Priya by Fri 12/11") | That's the format managers want, and it's checkable. |
| Competitors | Map to a picklist of known competitors, plus "other: <name>". Separate "mentioned" from "actively evaluating". | Picklist hygiene. A competitor named in passing is not a competitor in the deal. |
| Pain points | 1–3 bullets in the customer's words | Customer language is more useful than a paraphrase, and easier to verify. |
| Champion / Economic Buyer | Name, title and the evidence, with a confidence level. Default to "candidate". | The model can't confirm power from one call. Reps confirm. |
| Writes | Only on an explicit rep click, and only to the sandbox in round 1. Production write-back is a round-2 decision. | It keeps the blast radius small and earns trust. |
| UI | A minimal web page (Streamlit or a simple Next.js page): paste a Gong call URL or ID, then review fields | 3 days. No Salesforce Lightning component. |
| Model | The company's approved frontier model with structured output. Long transcripts fit in context (60 min is roughly 10–15k tokens). | Don't optimize cost yet. Note the cost per call in the logs. |

**Prompt essentials:**
- Field definitions written the way *this* sales org uses them. Get these from the sales ops or enablement MEDDICC doc, not from generic definitions.
- Explicit rules:
  - "Only use statements made on this call."
  - "If not discussed, return not_discussed."
  - "Customer statements outweigh rep statements." The rep saying "so you'll sign by Q1?" is not evidence. The buyer agreeing is.
  - "Hypotheticals and maybes are not commitments."
- Two or three worked examples from real calls, once we have labeled ones (Day 2).

## 4. Logging (from the first call)

For every run, store:
- the transcript ID, the prompt version and the model
- the full input and the raw output
- the parsed fields
- latency, tokens and cost
- for each field, what the rep did (accept, edit with the final value, reject) and an optional reason
- the time spent on the review screen

Use SQLite or a JSONL file plus a simple viewer. This is the dataset for error analysis and the first eval set. Without it, the test produces opinions rather than evidence.

## 5. Evaluation

**Before reps touch it (Day 2), build a labeled set:**
- Pull **20–30 recent calls** across the 5 reps, a mix of discovery, demo, negotiation and a few messy ones (multi-party, little deal talk).
- For each call, a rep or sales ops person writes the "correct" field values. Use the Salesforce value after the call as a starting point, but check it, because Salesforce is often stale. That's the problem we're solving.
- Run the prototype, then read the outputs **trace by trace** and write down every failure in plain words. Group them into failure types. Expected types:
  - **Hallucinated fill:** a value for something not discussed.
  - **Wrong speaker attribution:** a rep claim treated as a customer commitment.
  - **Overconfident close date:** "we'd love to be live by Q2" turned into a close date.
  - **Competitor false positive:** a mention, not an evaluation.
  - **Stale overwrite:** an existing better value replaced.
  - **Missed field:** discussed but not extracted.
  - **Vague next step:** no owner or date.
  - **Champion inflated:** a friendly contact called a champion.
- Turn the frequent or costly failure types into simple pass/fail checks:
  - Code checks: the quote exists verbatim in the transcript; the quote's speaker is external for buyer-commitment fields; the close date is a valid future date; the competitor is on the picklist.
  - Human labels for the judgment fields.
- Fix the prompt, rerun the set, and compare. Freeze this as eval set v1. From now on, every prompt change reruns it.

**Metrics:**

| Metric | Target to keep going (assumed; adjust with sales ops) |
|---|---|
| Field accuracy (matches label or acceptable variant), per field | ≥80% on next step, competitors and pain points; ≥70% on MEDDICC fields |
| False-fill rate (value given when not discussed) | ≤5% overall; **0 on close date** in the labeled set |
| Evidence-quote validity (quote exists, right speaker) | ≥98% |
| Rep acceptance rate (accept + minor edit) in the live test | ≥60% of suggested fields |
| Time to update Salesforce after a call | Clear reduction against each rep's own baseline. Time 2–3 manual updates per rep on Day 1. |
| Rep "would keep using" (simple yes/no + why) | ≥3 of 5 |

## 6. Three-day plan

**Day 0 (before the clock starts, ~1 hour):**
- File the security request for transcript → LLM. Get Gong API credentials and a Salesforce sandbox user.
- Recruit the 5 reps and book 20 minutes each on Day 3.
- Ask sales ops for the MEDDICC definitions and the competitor picklist.

**Day 1: build the pipe.**
- Gong pull script, transcript normalizer (speaker, affiliation, timestamps) and Salesforce read of the current opp fields.
- A single prompt with JSON schema output. Validators for the schema, quote-exists and speaker checks.
- A bare-bones review page: field, current value, suggested value, quote, accept/edit/reject.
- Logging on from the first run.
- Run it on 5 calls. Read every output.
- Collect the manual-update timing baselines from the reps (async: "time your next 2 updates").

**Day 2: error analysis and fixes.**
- Label 20–30 calls (2–3 hours of sales ops or rep time; split it across people).
- Run the set. Read all the traces. Build the failure taxonomy and count by type.
- Fix the top 2–3 failure types: prompt rules, examples, schema changes such as the `mentioned` vs `evaluating` split, and code checks.
- Rerun. Record before and after in a one-page table.
- Wire "Save" to the Salesforce sandbox (or a formatted copy block if the sandbox isn't ready).

**Day 3: rep test.**
- Each rep runs 3–5 of their own recent calls live, ideally the same day as the call.
- Sit in on at least 2 sessions, watch them and say nothing.
- Capture per-field actions (logged automatically), time on screen and a 5-question debrief:
  1. Which fields did you trust?
  2. Which would you never let it touch?
  3. Did anything wrong almost get through?
  4. Would you use it tomorrow?
  5. What's missing?
- Afternoon: run error analysis on the live traces. Add any new failure types to the eval set (it is now v2).
- Write a short readout with the go / iterate / stop call.

## 7. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Security approval doesn't arrive | Day 0 request. Fallback: run on redacted or internal test calls, or use the vendor's enterprise endpoint already approved for other work. |
| Bad data in Salesforce (especially close date) skews the forecast | Sandbox only. Close date needs explicit evidence and shows a side-by-side diff. Never write without a rep click. |
| Reps rubber-stamp suggestions | Check the edit rate on fields we know are wrong in the labeled set. If reps accept errors, the UI needs friction on high-risk fields. |
| Transcript quality (crosstalk, wrong speaker labels) | Normalizer flags low speaker-label confidence. Note it as a separate failure type, not a model error. |
| One call isn't the whole deal | Accept the limitation for the prototype. Pass current Salesforce values so the model updates rather than replaces. Multi-call history is a later step. |
| Small sample (5 reps, ~20 live calls) | Treat results as directional. The decision is "worth a 4-week pilot or not", not "ship". |

## 8. Decision criteria at end of Day 3

- **Go to a pilot** (more reps, production write-back with review, Gong webhook trigger) if:
  - accuracy and false-fill hit the targets above,
  - no close-date errors would have been saved without the rep catching them, and
  - at least 3 of 5 reps would keep using it.
- **Iterate one more week** if reps want it but 1–2 fields are below the bar. You could ship a narrower version: next step, competitors and pain points only, with MEDDICC as "suggestions" in a notes field.
- **Stop or rethink** if:
  - reps don't save time because review takes as long as typing, or
  - false fills on high-stakes fields can't be pushed down with prompt and check fixes.

## 9. What you'll have at the end

- A working review page connected to Gong and a Salesforce sandbox.
- Eval set v2: about 30 labeled calls, failure taxonomy, code checks and a before/after table.
- The full trace log of the rep sessions.
- A one-page readout with per-field accuracy, false-fill rates, time saved, rep verdicts and a recommendation on which fields to automate first.
