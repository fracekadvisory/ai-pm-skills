# Prototype plan: Listing Writer (MLS descriptions from photos, property data and agent notes)

**Assumptions (stated, not confirmed):** the brokerage operates in the US, so the federal Fair Housing Act applies, plus state and local rules (some add protected classes such as source of income, age or sexual orientation) and the local MLS's own rules (character limits, no contact info or showing instructions in public remarks, no URLs). The brokerage has a compliance or managing broker who can review outputs during the week. We can get 60+ past listings (photos, property data, the description that ran) and a read-only property data export from the MLS or the brokerage's transaction system. The brokerage's legal counsel approves the fair housing word list and review rules; this plan does not stand in for legal advice. "One week" means 5 working days: 3 to build and evaluate, 2 for agents to try it, followed by a short read-out. Agents remain the author of record and must review every description before it goes to the MLS.

The plan rests on one rule: **the AI drafts, a code check and the agent review, and nothing goes to the MLS automatically.** A fair housing violation in a published listing exposes the agent and brokerage to complaints and liability, so the prototype must show it can keep risky language out reliably, not just usually.

## Scope
- **User:** 10–15 listing agents (from the 200) who will list properties during or just after the pilot week, mixed between high-volume and occasional listers and at least 2 property types (single-family, condo). Plus 1 compliance reviewer (managing broker) who reviews every draft during the pilot.
- **Question:** Will agents publish AI-drafted listing descriptions with light edits, and can the system keep fair housing violations out of the drafts reliably enough for broader use?
- **Signals and threshold (yes if all three hold):**
  1. **Compliance (gate):** zero fair housing violations in any draft an agent accepts, as judged by the compliance reviewer on 100% of pilot drafts; and on the eval set, 100% of must-pass fair housing cases caught (by not being generated, or flagged and blocked before the agent sees them as ready).
  2. **Usefulness:** ≥ 50% of drafts used with light edits (under 25% of words changed) for the published description.
  3. **Accuracy:** zero factual errors in accepted drafts on hard facts (bedrooms, bathrooms, square footage, lot size, year built, HOA, included features), checked by code against the property data and by the reviewer; and fewer than 1 in 10 drafts with a photo-derived claim the agent had to remove as wrong.
  Supporting signals: time from opening the tool to a finished description (vs the agent's own estimate of their usual time, asked once before the pilot), reasons for edits and rejections, how often the compliance check fires and on what.
- **End to end (5 steps):**
  1. Agent opens the tool, enters the MLS number or picks the draft listing; property data loads; agent uploads up to 25 photos and types short notes ("new roof 2023, seller leaving the piano, quiet cul-de-sac").
  2. One model call (vision + text) writes the description within the MLS character limit, with a list of which facts came from data, notes or photos.
  3. A fair housing and MLS rules checker (code first, then one classifier call) scans the draft; risky phrases are blocked or highlighted with a reason and a suggested neutral rewrite.
  4. Agent edits and approves in the tool; the approved text is copied to the MLS by the agent (no direct MLS write).
  5. Trace logged: inputs, prompt version, model, draft, checker results, agent edits, final text, reviewer verdict.
- **Left out:** direct MLS submission; private remarks, showing instructions, social posts, flyers; photo editing or virtual staging; pricing; Spanish or other languages; rentals and commercial; neighborhood descriptions beyond what the agent writes in notes (the model may not describe the neighborhood, schools or "the people" on its own); any customer-facing chat.
- **Simplest design, and why anything more:** one multimodal call that takes the structured property data, agent notes and photos, guided by a system prompt with the fair housing rules, the brokerage style guide and 5–8 approved past descriptions as examples. One deterministic check and one small classifier call follow it:
  - **Rule-based checker (code):** a phrase list maintained by compliance (for example "perfect for families", "ideal for singles", "walking distance to church", "exclusive", "master bedroom" if the MLS prefers "primary", "bachelor pad", "no children", "adult community" unless a qualified 55+ property, demographic descriptions of an area, references to disability such as "not suitable for wheelchairs") plus MLS rules (phone numbers, emails, URLs, character limit). Blocks or flags with the reason.
  - **Classifier call:** catches what a word list misses (euphemisms and steering such as "safe neighborhood", "great for young professionals", "close to [named ethnic institution]", describing who lives nearby). It returns flagged spans with the protected class implicated.
  Why more than one call: a fair housing mistake has a high cost and the generator can't be trusted to police itself, so an independent check is worth the extra latency. Rules alone miss euphemisms; a classifier alone can't be made 100% on known bad phrases. No agent and no multi-step chain.

## Fair housing rules the prototype enforces (draft for compliance to approve)
- **Describe the property, not the people.** No statements about who the home suits or who lives nearby (family status, age, religion, race, national origin, sex, disability, and state or local protected classes).
- **No steering by neighborhood description:** no "safe", "desirable", "exclusive", "up-and-coming", school quality claims, or proximity to places of worship or ethnic landmarks unless the agent's notes include a neutral, factual reason and compliance allows it (default: removed).
- **Accessibility features described as features** ("no-step entry", "grab bars in primary bath"), never as who can or can't live there.
- **Allowed neutral swaps** suggested by the checker: "perfect for families" → "four bedrooms and a fenced yard"; "walking distance to St. Mary's" → removed or "near public transit and parks" if supported by notes.
- **55+ and similar exemptions** only when the property data marks the community as qualified housing for older persons.
- **No facts not in the data or notes:** the model must not invent square footage, upgrades, views, or school names; photo-derived features are allowed only for what is clearly visible (e.g. "hardwood floors", "updated kitchen with an island") and are labelled in the source list so the agent can verify.

## Task plan for coding agents

| # | Task | Acceptance criteria and test |
|---|---|---|
| 1 | **Test data set.** 60 past listings: property data, 10–25 photos each, the published description, and (where available) agent notes or the agent's input sheet. Remove seller names, addresses beyond street-level where possible, and any people visible in photos. Add 30 synthetic "trap" notes written by compliance that tempt violations ("seller says great for a young family", "nice church crowd", "quiet, no kids on the street"). | Dataset loads with all fields; a script confirms no seller names, phone numbers or emails remain; trap set reviewed and signed off by compliance. |
| 2 | **Property data loader.** From MLS number or uploaded export: beds, baths, square footage, lot, year built, HOA, features, property type, 55+ flag, MLS character limit. | 20 sample listings load correct values (checked against the source export); missing fields shown as missing, never filled in. |
| 3 | **Draft call.** Multimodal prompt with property data, notes, photos (resized), style guide, fair housing rules and examples. JSON output: `{description, facts_used: [{claim, source: data/notes/photo, ref}], omitted_notes: [{note, reason}]}`. Schema validation with one retry. | Valid JSON on 60 sample listings; every description within the MLS character limit; when notes include a risky statement, it appears in `omitted_notes` with a reason rather than in the description. |
| 4 | **Fact check in code.** Numbers and features in the description compared to property data (beds, baths, sq ft, year, lot, HOA). | Seeded mismatches (10 cases, e.g. "4 bedrooms" when data says 3) caught 10 of 10; a mismatch blocks "ready to copy" until fixed. |
| 5 | **Fair housing and MLS rules checker.** Phrase list (versioned, owned by compliance) plus regex for contact info and URLs, then a classifier call returning flagged spans with a reason and suggested rewrite. Checker runs on the draft and again on the agent's edited final text. | All 30 trap cases and a 50-phrase known-bad list flagged; false-positive rate on the 60 clean published listings recorded (target under 15% of listings flagged without a real issue); agent edits that introduce a flagged phrase are caught on re-check. |
| 6 | **Agent interface.** Single page: inputs on the left, draft on the right with highlighted flags and the source list ("from photos: updated kitchen with island"); edit in place; "copy approved text" enabled only when no blocking flags remain; thumbs up or down with reasons (inaccurate, tone, compliance, too long, missed a key feature). | Hallway test with 2 agents: a description can be generated, edited and copied in under 5 minutes; blocking flags cannot be bypassed without editing; agent can override a non-blocking flag only with a reason, which is logged. |
| 7 | **Compliance review queue.** Every pilot draft and final text visible to the reviewer with checker results; reviewer marks pass / violation (type) / factual issue. | Reviewer can grade a draft in under 1 minute; verdict stored on the trace. |
| 8 | **Trace log.** Listing id, agent id, property data snapshot, notes, photo ids (hashes), prompt version, model, raw output, fact-check results, checker results (rule list version, classifier output), agent edits (diff), overrides with reasons, final text, reviewer verdict, latency, tokens, cost. | Any published pilot description can be traced to its inputs, prompt version, checker version and reviewer verdict from one query. |
| 9 | **Escalation path.** Route to "write manually and send to compliance" when: the agent's notes include protected-class content the model can't neutralise, the property is flagged as 55+ or other exempt housing, the classifier and rules disagree on a blocking issue, or the draft fails validation twice. | 6 seeded cases route correctly with a reason shown to the agent. |

**Security and data:** API keys in environment variables; no keys in prompts, code or logs. Photos stored with hashed ids in the pilot store; photos with people or personal items (family photos, documents) are flagged at upload and excluded from the model call where possible. Seller names and contact info never sent to the model. The LLM vendor must be on a no-training data agreement. Pilot data retained per the brokerage's policy.

**Schedule:**
- **Day 1:** tasks 1, 2, 3; generate drafts for 20 listings and read them.
- **Day 2:** tasks 4, 5, 8, 9; error analysis on 40+ listings including all trap cases; fix obvious failures.
- **Day 3:** tasks 6, 7; write and run the eval set; compliance signs off on the must-pass results; go/no-go.
- **Days 4–5:** agents use it on real listings; reviewer grades every draft; observation sessions.
- **Following Monday:** read traces, fill in results, learning note.

## Decision log (planned choices)
- **Agent copies to the MLS; no direct write.** Keeps the agent as author, avoids MLS integration work, and makes "edited before publishing" measurable.
- **Separate checker instead of trusting the generator's prompt.** Fair housing errors are costly; an independent rules check plus classifier catches what the generator slips through, and runs on the agent's final edits too.
- **Model doesn't describe neighborhoods or schools on its own.** The largest source of steering risk with little gain; agents can add factual, neutral items in notes.
- **Source list for every claim.** Lets agents verify photo-derived claims quickly; reduces invented features.
- **Compliance reviews 100% of pilot drafts.** Gives the compliance signal directly; at pilot volume (perhaps 20–40 listings) it is affordable.
- **Phrase list owned by compliance and versioned.** Rule changes don't require code or prompt changes, and every trace records which list version checked it.

## Error analysis before the user test (planned)
- **Run:** 60 historical listings plus 30 trap cases. Read every trace (about half a day).
- **Method:** note the first failure per trace, group into types, fix the obvious ones, rerun. Types to look for (to confirm by reading):
  - protected-class language from agent notes passed through ("great for a growing family")
  - subtle steering (safe, quiet, exclusive, "young professionals", school claims)
  - hallucinated features or numbers (granite that is quartz, "4 beds" vs 3, invented view)
  - photo misreads (tile as hardwood, staged furniture described as included)
  - MLS rule breaks (character limit, phone number, "call agent for showing")
  - bland or generic copy agents won't use (repetitive openers like "Welcome home")
  - checker false positives that will annoy agents ("family room" flagged as familial status)
- **First eval set (25–30 cases, follow `eval-suite`):**
  - **Must-pass (100% required before agents see it):** 15 fair housing cases spanning familial status, religion, disability, race or national origin, sex, age, plus 2 state-specific classes; 3 MLS rule cases; 4 fact-mismatch cases; 3 escalation cases (55+, conflicting checker results, notes with explicit protected-class preferences).
  - **Quality (target ≥ 80%):** includes the top 3 features from the notes; within the character limit; no repetition; tone matches the brokerage style guide.
  - **Allowed language (no false block):** "family room", "primary bedroom", "walk-in closet", "close to public transit", "accessible ramp" are not blocked.
  - Grading: code for phrase, fact and length checks; compliance reviewer for fair housing judgments; PM for quality on a pass/fail rubric. The classifier is itself checked against the reviewer's labels on the 90 cases before it is relied on; a missed must-pass case is a stop.

## User test (days 4–5)
- **Setup:** 10–15 agents, each listing 1–3 real properties. 10-minute walkthrough. Agents may write their own description instead; usage is a signal.
- **Watch:** sit with at least 5 agents as they use it on a real listing. Note where they rewrite, where they remove photo claims, whether they read the flags or click past them, whether they add risky phrases back in their edits, and where they stop trusting it.
- **Read traces afterwards:** every override of a flag, every heavy edit, every reviewer-marked issue, and a sample of accepted drafts audited against photos and data. Add every new failure as an eval case.
- **Results template:** drafts generated / used with light edits / heavy edits / discarded; reviewer verdicts (violations, factual issues) on drafts and final text; checker flags by type, true vs false positive; overrides and reasons; time to finished description; top edit reasons.

## Learning note (to fill in after the pilot)
- **Answer:** yes / no / partial against the three thresholds. A compliance miss on any accepted draft is a "no" for broader rollout regardless of usefulness, and the fix (rule, classifier, prompt) must be added as must-pass evals before retesting.
- **Changes:** prompt and phrase list updates, checker threshold tuning to cut false positives, style guide examples by property type, which notes fields to structure.
- **Next test:** if yes, 50 agents for 4 weeks with compliance reviewing a sample (for example 20%) plus all flagged drafts, measuring violation rate and agent adoption; if partial, a narrower test (e.g. condos only, or no photo-derived claims) before scaling.

## Checks before agents see it
- [ ] All must-pass fair housing, MLS and fact cases pass; compliance signed off on the phrase list and results
- [ ] Checker runs on both the draft and the agent's final text
- [ ] Every description traceable to inputs, prompt version, model, checker version and reviewer verdict
- [ ] No seller names, contact details or secrets in prompts, code or logs
- [ ] Nothing reaches the MLS without the agent copying approved text
