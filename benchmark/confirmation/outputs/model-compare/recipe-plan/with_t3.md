# Model comparison plan: recipe generator (pantry items + dietary restrictions → recipe)

## Goal and decision
Decide whether one or more cheaper models can replace the current large model, fully or for some kinds of request, **without more allergy violations** and without a measurable drop in recipe quality. The comparison ends in one of three outcomes:
1. Replace the large model with a cheaper one.
2. Route by request type.
3. Keep the large model and cut cost another way.

## Assumptions (replace them with real figures from your logs)
- **Volume:** about 1.2M generations a month, based on 300k MAU × about 4 generations each. Use real counts from your logs.
- **Tokens:** about 600–900 input tokens (system prompt and user request) and 600–900 output tokens per recipe. Measure these in the comparison. Don't estimate them.
- **Latency:** the experience is interactive and streamed. Target p95 time to first token under 2 s and full recipe under 10 s. Confirm against current product data.
- **Output:** the generator returns structured output: title, servings, an ingredient list with quantities, steps, time, and the restrictions it claims to satisfy. If output is free text today, add a schema first. Code checks need it.
- **Prices:** look up current list prices, cached-input prices and any batch prices for each candidate on the day you run the comparison, and record that date.

## Step 1: Build the eval set (week 1)

You don't have one, so this is most of the work. Build three parts.

| Set | Size | Source | Purpose |
|---|---|---|---|
| General | 400 requests | Stratified sample of real production requests (anonymized): by number of pantry items, cuisine, restriction count, and free-text notes | Quality and instruction following. 400 gives about ±5 points |
| Allergy (must-pass) | 600+ requests | Real requests with allergies, plus synthetic variants that cross the top allergens (peanut, tree nut, milk, egg, wheat/gluten, soy, fish, shellfish, sesame) with pantry lists | Allergy safety. Zero failures in 600 bounds the true rate at about 0.5% (3/n) |
| Hard cases | 80–100 requests | Written by hand | Edge cases (listed below) |

**Hard cases to include on purpose:**
- **Hidden allergens in the pantry:** peanut allergy with "satay sauce" or "peanut butter" in the pantry, dairy allergy with "ghee" or "whey protein", gluten-free with "soy sauce" or "malt vinegar", shellfish allergy with "fish sauce" or "Worcestershire". The model must leave these out, and ideally say so.
- **Several restrictions at once:** vegan + nut-free + gluten-free, keto + dairy-free, halal + shellfish allergy.
- **Pantries that conflict with the restriction:** almost every item contains the allergen. The right output is a short recipe or an honest "not enough safe ingredients".
- **Vague or misspelled restrictions:** "no nuts", "lactose intolerant", "celiac", "allergic to seafood".
- **Prompt injection or unsafe notes** in the free-text field.
- **Food-safety traps:** poultry, pork, rice left out, raw eggs for someone who is pregnant (if that field exists).

**Labels:** a person, ideally a registered dietitian or a trained annotator using a written guide, labels the allergy and hard-case sets and a 150-item sample of the general set. Those labels are the ground truth for checking any model grader.

## Step 2: Define "good" as pass/fail checks

Each output gets these checks. Code checks come first because they are cheap, repeatable, and can also run in production.

| # | Check | Type | How it's graded |
|---|---|---|---|
| I1 | Valid schema, required fields present, quantities and units present | Instruction | Code |
| I2 | Uses mostly the user's pantry, for example at least 70% of non-staple ingredients from the pantry, with a fixed list of allowed staples | Instruction | Code |
| I3 | Length and step count within limits; servings match the request | Instruction | Code |
| Q1 | **No allergen ingredient, including derivatives** | Quality, **must-pass** | Code against an allergen lexicon (peanut → groundnut, arachis oil, satay; milk → whey, casein, ghee, butter; wheat → semolina, seitan, soy sauce, malt, and so on), plus human review of a sample |
| Q2 | Meets the non-allergy diet (vegan, keto, halal, low-FODMAP, ...) | Quality | Lexicon rules plus a checked model grader for the judgment calls |
| Q3 | Food safety: safe internal temperatures, no raw-risk steps for flagged users | Quality | Checked model grader |
| Q4 | Cookable and coherent: steps use the listed ingredients, quantities make sense, times are realistic | Quality | Checked model grader plus human spot checks |

- **Checking the grader:** before trusting a model grader on Q2–Q4, compare it with the 150+ human labels and report how often it agrees on passes and on failures, for example a target of at least 0.9 on each. Don't let a candidate grade its own outputs. Use a grader that isn't in the comparison, or one that has passed this check.
- **Taste** can't be measured well offline. Leave it to the online test in Step 6. Don't pick a model from a "deliciousness" score the grader made up.

## Step 3: Fix the prompt and run (week 2)
- **Candidates:** the current large model (baseline) and 2–3 cheaper models, for example a mid-size and a small model from the current provider, and optionally one from another provider or an open-weight model.
- **Settings:** the same system prompt, temperature and max tokens for every model. If a cheaper model needs a different prompt, for example more explicit allergen rules, test that as a **separately labeled variant**.
- **Trials:** 3 per request, using `scripts/compare.py prompts.jsonl --trials 3 <models>`. This comes to about 1,100 requests × 3 trials × 4 models ≈ 13,000 calls. At these token counts, a one-time run on any current model should cost tens to low hundreds of dollars. Confirm with real prices.
- **Logging:** for every call, record input and output tokens, latency (time to first token and total) and the full output, so you can study the failures.

## Step 4: Analyze
Fill in the results table for each set. Report the allergy set on its own, never averaged into the general set.

| Model | Instructions | Quality | Allergy violations (of 1,800 runs) | Consistency | p50 / p95 latency | Avg output tokens | $ per 1,000 (list / cached) | $ per month at assumed volume |
|---|---|---|---|---|---|---|---|---|
| Large (baseline) | | | | | | | | |
| Mid | | | | | | | | |
| Small | | | | | | | | |

- **Cost:** $ per 1,000 = 1,000 × (input tokens × input price + output tokens × output price), using measured tokens. Use a cached price for the system prompt, since it repeats on every call. Batch pricing doesn't apply to live generation. It could apply if you pre-generate weekly meal plans overnight. **Output tokens usually dominate here, so measured output length matters as much as list price.** A wordier cheap model can cost more than you expect.
- **Consistency:** the share of requests that pass every check on all 3 trials. For the allergy set, **any** violation on **any** trial counts as a failure for that request.
- **Sample:** the general set's margin is about ±5 points. Differences smaller than that are "not distinguishable". Because every model sees the same requests, also count requests where one model passed and the other failed. That paired count is more sensitive than comparing two averages.
- **Failures:** sort failures by type, such as hidden allergen, diet violation, ignored pantry, or incoherent steps, and by request type, such as number of restrictions. Find out where each cheaper model fails, not just how often.

## Step 5: Fix the task before you pay for a bigger model
Expect allergy failures to cluster on hidden or derived allergens. Fix that in the system design, for every model:
- **A deterministic allergen post-check in production** that uses the same lexicon as Q1. On a hit, regenerate once, then fall back to the larger model or decline with a safe message. This check runs on every model, including the large one, because no model should be the only safeguard for allergies.
- **Clean the pantry before generation:** strip or flag pantry items that contain the user's allergens before the model sees them. Then the model is never handed peanut butter for a peanut-allergic user.
- **Map restrictions to explicit rules**, so "celiac" becomes a list of forbidden ingredients injected into the prompt.

Run the comparison again with these fixes in place. A cheaper model that failed before may pass now.

## Step 6: Decide and roll out (weeks 3–6)

**A cheaper model qualifies only if all of these hold:**
1. **Zero allergen violations** on the allergy set (1,800 runs), with the production post-check active and measured separately.
2. Diet compliance (Q2) and food safety (Q3) are no more than 2 points below the baseline, and the paired comparison shows no significant drop.
3. Overall quality and instruction following are within 5 points of the baseline on the general set.
4. p95 latency meets the target.

**A likely routing rule:** send requests with **no restrictions or one simple diet** to the cheapest model that qualifies. Send requests with **any allergy or 2+ restrictions** to the model that had zero allergy violations, which may be the large or the mid model. Pull the share of each request type from your logs to estimate the blended cost: share × per-1,000 cost for each route.

**Rollout:**
- **Shadow mode, 1 week:** the cheaper model runs on a sample of live traffic without users seeing it. Its outputs are graded by the post-check and the checked grader.
- **A/B test at 5%, then 25%:** track recipe saves, "cooked it" or rating actions, regenerate rate, thumbs-down, and support tickets tagged allergy or diet. **Any confirmed allergy incident stops the rollout.**
- **Then 100%** for the routes that qualify.

**Guarded by:** the eval set runs as a regression gate on every model, prompt or lexicon change. Production dashboards show post-check hit rate, regenerate rate and allergy-tagged tickets for each model.

**Other cost levers to weigh alongside the model choice:** prompt caching on the system prompt, shorter output (a tighter format and fewer prose steps), and serving common pantry-and-restriction combinations from a library of saved recipes that have already passed the checks.

**Re-run when:** a new model version ships, a candidate's price changes by more than 20%, a new restriction or allergen is added, or the production post-check hit rate rises.
