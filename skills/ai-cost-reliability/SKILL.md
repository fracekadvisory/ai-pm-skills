---
name: ai-cost-reliability
description: Works out what each model call in an AI feature buys in quality, what it costs in time and money per successful task and per customer, and how the product recovers when calls fail, producing a unit-economics model, a latency budget, a failure plan and production alerts. Use when pricing an AI feature, choosing models, setting usage limits, or hardening an AI feature for production.
---

# AI cost and reliability

## Example and template
See `references/example.md` for a complete worked example, and use `assets/template.md` for the output.

## 1. Map the calls
For one user action, list every model call: purpose, model, typical input and output tokens, how much of the input repeats across calls (system prompt, documents, tool definitions), how often it runs, retries, and whether the user waits for it. For agents, measure the real number of steps per task from traces; it is usually higher than planned.

## 2. Cost per successful task and per customer
Put the call map in a JSON file and run `scripts/cost_model.py model.json` (format in `references/cost-model.md`). It computes:
- Cost per call from input, cached input, output, and batch pricing
- Cost per user action, including retries
- **Cost per successful task** = cost per action ÷ success rate. A cheap model that fails often and gets retried, or escalated to a person, can cost more than an expensive one that succeeds.
- Cost per customer per month for a typical and a heavy user, and the gross margin against the plan price
Flag any plan where a heavy user costs more than they pay, and decide the limit.

## 3. Levers, in the order to try them
1. **Cut what does not earn its place.** For each call, ask what eval score or user outcome drops if you remove it. Remove or downgrade calls that move nothing.
2. **Prompt caching** for repeated prefixes (long system prompts, documents, tool definitions). Cached reads are billed at a small fraction of normal input and also cut time to first token. Put stable content first and variable content last so the prefix stays identical.
3. **Batch processing** for work no one waits for (overnight enrichment, backfills, offline evals). It is typically half the price, with results in hours.
4. **Route by difficulty.** A smaller model for classification, extraction and routing; a larger one only for the hard steps. Prove it with `model-compare` and guard it with `eval-suite`.
5. **Trim context.** Fewer, better retrieved chunks and compacted history cut cost and often improve answers (see `context-rag-debug`).
6. **Product limits**: caps, quotas, fair-use tiers, or charging per unit of work for heavy use.
Check current prices and discount terms with the provider; they change.

## 4. Latency budget
Set targets for the user-facing wait (for example first visible output under 2 seconds, done under 10). Spend them deliberately: stream output, run independent calls in parallel, cache repeated prefixes, precompute, and move slow work off the critical path. Measure p50 and p95, not the average; users remember the slow ones.

## 5. Failure modes and recovery
| Failure | How we detect it | What the user sees | Recovery |

Cover: timeouts, rate limits, provider outage, malformed output, refusals, low-quality or ungrounded answers, tool errors, agent loops, and cost runaway. Recovery options: retry with backoff and jitter (only for safe, idempotent calls), fall back to another model or provider, return a safe partial answer, queue and notify, hand to a person. Validate structured output against a schema before using it. Cap steps and spend per task so a loop cannot run up a bill.

## 6. Watch it in production
Track per feature: cost per successful task, cost per customer (median and top 5%), cache hit rate, p50 and p95 latency, error, fallback and retry rates, escalation rate, and eval scores over time. Alert on a cost-per-customer jump, an error spike, a cache hit rate drop, and an eval regression.

## Common mistakes
- Estimating tokens instead of measuring them from traces
- Pricing on the typical user and discovering the heavy user loses money
- Cost per call instead of cost per successful task
- Switching to a cheaper model before trying caching, context trimming and cutting calls
- Retrying non-idempotent calls, or retrying without a cap
- Watching averages; users feel the p95

## Output
The call map, the cost model (per call, per successful task, per customer, margin by plan), the levers chosen and their measured effect, the latency budget, the failure table, the limits you will enforce, and the dashboard and alerts.

## Checks
- Costs use measured tokens and steps, not guesses
- Cost per successful task, not just per call, is known
- A heavy user on every plan is still profitable, or there is a limit
- Every failure mode has a detection and a user-visible recovery
