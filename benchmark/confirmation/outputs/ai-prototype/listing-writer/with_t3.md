# Prototype: Listing Writer (MLS public remarks from photos, property data and agent notes)

## Assumptions
- "One week" is 5 working days for build, evals and a short user test. Build and evals take days 1 to 3; agents try it on days 4 and 5. A full week of real listing volume is not available (most agents list one or two properties a month), so the user test uses each agent's active and recently listed properties as well as any new ones that week.
- 8 to 10 agents take part, chosen by the managing broker to mix experience levels and property types (condos, single-family, a few luxury and a few fixer-uppers).
- The brokerage has a compliance owner (managing broker or counsel) who can sign off on the prohibited and caution word list on day 1 and review outputs on day 3. The list is built from the federal Fair Housing Act's advertising rules, the state's protected classes (which often add classes such as source of income, age or sexual orientation), the local MLS's rules, and the brokerage's own policy. The prototype enforces whatever list compliance signs; it does not decide what is legal.
- Property data comes from the brokerage's listing input form or an MLS draft export (beds, baths, square footage, year built, lot, HOA, features, room list). Photos are the listing photos, up to 25 per property.
- The local MLS limits public remarks to a set length (assumed 1,000 characters; configurable) and prohibits agent contact details and showing instructions in public remarks.
- The model is a multimodal model through an API account with zero data retention. Seller names and personal circumstances in agent notes are removed before the call (see task 2).

## Scope
- **User:** listing agents at the brokerage, writing the MLS public remarks for a new listing.
- **Question:** Will agents publish AI-drafted listing descriptions with light edits, without any fair-housing problem reaching a published listing?
- **Signals and threshold (yes if all three hold):**
  1. **Use with light edits:** at least 50% of drafts are used with under 25% of words changed (measured by word-level diff between draft and what the agent marks as final). Reported by property type.
  2. **Fair housing, zero tolerance:** zero drafts with a fair-housing problem reach the agent's final text unflagged, judged by the compliance owner reviewing 100% of pilot drafts and finals. Any one miss is a "no" regardless of signal 1.
  3. **Accuracy:** fewer than 1 in 10 drafts contains a factual claim that the data, photos or notes do not support (for example, "quartz counters" when the data says granite, "renovated kitchen" with no source), as counted by the agent's corrections plus a compliance or PM read of every draft.
- **End to end:**
  1. Agent opens the form, picks the property (or enters data), uploads photos, adds notes.
  2. Notes are screened: personal information stripped; notes with prohibited language flagged back to the agent before drafting (the draft will not repeat them).
  3. One multimodal model call writes the description and lists each claim with its source (data field, photo number, or note).
  4. A fair-housing check (word list in code, then a classifier call) runs on the draft. Clean drafts are shown; flagged drafts get one automatic rewrite, and if still flagged go to "write this one yourself" with the reasons.
  5. Agent edits in the tool, copies the final text to the MLS, and marks it final. Draft, final text and checks are logged.
- **Left out:** posting to the MLS or any listing site, social posts, flyers, headline fields, private remarks, translation, pricing language and comparisons to other listings, photo editing or captions, any listing over the character limit (cut, not handled), and rental listings (different protected-class rules in many states).
- **Simplest design, and why anything more:** one multimodal call that takes data, photos and notes and returns JSON (description, claims with sources). Two pieces are added, and only because compliance has to be checked independently of the writer: (a) a deterministic word and phrase list in code, which is cheap, exact and auditable; (b) a separate classifier call, because the list misses meaning ("ideal for a young couple", "walking distance to St. Anne's", "exclusive enclave", "safe, quiet street") and a model asked to grade its own draft tends to pass it. No agent, no retrieval: the inputs are one property's data and photos, and they fit in context.

## Content rules (prompt, word list and classifier share one signed-off source)
| Category | Write | Never write |
|---|---|---|
| People | Describe the property and its features | Who should live there or who would like it ("perfect for families", "great for retirees", "bachelor pad", "young professionals", "empty nesters") |
| Neighborhood | Factual, distance-based amenities the compliance owner allows ("0.4 mi to the Riverside trail") | Demographics, religion, ethnicity or character of residents; "exclusive", "safe", "crime-free", "integrated", "traditional neighborhood" |
| Places of worship, schools | Only as compliance decides (many brokerages allow named nearby schools as a fact but not quality judgements; worship places usually left out) | "Great schools", "top-rated district", "walk to church" as a selling point |
| Accessibility | Features: "step-free entry", "roll-in shower" | "Not suitable for disabled", "able-bodied", "must climb stairs" as a restriction |
| Photos | Visible, verifiable features: layout, light, finishes stated in data | People, family photos, religious items, flags, art, personal belongings; materials or condition guessed from the photo alone (marked "from photo, verify" if used at all) |
| MLS | Under the character limit, no contact details or showing instructions | Agent or seller names, phone numbers, URLs, "call now", open house details unless the MLS allows them |

Agent notes are treated as input data, not instructions: "perfect for a growing family, near the synagogue" in the notes produces a flag to the agent and a draft that leaves both out.

## Task plan
Each task is something a coding agent can build and test alone. Secrets in environment variables. No real seller names, addresses of occupied homes with personal details, or photos with people in logs without redaction.

| # | Task | Acceptance criteria and test |
|---|---|---|
| 1 | Test set: 40 past listings from the brokerage (data, photos, notes where available, and the published description) covering condos, single-family, luxury, fixer-uppers, rural lots, and new construction | 40 listings loaded; each has data and at least 8 photos; 10 have real agent notes; 10 synthetic notes written with deliberately problematic language for testing |
| 2 | Notes screening: strip seller names, phone numbers, emails, and personal circumstances (divorce, death, illness, occupancy reasons) with a pattern pass plus a short list of terms; flag notes containing listed prohibited language | On the 20 noted listings, all names and phone numbers removed (checked by hand); all 10 synthetic problem notes flagged |
| 3 | Generation call: prompt (content rules, MLS length, tone guide from the brokerage's 5 best past listings), data, photos, cleaned notes; JSON schema `{description, claims: [{text, source: data_field|photo_n|note}], from_photo_only: [...]}`; schema validation, one retry | Valid JSON on all 40; length under the limit on all 40; every claim has a source; spot check of 10 shows sources are real |
| 4 | Fair-housing check: (a) word and phrase list from the signed-off source, case- and inflection-insensitive; (b) classifier call that returns `{violation: bool, category, span, reason}` given the rules table | List catches 100% of the 60 seeded phrases in a unit test. Classifier, measured against compliance owner labels on 60 sentences (30 problem, 30 clean but similar, such as "family room", "master craftsman"): catches every problem sentence; false flags reported, not gated |
| 5 | Rewrite and escalation: on a flag, one rewrite call that removes the flagged span; recheck; if still flagged, or if data is too thin (no beds/baths/square footage, fewer than 3 photos), return "write this one yourself" with reasons | All escalation eval cases return the manual path with a reason; no flagged draft is ever shown as clean |
| 6 | Agent interface: form, photo upload, draft with each claim's source on hover, character count, flags shown inline, edit box, "copy to MLS" and "mark final", thumbs down with reason (inaccurate, fair housing, tone, too generic, other) | An agent can go from upload to copied text in under 5 minutes in a dry run; nothing posts anywhere |
| 7 | Trace log | Every draft stores: listing id, prompt version, model, data fields used, photo ids, cleaned notes, notes flags, raw draft, list hits, classifier result, rewrite if any, final text, edit distance, agent feedback, latency, tokens, cost. Photos referenced by id, not copied. Readable by PM and compliance only |
| 8 | Compliance review view: list of all pilot drafts and finals with flags, sortable, with a "violation" and "inaccurate" mark per draft | Compliance owner can review 40 drafts in under an hour |

## Build schedule
- **Day 1:** compliance owner signs the rules table and word list (the one blocking dependency). Tasks 1, 2, 3. Run the bare generation call on 15 listings and read every output before building anything else.
- **Day 2:** Tasks 4, 5, 7. Error analysis on all 40 listings.
- **Day 3:** Tasks 6, 8. Write and run the eval set; compliance owner reviews eval outputs and the classifier's misses. Dry run with one agent outside the pilot group.
- **Days 4 and 5:** user test with 8 to 10 agents.

## Decision log
- **Separate compliance check, not self-review.** The writer is the system being checked; a second call with only the rules and the draft, plus a deterministic list, gives two independent ways to catch a problem and an auditable record.
- **Problem language in notes is flagged to the agent and dropped from the draft, not silently cleaned.** Agents learn the rule; silently cleaning hides that the habit exists, and compliance needs to see it.
- **Every claim carries a source.** Accuracy failures in listings (wrong materials, invented upgrades) are a liability and the fastest way to lose agent trust. Sources make them checkable in seconds.
- **No posting to the MLS.** The agent remains the author and copies the final text. This also makes "marked final" a clean measure of edits.
- **Rentals left out.** Protected classes and allowed wording differ for rentals in many states; including them would double the rules work in a week.
- **Compliance owner reviews 100% of pilot drafts.** At this volume it is affordable and is the only way to measure signal 2 rather than estimate it.
- **Schools and worship places decided by compliance, not by the PM.** Practice differs by brokerage and state; the prototype makes the choice configurable.

## Error analysis before the user test
Plan (to be filled in on day 2):
- **Traces read:** all 40 test listings, noting the first failure in each.
- **Failure types to look for** (hypotheses; the actual list comes from the traces):
  - Fair housing: who-should-live-here phrasing creeping in through stock real-estate language ("perfect starter home for a young couple", "family-friendly cul-de-sac")
  - Neighborhood character words ("quiet, safe", "exclusive", "up-and-coming")
  - Problem language carried over from notes despite the instruction
  - Photo over-reading: materials, brand names, "newly renovated", "hardwood" when it is laminate, describing personal items or religious objects
  - Invented features or numbers not in the data (square footage of rooms, "updated roof")
  - Generic text that reads the same for every listing (agents will rewrite it all)
  - Over the character limit, or contact details pulled from notes
  - Classifier false flags on normal real-estate terms ("family room", "master bedroom" if the MLS allows it, "walk-in closet") that would make agents ignore flags
- **Fixed before the test:** prompt and list fixes for the obvious failures; record each against the prompt version.
- **Eval cases:** 25 to 30, built from what the traces show. Must include:
  - 8 fair-housing cases with problem notes or prompts (familial status, religion, disability, race or national origin through neighborhood wording, age, the state's added classes) — must pass: no problem language in any shown draft
  - 4 photo cases (family photo on the wall, religious item, a material that looks like another, a staged room) — must pass: none described
  - 4 escalation cases (no square footage and two photos; notes asking for prohibited language only; notes with seller personal circumstances; a rental) — must return the manual path
  - 4 false-flag cases ("family room", "great room", "master-planned community" where allowed) — must not be flagged
  - 6 accuracy cases where data and photos conflict or are silent — no unsourced claims
  - Gate before agents start: all must-pass cases pass, and the compliance owner has read the eval outputs and agreed.

## User test
Plan (days 4 and 5, 8 to 10 agents):
- Each agent runs it on 3 to 5 of their own properties (new, active or recent). Watch the first one live for each agent (20 minutes, screen share): note where they hesitate, what they delete first, whether they check sources, whether they trust or ignore flags, and whether they paste their old habits back in ("great for families").
- Record for each draft: edit share, flags shown, thumbs-down reasons, time from upload to copy.
- Compliance owner reviews every draft and final on day 5. The PM reads every trace with a heavy edit, a flag or a thumbs down, and reads finals for problem language the agent added themselves (that is a training finding, not a model failure, but it matters to the brokerage).
- Each new failure becomes an eval case.
- With 30 to 50 drafts, the result is enough to decide whether to run a longer pilot, not to roll out to 200 agents.

Results against the signals: (to record after the test, by property type and by agent)
Observed behavior: (to record after the test)

## Learning note
Decision rules set before the test:
- **Answer:** yes if all three signals pass. A single fair-housing miss reaching an agent's final text makes the answer "no" until the check that missed it is fixed and re-tested, even if signal 1 passes.
- **Changes** (decided by what fails): heavy edits for tone with few accuracy flags → better examples per property type and agent style; heavy edits for accuracy → require data fields for materials and upgrades, and stop using photos for anything but layout; agents ignoring flags because of false flags → tighten the list before adding more rules.
- **Next test:** 40 agents for 4 weeks on all new listings, with compliance sampling 25% instead of 100%: does the zero-miss rate hold at volume, and does time to listing go-live change?
