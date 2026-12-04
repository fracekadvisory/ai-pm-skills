---
name: model-compare
description: Compare language models on the tasks a product actually needs, measuring instruction following, quality, tokens, latency and cost, and recommend which model to use where. Use when choosing a model, routing between models, or justifying a model change.
---

# Model comparison

Choose models by evidence from your own tasks, not leaderboards.

## Inputs
- 10 to 30 representative prompts from the real product, including hard and edge cases (use the evals skill's case file if one exists)
- The candidate models and their current per-token prices (look them up; prices change)
- What "good" means for this task: format, accuracy, tone, refusal or escalation behavior

## Steps
1. **Fix the prompt and settings.** Same system prompt, same temperature, same max tokens for every model. Change one thing at a time.
2. **Run every prompt on every model** with `scripts/compare.py` (or record outputs by hand into `results.csv`). Capture input tokens, output tokens, latency to first token if available, total latency and the output.
3. **Score instruction following** per output: did it follow format, length, required fields and constraints? Pass or fail, with the reason.
4. **Score quality** against the task's definition of good. Use a rubric of 3 to 5 criteria. If a model grades outputs, spot-check at least a fifth by hand.
5. **Compute cost** per call and per 1,000 calls from tokens and price.
6. **Look at the failures**, not just the averages. Which model fails on the cases that matter most?
7. **Recommend.** One model, or a routing rule (for example a small model for classification and a large one for drafting), with the trade-off stated.

## Output
A table per model: pass rate on instructions, quality score, median and slowest latency, average tokens, cost per 1,000 calls, notable failures. Then the recommendation and what would change it.

## Script
`scripts/compare.py` runs a prompt file against models through the Anthropic API when `ANTHROPIC_API_KEY` is set, and writes `results.csv`. Edit `PRICES` with current prices. Other providers: add a function with the same signature.
