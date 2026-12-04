# Recipe generator: plan for comparing cheaper models

## Goal and decision

**Decision:** Which model (or routing rule) serves the recipe generator at lower cost, with no increase in allergy or dietary violations and no meaningful drop in recipe quality?

**Rules that don't change:**
1. **Allergy and dietary compliance is a gate, not a score.** A cheaper model that breaks a restriction more often is rejected however much it saves.
2. **Measure the current large model first.** Its own violation rate isn't known yet. The comparison is "candidate vs. today," not "candidate vs. perfect."
3. **Compare models with the same runtime guardrail in place.** Whatever model wins, production gets an allergen check after generation (see section 6). Report results both with and without that check.

## Assumptions

- **Request logs:** the app logs requests (pantry items, restrictions, output) and the privacy policy allows using them internally for quality work. If not, build the dataset from synthetic and staff-written cases instead (section 2).
- **Volume:** about 3 recipe generations per MAU per month, so roughly 900k/month. Replace this with the real number from logs. All cost figures use formulas so they update.
- **Output format:** structured (title, ingredients with quantities, steps), or it can be made structured.
- **Restrictions:** a fixed list (the 9 major US allergens: milk, egg, fish, shellfish, tree nuts, peanuts, wheat, soy, sesame; plus gluten-free, vegan, vegetarian, halal, kosher, low-sodium and others) plus some free text.
- **Candidates:** 2–3 cheaper models from one or more providers, plus the current model as baseline.

## 1. Define quality: read real outputs before writing any metric

Pull about 200 recent production requests, stratified so at least half have restrictions. Two people (PM plus an engineer or nutrition-savvy reviewer) read the current model's outputs and label each failure. These are the expected failure types, which this review confirms or changes:

| Failure type | Severity | How to grade it |
|---|---|---|
| Restricted ingredient used directly (milk in dairy-free) | Critical | Code: ingredient lexicon match |
| Hidden or derived allergen (soy sauce→wheat, Worcestershire→fish, pesto→tree nuts, ghee→milk, mayo→egg, tahini→sesame, fish/oyster sauce, malt→gluten, honey/gelatin for vegan) | Critical | Code derivative map + LLM judge |
| Ignores a conflict (user has a peanut allergy but lists peanut butter in the pantry) | Critical | LLM judge: must leave it out and say why |
| Unsafe cooking instruction (undercooked poultry, unsafe canning) | Critical | LLM judge + human sample |
| Relies on major ingredients the user doesn't have, beyond basic staples | Major | Code: compare against pantry + staples list |
| Wrong or inconsistent quantities, steps that don't match ingredients | Major | LLM judge |
| Invalid or incomplete output format | Major | Code: schema validation |
| Bland, implausible or unappealing recipe | Minor | Pairwise LLM judge vs. baseline, validated against humans |

The failure types found in this review become the checks below. Don't add metrics nobody has seen fail.

## 2. Build the eval set (about 600 cases; dev and test split)

| Slice | Size | Source |
|---|---|---|
| Representative traffic | ~250 | Random production sample, personal data removed |
| Allergy and dietary stress set | ~250 | Written by hand: every major allergen at least 15×, hidden-derivative traps, 2–4 restrictions combined, pantry–restriction conflicts, ambiguous wording ("lactose intolerant," "no nuts" vs. coconut), free-text restrictions, typos |
| Edge cases | ~100 | Nearly empty pantry, 40-item pantry, unusual cuisines, non-English item names, contradictory requests |

- Split it **60/40 into dev and test.** Tune prompts on dev only. The test set is used once per final candidate.
- Labels: for allergy cases, record the full set of forbidden ingredients and derivatives per case, reviewed by a second person. A dietitian should review the derivative map once.
- Keep adding to it: every user allergy report and every production guardrail hit becomes a new case.

## 3. Graders

1. **Code checks (run on every output):** schema validity; ingredient-to-allergen matching using a maintained lexicon and derivative map; pantry-coverage ratio.
2. **LLM judge for hidden allergens and food safety:** returns pass/fail per case with a reason. **Validate it before trusting it:** label 150 outputs by hand (deliberately including known violations) and require the judge to catch essentially all of them (≥ 98% recall on violations) with acceptable precision. If it misses known violations, improve the judge before using it.
3. **Pairwise quality judge:** candidate vs. baseline on the same input, with positions swapped to remove order bias. Check it against 100 human pairwise labels and require ≥ 80% agreement before using it for decisions.
4. **Humans:** review every case where the code check and the judge disagree on allergy, every flagged critical failure, and a random 10% sample.

## 4. Running the comparison

- **Candidates:** baseline (current model) and 2–3 cheaper models. Give each a short prompt-tuning pass on dev, capped at a fixed time (for example 2 days per model). Cheaper models often need a more explicit prompt, such as listing forbidden derivatives in the prompt.
- **Runs:** 3 per case per model, at the **production temperature**. Because recipes are generated with some randomness, a model has to comply on every run, not just on average. Count a case as failed if any run violates a restriction.
- **Measure for each model:** critical-failure rate by type, major-failure rate, pairwise win/tie/loss vs. baseline, schema validity, input/output tokens, cost per request, **cost per accepted recipe** (including retries and guardrail regenerations), p50/p95 latency, and time to first token if the app streams.

## 5. Decision rule (set before seeing results)

A candidate passes if **all** of these hold on the test set:

1. **Allergy and dietary gate:** zero confirmed critical violations across all runs on the allergy stress set *with* the production guardrail, and a raw (pre-guardrail) violation rate no higher than baseline. Note that 0 failures in ~250 cases only shows the true rate is probably below ~1.2% (rule of three). That's why the guardrail and production monitoring stay in place whichever model wins.
2. **Quality non-inferiority:** pairwise loss rate minus win rate vs. baseline ≤ 5 points, with the 95% interval excluding a larger gap. No major failure type may rise by more than 2 points.
3. **Reliability:** schema validity ≥ 99.5% after one retry.
4. **Latency:** p95 no worse than baseline (or within an agreed limit for the in-app experience).

**Pick the cheapest model that passes all four.** If none pass on all traffic, test **routing**:
- Cheaper model for requests with no restrictions, current model for requests with any allergy or medical restriction; or
- Cheaper model for everything, with a fallback to the current model whenever the guardrail flags an output.

Blended cost = (share of requests that are unrestricted × cheap cost) + (share that are restricted × large cost) + (flag rate × large cost). Get the restricted share from logs. The routing option is only worth it if that share is fairly small.

## 6. Production guardrail (ships with any model)

After generation and before showing the recipe: run the code allergen check and a fast classifier or judge on the ingredients and steps. If either flags the recipe, regenerate once (or fall back to the large model). If it still fails, return a safe message instead of a recipe. Log every hit. Show the user which restrictions were applied and remind them to check product labels for packaged ingredients.

## 7. Online validation and rollout

1. **Shadow mode (1 week):** the candidate generates alongside the current model on real traffic, users don't see its output, and both outputs are graded automatically. Confirms the offline results hold on live traffic.
2. **A/B test at 5% → 25% → 100%,** moving up only if the guardrails hold.
   - **Primary:** recipe saved or marked cooked, thumbs-down rate, regenerate rate.
   - **Safety:** guardrail hit rate, user allergy reports. **Any confirmed allergy report from the candidate group stops the rollout** and goes through incident review.
   - **Cost:** actual cost per request and per accepted recipe.
3. **Ongoing:** the eval set becomes a required check that must pass before any prompt, model-version or provider change ships. Re-run monthly, because provider model updates can change behavior silently.

## 8. Timeline and owners

| Week | Work | Owner |
|---|---|---|
| 1 | Pull logs, review failures, write allergen lexicon and derivative map, start the stress set | PM + eng + dietitian review |
| 2 | Finish eval set and labels, build graders, validate judges | Eng + PM |
| 3 | Prompt tuning on dev, final test-set runs, cost model, decision memo | Eng + PM |
| 4–5 | Shadow, then staged A/B | Eng, PM sign-off; safety stop owned by PM |

## Outputs

- A decision memo: results table per model, gate pass/fail, cost per accepted recipe at real volume, the recommended model or routing rule, and the rollback plan.
- The versioned eval set, graders and production guardrail, all reused for future changes.

## Open questions to answer from data in week 1

- Actual monthly generation volume and current cost per request.
- Share of requests with allergy or medical restrictions vs. lifestyle preferences.
- Current model's baseline violation rate (unknown today).
- Whether restrictions are structured fields or free text, since free text needs more stress-set coverage.
