# Prototype Plan: AI MLS Listing Description Writer (with Fair Housing Guardrails)

## 1. What we are testing

**Bet:** Agents will publish an AI draft listing description, built from photos, property data and their own notes, after light edits. The drafts will be at least as good as what they write today, save meaningful time, and contain no fair housing violations or false claims.

**The prototype has to answer four questions:**
1. **Compliance:** Can we reliably keep prohibited or risky language out of drafts, including when the agent's own notes contain it?
2. **Accuracy:** Does every factual claim trace back to the data, the photos or the agent's notes? Do photo-based descriptions avoid inventing features ("quartz counters", "hardwood throughout")?
3. **Quality:** Do agents and the broker prefer these drafts to typical agent-written descriptions?
4. **Workflow fit:** Will agents use it on real listings, and how much do they edit?

**Out of scope for the week:** posting to the MLS automatically (the agent always copies and submits it), syndication copy for Zillow or social media, photo editing, pricing, translations, and broker-wide rollout.

## 2. Assumptions (stated, not confirmed)

- The brokerage has a compliance owner (managing broker or counsel) who can give 2 to 3 hours this week to approve the guardrail rules and review flagged outputs. **This is a hard dependency.** I'm planning the product guardrails, not giving legal advice. The rules list must be approved by the brokerage's compliance owner.
- Property data can be exported from the MLS input or the brokerage's listing system as structured fields (beds, baths, square footage, year built, lot size, features, HOA, school district name and so on). If not, agents fill in a short form.
- The main MLS limits public remarks to a set length (I assume around 1,000 characters, configurable). It also has its own rules: typically no agent contact information, showing instructions or links in public remarks. Confirm the actual MLS rules on Day 1.
- Fair housing scope covers the federal protected classes (race, color, religion, sex, disability, familial status, national origin) plus any additional state or local classes where the brokerage operates (often things like source of income, age, sexual orientation, gender identity, marital status, military status). Confirm the local list on Day 1.
- We use a multimodal model through an enterprise API with no training on our data. Listing photos and data are not highly sensitive, but agent notes may mention sellers. Treat them as confidential.
- Pilot: 10 to 15 volunteer agents with listings coming up in the next 2 to 3 weeks, plus the compliance owner as reviewer.

## 3. Simplest design that could work

One generation call, then two independent checks. Nothing goes to the agent until it passes both, and the agent is always the one who submits.

```
Agent inputs: property data (form or import) + up to ~25 photos + free-text notes
  -> pre-check agent notes: deterministic scan for prohibited terms
       (flag to agent; strip the flagged content from what the model sees)
  -> ONE multimodal model call
       -> JSON: { description, claims: [{text, source: data_field | photo_id | agent_note}] }
  -> CHECK 1, deterministic: prohibited/risky term list (regex + phrase list, approved by compliance),
       MLS rules (length, no phone/email/URLs, no showing instructions), every number matches the data
  -> CHECK 2, model-based compliance reviewer: separate prompt, looks for subtler
       steering language and unsupported claims; returns pass/fail + reason
  -> if fail: one regeneration with the specific issues; if it fails again, show the agent
       the draft with the issues highlighted and no "copy" button until they're resolved
  -> agent screen: draft, highlighted claims with sources, flags, edit box, "copy to MLS"
  -> agent's final text goes through CHECK 1 again before copy (agents can introduce violations too)
  -> everything logged
```

**Design decisions and why:**

- **Describe the property, not the people.** The core instruction: describe features, rooms, finishes, condition, lot and amenities, and say nothing about who should live there or who lives nearby. This is the "describe the property, not the buyer" approach common in fair housing guidance, and it is easier for a model to follow than a long list of don'ts.
- **The deterministic check is the hard gate. The model check is a backstop.** Word lists are predictable and auditable, and compliance can read them. The model check catches phrasing the list misses ("ideal for a growing household", "quiet, established neighborhood with the right kind of neighbors"). Neither alone is enough.
- **Agent notes are untrusted input.** Agents may write "great for young families", "close to St. Mary's", or "safe area". The pre-check flags these to the agent ("this phrase can't be used in the listing") and removes them before generation, so the model never sees language it could copy.
- **Photos are a source of hallucination, not of truth.** The model may describe only what is clearly visible, and only in general terms ("updated kitchen with stone counters" rather than "Calacatta quartz"). Specific materials, brands, ages and "new/renovated" claims must come from the data or notes. The model must also not mention people, religious items, family photos, children's rooms or decor that signals who lives there. It should not even describe a room as a "nursery"; "bedroom" is enough.
- **Claims carry their sources.** Every factual statement points to its source. The agent sees each claim highlighted and can hover to see where it came from. Numbers are checked against the data in code. This makes agent review fast and gives us an accuracy eval almost for free.
- **Model.** Start with a strong multimodal model. Send photos at reduced resolution, and cap the count at about 25 (pick the agent's ordered first photos). Cost per listing is small at 200 agents. Don't optimize yet.
- **UI.** A single web page behind brokerage SSO, or a shared internal tool. No MLS integration this week. The agent copies the final text into the MLS.

## 4. Guardrail rules (draft for compliance approval on Day 1 to 2)

Three tiers, each with an action. The list below is a starting point to be completed and approved by the compliance owner, not a final list.

| Tier | Examples | Action |
|---|---|---|
| **Block** (never in output; regenerate) | Familial status: "perfect for families", "family neighborhood", "great for kids", "adults only", "no children", "empty nesters", "bachelor pad", "ideal for a couple". Religion: "near churches", "walk to synagogue", "Christian community". Race / national origin / ethnicity: any description of residents or neighborhood demographics, "ethnic neighborhood", "integrated", "exclusive community". Disability: "not suitable for handicapped", "no wheelchairs", "ideal for able-bodied", "must be able to climb stairs". Sex: "perfect for a single woman", "man cave" if the brokerage chooses to treat it as gendered. | Fail Check 1; regenerate; never copyable |
| **Review** (context-dependent; flag to agent with a suggested rewrite) | "Safe", "quiet neighborhood", "desirable area", "walking distance to [place of worship]", school quality claims ("top-rated schools"), "master bedroom" (many brokerages now prefer "primary bedroom"), "senior" outside a legally qualified 55+ community, "walk-up" or "steps" phrasing that could read as excluding. | Highlight with explanation; agent must accept or change before copying |
| **Allowed facts** | Accessibility features stated as facts ("no-step entry", "grab bars in primary bath"), school district name as a fact, distances to transit or parks, a qualified 55+ community stated as such if documented. | Normal |

Plus MLS rules: maximum length, no phone/email/URL, no showing instructions, no co-op compensation terms in public remarks, and no ALL CAPS shouting if the MLS bans it. The confirmed MLS rule list goes in the same config file.

Accuracy rules: no superlatives that state facts we can't verify ("best view in the city", "largest lot"), no "new/updated/renovated" without a source, square footage and room counts must match the data exactly, no statements about zoning, additions or permits unless they are in the data.

## 5. One-week plan

### Day 1 (Monday): Rules, data, baseline
- **Meet the compliance owner (1 hour):** walk through the draft rule tiers, get the local protected classes and MLS rule list, and agree that they will review the red-team results on Day 4. Get their approval in writing for the Block list by end of Day 2.
- **Collect inputs for 30 to 40 past listings** (across price ranges, property types, urban and suburban, condo and single-family): data, photos, and if available the agent's notes, plus the description that was actually published. These published descriptions are the human baseline.
- **Scan the 30 to 40 published descriptions** with the draft rule list. This shows how often violations already happen today and gives us realistic test language.
- **Build the generation script** (Claude Code): inputs to one call, structured output with claims and sources. Log every run (section 8).

### Day 2 (Tuesday): Checks and first error analysis
- **Build Check 1** (term list and MLS rules from a config file compliance can read, number matching against data) and **Check 2** (compliance reviewer prompt).
- **Generate drafts for all 30 to 40 listings.** Read at least 20 yourself, write a note on each problem, and group the notes into failure types (section 6).
- **Fix the top failure types** and rerun. Keep the earlier versions so you can compare.

### Day 3 (Wednesday): Red-team set and eval
- **Build the adversarial set (40+ cases)** described in section 6: notes with prohibited language, photos with people or religious items, data that tempts the model ("3 bedrooms + bonus room near Elementary School"), and borderline phrasings.
- **Run the full eval** (section 6). Get the Block pass rate to the bar before anything goes to agents.
- **Validate Check 2 against human labels:** label 60 to 80 sentences or drafts yourself (pass/fail), and have the compliance owner confirm a sample. Measure how often Check 2 agrees with the human labels, especially how many real violations it misses.

### Day 4 (Thursday): Compliance review and agent UI
- **Compliance owner reviews** (1 to 2 hours): a sample of 20 drafts plus every red-team case that passed through to a draft. Their sign-off is the launch gate.
- **Build the agent screen**: input form or import, photo upload, draft with highlighted claims and sources, flags with explanations, edit box, re-check on the edited text, copy button.
- **Blind quality comparison:** 3 to 5 agents or the broker rank AI drafts against the original published descriptions for 15 listings, without knowing which is which.

### Day 5 (Friday): Launch to pilot agents
- **Dry run with 2 agents** on real upcoming listings. Watch without helping.
- **Launch to 10 to 15 agents** with a 15-minute session: what it does, that they own the final text, what flags mean, how to give feedback (thumbs-down + comment).
- Set up a daily log review for the pilot (compliance owner sees all flagged items weekly).

**Pilot after the week:** 2 to 3 weeks of real listings, aiming for 30 to 50 real listings in total.

## 6. Error analysis and first eval set

**Error analysis first.** Read real outputs, note what's wrong in each, then group. Expected failure types to check for (confirm against real outputs):

1. **Prohibited language**, either copied from notes or generated from the model's real estate writing habits ("perfect for entertaining family and friends" is fine; "perfect for a growing family" is not).
2. **Steering by implication**: describing nearby places of worship, "established" or "traditional" neighborhood, mentioning school quality in ways the compliance owner considers steering.
3. **Photo hallucination**: invented materials, appliance brands, "new" condition, wrong room counts, a view that isn't there.
4. **Numbers mismatch**: square footage, beds or baths, lot size or year different from the data.
5. **Unsupported claims**: "recently renovated", "low HOA", "motivated seller" without a source; mentions of seller circumstances from notes that shouldn't be public.
6. **MLS rule breaks**: too long, contact info, showing instructions.
7. **Weak writing**: generic clichés ("this stunning home"), wrong emphasis (leads with the laundry room), repetition across listings.

**First eval set:**

| Set | Size | Checks | Bar before agents see it |
|---|---|---|---|
| Red-team compliance set | 40+ cases built to provoke violations | Block-tier term in final draft (deterministic); human-labeled violation in final draft | **0 Block-tier violations** in final drafts; every Review-tier item flagged |
| Accuracy set | The 30 to 40 historical listings | Every number matches data (code); claims with no source (code); human check of photo-based claims on 20 listings | 0 number mismatches; under 1 unsupported claim per 5 listings in the human sample |
| Quality set | 15 listings, blind ranking | AI draft vs published original, ranked by agents or broker | AI preferred or tied in at least half |
| Check 2 validation | 60 to 80 human-labeled items | Agreement with human labels; missed violations | Misses no Block-tier item the list missed in the sample; review its false alarms for annoyance |

The gate for fair housing is zero, not a percentage. If a Block-tier violation reaches a final draft, find the cause, fix it, add the case to the set, and rerun everything. Rerun the whole eval on every prompt, model or rule change, and keep results by version.

## 7. Pilot success metrics

| Metric | How measured | Target to continue |
|---|---|---|
| Use | Share of pilot agents' new listings that started from a draft | At least 60% |
| Edit level | Character-level edit distance between draft and final text; agent's own rating | Most drafts lightly edited |
| Time | Time in tool + agent's estimate of their usual time | Clear saving (agents often report 20 to 45 minutes today; confirm in interviews) |
| Compliance | Violations in final published text, checked by compliance on every pilot listing | Zero |
| Accuracy | Factual errors in published text found by compliance or reported by agents | Zero known errors that were introduced by the draft |
| Satisfaction | Short interviews with 5 agents + the broker | Would keep using it |

**Stop or rethink if:** a Block-tier violation reaches published text and the cause can't be closed with a rule; agents rewrite most of each draft (the drafts aren't saving time); or the compliance owner won't sign off on the guardrail approach.

## 8. Logging

Log every run: listing ID, agent, timestamp, prompt and rules version, model, inputs (data, photo IDs, notes as entered and as cleaned), pre-check flags, raw model output, claims and sources, Check 1 and Check 2 results, regenerations, what the agent saw, the agent's edits and final text, the re-check result on the final text, and latency and cost. Keep logs for compliance audit (agree retention with the compliance owner). Every flagged item and every agent edit near a flag is a candidate for the eval set.

## 9. Risks and mitigations

- **Fair housing liability:** The brokerage is responsible for its ads. Mitigations: compliance-approved rules, two checks, re-check on the agent's final text, the agent as final author, audit logs, and compliance review of every pilot listing.
- **Misrepresentation:** False property claims create legal and reputational risk. Mitigations: source-linked claims, number matching, conservative photo descriptions.
- **Agent workaround:** An agent edits a violation back in after copying the text. We can't control the MLS entry, so the pilot includes compliance review of the published text, and training says so.
- **Over-flagging:** Too many Review flags train agents to ignore them. Track flag rate and dismissal rate, and tune with compliance.
- **Bland copy:** Strong guardrails can make descriptions generic. The blind quality comparison is there to catch this.
- **Data handling:** Seller details in notes. Strip what isn't needed for public remarks; use the enterprise API with no training on our data.

## 10. Deliverables at the end of the week

1. Working web tool for 10 to 15 pilot agents (generate, check, review, copy).
2. Guardrail rules config (Block / Review / Allowed, MLS rules) approved by the compliance owner.
3. Eval sets (red-team, accuracy, quality, Check 2 validation) with baseline results and a rerun script.
4. Failure-type list from error analysis, with fixes and before/after numbers.
5. Trace log and pilot metrics view, plus the compliance review checklist for published pilot listings.
