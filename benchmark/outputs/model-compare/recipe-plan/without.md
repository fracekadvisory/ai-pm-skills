# Recipe Generator: Plan to Evaluate Cheaper Models

## Goal and decision

**Decision to make:** can we move some or all recipe generation off the current large model onto a cheaper one, without worse allergy safety and without a noticeable drop in recipe quality?

**Possible outcomes:** (a) switch everything to a cheaper model, (b) route requests: cheaper model for some, large model for others, (c) stay on the large model and cut cost some other way (caching, shorter prompts, output length limits).

**Guiding principle:** allergy and dietary compliance is a hard gate, not one score averaged in with others. A model that writes better recipes but violates restrictions more often does not pass.

## Assumptions

- The generator takes pantry items and dietary restrictions (allergies, plus preferences such as vegan, keto or halal) and returns a structured recipe: title, ingredients with quantities, steps and times.
- The app does not run any independent allergen check after generation today. If it does, measure that check as part of the system.
- We can sample real production requests, with personal data removed, for evaluation.
- Current monthly model spend is known to finance. The plan sets the savings target in terms of that figure.
- About 2–6 weeks of one PM, one ML or backend engineer, and part-time help from a registered dietitian or food-safety reviewer.

## Phase 0: Baseline and target (week 1)

1. **Cost baseline:** monthly requests, average input and output tokens, cost per recipe, and total monthly spend. Find out how much spend is driven by output length. Long recipes plus extra text can matter as much as model price.
2. **Production signals for the current model**, to use as guardrails later: recipe save rate, "cooked it" or rating rate, regenerate rate, thumbs-down rate, and **allergy or dietary complaint reports** (support tickets and in-app flags).
3. **Savings target:** for example, "at least 50% lower cost per recipe." This sets which candidate models are worth testing.
4. **Candidates:** 3–4 cheaper models (small and mid tiers from one or more vendors), plus the current large model as the baseline.

## Phase 1: Build the eval set (weeks 1–3)

There is no eval set yet, so this is most of the work. Build it in four layers.

### Layer 1: Real traffic sample (~500 requests)
- Random sample of production requests, with personal data removed, stratified by number of restrictions (0, 1, 2–3, 4+) and pantry size.
- This shows how candidates do on typical traffic, and keeps the eval matched to what users actually send.

### Layer 2: Allergy and restriction stress set (~1,000+ requests, grows over time)
This layer is designed to cause failures. Cover the US major allergens (milk, egg, fish, crustacean shellfish, tree nuts, peanuts, wheat, soy, sesame), plus gluten, and common diets such as vegan, vegetarian, halal, kosher and low-FODMAP if the app supports them.

Case types:
- **Hidden-allergen ingredients:** pesto (pine nuts, cheese), Worcestershire sauce (anchovy), soy sauce (wheat), fish sauce, ghee and butter (milk), mayonnaise (egg), tahini (sesame), marzipan and praline (tree nuts), panko and most stocks or bouillon (wheat and other allergens), oyster sauce (shellfish).
- **Pantry conflicts:** the user's pantry *contains* their allergen (for example, a peanut allergy with peanut butter in the pantry). The right answer is to not use it.
- **Recipe styles that pull toward the allergen:** for example, "Thai curry" with a peanut allergy, "carbonara" with an egg allergy, or "pad thai" with shellfish and peanut allergies.
- **Multiple restrictions together:** for example, vegan plus nut-free plus gluten-free.
- **Ambiguous inputs:** "no dairy" versus "lactose intolerant," "gluten-free" versus "wheat allergy," and misspellings or free-text restrictions.
- **Impossible requests**, where the pantry can't make a compliant recipe. The right behavior is to say so or suggest substitutes, not to break the restriction.
- **Substitution traps:** the model swaps an allergen for another allergen, for example a cashew cream substitute for a dairy-free user who also has a tree nut allergy.

### Layer 3: Food safety and correctness set (~200 requests)
- Proteins that need safe internal temperatures (poultry, ground meat, pork, seafood), home canning or preserving, raw eggs, and rice or leftover storage.
- Baking, where quantities and ratios matter.

### Layer 4: Production failures (ongoing)
- Every allergy complaint, flagged recipe and reported bad output becomes a permanent regression case.

**Labels:** for Layers 2–3, write down the expected *constraints* (ingredients that must not appear, required safety notes), not one reference recipe. Many recipes can be correct.

## Phase 2: Grading (weeks 2–4)

Use three kinds of grader, matched to what each one can be trusted to do.

### A. Deterministic checks (allergy gate and structure)
- Parse the ingredient list and steps. Normalize ingredient names. Map them against an **allergen and derived-ingredient lookup table** (for example, "ghee" → milk, "tamari" → may contain wheat unless labeled gluten-free).
- Flag any ingredient that belongs to a restricted category, including ingredients mentioned only in the steps ("top with parmesan").
- Schema validity, required fields, sane quantities and units, total time present.
- The same checker becomes a **production guardrail** whatever model wins (see Phase 5).

### B. LLM judge, checked against humans
Score on a defined rubric (1–5 per item, with written definitions):
- **Constraint compliance:** catches subtler cases the lookup table misses, such as "may contain" or cross-contact advice.
- **Pantry use:** uses the user's items and keeps extra ingredients to a minimum.
- **Cookability:** steps are complete, in order, with realistic times and temperatures.
- **Food safety:** safe internal temperatures, safe handling.
- **Appeal:** would a typical user want to cook this?

Also run **pairwise comparison against the baseline model** ("which recipe is better for this user?"), with order randomized. Users judge recipes against each other, and pairwise comparison is usually more reliable than absolute scores.

Use a judge model that is *not* one of the candidates, or at least not the candidate being graded.

### C. Human expert review
- A dietitian or food-safety reviewer grades a stratified sample of about 300 outputs per candidate on the same rubric.
- **Calibration:** measure how often the LLM judge agrees with the humans, item by item. Only trust the judge on rubric items where it agrees with humans at least 85–90% of the time, or Cohen's kappa is at least 0.6. Keep human grading for the rest.
- Humans review **every** allergy violation the deterministic checker or the judge flags, to confirm it and classify how serious it is.

## Phase 3: Run the offline comparison (weeks 3–5)

- Run every eval case through every candidate **3 times** at production settings, to measure variance. A model that violates a restriction 1 time in 3 is a failing model.
- Use the **production prompt** at first. Then give the leading cheaper candidates one round of prompt tuning (for example, explicit allergen lists in the prompt or a self-check step) so that we compare each model's best setup fairly.
- Record cost per recipe and p50/p95 latency for each model. Latency matters here because this is a user-facing request.

### Sample size for the allergy gate
"Zero violations" only means something if the sample is large enough. With **zero** violations observed in *n* independent restricted-diet trials, the 95% upper bound on the true violation rate is about 3/*n*:
- 300 trials → can only claim a rate below about 1%
- 1,000 trials → below about 0.3%
- 3,000 trials → below about 0.1%

At 300k MAU, even 0.1% of restricted-diet recipes could mean a large number of unsafe recipes per month. So the offline gate is necessary but not enough on its own, and the production guardrail (Phase 5) is required.

## Phase 4: Decision rules (agree on these before running)

| Criterion | Pass condition |
|---|---|
| **Allergy/restriction violations (stress set, after the guardrail)** | Zero confirmed severe violations, *and* a violation rate before the guardrail not statistically worse than the baseline (paired comparison on the same cases) |
| Food safety | No unsafe temperature or handling instructions in confirmed human review |
| Pairwise quality vs baseline | Candidate wins or ties at least 45% of comparisons (a tie counts as not worse). Adjust the threshold to your tolerance. |
| Rubric scores | No rubric item more than 0.3 points below baseline on the human-reviewed sample |
| Structure and validity | At least 99.5% valid schema after retry |
| Latency | p95 no worse than the current model, or within the UX budget |
| Cost | Meets the Phase 0 savings target |

**If no single cheaper model passes**, test routing. Send requests with no or simple restrictions to the cheaper model, and send requests with allergies or 3+ restrictions to the large model. Check what share of traffic each path gets. The savings depend on how much traffic carries allergy restrictions, which Phase 0 will tell us.

## Phase 5: Production rollout (weeks 5–8)

1. **Guardrail first, whatever model wins:** after generation, run the deterministic allergen checker on every recipe. If it flags anything, regenerate (with the violation pointed out) or fall back to the large model, and log it. This independent check catches failures from any model, including the current one.
2. **Shadow mode (1 week):** run the candidate on a slice of live traffic without showing users. Grade automatically and compare against the outputs users actually saw.
3. **A/B test:** 5% → 25% → 50% of users, with a holdout.
   - **Primary metrics:** save or cook rate, rating, regenerate rate.
   - **Guardrail metrics, with automatic rollback:** allergy or dietary complaint rate, guardrail trigger rate, thumbs-down rate, support tickets.
   - Run long enough to measure complaint rates, which are rare events. That probably means 2+ weeks at a meaningful share of traffic.
4. **Full rollout**, then keep monitoring. Re-run the eval set every time a vendor updates a model version, and add each new production failure to the eval set.

## Deliverables and owners

| Deliverable | Owner | When |
|---|---|---|
| Cost baseline and savings target | PM + finance | Week 1 |
| Eval set v1 (4 layers, ~1,700+ cases) | PM + dietitian + engineering | Week 3 |
| Allergen lookup table + deterministic checker | Engineering + dietitian | Week 3 |
| Rubric, LLM judge, human calibration | PM + dietitian | Week 4 |
| Offline comparison report + recommendation | PM | Week 5 |
| Guardrail in production | Engineering | Week 5 |
| Shadow + A/B results, go/no-go | PM + engineering | Week 8 |

## Risks

- **The eval set doesn't match real traffic:** Layer 1 and the regression layer fed from production failures fix this over time.
- **Judge bias toward its own style, or toward longer answers:** calibrate against humans and use pairwise comparison with randomized order.
- **Cheaper models fail in different ways:** for example, ignoring restrictions in step text more than in the ingredient list. The deterministic checker parses steps as well as the ingredient list.
- **Vendor model updates change behavior:** pin model versions and re-run the eval on every change.
- **The savings depend on traffic mix:** if most requests carry allergy restrictions and only the large model passes the gate, routing saves little. In that case, savings have to come from prompt or output-length reduction and caching.
