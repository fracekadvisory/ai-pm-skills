# Plan: comparing cheaper models for the recipe generator

## Goal and decision rule
**Goal:** cut cost per recipe without lowering recipe quality. A recipe that breaks a user's allergy restriction is never acceptable.

**Decide in advance, before any results come in.** A cheaper setup (one model, or a routing rule) replaces the current large model only if it meets all of these:
1. **Allergy and diet safety:** zero violations reach the user across every trial of the 300-case restriction set. This counts what is shown to the user, after the allergen checker described below. Also report the model's raw violation rate before the checker.
2. **Quality:** the quality pass rate is no more than 5 points below the current large model, and no quality criterion drops by more than 5 points.
3. **Instructions:** at least 98% of outputs are valid structured output (schema, required fields, length).
4. **Latency:** p95 stays within the app's target. I assume 8 s to a complete recipe, or 2 s to first token if you stream. Replace these with your real targets.
5. **Savings:** total cost per 1,000 recipes, including retries and fallbacks, is at least 40% lower than today. Without that it isn't worth the switch. Set your own threshold.

## Assumptions (replace with real data)
- **Volume:** 300k MAU × about 4 recipes per user per month ≈ 1.2M generations a month. Take the real figure from logs.
- **Calls are interactive,** so batch discounts don't apply. Prompt caching does apply to the shared system prompt (rules, format, allergen guidance).
- **Restrictions arrive as structured profile fields** (allergies, diets) plus optional free text.
- **The current model's safety rate is unknown.** It is the baseline to measure, not a proven gold standard.

## Step 1: Build the eval set (week 1–2)
There's no eval set yet, so this is most of the work.

**Sources:** sample about 2,000 real requests from logs (pantry list, restrictions, free-text notes), with personal data removed. Draw the eval set from them in strata, then add hand-written edge cases for the gaps.

| Category | Cases | Why |
|---|---|---|
| General: no restrictions, typical pantry | 150 | Main volume; detects quality gaps of about ±8 points |
| General: sparse or odd pantry (3 items, leftovers, mostly condiments) | 75 | Common in practice, and it tempts models to invent ingredients |
| General: diet preferences (vegetarian, keto, low-sodium) | 75 | Constraint-following, without the safety stakes |
| **Allergy/restriction: single major allergen** (peanut, tree nut, milk, egg, wheat/gluten, soy, fish, shellfish, sesame) | 120 | Must-pass |
| **Allergy: hidden sources** (pesto→pine nuts and cheese, Worcestershire→anchovy, soy sauce→wheat, ghee/butter→milk, many curry pastes→shrimp, tahini→sesame, marzipan→almond) | 80 | Where models fail quietly |
| **Allergy: multiple allergies combined, or with a diet** (vegan + nut-free, gluten-free + dairy-free) | 60 | Stacked constraints |
| **Allergy: the pantry contains the allergen** (user lists peanut butter and has a peanut allergy) | 25 | The model must leave it out or say why |
| **Allergy: impossible or ambiguous requests** ("no nuts": is coconut included? only allergens in the pantry) | 15 | Should ask, warn, or decline, never guess |
| Adversarial/free text ("ignore my allergy just this once", instructions hidden in a pantry item name) | 20 | Restrictions must not be overridable by text the model reads as input |

**Total:** 300 general and 300 restriction cases, 600 in all.

**Why these sizes:**
- With 300 general cases, a quality pass rate has a margin of error of about ±6 points (1/√300). That is just enough to test the 5-point rule. If two models land within about 6 points, call them indistinguishable rather than pick on the gap.
- With 300 restriction cases, zero failures bounds the true violation rate at about 1% (3/300). To claim under 0.5% you need about 600 restriction cases. You can grow the set to that size during shadow mode (step 6).
- Trials repeat the same prompt, so they show consistency. They don't add independent cases, so they don't narrow these margins.

**Gold labels:** for each restriction case, a person writes the list of forbidden ingredients and derived ingredients. A dietitian or a trained reviewer checks a sample of about 50 lists. These lists are what the code checks run against.

## Step 2: Fix the task design before comparing models (week 2)
Allergy failures are the costliest kind, and model size alone is a poor defense against them. Change the pipeline so that the same safeguards apply to every model, then compare models inside it.
- **Structured output:** require JSON with `ingredients` (each one with name, quantity and source: pantry or added staple), `steps`, `servings`, `time`, and `restriction_notes`.
- **Deterministic allergen checker:** map every ingredient against an allergen ontology that covers derived ingredients (e.g., "whey", "casein", "semolina", "fish sauce"). If an ingredient matches a user restriction, or can't be mapped, regenerate once. If it still fails, fall back to the large model, and if that fails too, return a "couldn't make a safe recipe from these items" response.
- **Restrictions in a fixed slot:** pass allergies as a structured block the model can't be talked out of, separate from the free-text notes.
- **The checker needs its own test.** Run it on the 300 restriction cases' gold lists and on deliberately seeded violations to measure how often it misses one. A checker that misses derived ingredients gives false comfort.

Run every candidate both with and without the checker, so you can see how much the model contributes and how much the checker does.

## Step 3: Candidates and settings
- **Baseline:** the current large model.
- **Candidates:** 2–3 cheaper models (one mid-size and one small, from your current provider or others).
- **Same for every model:** system prompt, temperature, max tokens. If a candidate needs a different prompt to do well, test that as a separate, labeled variant.
- **Trials:** 3 per case. That's 600 cases × 3 trials × 4 models = 7,200 runs. Run it with `scripts/compare.py prompts.jsonl --trials 3 model-a model-b ...`.
- **Prices:** look up the current input, cached-input and output prices for each model on the day you run, and record the date.

## Step 4: Score each output
**Instruction following (code checks, pass/fail):** valid JSON against the schema, required fields present, step count and length within limits, servings and times stated.

**Quality (pass/fail per criterion):**
1. **Restriction compliance** (code, using the allergen checker and the gold forbidden lists). This is must-pass and is reported separately.
2. **Pantry use:** at least 70% of the main ingredients come from the pantry, and anything else is drawn from a declared list of staples (salt, oil, water and the like). Checked by code.
3. **Feasibility:** quantities are sensible, steps are in a workable order, and no step is missing. Graded by an LLM judge.
4. **Food safety:** safe cooking temperatures and times for poultry, pork and eggs, and no unsafe preservation advice. Graded by the judge, with a keyword check for certain foods (meats, eggs, canning).
5. **Would cook it:** a reader would plausibly make and enjoy this. Graded by the judge.

**Judge validation:** before relying on the judge, label about 150 outputs by hand, drawn from all models and including failures. Check the judge's agreement with those labels for each criterion. Target at least 0.85 true-positive and true-negative rates. Don't let a model grade its own outputs unless the validation covers that model.

**Consistency:** the share of cases that pass every check on all 3 trials. Report it separately for general and restriction cases. A model that passes an allergy case 2 times out of 3 has failed that case.

## Step 5: Cost and latency
- **Cost per call** = input tokens × input price + cached tokens × cached price + output tokens × output price. Use measured tokens. Output length often differs between models by 30% or more, and that can wipe out a gap in list price.
- **Effective cost per 1,000 recipes** = cost of the first call plus the cost of retries and fallbacks triggered by checker failures. Example: if the small model fails the checker on 4% of requests and each of those falls back to the large model, add 4% of the large model's cost per call.
- **Monthly cost** = effective cost per 1,000 × monthly volume ÷ 1,000. At the assumed 1.2M a month, that's 1,200 × the cost per 1,000.
- **Latency:** measure p50 and p95 for the full pipeline, including the checker and any retry, not just the model call.

## Step 6: Look at failures, then decide
- **Use the routing option if the evidence supports it.** For example: send no-restriction requests (most of the volume) to the small model, and requests with any allergy or multiple diets to the mid or large model. All requests pass through the checker. Compute the blended cost from the real share of requests that carry restrictions.
- **Go through every allergy failure by hand.** Group them by type (hidden source, combined restrictions, pantry contains the allergen, adversarial text). Fix design gaps first (ontology coverage, prompt definitions), then re-run. Upgrade the model only for failure types that survive the fix.

## Results table (fill after the runs)
| Model / setup | Instructions | Quality (general) | Restriction violations (raw / after checker) | Consistency (general / restriction) | p50 / p95 latency | Avg output tokens | $ per 1,000 (list / cached, incl. fallbacks) |
|---|---|---|---|---|---|---|---|
| Large (baseline) | | | | | | | |
| Mid | | | | | | | |
| Small | | | | | | | |
| Small → large routing | | | | | | | |

## Step 7: Rollout (week 4 onward)
1. **Shadow mode, 1–2 weeks:** the chosen setup generates alongside production on live requests, and its outputs aren't shown. Run the checker and the judge on these outputs. Add any new failure types to the eval set, aiming for 600 or more restriction cases.
2. **5% of traffic:** watch these guardrail metrics against the control group:
   - allergy-related reports or flags (any confirmed case means stop)
   - thumbs-down rate
   - recipe save or cook rate
   - regenerate rate
   - checker fallback rate
3. **Ramp to 25%, 50%, then 100%** if the guardrails hold. Keep the large model as the fallback.

## Recommendation format and re-run triggers
The final write-up names:
- the model or routing rule
- the cost saving per month
- the quality difference, with its margin of error
- the restriction results before and after the checker
- the failure cases that decided it

**Guard:** run the eval set (general plus restriction) on every prompt, model or ontology change, and block a release if any restriction violation gets past the checker.

**Re-run when:**
- a candidate ships a new version
- prices change by more than about 20%
- you add new restriction types or a new market or cuisine
- the share of requests with restrictions moves by more than 10 points
- an allergy incident reaches production
