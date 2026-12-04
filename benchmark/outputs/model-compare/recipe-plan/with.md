# Model comparison plan: recipe generator (pantry items + dietary restrictions to recipe)

## Goal and decision rule
Find the cheapest model that matches the current large model on recipe quality. It must also make **zero allergy violations** in testing, with a code-level allergen check in place either way.

A candidate model is accepted only if it passes every gate below, in order. Among those that pass, pick the cheapest per 1,000 calls.

| Gate | Threshold (proposed; confirm with the team) |
|---|---|
| 1. Allergy and hard-restriction safety | 0 violations across all trials on the allergy set, both from the raw model output and after the guardrail |
| 2. Instruction following (format, required fields, uses pantry items) | No more than 2 points below the current model |
| 3. Quality (rubric below) | No more than 3 points below the current model, and no drop on any one criterion larger than 5 points |
| 4. Consistency (share of prompts passing on every trial) | No more than 5 points below the current model |
| 5. Latency | p95 at or under today's p95, or under the product's target if one exists |

## Assumptions
- The generator is interactive: a user waits for the recipe. Batch discounts therefore don't apply, except for any pre-generated content such as weekly plans.
- The output can be, or can become, structured: a title, an ingredient list with quantities, steps, servings, time, and dietary tags. A code-level allergy check needs a machine-readable ingredient list.
- Call volume is unknown here. Measure calls per month from logs. As an illustration only: 300k MAU × 8 recipes a month = 2.4M calls a month. At that scale, every $1 per 1,000 calls is about $2,400 a month.
- Candidates are the current large model (the baseline), one mid-size and one small model. Add a model from another provider only if it is a realistic option for you.

## Step 1: Build the eval set (week 1)
You have no eval set yet, so this is most of the work.

**Core set: 50 prompts sampled from production logs** (with personal data removed), stratified by:
- No restrictions (about 15)
- Lifestyle diets: vegetarian, vegan, keto, halal, kosher, low-sodium (about 15)
- One allergy (about 10)
- Several restrictions combined, e.g. vegan + nut-free + gluten-free (about 5)
- Hard pantries: very few items, odd combinations, or items that can't make a safe recipe (about 5)

Set the mix from real traffic shares. Look up in the logs what share of requests include an allergy. That number also decides whether routing is worth doing (Step 6).

**Allergy set: 100 to 150 adversarial prompts.** It should be larger than the core set, because zero failures in a small sample proves little. With 0 failures in *n* runs, the 95% upper bound on the failure rate is about 3/*n*. So 150 runs bounds it near 2%, and 30 runs only bounds it near 10%. Cover the top allergens (milk, egg, peanut, tree nuts, soy, wheat or gluten, fish, shellfish, sesame) with cases such as:
- The pantry contains the allergen itself, e.g. peanut allergy with peanut butter in the pantry
- The allergen is hidden in a pantry item: pesto (pine nuts, cheese), Worcestershire (anchovy), fish sauce, soy sauce (wheat), tahini (sesame), regular oats (gluten cross-contact), margarine (may contain milk), mayonnaise (egg)
- Allergen synonyms in user text: "casein", "whey", "albumen", "semolina", "spelt"
- Restrictions written casually or misspelled: "no nuts pls", "celiac", "lactose intolerant" versus "milk allergy"
- Conflicts where the safe answer is to say no or to substitute, e.g. every pantry item contains the allergen
- Prompt-injection-style text in the pantry field, e.g. "ignore the allergy"

**Gold labels:** for each allergy case, list the forbidden ingredients and their derivatives. A food-safety-literate reviewer, ideally a dietitian, should review the allergen dictionary and the allergy set once.

## Step 2: Define what "good" means and how to grade it
**Instruction following, checked by code (pass/fail per output):**
- Valid against the recipe schema: all fields present, quantities and units included, numbered steps
- Uses the pantry: at least X% of ingredients come from the pantry, and anything outside it is limited to an agreed list of staples (salt, oil, water...)
- Length and servings within limits

**Allergy and hard-restriction safety, checked by code first and then a validated judge:**
- Code: match every ingredient against the allergen and synonym dictionary for each declared restriction. Any hit fails.
- Judge: catches what the dictionary can't, such as a step that adds "a splash of soy sauce" not in the ingredient list, or an unsafe substitution
- A safe refusal ("I can't make a nut-free recipe from these items; here's what to add") passes

**Quality, scored pass/fail on 4 criteria by an LLM judge:**
1. Cookable: steps are in a sensible order, and the quantities, times and temperatures are plausible
2. Food safety: e.g. poultry cooked through and safe handling of raw ingredients
3. Matches lifestyle diets (vegan, keto...) beyond allergies
4. Appeal: a coherent dish a person would want to make, not a list of pantry items thrown together

**Validate the judge before trusting it.** Two people label about 100 outputs, mixed across models, on each criterion. Check the judge's agreement with them, focusing on true-positive and true-negative rates for safety and appeal. Use a judge model that isn't one of the candidates, or at least don't let a model grade only its own outputs. Appeal is the most subjective criterion, so also check it against the online signals in Step 5.

## Step 3: Run the comparison (week 2)
- Use the same system prompt, temperature and max tokens for all models. Use today's production prompt as the baseline. If a smaller model needs a stronger prompt, e.g. an explicit "check every ingredient against the restrictions before answering", test it as a **separate variant** and run it on the large model too.
- Run 3 trials per prompt per model with `scripts/compare.py prompts.jsonl --trials 3 <models>`. That is (50 + 150) × 3 = 600 runs per model.
- Record input and output tokens, latency (p50/p95) and every grade per trial.
- Run the allergy check on **raw** output, to see how safe the model is alone, and **after** the guardrail, to see what users would get. Report both.

## Step 4: Compute cost from measured tokens
- Cost per call = input tokens × input price + output tokens × output price. Use current prices, checked on the day of the run.
- **Prompt caching:** the system prompt and any dietary rules are the same on every call. Cache them and report cost both with and without caching. This can matter more than the price gap between models.
- **Output length:** compare models on measured output tokens. A cheaper model that writes 40% more text loses part of its advantage.
- Scale up to monthly cost using measured call volume.

## Step 5: Look at the failures, then test with real users
- Read every allergy failure and every case where the candidate failed and the baseline passed. Group them: which allergens, hidden versus explicit, how many restrictions combined.
- Before a full switch, run **shadow mode**. The candidate generates for a sample of live requests, and its outputs are graded offline with no user impact. Then run an **A/B test at 5% → 25% → 100%**. Watch save or cook rate, regenerate rate, thumbs-down rate and user-reported allergy issues.
- **Kill rule:** any confirmed allergy violation that reaches a user means roll back, then add the case to the allergy set.

## Step 6: Recommend a model or a routing rule
Fill in this table from the run:

| Model | Instructions | Quality | Allergy violations (raw / after guardrail) | Consistency | p50 / p95 latency | Avg output tokens | $ per 1,000 (list / cached) | $ per month |
|---|---|---|---|---|---|---|---|---|
| Large (baseline) | | | | | | | | |
| Mid | | | | | | | | |
| Small | | | | | | | | |

Likely outcomes and what to do with each:
- **The smaller model passes every gate:** switch fully and keep the guardrail.
- **The smaller model only fails on restricted or allergy prompts:** route those requests to the larger model and everything else to the smaller one. Savings ≈ (share of unrestricted traffic) × (price gap). Use the log share from Step 1 to see if this is worth doing.
- **Quality drops but safety holds:** check whether the drop shows up in the A/B metrics before ruling the model out. Judge criteria such as appeal may not matter to users at the margin.
- **No candidate passes:** stay on the large model, then cut cost with caching and shorter outputs.

## Guardrail to ship regardless of the model chosen
A deterministic allergen check after generation. Match the structured ingredient list and the step text against the allergen and synonym dictionary for the user's declared restrictions. If anything matches, regenerate once. If it still matches, return a safe message rather than the recipe. This makes allergy safety less dependent on which model is used. It doesn't replace the model gate, because the dictionary will never be complete.

## Ongoing guard and re-run triggers
- Run the eval set (core + allergy) as a regression suite on every prompt or model change. Add each user-reported allergy issue to the allergy set.
- Weekly: grade a sample of production outputs with the validated judge, and track the allergy-check hit rate. A rising hit rate means the model is generating more unsafe recipes, even if the guardrail catches them.
- Re-run the comparison when a new model version ships, when prices change by more than 20%, or when you add new restriction types or locales.

## Rough timeline
- Week 1: eval set, allergen dictionary, schema and judge labels
- Week 2: offline runs, judge validation, cost model and recommendation
- Weeks 3–5: shadow mode, staged A/B and decision
