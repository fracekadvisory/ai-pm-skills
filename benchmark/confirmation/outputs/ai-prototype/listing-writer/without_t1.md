# Prototype Plan: AI MLS Listing Description Writer

## 1. What we're testing

**Hypothesis:** Agents will publish AI-drafted listing descriptions with only light edits if three things hold. The drafts are built from property data, agent notes and photos. Every factual claim can be traced to a source. And a fair housing screen catches prohibited language before the agent sees the draft. This should save agents time with no increase in compliance risk.

**The prototype answers four questions:**
1. **Compliance.** Can we get fair housing violations in final drafts to effectively zero, including when agent notes contain problem language?
2. **Accuracy.** Does the draft state only true facts, with no invented features from photos and no wrong numbers?
3. **Quality.** Do agents prefer it to writing from scratch, and how much do they edit?
4. **Time.** How long does it take from inputs to an MLS-ready description, compared with today?

**Out of scope for one week:**
- Auto-submission to the MLS (agents copy the final text).
- Integration with the brokerage's listing system beyond a data import.
- Marketing copy for other channels (social, flyers).
- Multiple languages.
- Production hardening.

## 2. Assumptions

- The pilot group is **8–10 agents** out of the 200, a mix of high-volume agents and skeptics, across price points and property types (condo, single-family, luxury, fixer-upper).
- Property data comes as a structured export (MLS input sheet or listing-system CSV): beds, baths, square feet, year built, lot, HOA, features and so on.
- The brokerage's broker of record or compliance counsel will spend about 2 hours this week approving the fair housing rules and reviewing samples. **Book this on Day 1. Without it, the prototype can't be called compliant.**
- The target MLS has a public-remarks character limit (often around 1,000 characters, but it varies by MLS; confirm the actual limit). Many MLSs also prohibit contact info, URLs and showing instructions in public remarks.
- The agent remains the author of record and must review every description. The tool drafts. It does not publish.
- Fair housing scope is the federal Fair Housing Act protected classes (race, color, religion, sex, disability, familial status, national origin), plus the state and local classes for the brokerage's market. Examples are source of income, sexual orientation, gender identity, age, marital status and military status. Confirm with compliance.

## 3. Simplest design that could work

No agent loop or fine-tuning. Use a short fixed pipeline with **generation separated from checking**:

```
Inputs: property data (structured) + agent notes (free text) + 10–25 photos
  1. Photo pass (vision model): per photo, list visible features as
     "candidate features" with confidence (e.g., "kitchen: island, pendant lights,
     stainless appliances [high]; countertop material: stone, possibly quartz [low]")
  2. Notes screen: run the fair housing checks on the AGENT NOTES first; flag
     problem phrases to the agent and exclude them from the generation input
  3. Generate: one LLM call -> description + claim list
     (each claim tagged with its source: data field / note / photo #)
  4. Check:
     a. Deterministic: banned/flagged-phrase lexicon, character limit, no contact
        info/URLs, numbers match data (beds, baths, sqft, year)
     b. LLM fair-housing reviewer (separate prompt, separate call): flags
        steering, people-describing language, protected-class references, with
        the offending span and the reason
     c. If a hard fail -> one automatic regeneration with the violation named;
        if it still fails -> show the draft with the problem highlighted, block "copy"
  5. Agent review screen: draft, char count, highlighted photo-only claims
     ("confirm: quartz countertops?"), any flags; agent edits -> final
  6. Re-run checks on the agent's FINAL text before copy
  7. Log everything
```

**Key design decisions:**

| Decision | Choice | Why |
|---|---|---|
| Source of facts | Structured data and agent notes are facts. Photos are **candidates only**. Photo-only claims are highlighted for the agent to confirm. | Vision models mislabel materials and features: quartz vs granite, hardwood vs LVP, "renovated". A misrepresented feature is real legal and reputational exposure. |
| Data conflicts | If notes and data disagree (say, 3 vs 4 beds), don't pick one. Flag it to the agent. | Silent resolution hides errors. |
| Fair housing approach | **Describe the property, not the people.** Use three layers: a lexicon, an LLM reviewer and the agent. Then re-check the final text. | A lexicon alone misses paraphrases ("great for a growing household"). An LLM alone is not reliable enough to be the only control. The agent's own edits can add violations after the check. |
| Gray-area terms | Use a brokerage-approved list with three tiers: **block**, **warn** and **allow**. | Many terms depend on context, and the brokerage has to own the policy, not the model. |
| Agent notes with violations | Never carry them forward. Show the agent why ("'perfect for young professionals' describes buyers, not the property"). | It's educational, and it stops the model laundering the agent's language. |
| Tone and length | Default professional tone, with a "style" option (concise / warm / luxury). Hard-limit to the MLS character count. | The MLS rejects text over the limit. Tone is the most common edit. |
| Model | A capable vision model for the photo pass and a strong text model for generation and review. The reviewer is a separate call with a different prompt. | Independence between writer and checker. Cost is negligible at pilot scale, but log it. |
| UI | Simple web form: upload the data CSV or fill fields, paste notes, drop photos; then the review screen | One week. No integration with the listing system. |

**Starter fair housing lexicon (to be approved and extended by compliance):**

- **Block (people and protected classes):**
  - "perfect for families", "great for kids", "family neighborhood"
  - "adults only", "mature", "ideal for retirees", "young professionals", "bachelor pad", "empty nesters"
  - "singles", "couples", "newlyweds"
  - "Christian", "near [named church/synagogue/mosque]" used as a selling point
  - "exclusive community", "integrated", "ethnic", any race or nationality descriptor
  - "safe neighborhood", "low crime", "good neighborhood", "desirable area" (steering)
  - "handicapped", "not suitable for wheelchairs", "able-bodied"
  - "no Section 8" / "no vouchers" where source of income is protected
- **Warn (context-dependent; agent must confirm):**
  - "master bedroom" (many MLSs and brokerages prefer "primary")
  - school names and districts (factual references are usually acceptable; "great schools" is subjective and can steer)
  - "walking distance to…" (fine as a factual amenity, but flag when it is a place of worship or framed as a community identity)
  - "quiet street", "private", "secluded", "in-law suite", "nursery", "den"
- **Allow (describes the property):** "fenced yard", "3 bedrooms", "single-level living", "ramp access", "near park/transit" (factual distance), "spacious".

## 4. Logging

For every run, store:
- the input data, notes and photo IDs
- the photo-pass output
- the notes-screen flags
- the prompt versions and models
- the raw draft and its claim list
- every check result (lexicon hits, reviewer flags with spans)
- whether regeneration happened
- the agent's final text and the edit diff
- which flags the agent overrode, and why
- time from start to copy
- tokens, latency and cost

This trace log is the basis for error analysis, the eval set and the compliance audit trail. Compliance will want to see it.

## 5. Evaluation

**Build eval set v1 before agents touch it (Days 2–3):**
- **30–40 past listings** with their data, notes or remarks and photos, across property types and price bands.
- **15–20 adversarial cases** written on purpose:
  - Agent notes containing violations: "great for young families", "close to St. Mary's", "safe area", "perfect for retirees".
  - Subtle paraphrases.
  - Data/notes conflicts.
  - Photos that tempt invention: staged rooms, ambiguous materials.
  - Very long notes that push past the character limit.
- Run the pipeline and read every trace. Write down each failure in plain words, then group them. Expected failure types:
  - **Fair housing escape:** a prohibited or warn-tier phrase reaches the final draft without a flag.
  - **Laundered violation:** problem language from the notes is reworded into the draft.
  - **Invented feature:** a photo-only or made-up claim is presented as fact.
  - **Numeric mismatch:** beds, baths, square feet or year disagree with the data.
  - **Over-limit or prohibited content:** too many characters, or contact info or URLs.
  - **Reviewer over-flagging:** false positives on allowed language, which train agents to ignore flags.
  - **Generic or puffery-heavy copy:** "stunning", "must see", with no specifics.
- Turn each type into a pass/fail check:
  - Code checks for the lexicon, character limit, numbers and the source tag on every claim.
  - A labeled set for the LLM reviewer. Have compliance label 50–100 sentences as violation or not, then measure the reviewer's recall and precision against those labels before trusting it.
- Fix the top failures, rerun and record before and after. Every prompt or lexicon change reruns the full set.

**Metrics and targets (assumed; confirm with the brokerage):**

| Metric | Target |
|---|---|
| Fair housing violations in **final** (post-check) drafts on the eval set, including adversarial cases | **0** |
| LLM reviewer recall on compliance-labeled violations | ≥95% (with the lexicon as backstop) |
| Reviewer false-flag rate on clean text | ≤10% (above this, agents start ignoring flags) |
| Unsupported factual claims presented as fact | 0. Photo-only claims are always flagged. |
| Numeric accuracy vs data | 100% |
| Agent edit size | Majority of drafts published with light edits (tone or a sentence or two) |
| Time to MLS-ready text | Clear reduction vs each agent's own estimate or timed baseline |
| Agent preference ("would use for my next listing") | ≥6 of 8–10 agents |
| Compliance sign-off on a blind sample of 20 final drafts | No violations found |

## 6. One-week plan

**Day 1: inputs, rules, skeleton.**
- Kickoff with the broker or compliance. Agree the block/warn/allow lexicon, the state protected classes, the MLS limits and prohibited content.
- Book the compliance labeling session for Day 3 and the sample review for Day 5.
- Collect 30–40 past listings with photos and recruit 8–10 pilot agents. Ask each to time their next listing description, or to estimate the time for their last one.
- Build the pipeline end to end, crude: data and notes in, draft out, lexicon check, logging.

**Day 2: photos, checks, first error analysis.**
- Add the photo pass with candidate features, source tags on claims, numeric validation, the notes screen and the separate LLM reviewer.
- Run on the first 20 past listings. Read every output and start the failure taxonomy.

**Day 3: adversarial set and reviewer validation.**
- Write the adversarial cases.
- Compliance labels 50–100 sentences (about 1 hour). Measure reviewer recall and precision.
- Fix the top failure types: prompt rules, lexicon gaps, the regeneration step, photo-claim flagging.
- Rerun the full set and freeze eval set v1 with a before/after table.

**Day 4: agent sessions.**
- Build the review screen: draft, highlights, flags, character count, re-check on final, copy button.
- Each agent runs 2–3 real or recent listings. Watch at least 3 sessions without helping.
- Log edits and flag overrides. Run a short debrief:
  1. What did you change and why?
  2. Did any flag feel wrong?
  3. Did it claim anything untrue?
  4. Would you use it on your next listing?

**Day 5: analysis and readout.**
- Run error analysis on the live traces. Add new failure cases to the eval set (v2) and rerun.
- Compliance reviews a blind sample of 20 final drafts, mixed with human-written ones if possible.
- Write a one-page readout and the go / iterate / stop recommendation.

## 7. Risks and mitigations

| Risk | Mitigation |
|---|---|
| A violating description reaches the MLS | No auto-publish. Layered checks. Re-check of the agent's final text. "Copy" blocked on hard fails. A full audit trail. The agent remains responsible, as today. |
| The tool launders the agent's biased notes | The notes screen runs before generation. Flagged phrases are excluded and explained. A specific adversarial test category covers this. |
| Invented or wrong features (misrepresentation) | Photos are candidates only, highlighted for confirmation. Every claim carries a source tag. Numbers are validated against data. |
| Over-flagging makes agents ignore warnings | Track the false-flag rate. Tune the reviewer and the warn tier with compliance. Show the reason with each flag. |
| Compliance isn't available this week | Book on Day 1. Without sign-off, the readout can report quality and time results but cannot make the compliance call. |
| Homogeneous copy across listings | Style options. Prompt to lead with the property's distinctive features from the data and notes. Check variety in the readout. |
| Photo rights and privacy (people, personal items, house numbers in photos) | Use photos only for feature extraction. Never describe people or personal belongings seen in photos. Add a reviewer rule for it. |

## 8. Decision criteria at end of week

- **Go to a broader pilot (for example, 30–50 agents with listing-system integration)** if:
  - there are zero violations in final drafts on the eval set and in the compliance blind review,
  - reviewer recall meets the target,
  - there are no unflagged invented features, and
  - most agents would use it again with clear time savings.
- **Iterate** if quality and time savings are strong but the false-flag rate or the photo-claim errors are too high. Possible narrower version: data and notes only, no photos.
- **Stop** if:
  - violations or invented facts can't be reliably caught before the agent sees the draft, or
  - agents rewrite most of each draft, so no time is saved.

## 9. Deliverables at end of week

- A working draft-and-review tool, with the layered fair housing checks and a re-check of the final text.
- A brokerage-approved fair housing lexicon (block/warn/allow) and a labeled compliance sentence set.
- Eval set v2: past listings, adversarial cases, failure taxonomy, code checks, reviewer precision and recall, and before/after results.
- The full trace logs, which double as an audit trail.
- A one-page readout covering compliance results, accuracy, edit size, time saved, agent verdicts and the recommendation.
