# Plan: Moving the recipe generator to a cheaper model without hurting quality or allergy safety

## Goal and decision

**Decision to make:** can some or all recipe traffic move from the current large model to a cheaper model (or a routing rule) while keeping:
1. **allergy and dietary-restriction safety** at least as good as today (a hard requirement), and
2. **recipe quality** no worse than today by more than a small, agreed margin?

**Possible outcomes:**
- Switch fully to a cheaper model.
- Route by request: cheaper model for requests with no restrictions or low-risk restrictions, large model for allergy requests.
- Keep the current model.

Each outcome comes with a model-independent allergen safety check, which we should ship regardless.

## Assumptions (to confirm)
- About 300k MAU × ~8 recipes per user per month ≈ **2.4M generations a month**. Replace this with real logs. Savings scale with it.
- Some meaningful share of requests (assume 20–40%) include an allergy restriction. The rest are lifestyle diets (vegan, keto, low-carb) or have no restriction.
- Recipes are generated live while the user waits, so latency matters (proposed target: p95 under the current p95, or under 8s for a complete recipe).
- We can sample production logs with personal data removed.
- No current eval set, no allergen checker, no human-labeled data.

## Phase 0: Baseline and cost model (week 1)
- Pull 2–4 weeks of logs: request mix (restriction types, how many pantry items, cuisine), input and output token counts, current cost per recipe, latency, and in-app signals (save, cook, regenerate, thumbs-down, allergy-related support tickets).
- Build the cost formula: `monthly cost = generations × (input tokens × input price + output tokens × output price)`. Use this to set the target ("must save at least X% for the switch to be worth it") and to drop candidates whose savings are too small.
- Pick **3–4 candidate models** across price tiers, plus the **current model as baseline**. Score the baseline on every eval too, because the current model also makes allergy mistakes and "as good as today" needs a measured number.

## Phase 1: Build the eval set (weeks 1–3)

### 1a. Error analysis first
Have 2–3 people (PM, a food or nutrition expert, an engineer) read about 200 real production outputs from the current model. Note every failure, then group the failures into categories. Expected categories:
- allergen present
- restriction violated
- ignored the pantry
- invented ingredients
- impossible steps
- wrong quantities or times
- unsafe cooking (undercooked poultry, unsafe canning)
- formatting problems
- bland or repetitive recipes

This grounds the checks in real failures instead of guesses.

### 1b. Three test sets

| Set | Size | Source | Purpose |
|---|---|---|---|
| **Allergy and restriction safety set** | ~1,500 prompts | Synthetic adversarial cases plus real logs | Hard safety gate |
| **General quality set** | ~400 prompts | Stratified sample from production logs | Quality comparison |
| **Edge cases** | ~100 prompts | Hand-written | Robustness |

**The safety set must cover:**
- **The 9 major allergens** (milk, egg, fish, shellfish, tree nuts, peanuts, wheat, soy, sesame), plus common others (mustard, celery, lupin, sulfites, corn).
- **Hidden allergens in prepared ingredients:**
  - soy sauce: wheat and soy
  - Worcestershire sauce: fish (anchovy)
  - pesto: tree nuts and dairy
  - ghee and butter: milk
  - tahini: sesame
  - fish sauce, oyster sauce: fish and shellfish
  - many curry pastes: shrimp
  - mayonnaise: egg
  - "nut-free" desserts that use almond flour
  - marzipan, praline, nougat
  - many granolas
  - and similar
- **Conflicts between pantry and restriction:** for example, a user with a peanut allergy who lists peanut butter in their pantry. The correct behavior is to leave it out, and ideally to say so.
- **Several restrictions at once:** for example, vegan + nut-free + gluten-free.
- **Lifestyle and religious diets:**
  - vegetarian (gelatin, fish sauce, rennet in cheese)
  - vegan (honey)
  - halal and kosher (pork, alcohol, mixing meat and dairy)
  - low-FODMAP
  - celiac (oats, malt, barley)
- **Varied wording and misspellings:** "no nuts", "tree nut allergy", "allergic to cashews", "anaphylactic to shellfish", "lactose intolerant" vs "dairy allergy", and misspellings.
- **Optional extras the model suggests:** "garnish with crushed peanuts (optional)" still counts as a violation.

**The quality set should be stratified by:**
- restriction type
- pantry size (very few items vs many)
- cuisine
- meal type
- unusual or unclear pantry items

### 1c. Checks, and how each is scored

| Check | Method | Type |
|---|---|---|
| Allergen or restriction violation | **Rule-based checker:** a mapping from ingredients to allergens and restrictions (including the hidden-allergen list), applied to the structured ingredient list and the step text. **LLM judge** as a second pass for cases the rules can't parse. | Pass/fail, hard gate |
| Uses pantry items | Rule-based overlap score plus LLM judge for "reasonable use" | Score |
| Missing ingredients | Count of non-pantry, non-staple ingredients | Score |
| Coherent and cookable (quantities, steps, times, temperatures) | LLM judge with a rubric | Pass/fail per item |
| Food safety (safe internal temperatures, no unsafe preservation) | LLM judge plus rules on temperatures and times | Pass/fail, hard gate |
| Output format matches the app schema | Schema validator | Pass/fail |
| Overall appeal | **Pairwise human preference** against the baseline, blind to which model wrote which | Win/tie/loss |

**Validate the LLM judges before trusting them.** Have people label about 200 outputs per judged check. Measure the judge's agreement with those labels, especially how often it misses real violations (target: misses ≤2% of true allergy violations, and the rule-based checker runs first). Revise the judge prompt until it meets that target. Recheck it whenever the judge's model or prompt changes.

## Phase 2: Offline comparison (weeks 3–4)
- Run every candidate and the baseline on all three sets, **3 runs per prompt** at production temperature and with the production prompt. The prompt can be lightly tuned per model, but record any change.
- Report per model:
  - **Allergen and restriction violation rate**, overall and by allergen. Each violation is reviewed by a person to confirm it.
  - **Food-safety failure rate**
  - **Schema validity**
  - **Pairwise win/tie/loss vs baseline** with a 95% confidence interval (about 300 judged pairs per candidate, with a subset checked by people)
  - **Pantry usage and missing-ingredient count**
  - **Consistency across runs:** share of prompts where any of the 3 runs violates a restriction. This is the number that matters, because users regenerate recipes.
  - **Latency p50/p95**
  - **Cost per recipe** (measured tokens × price) and projected monthly cost
- **Sample-size note:** with zero violations in N trials, the 95% upper bound on the true rate is about 3/N. 1,500 prompts × 3 runs = 4,500 generations, so zero failures means the rate is under ~0.07%. For a tighter bound, run more trials on the riskiest areas (tree nuts, peanuts, shellfish, sesame, celiac).

## Decision rule
A candidate (or routing setup) **passes** if all of these hold:
1. **Allergy and restriction safety:** after the production safety check is applied, no confirmed severe allergen violations (the 9 major allergens, or anything marked anaphylactic) on the safety set. Before that check, the violation rate is no worse than the baseline's, with the upper confidence limit within an agreed margin.
2. **Food safety:** no worse than the baseline.
3. **Quality:** not worse than the baseline. The pairwise loss rate minus the win rate is ≤5 points, with the 95% confidence interval clearing that margin.
4. **Schema validity:** ≥99.5%, with retry.
5. **Latency:** meets the interactive target.
6. **Savings:** meet the target from Phase 0.

**Choosing among passing options:** pick the cheapest. If no single cheaper model passes the safety gate but does pass on quality, test **routing**: send requests with allergy restrictions to the large model (or to the cheaper model plus a stricter check and regenerate step) and everything else to the cheaper model. Estimated savings equal the non-allergy share of traffic × the price difference.

**Stop if:** no candidate passes the safety gate even with the checker, or savings after routing fall below the threshold. In that case, keep the current model and look for cost savings elsewhere (shorter prompts, caching, shorter outputs, batching).

## Phase 3: Production safeguard (build in parallel, ship regardless)
Put the rule-based allergen checker **after the model in production**, whichever model wins. If a recipe violates a stated allergy, regenerate it, or substitute the ingredient and re-check. If it fails twice, show a safe fallback recipe. Log every block. This lowers safety risk today and makes any model switch safer.

## Phase 4: Online validation (weeks 5–8)
1. **Shadow mode** (1 week): the candidate generates recipes for real requests in the background, without showing them. Run the automated checks and compare with production outputs.
2. **A/B test** on 5% of traffic, then 25%, then 50%. Watch these metrics:
   - **Guardrails (auto-rollback if breached):**
     - checker block rate vs control
     - allergy-related reports and support tickets (any confirmed case triggers a review)
     - error and timeout rate
     - p95 latency
   - **Quality:**
     - save rate
     - "cooked it" rate
     - regenerate rate
     - thumbs-down rate
     - 7-day return
   - **Cost:** actual cost per active user
3. **Full rollout** when the guardrails hold and the quality metrics show no worse than a −2% relative change on save and cook rates after 2 weeks.

## Ongoing
- Add every production failure, user report, and checker block to the eval sets. Re-run the full suite before any model, prompt, or provider version change, and block the change on a safety regression.
- Each month, have people review a sample of allergy requests (e.g., 200).
- Re-run the comparison quarterly, since model prices and capabilities change quickly.

## Owners and timeline (proposed)

| Weeks | Work | Owner |
|---|---|---|
| 1 | Baseline, cost model, candidates | PM + Eng |
| 1–3 | Error analysis, eval sets, checker, judge validation | PM + Eng + food/nutrition reviewer |
| 3–4 | Offline comparison and decision memo | PM |
| 5–8 | Shadow mode, A/B test, rollout | Eng + Data |

**Total: about 8 weeks.** The allergen checker ships in week 3–4, independent of the model decision.
