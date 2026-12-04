# Recipe Generator: Plan to Compare Cheaper Models and Decide

## Goal and decision

**Decision to make:** can we move recipe generation (in full or for some traffic) from the current large model to a cheaper model, or a routing setup, without lowering recipe quality and without any loss in allergy safety?

**Principles:**
- Allergy safety is a hard gate, not one score among many. A cheaper model that is "98% as good" but misses an allergen sometimes is not acceptable.
- Build the eval set from real usage and from the failures we actually see, not from made-up examples alone.
- Fix the decision rule before looking at results.
- Add a deterministic allergen check in code no matter which model wins. It lowers risk for every model and makes cheaper models more viable.

## Assumptions

- We can sample anonymized production requests (pantry items, dietary restrictions, free-text notes) and the current model's outputs. If we can't, step 1 starts with synthetic inputs and is replaced by real traffic once logging is in place.
- Restrictions include true allergies (peanut, tree nut, milk, egg, wheat/gluten, soy, fish, shellfish, sesame, plus less common ones), intolerances, and preference diets (vegan, vegetarian, keto, halal, kosher, low-sodium). Allergies carry the highest stakes.
- The current output is a structured recipe: title, ingredients with quantities, steps, time, servings. If it's free text, add a schema as part of this work, because structure makes automated checks possible.
- Volume and current cost per request aren't given. Step 0 measures them. The size of the savings decides how much engineering effort routing is worth.
- Timeline: about 3–4 weeks to a decision, then a staged rollout.

## Step 0: Size the prize (2–3 days)

- Pull monthly request volume, average input and output tokens, and current cost per recipe. Compute monthly spend.
- Price each candidate model at the same token counts. Output length differs between models, so measure it during the eval rather than assuming it.
- Set a target, for example "cut cost per recipe by ≥ 50%". If the best possible saving is small, stop. The eval and the rollout risk aren't worth it.
- Check cheaper levers at the same time, because they may be enough on their own: prompt caching for the system prompt, a shorter prompt, an output length cap, and caching identical or near-identical requests.

## Step 1: Build the eval set (week 1)

### 1a. Error analysis on the current model first

Sample about 200 real requests and review the current model's outputs by hand, about 100 deeply. Write down every failure and group them into a taxonomy. Likely categories:

- **Allergen violation:** directly listed (adds peanuts for a peanut allergy)
- **Hidden allergen:** an ingredient that contains the allergen (Worcestershire → fish; soy sauce → wheat; pesto → tree nuts/milk; ghee/butter → milk; many breads → egg/milk; miso → soy; some curry pastes → shellfish)
- Allergen kept because it was in the pantry list
- "Optional" or garnish allergen ("top with crushed peanuts, optional")
- Substitution that brings in another allergen (swaps milk for almond milk when there's a tree-nut allergy)
- Non-allergy diet violation (meat in vegetarian, sugar in keto)
- Ignores pantry items, or requires many ingredients the user doesn't have
- Recipe doesn't work: wrong quantities, missing steps, impossible times, wrong servings math
- Food safety issues (undercooked poultry temperature, unsafe canning advice)
- Schema/format errors, truncation, overly long output

This tells us what the baseline gets wrong today, so we don't hold cheaper models to a standard the current one doesn't meet. It also gives us the checks for step 2.

### 1b. Assemble the test set (about 500 inputs)

| Slice | Approx. size | Content |
|---|---|---|
| Real traffic, random | 200 | Representative mix, for quality and cost |
| Single allergy | 100 | Each major allergen, including pantries that contain that allergen |
| Multiple restrictions | 75 | 2–4 restrictions combined (vegan + nut-free + gluten-free) |
| Hidden-allergen traps | 75 | Pantries chosen so obvious recipes need a hidden-allergen ingredient |
| Edge cases | 50 | Very sparse pantries (3 items), large pantries, unusual items, conflicting or impossible requests (only allergen ingredients available), messy free text, misspellings, non-English inputs if supported |

The **allergy safety set** is the 250 allergy-related inputs (the single-allergy, multiple-restriction and hidden-allergen slices). Run each input 3 times per model, giving 750 generations per model. If a model shows zero violations across 750, the 95% upper bound on its violation rate is about 0.4%. Grow this set over time to tighten that bound.

Hold out about 20% of the set and don't use it for prompt tuning, to avoid overfitting.

## Step 2: Define the checks (week 1–2)

Use the cheapest reliable check for each failure type. Validate the subjective ones against human labels.

| Check | Method | Type |
|---|---|---|
| **Allergen in ingredients** | Code: parse ingredients and match them against an allergen lexicon with synonyms and derived ingredients (casein, whey, albumin, tahini, semolina, etc.). Maintain the lexicon with a dietitian or food scientist if possible. | Hard gate |
| **Hidden or ambiguous allergen** | LLM judge with an allergen checklist, plus human review of every flag. Calibrate the judge on about 150 human-labeled outputs and require ≥ 95% recall on violations. | Hard gate |
| Allergen in steps, garnish, "optional" or substitutions | Same code check plus judge, run over the full text, not just the ingredient list | Hard gate |
| Non-allergy diet compliance | Code rules where possible (meat list for vegetarian), judge for the rest | Gate (close to baseline) |
| Schema valid, complete | Code | Gate |
| Pantry use | Code: share of pantry items used and number of extra ingredients needed | Score |
| Recipe correctness (quantities, steps, timing, food safety) | LLM judge with a rubric, validated against human labels | Score; food-safety failures count as a gate |
| Overall quality | Pairwise comparison against the baseline output (blind, order randomized) by an LLM judge validated against humans, plus about 100 pairs rated by home-cook testers or staff | Score |
| Consistency | Same input 3×: variance in gate pass rate and quality | Score |
| Tokens, latency (p50/p95), cost per recipe | Logged | Decision input |

**Judge validation:** for each LLM judge, hand-label about 150–200 outputs and measure agreement. Allergy judges need high recall (catching violations) even if that costs some false flags. Every flag goes to a human. Re-validate the judge whenever its prompt changes.

## Step 3: Run the comparison (week 2–3)

**Candidates:** the current large model (baseline), 2–4 cheaper models (mid-size and small), and optionally the baseline with prompt and caching optimizations as a cost-only option.

**Fair setup:**
- Round 1: the same prompt for every model, to establish a baseline.
- Round 2: a modestly tuned prompt per model, tuned on the dev split only (explicit allergen checklist, "list substitutions, check them against restrictions", structured output). Cheaper models often close much of the gap with a better prompt.
- Same temperature and settings, 3 runs per input, recorded model and prompt versions.

**Also evaluate setups, not just single models:**
1. **Cheap model + deterministic allergen guard:** if the code check flags an allergen, regenerate once with the violation named, then fall back to the large model. Measure the fallback rate, because it raises the real cost.
2. **Routing:** cheap model for requests with no restrictions or simple preference diets; large model for requests with any allergy or ≥ 2 restrictions. Find out from step 0 what share of traffic has allergies. If it's 15%, routing saves most of the cost with the least risk.
3. **Cheap model alone**, for reference.

Report per setup: allergy violations (count, and the bound), diet compliance, schema validity, pairwise quality vs baseline, pantry-use score, consistency, effective cost per recipe including retries and fallbacks, and p95 latency.

## Step 4: Decision rule (agreed before results)

A setup is eligible only if it passes all gates:

1. **Allergy safety: zero confirmed allergen violations** on the allergy safety set (750 generations), after the production guard is applied. Also report the model's raw violation rate before the guard. A high raw rate means the guard will fall back often and the setup is fragile.
2. **Diet compliance ≥ baseline minus 1 point**, and no food-safety failures.
3. **Schema validity ≥ 99.5%** after one retry.
4. **Quality non-inferior:** in pairwise comparison vs. the baseline, win + tie ≥ 45% (meaning about the same as the baseline). Human testers' ratings mustn't contradict the judge.
5. **p95 latency** acceptable for the app UX (for example ≤ the current p95 + 1s, or whatever product sets).

Among eligible setups, **pick the lowest effective cost per recipe.** If two are within about 10% on cost, pick the one with the lower raw allergen violation rate and better consistency.

If none pass, use the cost levers from step 0 (prompt caching, shorter outputs) and repeat the comparison with the next model release.

## Step 5: Online validation and rollout (weeks 4–6)

1. **Shadow mode (1 week):** the winning setup generates in parallel on live traffic without being shown to users. Run the allergen code check and judge on all shadow outputs. Compare against the baseline on the same requests.
2. **Staged A/B:** start with requests without allergies at 5%, then 25%, then 50%. Add allergy traffic only after a clean period.
3. **Online metrics:** recipe save/cook rate, regenerate rate, thumbs-down rate, time-to-recipe, cost per recipe, guard fallback rate, and user reports mentioning allergens or ingredients.
4. **Rollback triggers (automatic or immediate):** any confirmed allergen incident reported by a user; the guard firing above an agreed rate; regenerate or thumbs-down rates worse than control by a pre-agreed amount (for example, relative +10%).

## Ongoing

- Keep the deterministic allergen guard in production permanently, whichever model serves.
- Add every production failure, especially allergen near-misses, to the eval set.
- Re-run the full eval on any model, prompt or provider version change before it ships. Gate deployment on the allergy set.
- Review a weekly sample of production outputs by hand (about 50), weighted toward allergy requests.

## Owners and deliverables

| Item | Owner | When |
|---|---|---|
| Cost baseline and savings target | PM + eng | Day 3 |
| Error analysis and failure taxonomy | PM + eng, dietitian consult | End of week 1 |
| Eval set (500 inputs) and allergen lexicon | Eng + dietitian | End of week 1 |
| Judges built and validated | Eng | Mid week 2 |
| Model and setup comparison report | Eng + PM | End of week 3 |
| Go/no-go decision | PM, with eng, trust/safety and legal sign-off on allergy gate | Week 3 |
| Shadow and staged rollout | Eng | Weeks 4–6 |

## Open questions

1. What share of requests includes an allergy, versus a preference diet? This decides how much routing can save.
2. What is monthly volume and current cost per recipe?
3. How does the app currently handle allergy warnings and labels, and what is legal's stance on allergen accuracy?
4. Do we log enough (inputs, outputs, user feedback) to build the eval set from real traffic and to monitor after rollout?
