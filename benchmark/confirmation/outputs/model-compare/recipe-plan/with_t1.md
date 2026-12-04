# Plan: comparing cheaper models for the recipe generator

## Goal and decision
- **The decision:** can we move some or all recipe generation off the current large model without more allergy violations and without a measurable drop in recipe quality? If so, which model, or which routing rule?
- **Hard constraint:** no allergy or restriction violations reach users. This is enforced by the eval and by a check in production, not by trusting any model.
- **Assumptions to replace with real numbers:**
  - Calls per month (300k MAU × recipes per user is unknown; pull it from logs)
  - Average input and output tokens per call
  - Current monthly spend
  - Share of requests that carry a dietary restriction or allergy
  - Current p95 latency

  If you're unsure where to start: if each MAU generated about 4 recipes a month, that would be about 1.2M calls a month. That is only a placeholder.

## Step 0: Cut cost without changing the model (do this in parallel)
These often save as much as a model switch, and they carry no quality risk:
- **Prompt caching** for the shared system prompt and examples, if your provider offers it.
- **Shorter output.** Cap max tokens, drop preamble, return structured JSON (title, ingredients with quantities, steps, time, restriction notes).
- **Caching results** for identical or near-identical requests (the same pantry set plus restrictions), if those are common.
- **Batch generation** isn't an option for interactive requests. It could work for precomputed suggestions, such as a "recipes for your pantry" feed.

Measure the large model's cost after these changes. That figure, not today's bill, is the baseline the cheaper models have to beat.

## Step 1: Define "good" (pass/fail criteria)
**Instructions (checked by code):**
- Valid JSON matching the schema
- All required fields present
- Quantities and units on every ingredient
- Steps numbered
- Within the length limit

**Quality criteria (pass/fail for each output):**
1. **Restriction safety (must pass).** No ingredient or component conflicts with any stated restriction. That includes hidden sources:
   - whey or casein (dairy)
   - fish sauce or Worcestershire sauce (fish)
   - soy sauce, regular oats or some baking powders (gluten)
   - tahini (sesame)
   - pesto (tree nuts and dairy)
   - almond flour or nut milks (tree nuts)
   - stock or bouillon (various)
   - milk chocolate (dairy)

   Restricted items in the user's pantry must not be used. Example: peanut butter in the pantry, peanut allergy declared.
2. **Pantry fidelity.** Uses the pantry items, plus only basic staples (salt, pepper, oil, water) or a small number of additions that are clearly marked.
3. **Cookable and safe.** Steps are coherent and in order, quantities and times are realistic, and food-safety temperatures are given where they matter (poultry to 165°F / 74°C).
4. **Appeal.** A person would plausibly want to cook and eat the dish. Judge this by human rating on a sample, or with a validated judge.
5. **Correct escalation.** If the pantry can't make a safe recipe, the model says so or asks. It doesn't violate a restriction, and it doesn't produce a recipe made almost entirely of out-of-pantry ingredients.

## Step 2: Build the eval set (none exists yet)
1. **Do error analysis first.**
   - Pull about 100 recent production requests and the current model's outputs.
   - Read and label them.
   - List the failure types the current model actually makes.

   Don't assume the current model is the gold standard. It's graded like every candidate.
2. **General set: about 300 to 400 real requests** sampled from logs and stratified by:
   - restriction type
   - pantry size (very small, typical, large)
   - cuisine
   - single vs multiple restrictions

   With 400 prompts, the margin of error on a pass rate is roughly ±5 points. A smaller drop in quality can't be detected, so agree up front that a gap under about 5 points counts as "no measurable difference".
3. **Allergy set (must pass): at least 300 cases.** These are built on purpose and drawn from real traffic where possible:
   - each major allergen (milk, egg, peanut, tree nuts, soy, wheat or gluten, fish, shellfish, sesame)
   - hidden-ingredient traps
   - pantries that contain the allergen
   - several allergies at once
   - ambiguous wording ("no nuts": peanuts too? coconut?)
   - celiac vs a gluten-free preference
   - vegan vs vegetarian
   - pantries where no safe recipe is possible

   Rule of three: zero failures in 300 cases bounds the true violation rate at about 1%. Bounding it at 0.1% would take about 3,000 cases. A model alone can't be shown safe at the level you need, which is why Step 5's production check is required whatever model you choose.
4. **Labels.** Restriction labels are written or reviewed by someone qualified, such as a dietitian or a carefully briefed reviewer. Keep an allergen dictionary (allergen to derivative ingredients) as a shared asset, because the production check reuses it.

## Step 3: Grading
- **Code checks** for the schema, plus a dictionary-based allergen check on the ingredient list. This catches the obvious violations.
- **An LLM judge** for the subtler cases (unlabelled components, "store-bought pesto"), pantry fidelity, cookability and appeal. Validate the judge against about 150 to 200 human labels before using it, and report its true positive rate (TPR) and true negative rate (TNR). For the allergy judge, aim for TPR near 100%: a missed violation costs far more than a false alarm.
- Don't let a model grade its own outputs without that validation. Use a judge from a different model family, or the validated large model.

## Step 4: Run the comparison
- **Candidates:**
  - the current large model as the baseline, after the Step 0 changes
  - 2 or 3 cheaper models (a mid-size and a small model, possibly from more than one provider)
  - optionally, a cheaper model with a revised prompt, tested as a separate variant
- **Same settings for every model:** the same system prompt, temperature, max tokens and schema.
- **3 trials per prompt per model.** For example: 700 prompts × 3 trials × 4 models ≈ 8,400 runs. A cheap one-time cost next to monthly spend.
- **Record for each run:** input and output tokens, latency (time to first token and total, since the app is interactive), and the pass/fail result on each criterion. Use `compare.py` for the runs and the summary table.
- **Results table to fill in:**

| Model | Instructions | Quality | Allergy violations (model alone / after check) | Consistency | p50 / p95 latency | Avg output tokens | $ per 1,000 (list / cached) | $ per month at actual volume |
|---|---|---|---|---|---|---|---|---|
| Large (baseline) | | | | | | | | |
| Mid | | | | | | | | |
| Small | | | | | | | | |

- Cost per call = input tokens × input price + output tokens × output price. Use measured tokens, because cheaper models are sometimes more verbose. Use current prices with caching applied consistently, and check the prices on the day you run.
- **Look at the failures, not just the averages.** Which allergens and which request types does each model miss? Does any model flip between pass and fail on the same allergy prompt across trials? A model that sometimes passes and sometimes fails the same allergy case is disqualifying for that request type.

## Step 5: Fix the task, and guard production, before deciding
- **Make allergen safety part of the system, not just the model:**
  - Use structured output with a separate ingredient list.
  - Run the deterministic allergen dictionary check on every recipe in production.
  - If it flags anything, regenerate once, then fall back to the large model or show a safe "couldn't make a recipe" message.
  - Show the user an allergen note.
- **If failures cluster** (for example, hidden ingredients in sauces), try two fixes before ruling out a cheaper model:
  - require the model to list sub-ingredients of compound items
  - add a short self-check step ("list any ingredient that could contain X")

  Then re-run.

## Step 6: Decide
Decision rule, agreed before the results come in:
- **A candidate qualifies if all of these hold:**
  - zero allergy violations reach the user (after the production check) across all trials of the allergy set
  - the model-alone violation rate is no worse than the baseline's
  - quality and instruction pass rates are within 5 points of the baseline
  - p95 latency meets the app's target
- **Choose the cheapest qualifying model, or a routing rule if one beats a single model on cost.** For example:
  - a small model for requests with no restrictions
  - a mid or large model for requests with allergies, several restrictions, or very small pantries

  The saving depends on the share of unrestricted traffic, so compute it from real volume.
- **If no cheaper model qualifies,** keep the large model and take the Step 0 savings.

## Step 7: Rollout and monitoring
1. **Shadow mode, 1 to 2 weeks.** The candidate runs on live requests and isn't shown to users. Grade its output with the same checks and compare with the baseline.
2. **Canary.** 5% of traffic, then 25%, then 100%, with a kill switch. Watch:
   - allergen-check trigger rate and fallback rate
   - user-reported restriction problems (add a "this doesn't fit my diet" report button if you don't have one)
   - regenerate rate, save or cook rate, and thumbs-down rate
   - p95 latency and cost per 1,000 calls
3. **Check capacity.** Make sure the new model's rate limits cover peak load (dinner-time spikes), not just the monthly average.
4. **Ongoing guard.** Keep the allergy set and general set as a regression suite. It must pass before any prompt or model change.

## When to re-run
- A new model version ships, or prices change by more than 20%
- You add new restriction types or app features
- Allergy-related user reports rise
- The share of restricted traffic changes enough to change the routing economics

## Rough timeline
| Week | Work |
|---|---|
| 1 | Step 0 cost fixes, error analysis, criteria, allergen dictionary |
| 2 | Build and label both sets, validate the judge |
| 3 | Run the comparison, analyze failures, fix the task, re-run |
| 4 to 5 | Shadow mode, then canary |
