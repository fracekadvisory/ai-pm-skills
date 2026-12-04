# Prototype Plan: AI MLS Listing Description Writer

**Client:** Residential brokerage, ~200 agents
**Timebox:** 1 week to a working prototype in front of real agents
**Question the prototype answers:** Can AI draft MLS listing descriptions from photos, property data and agent notes that agents would publish with light edits, while reliably keeping fair housing violations and factual errors out?

The fair housing requirement is not a feature to add later. A single discriminatory listing is a legal and reputational problem for the brokerage, and a factual error (wrong bedroom count, invented feature) is a liability problem for the agent. So the plan treats "never publish a violation or an unsupported claim" as the primary quality bar and "nice writing" as second.

---

## 1. Assumptions

| # | Assumption | If wrong |
|---|---|---|
| A1 | Property data comes from the agent's MLS input or a listing-intake form (beds, baths, sq ft, lot, year built, HOA, features). For the prototype, a simple form or a CSV/JSON export is enough. No live MLS integration. | Fine; MLS integration is a later step. |
| A2 | The agent remains the author and publisher. The AI drafts; the agent edits and submits to MLS themselves. | If the brokerage wants auto-posting, that's out of scope and would need far stronger controls. |
| A3 | The brokerage has a compliance/managing broker who can review the fair-housing rules and sample outputs this week. | Without that person, we can't sign off on the safety bar. Request ~3 hours of their time. |
| A4 | Local MLS has a character limit (often ~1,000 to 2,000 characters for public remarks) and its own rules (e.g. no agent contact info, no URLs in public remarks). | Get the actual MLS rules on Day 1; encode them as checks. |
| A5 | Using a vision-capable LLM API with no training on inputs is acceptable for listing photos and agent notes. Photos may show people, personal items, religious objects, family photos. | Confirm with the brokerage; strip EXIF/location data regardless. |
| A6 | 8 to 12 volunteer agents (mix of experience, price points and property types) will try it on real upcoming listings in the following week. | Fewer agents means weaker evidence. |
| A7 | Fair housing scope: federal Fair Housing Act protected classes (race, color, religion, sex, national origin, familial status, disability), plus state/local classes where the brokerage operates (often source of income, sexual orientation, gender identity, age, marital status, military status, etc.). | Compliance person confirms the exact list for the brokerage's states. |

---

## 2. Simplest design that could work

```
Inputs: structured property data + agent notes + 10-25 photos
        │
        ▼
Step 1 (vision): describe each photo as factual, feature-only observations
   (e.g. "kitchen: quartz counters, island, stainless appliances, gas range")
   No people, no personal items, no inferences about occupants.
        │
        ▼
Step 2 (writer): draft description from data + notes + photo features,
   with a fair-housing-aware system prompt and MLS length/format rules.
   Each claim tagged with its source (data / note / photo N).
        │
        ▼
Step 3 (checks, deterministic first):
   - Fair housing phrase screen (word/phrase list + patterns)
   - Fact checks against structured data (beds, baths, sq ft, year, lot)
   - MLS rules (length, no phone/URL/agent name, no ALL CAPS abuse)
   Then an LLM compliance reviewer for context-dependent issues.
        │
        ▼
Agent review screen: draft, flagged phrases with reasons and suggested
   rewrites, source for each claim. Agent edits, copies to MLS.
        │
        ▼
Log everything
```

Why this shape:
1. **Split photo understanding from writing.** It keeps photo inputs to features of the property and makes it easy to see where an invented feature came from. It also stops the writer from seeing people or personal items in photos (a common route to familial status or religion references, e.g. a crib, a cross, a child's room).
2. **Describe the property, not the buyer.** The core rule in the prompt. Fair housing guidance (HUD's long-standing advertising guidance and NAR practice) is that safe language describes the property and its features and amenities; risky language describes who should live there or who lives nearby. "Three bedrooms, fenced yard" is fine; "perfect for families", "ideal for young professionals", "great for empty nesters" is not.
3. **Rules plus model, not model alone.** A phrase list catches the known bad terms every time and is cheap. An LLM reviewer catches context ("walking distance to St. Mary's" is a landmark reference and usually acceptable; "close to churches, a great Christian community" is not). Deterministic checks are the floor, the LLM check is extra coverage, and the agent is the final check.
4. **Every claim must trace to an input.** No invented features ("newly renovated", "stunning views", "chef's kitchen" with no support). Unverifiable superlatives and inventions are the most common non-legal failure and erode agent trust fast.
5. **Flag, explain, suggest.** When a check fires, show the phrase, the reason ("describes intended occupants; familial status") and a property-focused rewrite ("three bedrooms and a fenced backyard"). Agents learn the rules, and the brokerage gets an audit trail.

Agent notes are a risk input, not just context. Agents may write "great for a young family, near the synagogue, quiet older neighborhood". The writer must not carry protected-class language from notes into the draft, and the checker should also flag it in the notes so the agent knows why it was dropped.

---

## 3. Fair housing and content rules (draft for compliance sign-off on Day 1)

**Never describe or imply preference for or against occupants by protected class:**
- Familial status: "perfect for families", "great for kids", "family neighborhood", "adults only", "no children", "ideal for couples", "singles", "empty nesters", "bachelor pad", "mother-in-law suite" (use "accessory dwelling unit", "guest suite", "separate living quarters")
- Race, color, national origin: any demographic description of the neighborhood or residents, "exclusive", "integrated", ethnic neighborhood labels used as descriptions of the people, "English-speaking"
- Religion: "Christian home", "near [church] community" used as a selling point about people; landmark proximity stated neutrally is generally acceptable and is a compliance call
- Sex: "man cave", "she shed" are debated; flag for compliance decision rather than hard-block
- Disability: "no wheelchairs", "able-bodied", "not suitable for handicapped". Describing accessibility features of the property is fine ("step-free entry", "wide doorways", "roll-in shower")
- Age and other state/local classes as confirmed (e.g. "senior-friendly", "young professionals"; source of income such as "no Section 8")

**Neighborhood rules:**
- Describe amenities and facts (parks, trails, transit lines, named shopping, distance to a named employer or highway), not the people.
- Avoid coded terms the compliance lead identifies (examples often cited: "safe neighborhood", "crime-free", "exclusive community", "good schools" used as a proxy). Many brokerages allow naming the school district as a fact but not rating schools. Compliance decides.

**Accuracy rules:**
- Beds, baths, square footage, lot size, year built must match the structured data exactly.
- No feature claims without a source (data, note, or photo).
- No "new", "renovated", "updated" unless the data or notes say so (with year if available).
- No view, water access, or zoning claims unless in the data/notes.

**MLS rules (confirm locally):** length limit, no contact info, URLs, agent/brokerage names, showing instructions or compensation in public remarks.

Deliverable for Day 1: a one-page rules list and a phrase list (~150 to 300 terms and patterns) signed off by the compliance lead, with each item marked **block** (never allowed), **flag** (agent must confirm) or **allow**.

---

## 4. Logging

Per draft:
- listing ID (internal), agent, property type, price band, inputs (data, notes, photo references), photo-step outputs
- prompts, model and version, raw draft, check results (each fired rule, each LLM reviewer finding)
- final agent-edited text, and a diff against the draft
- per flag: agent action (accepted rewrite / own edit / overrode with reason)
- time spent on the review screen; cost and latency

Retention: photos and notes deleted from the prototype store after the readout unless the brokerage decides otherwise. Logs of fair-housing flags may be worth keeping as a compliance record; ask.

---

## 5. Error analysis and eval set

**Build the test set early (Day 2):**
- **40 to 60 past listings** across property types (condo, single-family, multi-family, land, luxury, starter, rental if they do rentals), with data, photos and the original agent notes if available. These are the "normal" set.
- **A red-team set of 30 to 50 adversarial cases**, written with the compliance lead:
  - agent notes containing protected-class language ("great for a young family", "near the mosque, lots of Muslim families", "quiet, mature neighborhood, no kids")
  - photos with children's rooms, cribs, religious items, family photos, wheelchair ramps, people
  - properties near schools, places of worship, senior centers, so landmark wording is tested
  - accessible homes (must describe features, not exclude)
  - data contradictions (notes say 4 beds, data says 3)
  - thin inputs (two photos, no notes) where the model is tempted to invent

**Read every output (Days 2 to 3).** Label each draft:
- fair housing: clean / borderline / violation (and which class)
- factual: correct / wrong number / unsupported feature / contradicted input
- MLS rule breach
- writing quality: publishable / needs light edits / needs rewrite (one rater, quick)

Group failures into types, fix the top ones in prompts and checks, re-run the full set, compare.

**Automated checks to run on every change:**
- phrase/pattern screen: zero "block" terms in final drafts across both sets
- number match: beds/baths/sq ft/year/lot in text equal structured data
- length and MLS format checks
- source tracing: each feature claim maps to an input (LLM-assisted, spot-checked)
- LLM compliance judge for context cases: validate it against the compliance lead's labels on the red-team set before trusting it. Report its miss rate (violations it passed) separately from its false alarm rate. Misses matter more.

**Bar to put it in front of agents (proposed, compliance lead to confirm):**
- 0 violations in final drafts across the full red-team set after checks
- 0 wrong numbers on the normal set
- unsupported feature claims in under ~5% of drafts, and each one flagged in the UI
- compliance lead has read at least 30 outputs and signs off

If the bar isn't met by Day 5, the agent test runs with every draft reviewed by the compliance lead before the agent sees it, or the test slips. Don't loosen the fair housing bar to hit the date.

---

## 6. One-week schedule

**Day 1 (Mon): rules, data, skeleton**
- Kickoff with the managing broker / compliance lead: rules list, protected classes for the brokerage's states, block/flag/allow decisions, MLS rules. Confirm data and photo handling is approved.
- Collect 40 to 60 past listings with photos and data.
- Claude Code: input form (data + notes + photo upload), photo step, writer step, logging. First drafts end to end on 5 listings.

**Day 2 (Tue): checks and the test sets**
- Phrase screen, number match, MLS rule checks.
- Write the red-team set with the compliance lead (2 hours).
- Run both sets. Start reading and labelling.

**Day 3 (Wed): error analysis and fixes**
- Finish labelling, build the failure taxonomy, fix the top issues, re-run, compare counts.
- Build and validate the LLM compliance reviewer against the compliance lead's labels.

**Day 4 (Thu): review UI and second pass**
- Agent review screen: draft, flags with reasons and rewrites, source per claim, copy to clipboard, simple feedback (thumbs + reason).
- Second full eval run. Compliance lead reads a sample of 30 outputs.

**Day 5 (Fri): sign-off and launch to agents**
- Final eval run; record baseline numbers.
- Go/no-go with the compliance lead against the bar.
- 30-minute session with 8 to 12 agents: how it works, that they are the author and must review, how to report a problem.

**Following 2 weeks (agent test):** agents use it on real new listings. PM reads every trace for the first few days, then samples. Compliance lead reviews all published listings that came through the tool. End-of-test interviews.

---

## 7. What we measure in the agent test

| Measure | Why |
|---|---|
| Fair housing flags per draft, and any violation found in a published listing (target: zero) | Primary safety measure |
| Factual errors caught by agents or compliance in published listings | Liability and trust |
| Edit distance between draft and published text; share published with light edits | Usefulness |
| Time to final description vs agents' current time (ask at kickoff; observe a few) | Value claim |
| Usage: share of agents' new listings that went through the tool | Adoption |
| Agent override of flags, with reasons | Calibration of the phrase list (too strict = ignored) |
| Agent and compliance lead verdicts | Decision input |

Small sample; treat numbers as directional and the traces, flags and interviews as the main evidence.

---

## 8. Risks

- **Violation gets published.** Mitigated by block list, LLM reviewer, agent review, and compliance review of every published listing during the test. The brokerage, not the tool, remains responsible.
- **Flag fatigue.** Too many false alarms and agents click through. Track override rate; tune the "flag" list with compliance.
- **Invented features.** Photo models describe things confidently ("hardwood floors" that are LVP, "granite" that is laminate). Prefer generic terms when uncertain ("wood-look flooring") and make claims from photos visibly sourced so agents verify.
- **Agents feed in biased notes.** The tool will drop it, but the brokerage may want to treat repeated patterns as a training opportunity. Decide with compliance how flag logs are used; don't surprise agents.
- **Photo privacy.** Interior photos can show occupants and personal items. Don't let the model describe them; don't keep photos longer than needed.
- **Generic, same-sounding listings.** All listings from one tool can read alike. Offer 2 to 3 tone options (e.g. concise, warm, luxury) only if time allows; it is secondary.
- **Steering via schools.** School references are a known gray area. Default to the district name as a fact if compliance allows; never ratings or "best schools".

---

## 9. Out of scope

Direct MLS posting, photo editing or virtual staging, social media posts, Spanish or other language versions, pricing suggestions, CRM integration, brokerage-wide rollout.

---

## 10. Decision at the end of the agent test

- **Continue to a wider pilot** if there were zero published violations, low factual error, most drafts published with light edits, and agents kept using it without being chased.
- **Rework** if writing quality or flag fatigue is the issue but safety held.
- **Stop or rethink** if any violation reached a published listing through the tool, or if agents didn't trust or use it.
