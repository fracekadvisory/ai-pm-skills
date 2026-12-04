---
name: model-compare
description: Compares language models on the tasks a product actually needs, running the same prompts several times per model and measuring instruction following, quality, consistency, tokens, latency and cost, then recommends a model or a routing rule. Use when choosing a model, routing between models, or justifying a model change.
---

# Model comparison

Choose models by evidence from your own tasks, not leaderboards. Public benchmarks rarely match a product's inputs, format rules or failure costs.

## Example and template
See `references/example.md` for a complete worked example (rendered as `assets/example.html`), and use `assets/template.md` for the structure.

## Inputs
- 20 to 50 representative prompts from the real product, including hard and edge cases (reuse the `eval-suite` case file if one exists)
- The candidate models and their current per-token prices, including cached-input and batch prices (look them up; prices change)
- What "good" means for this task: format, accuracy, tone, refusal or escalation behavior, and the latency users will tolerate

## Steps
1. **Fix the prompt and settings.** Same system prompt, temperature and max tokens for every model. Change one thing at a time. If a model needs a different prompt to do well, test that as a separate variant and say so.
2. **Run every prompt on every model, 3 or more times** with `scripts/compare.py prompts.jsonl --trials 3 model-a model-b`. Outputs vary between runs; one run per prompt hides that.
3. **Score instruction following** per output: format, length, required fields, constraints. Pass or fail, with the reason. Prefer code checks.
4. **Score quality** against the task's definition of good, as pass/fail per criterion (3 to 5 criteria). If a model grades, validate it against your own labels first (see `eval-suite`, judge validation) and do not let a model grade its own outputs without that check.
5. **Measure consistency**: for each prompt, did all trials pass? A model that passes 90% on average but flips on the same prompt is riskier than its average suggests.
6. **Compute cost** per call and per 1,000 calls from real token counts. Note how prompt caching (repeated system prompts and documents) and batch processing (work that can wait) would change it; these often matter more than the list price gap between models.
7. **Check the sample can answer the question.** With n prompts, a pass rate has a margin of error of roughly ±1/√n (50 prompts ≈ ±14 points, 400 ≈ ±5). If the gap you care about is smaller than that, the comparison cannot decide it: add prompts, or say the models are not distinguishable yet. Trials on the same prompt are not independent prompts. For must-pass categories (safety, allergies, money), size the set so zero failures means something: zero failures in n cases bounds the true rate at about 3/n.
8. **Fix the task before buying a bigger model.** When failures cluster on one field or case type, ask whether the task design causes them: an ambiguous field (one "liability cap" for two different caps), a missing definition, no required source quote, no check step. Splitting a field, requiring the model to quote its evidence and verifying the quote against the source, or adding a cheap second check often beats a model upgrade at a fraction of the cost. Re-run the comparison after the fix.
9. **Look at the failures**, not just the averages. Which model fails on the cases that matter most?
10. **Recommend** one model, or a routing rule (a small model for classification or extraction, a larger one for hard reasoning or drafting), with the trade-off stated and the eval that will guard it. Say how it rolls out (shadow mode or a small share of traffic first) and whether the volume fits the time window and rate limits.

## Visual output
When you can produce a page (an HTML artifact or file), deliver the output as one self-contained page in the style of `assets/example.html`: copy its `<style>` block, lead with three KPI tiles and an "At a glance" visual showing quality against cost for each model, the routing split as a stacked bar, and KPIs for runs and sample size, then the full content. See `references/visual-kit.md` for the components and color rules. When you can only write Markdown, keep the same structure and use bracketed text labels such as `[HIGH]` and `[PASS]` instead of chips.

## Common mistakes
- Choosing from public leaderboards instead of the product's own tasks
- Paying for a bigger model to fix a failure caused by an ambiguous field or a missing verification step
- One run per prompt; averages hide models that flip on the same input
- Comparing list prices while ignoring caching, batch and output length
- Looking at average quality instead of where each model fails and what those failures cost
- Never re-running when new models or prices arrive

## Output
A table per model: instruction pass rate, quality pass rate, consistency (share of prompts passing on every trial), p50 and p95 latency, average tokens, cost per 1,000 calls (list and with caching or batch where relevant), notable failures. Then the recommendation, what would change it, and when to re-run (a new model release or price change).

## Checks
- Every model ran the same prompts, settings and number of trials
- Any model grader was checked against human labels
- Costs use measured tokens and current prices, and every figure in the write-up has been recomputed once; cost assumptions (caching, batch) are stated once and used consistently
- The sample size can detect the differences the decision depends on
- The recommendation names the failure cases that decided it

## Script
`scripts/compare.py prompts.jsonl --trials 3 model-a model-b` runs prompts through the Anthropic API when `ANTHROPIC_API_KEY` is set and writes `results.csv` (one row per trial). Fill `PRICES` with current prices. After scoring the `instructions_pass` and `quality_pass` columns (1 or 0), run `scripts/compare.py --summarize results.csv` for the per-model table. Other providers: add a function with the same signature as `call_anthropic`.
