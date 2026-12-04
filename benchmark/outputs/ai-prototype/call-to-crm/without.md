# Prototype Plan: Gong Call Transcript to Salesforce Opportunity Fields

## 1. What we are testing

**Hypothesis:** If reps get a pre-filled, evidence-backed set of opportunity updates within minutes of a call, and only have to accept or edit them, they will keep Salesforce current with much less effort, and the data will be at least as accurate as what they type by hand today.

The 3-day prototype has to answer three questions:

1. **Accuracy:** Can the model pull the right values from a real transcript often enough that reps trust it? (Per-field accept rate, edit rate, wrong-value rate.)
2. **Effort:** Does review-and-accept take meaningfully less time than manual entry? (Target: under 2 minutes per call, against a self-reported baseline.)
3. **Adoption:** Will the 5 reps use it unprompted after the first couple of days?

Out of scope for the prototype: automatic writes without rep review, forecasting, deal scoring, email follow-ups, manager dashboards, and production-grade auth or hosting.

## 2. Assumptions (stated because I can't ask)

| # | Assumption | If wrong |
|---|---|---|
| A1 | We can get a Gong API key (Access Key + Secret) from a Gong admin on Day 1. | Fall back to reps exporting or pasting transcripts. The prototype still works; it just adds friction. |
| A2 | We have a Salesforce **sandbox** or a dev org with the same opportunity fields, plus a connected app or integration user for API writes. Production writes only happen after Day 3 sign-off. | Run in "suggest only" mode: show values and let reps copy them in by hand. |
| A3 | Infosec allows sending call transcripts to an approved LLM provider (Anthropic API directly or through the company's cloud, such as Bedrock), with no training on the data and an existing DPA. | **Blocker.** Settle this before Day 1, not during it. |
| A4 | MEDDICC lives in custom Opportunity fields: mostly long text, some lookups (Economic Buyer and Champion as Contact lookups, or text). | The field map on Day 1 handles the variations. |
| A5 | Each Gong call is already linked to a Salesforce Opportunity (Gong's CRM association). | Add an opportunity picker to the UI. |
| A6 | The 5 reps run new-business deals with multiple calls per opportunity, so MEDDICC builds up over time instead of being filled from a single call. | This drives the "propose changes against current values" design below. |
| A7 | I (the PM) build with Claude Code, with roughly an hour from a Sales Ops or Salesforce admin on Day 1 and 5 reps available for a 20-minute kickoff. | Without the admin, the field mapping is the step that slips. |

## 3. Scope: fields and extraction rules

The output is a **proposed change** for each field, not a fresh value. The model sees the opportunity's current Salesforce values and the new transcript. For each field it returns one of `no_change`, `update`, or `append`, plus the proposed value, a confidence level, and **verbatim supporting quotes with timestamps**.

| Field | SF type (assumed) | Extraction rule | Notes / risk |
|---|---|---|---|
| Next Step | Text (255) | The concrete next action agreed on the call, with owner and date if stated. | High value, usually explicit. Watch the 255-char limit. |
| Next Step Date (if the field exists) | Date | Only if a date or relative date was stated. | Resolve relative dates against the **call date**, not today. |
| Close Date | Date | Propose a change **only** if the buyer states or implies a timeline ("need this live by Q3", "budget approval end of March"). Never infer from deal stage. | Highest risk field, because it drives the forecast. Always shown with the quote. Never pre-checked for accept. |
| Competitors | Multi-select picklist or text | Vendors the buyer names as being evaluated or currently used. | Map to existing picklist values. Show unknown names as "new value, admin needed". Separate "evaluating" from "incumbent". |
| Pain Points / Identify Pain | Long text | Business problems in the buyer's words, with impact where stated. | Append; don't overwrite earlier calls. |
| Metrics | Long text | Quantified impact or success measures the buyer stated (numbers, KPIs). | Never invent numbers. A quote is required. |
| Economic Buyer | Contact lookup / text | The person named as holding budget authority. | Propose a name and role. Match to existing Contacts. If no match, suggest "create contact" but don't create it automatically. |
| Decision Criteria | Long text | Stated technical, business, or commercial requirements. | Append. |
| Decision Process | Long text | Steps, approvers, and timeline for the decision. | Often spread across several calls. Append. |
| Paper Process (if MEDDPICC) | Long text | Legal, procurement, and security review steps. | Include only if the org uses MEDDPICC. |
| Champion | Contact lookup / text | The person actively selling internally for us. | **Judgment field.** Mark low confidence by default. The model suggests and the rep decides. |
| Competition (MEDDICC "C") | Long text | Competitive context: who, and where we stand. | Shares a source with Competitors. Keep the two consistent. |

**Hard rules in the prompt and in code validation:**
- Every non-`no_change` proposal must include at least one quote. Code checks that each quote appears in the transcript (fuzzy match ≥ 0.9). Proposals with unverifiable quotes are dropped and logged.
- Speaker attribution matters. Only buyer-side statements count for Metrics, Pain, Economic Buyer, and Decision Criteria. Our rep saying "so it sounds like budget is $200K?" is not evidence unless the buyer confirms it.
- `no_change` is the default. A false update costs more than a missed one, because it erodes trust.
- Output is strict JSON validated against a schema. Picklist and date fields are validated in code before the UI shows them.

## 4. User experience (the smallest thing reps will actually use)

**Flow:**
1. A call ends. The rep opens the prototype web app (local or internal URL), which lists **their calls from the last 7 days** pulled from Gong.
2. The rep clicks a call. Within about 30 seconds they see a **change review screen**:
   - One row per field: current SF value | proposed value | confidence | "show evidence" (the quotes, with a link to the Gong timestamp).
   - Each row has **Accept / Edit / Reject**. High-confidence rows can be pre-selected, except Close Date and Champion.
3. The rep clicks **Write to Salesforce**. Only accepted or edited fields are written. A Salesforce Note or Task is also logged ("Updated via call-to-CRM prototype from Gong call X") for auditability.
4. Optional, if time allows on Day 3: a Slack DM to the rep with a link when a new call is processed.

**Why a review screen rather than auto-write:** with 5 reps and real pipeline data, silently changing close dates would damage trust in the tool and in the forecast. The accept/edit/reject actions also give us labeled evaluation data for free.

**Tech (fast to build with Claude Code):**
- Python + Streamlit (or a small Next.js app if the team prefers). Single repo.
- Gong API: list calls by user and date, fetch transcript (speaker-labeled), fetch call metadata (parties, CRM associations).
- Salesforce: `simple-salesforce` (Python) via the integration user. Read the opportunity, write fields, create a Note or Task.
- LLM: Claude through the approved route. One call per transcript with the full transcript (most sales calls fit comfortably in context) and current field values. Structured JSON output.
- Storage: SQLite for proposals, rep decisions, and edit diffs (the evaluation log).
- Auth: for 5 users, a simple shared login or SSO proxy if it's easy. Each rep is mapped to their Gong user ID and SF user ID in config. Reps can only see their own calls.

## 5. Evaluation plan

**Before reps touch it (Day 2):**
- Build a **golden set of 15–20 past calls** from the 5 reps' deals, chosen to vary: discovery, demo, pricing or negotiation, a call with a competitor mentioned, a call with nothing new.
- Ground truth: the PM labels them, and ideally one rep or the sales manager checks 5 of them. Label per field: correct value or `no_change`.
- Metrics per field:
  - **Precision of updates:** of the proposed changes, the share that are correct. Target ≥ 85% overall and ≥ 90% for Next Step and Competitors.
  - **False update rate on `no_change` fields:** target ≤ 5%.
  - **Recall:** of the true updates, the share proposed. Target ≥ 70%. A missed field is less costly than a wrong one.
  - **Quote verification pass rate:** target ~100%. Failures point to a prompt bug.
- Iterate the prompt against this set 2–3 times. Keep a script so every prompt change re-runs the whole set.

**During the pilot (Day 3 onward):**
- Log every proposal and decision. Accept / edit / reject rate per field is the primary in-use signal.
- Time from opening the call to writing to Salesforce (instrumented).
- A 3-question survey after 1 week: "Did it save time?", "Did you trust it?", "Would you be upset if we took it away?"
- Data-quality check: compare MEDDICC field completeness on the 5 reps' opportunities before and after.

**Decision criteria after a 1–2 week pilot:**
- **Continue to build:** overall accept-or-light-edit rate ≥ 70%, reps use it on ≥ 60% of eligible calls without reminders, and no incident of a wrong close date being written.
- **Rework:** accuracy is good but usage is low. That points to a UX or workflow-placement problem, for example the tool may need to live inside Salesforce or Slack instead of a separate app.
- **Stop:** precision stays below 70% after prompt iteration, or reps reject most proposals as "not how I'd describe it". In the second case, the problem may be that MEDDICC needs rep judgment that transcripts don't capture.

## 6. Three-day plan

### Day 1: Plumbing and field map
- **Morning (blockers first)**
  - Confirm infosec approval for the LLM route (A3), the Gong API key (A1), and Salesforce sandbox and integration-user access (A2).
  - Meet the Salesforce admin for an hour to export the Opportunity field list (API names, types, picklist values) and agree the **field map** (`config/fields.yaml`: field, SF API name, type, update mode overwrite/append, allowed values).
  - Run the 20-minute rep kickoff: confirm which fields they hate updating most, and collect their Gong and SF user IDs.
- **Afternoon**
  - Gong client: list calls for a user, fetch the transcript with speakers, fetch the associated opportunity ID.
  - SF client: read the opportunity by ID, write fields in the sandbox, create a Note.
  - First end-to-end run: transcript → prompt → JSON → printed diff, on 3 real calls.
- **End-of-day check:** one real call produces a schema-valid proposal with verified quotes.

### Day 2: Extraction quality and evaluation
- Pull and label the 15–20 call golden set.
- Write the evaluation script (precision, recall, false update rate, quote verification per field).
- Prompt iteration: speaker rules, relative-date resolution, `no_change` bias, competitor normalization to picklist values, append formatting (dated bullet per call, e.g. `[2026-12-03] ...`).
- Code validation layer: schema, picklist values, date sanity (close date not in the past and not more than 24 months out without a flag), quote matching.
- **End-of-day check:** evaluation numbers at or near target on the golden set. If Close Date or Champion are clearly unreliable, **demote them to "suggestion only, never pre-selected"** instead of spending Day 3 on them.

### Day 3: Review UI, write-back, pilot launch
- Streamlit review screen: call list, diff table, evidence expanders, accept/edit/reject, write button.
- Write path: sandbox first, then production for the 5 reps' opportunities only, after the Sales Ops admin signs off. Field-level audit Note on every write.
- Logging to SQLite. A simple admin view of the per-field acceptance table.
- Dry run with one rep on a live call from that day. Fix what breaks.
- Onboard the other 4 reps (15 minutes each, or a single 30-minute session). Share a one-page "how it works and what to watch out for" note.
- **End-of-day check:** all 5 reps have run it on at least one real call.

**If Day 1 slips** (usually access): cut Slack notifications and the production write. Run the pilot in sandbox or "copy values" mode. The accuracy and trust questions can still be answered.

## 7. Risks and mitigations

| Risk | Likelihood | Mitigation |
|---|---|---|
| Infosec or legal blocks sending transcripts to an LLM | Medium | Raise it before Day 1. Use the company-approved provider route. Make no copies outside approved storage. Delete local transcripts after the pilot. |
| Wrong close date pollutes the forecast | Medium | Never pre-selected. Quote required. Show current vs proposed. Audit Note. Option to exclude the field entirely. |
| Hallucinated MEDDICC content (invented metrics or champion) | Medium | Quote-verification gate, buyer-speaker-only rule, `no_change` default, low default confidence on judgment fields. |
| Gong speaker labels are wrong (unknown speakers, merged speakers) | Medium | Use Gong's party affiliation (internal or external). If unknown, lower confidence and show the quote so the rep can judge. |
| Call not linked to an opportunity, or linked to the wrong one | Medium | Show the linked opportunity name prominently. Opportunity picker fallback. |
| Append fields grow into walls of text | High over time | Dated bullets. Model proposes only *new* information beyond current values. Later version: summarize or condense. |
| Reps don't open a separate app | Medium | Slack DM nudge (Day 3 stretch). If usage is the problem, the next step is a Salesforce Lightning component or Slack-native flow. |
| Reps feel "watched" (the tool reads calls and writes to CRM) | Low to medium | Position it as the rep's assistant. Nothing is written without them. Managers get no rep-level usage leaderboard in the pilot. |
| Different MEDDICC definitions across reps or managers | Medium | Put the org's own MEDDICC definitions (from sales enablement) into the prompt. Validate with the sales manager on Day 1 or 2. |

## 8. What I'd show at the end of the pilot

- Per-field table: proposals, accept %, edit %, reject %, plus examples of good and bad extractions.
- Time per update: tool vs rep-reported baseline.
- MEDDICC completeness before and after on the pilot reps' opportunities.
- Rep quotes from the survey.
- Recommendation (build, rework, or stop), with the main open questions for a production version: where it lives (Salesforce, Slack, Gong), automatic triggering after calls, multi-call summarization, admin-managed field config, and cost per call at full team scale.
