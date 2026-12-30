---
name: ai-cost-reliability
description: Works out what each model call in an AI feature buys in quality, what it costs in time and money per successful task and per customer, and how the product recovers when calls fail, producing a unit-economics model, a latency budget, a failure plan and production alerts. Use when pricing an AI feature, explaining a surprising model bill or falling margins, setting usage limits, or hardening an AI feature for production.
---

# AI cost and reliability

What an AI feature costs depends on how often it succeeds and who uses it most, not on the price list. Start with the largest cost, even when it is not the model.

## Example and template
See `references/example.md` for a complete worked example (rendered as `assets/example.html`), and use `assets/template.md` for the structure.

## 0. When something already went wrong, diagnose before prescribing
If you are responding to an incident or a surprising bill, start from the data, not from fixes:
- **Decompose the change.** Total cost = sessions × calls per session × cost per call (and latency or errors the same way). Pull traces for a normal day and the bad day and find which factor moved. A 9x bill on 20x traffic could mean cost per session fell, or that many sessions failed early and cost little; the numbers alone don't say which.
- **Separate what you know from what you assume.** Mark each figure as measured or assumed, and list what to pull from logs to settle the assumptions.
- **Test the story against the clock.** A daily total hides its peak: 20x traffic for six hours is not 20x for the day. State the duration and volume you assume, and show whether the conclusion survives a shorter or longer one. Do not rule a cause out on one assumed volume.
- **Only then pick levers**, aimed at the factor that actually moved.

## 1. Map the calls
For one user action, list every model call: purpose, model, typical input and output tokens, reasoning effort and reasoning tokens, how much of the input repeats across calls (system prompt, documents, tool definitions), how often it runs, retries, and whether the user waits for it. List the costs that are not model calls as well (transcription, search, data APIs, human review); one of them is often the largest. For agents, measure the real number of steps per task from traces; it is usually higher than planned.

Reasoning tokens are billed as output even when their text is never shown, and they count toward the output cap. Measure output from the usage the API reports, not from the length of the visible answer, or the estimate will come out low.

## 2. Cost per successful task and per customer
Put the call map in a JSON file and run `scripts/cost_model.py model.json` (format in `references/cost-model.md`). It computes:
- Cost per call from input, cached input, output (including reasoning tokens), and batch pricing
- Cost per user action, including retries
- **Cost per successful task** = cost per action ÷ success rate. A cheap model that fails often and gets retried, or escalated to a person, can cost more than an expensive one that succeeds.
- Cost per customer per month for a typical and a heavy user, and the gross margin against the plan price
Flag any plan where a heavy user costs more than they pay, and decide the limit.

## 3. Levers
This is a menu, not a running order. Work out what each lever is worth on this bill, then rank them by effect. If a small one is quick enough to do first, say so, but do not let it lead the recommendation.
1. **Cut or merge what does not earn its place.** For each call, ask what eval score or user outcome drops if you remove it. Remove or downgrade calls that move nothing, and merge calls that read the same input twice.
2. **Prompt caching** for repeated prefixes (long system prompts, documents, tool definitions). Cached reads are billed at a small fraction of normal input and also cut time to first token. Put stable content first and variable content last so the prefix stays identical.
3. **Batch processing** for work no one waits for (overnight enrichment, backfills, offline evals). It is typically half the price, with results in hours.
4. **Tune reasoning effort.** Lower it on calls that do not need it, one call at a time. It cuts both cost and wait, and it can cut quality, so prove each change with `model-compare` and guard it with `eval-suite`.
5. **Route by difficulty.** A smaller model for classification, extraction and routing; a larger one only for the hard steps. Prove it with `model-compare` and guard it with `eval-suite`.
6. **Trim context.** Fewer, better retrieved chunks and compacted history cut cost and often improve answers (see `context-rag-debug`).
7. **Product limits**: caps, quotas, fair-use tiers, or charging per unit of work for heavy use.
Check current prices and discount terms with the provider; they change.

## 4. Latency budget
Set targets for the user-facing wait (for example first visible output under 2 seconds, done under 10). Spend them deliberately: stream output, run independent calls in parallel, cache repeated prefixes, precompute, and move slow work off the critical path. Reasoning happens before the first visible word, so test the first-output target at the effort level you will ship. Measure p50 and p95, not the average; users remember the slow ones.

**Capacity.** When a rate limit or a surge matters, count every call that hits the limit, including the final write, status checks and retries. Use the average duration to work out how many sessions run at once, and p95 for what you promise users. Say what happens when demand is still above capacity.

## 5. Failure modes and recovery
Match the depth to the question. A reliability question needs the full table and the degradation plan. A pricing question needs only the failures that change the cost or lose the customer's work.

| Failure | How we detect it | What the user sees | Recovery |

Cover: timeouts, rate limits, provider outage, malformed output, answers cut off or left blank by the output cap, refusals, low-quality or ungrounded answers, tool errors, agent loops, and cost runaway. Recovery options: retry with backoff and jitter (only for safe, idempotent calls), fall back to another model or provider, return a safe partial answer, queue and notify, hand to a person. Validate structured output against a schema before using it. Cap steps and spend per task so a loop cannot run up a bill.

Write a **degradation plan**: the levels the product steps down through as load or errors rise, with the trigger for each. For example: full experience → cached or simpler answers → a fixed workflow instead of the agent → queue with a promised callback → hand to people. Each level says what the user sees and what brings the product back up.

## 6. Watch it in production
Track per feature: cost per successful task, cost per customer (median and top 5%), cache hit rate, reasoning tokens per call, p50 and p95 latency, error, fallback and retry rates, escalation rate, and eval scores over time. Alert on a cost-per-customer jump, an error spike, p95 latency over target, a cache hit rate drop, and an eval regression.

## 7. Reconcile every number
Before finishing, recompute each figure once and check that they agree with each other and with what was observed: unit costs times volumes equal the totals you state, savings percentages match your own before-and-after numbers, and your scenario reproduces the observed bill, latency or error rate. If they don't reconcile, an assumption is wrong. Fix it or state the gap; don't present both.

## Deliver it
The steps above are how you work, not the outline of your answer. Write for the person who asked.
- **Answer first.** Open with the recommendation, the one or two numbers behind it, and any decision the reader has to make.
- **Biggest effect first.** If you suggest starting with something smaller, say why.
- **Only what changes a decision or an action.** Give a step that turned up nothing one line, or leave it out. Always keep a risk, limit or failure the reader would be sorry to find out about later.
- **The reader's words.** Replace method terms with plain language, or explain each one once.
- **No firmer than the evidence.** When the facts fit two explanations, give both and say what would settle it.

For a page (an HTML artifact or file), follow `assets/example.html`: copy its `<style>` block, put the answer at the top, then three KPI tiles and an "At a glance" visual showing cost per task as a bar list, margin bars that turn red below zero, the degradation plan, and the failure table, then the rest. Components and color rules are in `references/visual-kit.md`. In Markdown, use bracketed labels such as `[HIGH]` and `[PASS]` instead of chips.

## Common mistakes
- Estimating tokens instead of measuring them from traces
- Pricing on the typical user and discovering the heavy user loses money
- Cost per call instead of cost per successful task
- Switching to a cheaper model before trying caching, context trimming and cutting calls
- Retrying non-idempotent calls, or retrying without a cap
- Prescribing fixes for an incident before working out which factor actually changed
- Figures that contradict each other, such as a scenario that implies a 45x bill when the observed bill was 9x
- Watching averages; users feel the p95

## Output
For an incident, the diagnosis first: which factor moved and how you know. Then the call map, the cost model (per call, per successful task, per customer, margin by plan), the levers chosen and their measured effect, the latency budget, the failure table and degradation plan, the limits you will enforce, and the dashboard and alerts.

## Checks
- Costs use measured tokens and steps, not guesses
- Cost per successful task, not just per call, is known
- A heavy user on every plan is still profitable, or there is a limit
- Every failure mode has a detection and a user-visible recovery
- For an incident, the cause is diagnosed from data before fixes are proposed
- Every figure reconciles with the others and with what was observed
