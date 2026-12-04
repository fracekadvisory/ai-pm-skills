# Model comparison: contract clause extraction (9 fields to JSON)

## Short answer

Don't choose C. Use **B as the default now** and **fix the liability cap field before you decide anything else**. After the fix, re-test A as a cheaper first pass with B as the fallback. At 40,000 contracts a month the cost gap between A and B is about $128 a month, so the deciding question is which model's errors get past legal review. The price matters much less.

## Setup (as reported)
- Prompts: 30 commercial contracts; 3 trials per model (90 runs per model)
- Grading: JSON validity (code check), field accuracy across 9 fields, and consistency (share of contracts where all 3 runs were fully correct)
- Prices: per-1,000-contract costs as you measured them. Date checked: not stated. Check current list and batch prices before you commit.
- Not reported: average output tokens, how you graded field accuracy (exact match or normalized), who wrote the gold labels, and accuracy for each field

## Results

| Model | Instructions (JSON valid) | Quality (field accuracy) | Consistency (all 3 runs correct) | p50 / p95 latency | Avg output tokens | $ per 1,000 (list / batch*) | $ per month at 40k (list / batch*) |
|---|---|---|---|---|---|---|---|
| A (small) | 99% | 91% | 60% (18 of 30) | 2.1 s / 4.0 s | not reported | $0.90 / ~$0.45 | $36 / ~$18 |
| B (mid) | 100% | 95% | 77% (~23 of 30) | 3.8 s / 6.5 s | not reported | $4.10 / ~$2.05 | $164 / ~$82 |
| C (large) | 100% | 96% | 80% (24 of 30) | 9.5 s / 21 s | not reported | $19 / ~$9.50 | $760 / ~$380 |

*Batch column assumption: the work runs overnight, so it can use a provider's batch API. I assumed a 50% batch discount, which is common but not universal. Check your provider's current rate and its completion window, which is often "within 24 hours" rather than "by morning". Prompt caching only helps the repeated system prompt and schema here. Each contract is unique, so caching will save little.

Annual cost at list price: A $432, B $1,968, C $9,120. Moving from B to C costs about $7,150 a year more, and moving from A to B costs about $1,540 a year more.

### What the sample can and cannot tell you
- With 30 contracts, any contract-level rate has a margin of error of about ±1/√30 ≈ **±18 points**.
- **B vs C (77% vs 80%) is one contract** (about 23 vs 24). Field accuracy of 95% vs 96% is about 3 field values out of 270 per run. These two models **cannot be told apart** on this data. Nothing here shows that C is better than B.
- **A vs B (60% vs 77%)** is about 5 contracts, which is inside the margin. The field-level gap (91% vs 95%) and your notes on where A fails are more informative than the headline gap.
- Trials on the same contract are not independent. Treat them as a measure of consistency, not as 90 samples.

### Where the models differed
- **A's errors are concentrated in one field: liability cap.** It returns the per-incident cap when the aggregate cap was asked for. This is an inference, so check it against your per-field numbers. If liability cap is right about 60% of the time for A, A's accuracy on the other 8 fields works out to about 95%, the same as B: (0.60 + 8 × 0.949) / 9 ≈ 0.91. Most of the gap between A and B may be this one field.
- **That error points the dangerous way.** A per-incident cap is usually lower than the aggregate. So A will tend to *under-report* the cap, and contracts whose real aggregate cap is over $1M can come in under the threshold and **skip legal review**. This is the most expensive failure in the data, and the headline accuracy hides it.
- **B's and C's errors are spread across fields.** A diffuse error rate is harder to fix with one change. It is also more likely to land on fields that nobody reviews, such as renewal or termination notice, where a wrong value means a missed renewal window.
- **About 1 contract in 5 from B or C has at least one wrong field on some run.** Legal only reviews the liability cap over $1M, so most of these errors pass through with no review. Whichever model you pick, this is the bigger exposure.
- **A's JSON is invalid 1% of the time**, about 400 contracts a month. A schema check with retry, or structured output mode, fixes this for close to nothing. It should not count against A.

## Fix the task before you pay for a bigger model

The liability cap failure looks like a field-design problem. One "liability cap" field is being asked to hold two different caps. Make these changes and then re-run all three models:

1. **Split the field:** `liability_cap_aggregate`, `liability_cap_per_incident`, `cap_basis` (fixed amount / multiple of fees / uncapped / not stated), `cap_carve_outs`. Define each one in the prompt with a short example.
2. **Require evidence:** for each field, return the verbatim source quote and its section reference. Then check in code that the quote appears in the contract text. A quote that can't be found marks the field as unverified.
3. **Normalize in code:** convert amounts to a number and a currency in code, not in the model. Where the cap is a formula, such as "fees paid in the prior 12 months", output `cap_basis = multiple_of_fees` and do not guess a dollar figure.
4. **Make the review gate fail safe:** send a contract to legal when the aggregate cap is over $1M, **or** the cap is a formula, uncapped, or unverified, **or** two cheap runs disagree on the cap. This makes the threshold robust to extraction errors.
5. **Add a cheap consistency check:** run A twice ($1.80 per 1,000) and send fields that disagree to B or to review. Your 60% all-3-runs-correct figure shows that A's run-to-run disagreement is a usable signal.

## How to decide (re-run plan)
- **Expand the set to 120–150 contracts.** That brings the margin to about ±8–9 points. Include hard cases on purpose: several caps, caps written as multiples of fees, uncapped or carve-out-only clauses, auto-renewal with notice windows, amendments that override the master agreement, and non-US governing law.
- **Make the threshold a must-pass category.** Build a sub-set of contracts with aggregate caps near or above $1M. The metric is the *missed-review rate*: the share of contracts that should go to legal but don't. Zero misses in n cases only bounds the true rate at about 3/n, so you need about 300 such contracts to claim under 1%. Synthetic variants of real clauses can fill this out.
- **Report accuracy per field and per error direction**, not just one number. A wrong renewal date is a different cost from a wrong party name.
- Have legal or a paralegal write the gold labels with a written rule for each field. Grade with code after normalization. If a model grades anything, check it against those human labels first.
- **Decision rule:**
  - Use **A, with a B fallback on disagreement or failed verification**, only if after the fix A has zero missed reviews in the threshold set and field accuracy within the margin of B on every field.
  - Otherwise use **B everywhere.** The saving is about $1,500 a year and does not justify a weaker model on legal fields.
  - Consider **C** only if the larger set shows a gap over B that is bigger than the margin, *on fields that matter*. Latency does not count against C overnight, but nothing so far justifies 4.6× B's cost.

## Recommendation
- **Model or routing rule:** **B** in production now, with the split liability fields, source quotes with code verification, and the fail-safe review gate. Re-test **A first, B on disagreement** after the fix. Adopt it only if it meets the decision rule above. At current volume it saves about $128 a month at list prices, so A needs to match B, not merely come close.
- **Trade-off:** B costs about 4.5× A, but the absolute amount is small. B's errors are spread across fields, which the review gate cannot catch. That is why per-field accuracy and the verified-quote check matter more than the choice of model.
- **Throughput:** about 1,300–1,800 contracts a night (40k spread over 22–30 nights). At B's p50 of 3.8 s, that is about 1.4–1.9 hours sequentially, and minutes with modest concurrency or a batch job. Check that the batch window and your rate limits finish before legal starts work.
- **Rollout:** run the fixed B pipeline in shadow mode alongside the current process for 1–2 weeks. Compare its review-gate decisions with legal's, then switch over. Do the same for A-with-fallback if it qualifies.
- **Guarded by:** the 120–150 contract regression set with per-field accuracy, the threshold sub-set with zero missed reviews as a hard gate, and in production, the rate of unverified quotes and the rate of legal overrides of extracted caps.
- **What would change it:** volume growing 10× or more, which makes the A-plus-fallback saving material; a larger set showing a real gap between C and B on renewal or termination fields; or legal review extending to other fields.
- **Re-run when:** a new model version ships, prices change by more than 20%, the schema changes, or contract mix shifts, for example a new paper type or more non-US contracts.
