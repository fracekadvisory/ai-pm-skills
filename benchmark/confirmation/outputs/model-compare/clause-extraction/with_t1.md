# Model comparison: contract clause extraction (9 fields to JSON)

## Short answer
- **Use Model B now.** Make two changes to the task design before you treat any model as final: split the liability-cap field, and require a source quote for it that code checks against the contract.
- **Don't buy Model C.** On 30 contracts you can't tell its accuracy apart from B's. It costs about 4.6 times as much and adds nothing that overnight processing needs.
- **Don't drop Model A yet. Re-test it after the field fix.** Its errors fall on the one field that decides whether legal reviews a contract. The fix may also be what removes them. Even so, switching saves only about $128 a month at list price, so A is worth adopting only if it matches B on the liability-cap check.
- **Base the decision on liability-cap routing, not on average field accuracy.** The costly mistake is a contract whose aggregate cap is over $1M that skips legal review. The current numbers don't measure that.

## Setup (as reported, plus my assumptions)
- Prompts: 30 contracts, 9 fields each; trials: 3 per model (90 runs and 810 field extractions per model)
- Grading: JSON validity by parser. For field accuracy, I assume exact or normalized match against labels made by a person. Please confirm how dates, party names and money amounts were normalized.
- Prices: the reported cost per 1,000 contracts. I assume these are list prices from measured tokens. The batch figures below assume a 50% batch discount. Check your provider's current batch price before relying on them.
- Assumptions: about 1,800 contracts a night (40,000 over roughly 22 business nights), and an overnight window of about 8 hours.

## Results
| Model | JSON valid | Field accuracy | Consistency (all 3 runs fully correct) | p50 / p95 latency | Avg output tokens | $ per 1,000 (list / batch*) | $ per month at 40k (list / batch*) |
|---|---|---|---|---|---|---|---|
| A (small) | 99% | 91% | 60% (18 of 30) | 2.1 s / 4.0 s | not reported | $0.90 / $0.45 | $36 / $18 |
| B (mid) | 100% | 95% | 77% (about 23 of 30) | 3.8 s / 6.5 s | not reported | $4.10 / $2.05 | $164 / $82 |
| C (large) | 100% | 96% | 80% (24 of 30) | 9.5 s / 21 s | not reported | $19.00 / $9.50 | $760 / $380 |

\*Batch assumes a 50% discount. Prompt caching helps little here because each contract is a unique, long input. Only the system prompt and schema repeat.

Where models differed:
- **A fails systematically on one field.** Most of its errors are on the liability cap: it returns the per-incident cap instead of the aggregate cap. The per-incident cap is usually the smaller number. So when the aggregate cap is over $1M and the per-incident cap is under it, A's output sends the contract **past** legal review. That is the expensive direction of error.
- **B and C fail in scattered ways and are statistically tied.** 95% vs 96% field accuracy and 23 vs 24 consistent contracts is a gap of one contract.
- **About 1 of A's 90 runs returned invalid JSON (99%).** Structured output or schema-constrained decoding plus one retry fixes this whatever the model.

## Can 30 contracts answer the question?
Mostly no.
- **Margin of error.** For rates per contract, the margin is roughly ±1/√30, or about ±18 points.
  - B vs C (77% vs 80%) can't be decided.
  - Even A vs B (60% vs 77%, a difference of 5 contracts) falls inside that margin.
  - A's case rests on where its errors land, not on the size of the gap.
- **Field accuracy looks more precise than it is.** It pools 810 extractions, but those are clustered within 30 contracts. Each field has only 30 independent cases.
- **The routing check is essentially unmeasured.** Liability-cap routing is a must-pass check, and the rule of three applies: zero misses in n cases bounds the true miss rate at about 3/n. Claiming fewer than 1% of over-$1M contracts are missed takes about **300 contracts above or near the threshold** with zero misses.

## Fix the task before buying a bigger model
A's liability-cap errors look like a task-design problem: one field, "liability cap", covers two different caps. Change the schema for all three models:
1. **Split the field:**
   - `aggregate_liability_cap` (amount, currency, or a formula such as "12 months of fees")
   - `per_incident_cap`
   - `uncapped_or_carve_outs` (for example indemnity, confidentiality or gross negligence)
   - `cap_not_found`
2. **Require evidence.** Each cap field must come with a verbatim quote from the contract. Code checks that the quote appears in the contract text and that the amount in the field appears in the quote.
3. **Add a cheap second check on the field that matters:**
   - Run the extraction twice, or run a short targeted prompt that only asks for the aggregate cap.
   - Send the contract to legal review if any of these happens:
     - the two answers disagree
     - quote verification fails
     - the cap is a formula that can't be resolved to an amount
     - the contract is uncapped
     - no aggregate cap is found
   - Running B twice costs about $328 a month at list price. That is still far below C.
4. **Fail toward review.** Any contract with a missing or unverified aggregate cap goes to legal. It never defaults to "under $1M".

Then re-run all three models on the revised schema.

## How to decide (the eval to run)
1. **Expand the set to 150 to 200 contracts with labels from legal.** Oversample these hard cases:
   - contracts with both a per-incident and an aggregate cap
   - caps stated as a multiple of fees
   - uncapped contracts and contracts with carve-outs
   - caps just above or below $1M
   - non-USD currencies
   - amendments that override the original cap

   Keep growing the subset of contracts above or near the threshold toward 300. Production review outcomes can supply these.
2. **Use three trials per model, with the same prompt, schema and settings for every model.**
3. **Score per field, not pooled.** The primary metric is **routing recall**: the share of contracts with an aggregate cap over $1M that are flagged for review. It must be 100% on the set. Also track:
   - routing false-positive rate (this is legal's workload)
   - per-field accuracy
   - consistency
4. **Read the failures for each model.** Which fields fail, and does any failure change a review decision?
5. **Decision rule:**
   - Choose the cheapest model that has **zero routing misses** across all trials after the fix, and whose accuracy on the other fields is within a margin you agree on in advance (for example 3 points) of the best model.
   - If A passes, use A. The saving is small, but so is the risk once the safety net is in place.
   - If it doesn't, use B.
   - Choose C only if B misses routing cases that C catches.
   - A cheaper alternative to choosing C: send only flagged contracts (disagreement or failed quote check) to C.

## Throughput
- At about 1,800 contracts a night over 8 hours, you need about 4 contracts a minute.
- Even C at a p95 of 21 seconds needs only a few concurrent calls. Latency doesn't matter here.
- Check two limits:
  - **Token-per-minute limits on long contracts.** For example, at 15k tokens per contract, about 27M input tokens a night, or roughly 56k a minute.
  - **The batch completion window.** Batch APIs may take up to 24 hours. If results must be ready by morning, submit early or keep a non-batch fallback.

## Recommendation
- **Model or routing rule:** Model B with the split liability-cap fields, quote verification, and a second check on the aggregate cap that sends contracts to legal on any disagreement or failure. Re-test A on the new schema and switch only if it has zero routing misses. Consider C only as a fallback for flagged contracts, not as the default.
- **Trade-off:** B costs about $128 a month more than A at list price, or about $64 with batch. In exchange you avoid A's known tendency to send over-$1M contracts past legal review. C would cost a further $596 a month for a gain you can't measure on this sample.
- **What decided it:** A's per-incident vs aggregate cap confusion. It is the only failure pattern tied to the review threshold.
- **Guarded by:** a regression set of 150 to 200 labelled contracts with routing recall as a must-pass check, plus production monitoring of:
  - quote-verification failures
  - two-run disagreement rate
  - contracts legal finds were wrongly routed
- **Rollout:**
  1. Run the new pipeline in shadow mode for 1 to 2 weeks alongside the current process.
  2. Compare routing decisions against what legal actually reviews.
  3. Then switch.
- **What would change it:**
  - After the fix, A matches B on routing (then use A).
  - B misses routing cases that C catches (then route flagged contracts to C).
  - Volume grows enough that the cost gap matters.
- **Re-run when:**
  - a new version of any candidate model ships
  - prices change by more than 20%
  - the schema changes
  - legal changes the $1M threshold
  - routing misses show up in production
- **Data I need from you:**
  - a per-field breakdown for B and C
  - for each of A's liability-cap errors, whether the wrong value crossed the $1M threshold
  - how the 30 contracts were chosen (random, or picked for hard cases)
