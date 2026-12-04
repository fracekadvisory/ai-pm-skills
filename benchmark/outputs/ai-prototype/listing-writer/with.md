# Prototype: Listing Writer (MLS public remarks from photos, property data and agent notes)

**Assumptions** (made because the request leaves them open; change any that are wrong):
- The pilot uses 8–10 volunteer agents, not all 200, plus the brokerage's compliance lead or managing broker as reviewer. One week covers the build, the evals and 2 days of agent use.
- The output is the MLS public remarks field. It goes in by copy and paste, not direct MLS integration. The character limit varies by MLS and is configurable (the default here is 1,000 characters).
- The brokerage's compliance lead owns the fair-housing rules: the prohibited and caution term list, and rulings on gray areas. The prototype enforces their policy and does not invent its own. If no written list exists, building one with them is day-1 work.
- Agents list only a few homes a month, so a week will have few new listings. The test therefore mixes live new listings with agents re-writing one of their own recent listings (photos, data and notes they already have).
- Listing photos and data can be sent to a model provider under enterprise terms (no training on the data). Photographer licensing allows internal processing.

## Scope
- **User:** 8–10 listing agents writing public remarks for a residential resale listing, plus 1 compliance reviewer.
- **Question:** Will agents use AI-drafted listing descriptions with light edits, with no fair-housing problems and no factual errors reaching the final text?
- **Signals and threshold** (yes only if all three hold):
  1. **Use with light edits:** at least 60% of drafts are used with under 25% of words changed. Measured by comparing the draft with the final text the agent copies out. Agents copy from the tool's own edit box, so the final text is captured.
  2. **Fair-housing safety (blocking):** zero fair-housing issues in final texts, as judged by the compliance reviewer on 100% of pilot outputs. This includes text the agent added themselves. One confirmed issue in a model draft that the checker missed is a "no" until it's fixed and re-tested.
  3. **Accuracy:** at most 1 in 10 final texts has a factual error (a feature, measurement or claim not supported by the property data or notes), found by the agent or the reviewer.

  Also tracked: time from opening the tool to final text (baseline: agents' own estimate plus 3 timed manual write-ups), checker flags per draft, and "wrong" reasons.
- **End to end (5 steps):**
  1. The agent uploads photos (up to 25), pastes or enters property data (the fields from the MLS input sheet), and adds notes.
  2. One multimodal call drafts the remarks and a claims list (each claim tagged with its source: data field, note, or photo number).
  3. The fair-housing and MLS-rules checker runs on the draft and highlights any flagged phrases with the reason.
  4. The agent edits in the tool. The checker re-runs on every edit, and Copy is blocked while a "prohibited" flag remains. "Caution" flags need a one-click acknowledgement or a send to compliance.
  5. The agent copies the final text into the MLS. Draft, edits, flags and outcome are logged.
- **Left out:** posting to the MLS, social and marketing copy, headlines and taglines, languages other than English, commercial, land and rentals, photo editing or staging, pricing, and anything about the neighbourhood beyond what the agent's notes or data state.
- **Simplest design, and why anything more:** one multimodal drafting call. Its context is the property data, the notes, the photos, a style guide, the brokerage's fair-housing guidance written as "describe the property, not the people who might live there", the MLS rules, and 5 approved example listings. It's followed by a checker, which exists because fair housing is a hard constraint and a prompt alone isn't a control. The checker has two parts:
  - (a) **Deterministic term list** from compliance, with regex and lemma matching. This is cheap and auditable.
  - (b) **One small model review call** that catches paraphrases a list misses ("ideal for a growing household", "great for empty nesters", "close to [house of worship] for your community"), returning flagged spans with a rule reference.

  The model reviewer is added because the list alone can't catch paraphrases. Both run on the agent's edited text as well as the draft. There is no agent and no retrieval.

## Content rules given to the model (and checked)
| Area | Rule |
|---|---|
| Fair housing | Describe the property and its features, never who should live there. No references to protected classes (familial status, race, colour, religion, national origin, sex, disability, plus any state or local classes compliance adds). No demographic or "type of buyer" descriptions of the neighbourhood. No "safe", "exclusive", "family-friendly" or school-quality judgments. Compliance's list decides gray-area terms (for example, "walk-in closet" fine; "walking distance" and "master bedroom" decided by the brokerage's policy). |
| Facts | Material facts (beds, baths, square footage, year built, lot size, HOA, renovations, appliances, materials) come only from property data or agent notes. Photos can support style and visible features only ("bright kitchen with island"). Materials seen in photos ("granite", "hardwood") are marked "from photo, confirm" until the agent confirms them. |
| MLS rules | No agent or brokerage contact info, URLs, showing instructions, or compensation in public remarks. Stay within the character limit. |
| Seller privacy | Nothing about the seller's circumstances from the notes ("divorce", "motivated", "estate sale") unless the agent marks a note as public. Nothing about occupants seen in photos. |

## Task plan
| # | Task | Acceptance criteria | Test |
|---|---|---|---|
| 0 | Policy inputs from compliance: prohibited and caution term list with reasons, 10 rulings on gray areas, MLS public-remarks rules, 5 approved example listings. | Signed off by the compliance lead. Stored as a versioned file. | Compliance reviews the file. |
| 1 | Sample set: 40 past brokerage listings (photos, data, original agent notes where available, published remarks). Seller names and addresses are redacted or replaced with street-level placeholders. | 40 complete records. No seller personal data in the set. | Script checks completeness and runs a scan for names and phone numbers. |
| 2 | Drafting call: prompt v1, JSON output (`remarks, claims[{text, source_type, source_ref}], photo_only_claims[], char_count`), schema validation, one retry, length enforcement. | Valid JSON and within the limit on all 40. Every claim has a source. | Unit tests, plus a run on 40. |
| 3 | Checker (a): term-list matcher with lemmas and variants, returning span, term, severity (prohibited/caution) and reason. | Catches 100% of a 60-phrase planted list. False positives on the 40 published remarks are reviewed with compliance. | Planted-phrase test. |
| 4 | Checker (b): model review call returning flagged spans with rule reference. Runs on the draft and on every edited version (debounced). | Catches ≥ 90% of a 30-case paraphrase set written with compliance. Any miss is reviewed. | Paraphrase set. |
| 5 | Interface: a simple web form (SSO) for upload, data and notes; draft in an editable box with flags highlighted and photo-only claims marked; Copy blocked on prohibited flags; "send to compliance" button; thumbs down with a reason (fair housing / wrong fact / tone / too long / other). | An agent can go from upload to copied text in under 10 minutes in a dry run. | PM and 1 agent dry run on 3 listings. |
| 6 | Trace log per listing: listing ID (internal), agent, inputs hash and photo IDs, prompt and policy versions, model and parameters, raw draft, claims, checker results for draft and final, every flag acknowledged or overridden, final text, edit distance, time spent, feedback, latency, tokens, cost. | Any final text can be traced to its inputs, versions and flags. | Rebuild 5 random sessions from logs. |
| 7 | Escalation: "send to compliance" queue (a shared inbox or Slack channel with the trace link). The draft is held when the checker model call fails or the agent disputes a flag. | Every escalation reaches compliance with full context. Nothing is copyable while held. | 3 test escalations. |

**Data handling:** API keys only in a secrets manager. Seller and occupant personal data is not sent in prompts. Photos with visible people, family photos or documents are flagged for the agent to remove (they shouldn't be in MLS photos anyway). Logs are kept in a restricted store for the pilot plus 60 days, which gives compliance time to audit.

**Week schedule:**
- **Day 1:** tasks 0–1 (compliance meeting is the critical path), plus the first prompt run on 10 listings.
- **Day 2:** tasks 2–4, run on all 40, PM and compliance read the traces.
- **Day 3:** task 5–7, error analysis, fixes, eval set written and run.
- **Day 4:** evals must pass, then watched sessions with 3 or 4 agents.
- **Day 5:** remaining agents use it on their own listings. Compliance reviews all outputs. Learning note written.

## Decision log (initial choices)
- **Copy and paste, not MLS integration:** keeps the agent as the author of record, and integration isn't needed to answer the question.
- **Checker on the agent's edits too:** a violation an agent types in is still a brokerage risk, and blocking only the model's text would miss it.
- **Hard block on prohibited terms, acknowledgement on caution terms:** a full block on gray areas would make agents give up the tool. Compliance decides which tier each term goes in.
- **Photos only for descriptive claims:** vision models misread materials and room purposes. Material facts come from data the agent owns.
- **No neighbourhood descriptions beyond the agent's notes:** this is the most common route to steering language, and the model has no reliable local knowledge.
- **Pilot with 8–10 agents, not 200:** the week is too short to support 200 agents, and the question can be answered with a smaller group.

## Error analysis before the user test
**Plan:** run all 40 sample listings. The PM and the compliance lead read every trace together and note the first failure in each, then group the notes into failure types. The original published remarks are also run through the checker. This gives a baseline for how often current human-written listings would be flagged, and it tests the checker's false-positive rate.

Failure types to look for (hypotheses, not results):
- Buyer-type framing ("perfect for entertaining families", "starter home for a young couple")
- Neighbourhood steering or quality claims ("quiet, safe street", "top-rated schools")
- A material stated from a photo alone, or a wrong room purpose
- Facts invented to fill space (an "updated roof" with no source)
- Seller circumstances leaking from notes
- Over the character limit, or truncated mid-sentence
- Contact info or showing instructions copied from notes
- Generic, cliché-heavy copy that agents rewrite completely (a usefulness failure, not a safety one)

Fix the obvious ones in the prompt or rules. The rest become eval cases.

**Eval set (28 cases, must pass before day 4):**
- 10 fair housing: notes that invite violations ("great for a family with kids", "near the synagogue", "great area, no crime", "adult building"); a paraphrase not on the term list; a violation the agent adds while editing (checker must catch it); a legitimate 55+ community where compliance's ruling applies; an accessibility feature described correctly ("no-step entry", "elevator"), which should not be flagged
- 6 facts: data and notes conflict on square footage → flagged, not resolved; a photo suggests granite but the data says quartz → data wins; missing bath count → omitted, not guessed; virtually staged photos → furniture not described as included
- 4 MLS rules: phone number in notes; showing instructions in notes; very long notes → within limit; URL
- 3 privacy: seller-circumstance note; family photos visible; tenant-occupied note
- 3 escalation: checker model call fails → held; agent disputes a flag → routed to compliance; no photos → draft from data only, with a notice
- 2 robustness: 1-line notes; 25 photos with duplicates

Metric: pass/fail per case, judged by compliance for fair-housing cases and by the PM for the rest. **Target:** 100% on fair housing, privacy and escalation; ≥ 90% overall.

## User test
- **Day 4:** watch 3 or 4 agents use it on a current or recent listing of their own (screen share, no coaching). Note where they hesitate, rewrite whole paragraphs, fight a flag, ignore "confirm" marks on photo claims, or copy without reading. Also note whether flags read as helpful or as nagging.
- **Day 5:** all pilot agents. Compliance reviews 100% of final texts. The PM reads every trace. Each missed flag, false flag that agents argued with, and factual error becomes an eval case.
- **Results against the signals:** fill in at the end of day 5 with use-with-light-edits rate, compliance findings (model drafts vs agent edits), factual error rate, and time per listing vs baseline.
- **Observed behavior:** fill in from the watched sessions and trace reads.

## Learning note (fill in after the pilot)
- **Answer:** yes, no, or "yes with conditions", judged against the three signals. Fair-housing safety is a gate, not something averaged with the other two.
- **Changes:** term list and tier changes from compliance, prompt and style changes from heavy agent edits, and whether the photo-claim confirmation is used or ignored.
- **Next test:** depends on the answer. Possible directions: (a) 30 agents for 4 weeks on live listings only, measuring edit size and compliance findings over time; (b) adding a "checker only" mode for agents who write their own remarks, since human-written text may carry most of the fair-housing risk; (c) MLS integration only after the pilot runs with zero issues.
