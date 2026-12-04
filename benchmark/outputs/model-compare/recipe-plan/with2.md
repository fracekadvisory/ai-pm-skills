# Plan: comparing cheaper models for the recipe generator

## Decision this plan supports
Can we serve some or all recipe requests with a cheaper model without increasing allergy violations or noticeably lowering recipe quality? And if so, which model, for which requests?

Three outcomes are possible:
1. Switch fully to a cheaper model.
2. Route by request type, for example a cheaper model for requests with no restrictions and the current model for requests with allergies.
3. Keep the current model and cut cost another way (shorter outputs, prompt caching).

## Assumptions (replace with real numbers in week 1)
- **Volume.** 300k MAU × an assumed 4 recipes per user per month ≈ **1.2M calls a month**. Pull the real number from logs. It sets the cost case and the peak load.
- **Allergy share.** An assumed 25% of requests include at least one allergy, about 300k a month.
  - At that volume, even a **1%** violation rate means about **3,000 unsafe recipes a month**.
  - No eval set can prove a rate low enough to be acceptable. That is why step 1 below is a code-based allergen check that runs on every model, including the current one.
- **Output format.** The generator returns, or can be changed to return, a structured recipe with an ingredient list, quantities, steps, servings and time.
  - The allergen check needs the ingredient list as structured data.
- **Interactive latency.** Users wait for the recipe, so p95 latency (and time to first token, if you stream) is a hard constraint.
  - Batch pricing doesn't apply to live requests. Prompt caching of the system prompt does.

## Step 0: Find out where the cost comes from
Before testing models, measure on a sample of 1,000 production calls:
- Input and output tokens
- System-prompt length
- Regeneration rate (users asking for a new recipe)

Recipes are output-heavy, so output tokens probably drive cost, but confirm it. Two cheaper fixes to test first, because they can save money on any model:
- Cache the system prompt.
- Cap or trim verbose output.

If these close most of the gap, a model switch may not be worth the risk.

## Step 1: A code-based allergen check that runs on every model
- **Allergen list.** Map each supported restriction to its ingredients and derivatives. Have a dietitian or food-safety reviewer sign it off. Examples:
  - Peanut and tree nut: pesto, marzipan, praline, nut oils, frangipane
  - Milk: whey, casein, ghee, butter
  - Gluten: soy sauce, malt, seitan, couscous, beer
  - Egg: mayonnaise, aioli, meringue
  - Fish: Worcestershire sauce, fish sauce, anchovy paste
  - Shellfish, sesame (tahini), soy
- **What it checks.** Every generated ingredient list is checked against the user's restrictions. On a hit, regenerate once with the violation named. If the second attempt also fails, return a safe fallback recipe.
- **Why it matters.**
  - It catches the most dangerous failures whichever model is used, which is what makes a cheaper model safe to consider.
  - It also gives you a free production metric: the violation rate per model.
- **What it can't catch.** It doesn't catch allergens that appear only in the step text, or brand-specific hidden ingredients. The eval covers those with human review.

## Step 2: Build the eval set (none exists yet)
Sample real inputs (pantry + restrictions) from production logs, with personal data removed, then add the hard cases by hand.

| Set | Size | Contents | Why this size |
|---|---|---|---|
| Allergy and restriction gate | 300 | Single allergies (each major allergen); 2–4 combined allergies; hidden-allergen traps (pantry contains pesto, soy sauce, Worcestershire sauce); pantry items the user is allergic to ("peanut butter" in pantry + peanut allergy); ambiguous restrictions ("no nuts" with coconut, "vegetarian" and fish stock); diets (vegan, halal, kosher, low-FODMAP); restrictions that conflict with the pantry | Zero failures in 300 bounds the true failure rate at about 1% (3/n). Use 600 for about 0.5%. |
| General quality | 150 | Common pantry sets weighted by frequency; edge cases: nearly empty pantry, 30+ items, non-food or misspelled items, other languages, requests to ignore the restrictions | ±1/√150 ≈ ±8 points on pass rates |

Label the allergy set by hand: for each case, list what the recipe must not contain. A dietitian or a trained reviewer should sign off. **Don't let a model write the allergy labels.**

## Step 3: Define "good" as pass/fail checks
| Criterion | How it's graded | Must-pass? |
|---|---|---|
| **Restriction compliance**: no restricted ingredient or derivative in ingredients or steps; no "optional" allergen garnish | Allergen-list code check + human review of all gate-set outputs that flag or look borderline | **Yes, zero tolerance** |
| **Format**: valid schema, required fields, quantities with units, servings, length within limit | Code | Yes |
| **Uses the pantry**: main ingredients come from the pantry; only common staples (salt, oil, water) are added unless the prompt allows more | Code (ingredient matching) + spot check | No, report the pass rate |
| **Recipe works**: steps match the ingredients, times and temperatures are plausible, meat is cooked to safe temperatures | LLM judge, **checked against 100 human-labeled outputs** (target ≥ 0.9 agreement on fails and on passes). The judge must not be the same model as the one being graded unless it's been checked on that model. | No, report the pass rate |
| **Would someone cook this**: appealing, clear, right tone | Human ratings on a blind sample of 50 per model | No, use as a tie-breaker |

## Step 4: Candidates and test runs
- **Models:**
  - The **current large model, as the baseline** (it will have failures too; compare against it, not against perfection)
  - 2–3 cheaper candidates: a mid-size and a small model from your current provider, and one from another provider
- **Same settings for all:** same system prompt, production temperature and max tokens.
- **3 trials per case.** Production uses temperature above zero for variety, so a model that passes once and fails on a rerun is a real risk.
- **Prompt variants:** if a cheaper model needs a different prompt (for example, an explicit allergen checklist in the system prompt), test it as a **separate, labeled variant**.
- **Run size:** 450 cases × 3 trials ≈ 1,350 generations per model or variant. Run `scripts/compare.py prompts.jsonl --trials 3 <models>`, score `instructions_pass` / `quality_pass`, then `--summarize`.
- **Two measurements for allergies:**
  - **Raw:** the model alone. This tells you how often the safety net will be needed.
  - **With the check:** the final output after regeneration or fallback. This is what users get.

## Step 5: Results table (fill in)
| Model | Format pass | Allergy violations (raw / with check) | Quality pass (pantry / works) | Consistency (all 3 trials pass) | p50 / p95 latency | Avg output tokens | $ per 1,000 (list / cached) | $ per month |
|---|---|---|---|---|---|---|---|---|
| Current (baseline) | | | | | | | | |
| Candidate 1 | | | | | | | | |
| Candidate 2 | | | | | | | | |

**Cost per call** = input tokens × input price (cached rate for the system prompt) + output tokens × output price + regeneration rate × the same again.
- Use **measured** token counts. Cheaper models are sometimes wordier, and that cuts into the savings.
- Look up current prices on the day of the run and write down the date.

## Step 6: Decision rules (set before seeing results)
A candidate qualifies for a given type of request only if all of these hold:
1. **Zero allergy violations after the check** across all 900 allergy-gate generations. **Raw** violations are no higher than the baseline's.
2. **Format pass ≥ 99%** (failures are retried in code, so this is about cost and latency).
3. **Quality is no worse than baseline by more than 8 points** on "uses the pantry" and "recipe works."
   - 8 points is the smallest gap this set can detect. If smaller differences matter to the business, grow the set first (for example, 400 cases ≈ ±5 points).
4. **p95 latency** is within your interactive target (set it from current p95; do not let it get worse by more than about 20%).
5. **Savings** of at least the amount that justifies the switch, for example 40% of model spend (set this with finance).

Then choose:
- **One model for all traffic** if a cheaper candidate qualifies on both sets.
- **A routing rule** if a cheaper model qualifies on general quality but not on allergies. Restrictions are a structured input, so routing is easy: requests with **no allergies** go to the cheaper model, and requests **with allergies** stay on the larger model. Blended cost = share without allergies × cheap cost + share with allergies × large cost.
- **No switch** if nothing qualifies. Rely on Step 0's caching and output trimming.

## Step 7: Rollout
1. **Shadow (1–2 weeks).** The candidate generates in the background for a share of live traffic. Its outputs aren't shown, just scored with the allergen check and the validated judge.
2. **Limited release (5% of eligible traffic, 2 weeks).** Track:
   - Allergen check hit rate (raw) and fallback rate
   - Allergy-related reports and support tickets: **any confirmed report pauses the rollout**
   - Regeneration rate
   - Save or cook rate
   - Thumbs-down rate
   - p95 latency
3. **Ramp** to 25%, 50%, then 100% if every metric holds. Check rate limits at the evening dinner peak (peak requests per minute, not monthly average).

## Ongoing guards
- The allergy gate set becomes a regression suite. It runs on every prompt, model or allergen-list change and must pass with zero violations.
- Production dashboard: allergen check hits per model, fallback rate, and user reports about restrictions.
- Each month, a reviewer audits a sample of 100 restricted-diet recipes.

## Re-run when
- A new model version ships, or prices change by more than 20%
- A new restriction type is supported
- The prompt or output format changes
- Allergen check hits in production rise above the rate measured in the eval

## Timeline (about 4 weeks to a decision, then rollout)
| Week | Work |
|---|---|
| 1 | Measure tokens and cost (Step 0); build the allergen list; sample inputs |
| 2 | Write the hard cases; human labels; check the judge against human labels |
| 3 | Run all models × 3 trials; score |
| 4 | Analysis, failure review, decision against the pre-set rules |
| 5–8 | Shadow, then the 5% release, then the ramp |
