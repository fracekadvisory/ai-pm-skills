# Contract Clause Extraction: Model Choice and How to Decide

## Short answer

Use **Model B as the primary extractor** and add a **second check on the liability cap field**, because that field decides which contracts legal reviews. Do not use Model A as it stands. Do not pay for Model C across all fields on the strength of this test, because the test cannot tell B and C apart.

Before you commit, run a larger test focused on the liability cap. The 30-contract test is enough to rule A out for now. It is not enough to choose between B and C.

## Assumptions

- The extracted fields feed a contract database or tracker, and the liability cap also drives routing: an aggregate cap above $1M goes to legal review.
- "Field accuracy" means exact match against a human-labeled answer, averaged over 9 fields × 30 contracts × 3 runs (810 field extractions per model).
- Overnight processing means latency only matters if it threatens the batch window (assumed to be about 8 hours).
- Prices are list prices with no batch discount. If your provider discounts batch jobs, every cost below gets smaller and the conclusions stay the same.
- Missing a contract that should go to legal costs far more than an extra review. A missed high-exposure contract is a business risk. An extra review costs maybe an hour of a lawyer's time.

## What the numbers say

### Cost is not the deciding factor

| Model | $/1k | Monthly cost (40k contracts) | Annual |
|---|---|---|---|
| A | $0.90 | $36 | $432 |
| B | $4.10 | $164 | $1,968 |
| C | $19.00 | $760 | $9,120 |

The most expensive option costs about $725/month more than the cheapest. That is roughly two to four hours of a lawyer's time, or one escalation that goes wrong. Choose on error profile, especially on the liability cap. Price barely matters here.

### Latency is not the deciding factor either, but plan for capacity

Run one at a time, 40k contracts at C's p50 of 9.5s would take about 105 hours. To finish in 8 hours you need roughly 15 or more parallel requests for C, plus headroom for the 21s p95 tail and retries. B needs about 6 or more. That is a rate-limit and orchestration question, not a reason to reject C. Confirm your account's throughput limits before choosing C.

### Model A's error is the dangerous kind

A's 91% field accuracy hides a systematic error on the field that matters most. Returning the **per-incident cap instead of the aggregate cap** usually means returning a *smaller* number, because per-incident caps are typically at or below the aggregate. So A will report some contracts as under $1M when their aggregate exposure is over $1M. Those contracts skip legal review. That is a silent false negative on your one safety control.

A's error is systematic, not random. That makes it fixable in principle, for example with a prompt that asks for per-incident and aggregate caps as separate fields. But saving $128/month against B does not justify the engineering and validation work. Revisit A only if volume grows 10× or more.

### B vs C: the test cannot separate them

- **Field accuracy 95% vs 96%:** across 810 extractions that is about 8 more correct fields for C. With a sample this small, the uncertainty on each number is about ±1.5 points, so the gap is within noise.
- **All-3-runs-correct 77% vs 80%:** across 30 contracts, that is 23 vs 24 contracts. It is a difference of **one contract**.
- **JSON validity 99% vs 100%:** A's 99% across 90 runs is about one failure. Handle it with schema validation and a retry whatever model you pick.

### Every model is wrong often enough that you need a safety net

Even the best result (C, 80% all-runs-correct) means about 1 in 5 contracts had an error in at least one run. At 40k/month that is on the order of 8,000 contracts with some error under C, about 9,000 under B, and 16,000 under A. Run-to-run inconsistency is also a signal in itself: when the same model gives different answers on the same contract, the clause is probably ambiguous. Use that.

## Recommended design

1. **Primary extraction with B** for all 9 fields. Use temperature 0, schema-constrained JSON output, and a validation-plus-retry step.
2. **Change the schema for the liability cap.** Extract `per_incident_cap`, `aggregate_cap`, `cap_basis` (fixed amount, multiple of fees, uncapped, or carve-outs), and the quoted source clause. Many caps are written as "fees paid in the prior 12 months," not as a dollar amount. Decide how those compare against $1M. If they can't be resolved, send them to review.
3. **Second, independent read of the cap only.** Run C (or a second B pass with a different prompt) on the liability cap fields. If the two disagree, or either one is at or above roughly $750k–$1M, or `cap_basis` is not a fixed amount, send the contract to legal review. Running C on every contract costs at most $760/month, and less if you only send it the clause.
4. **Use evidence quotes.** Require the model to return the exact text it extracted each value from. Check programmatically that the quote appears in the contract. A value with no matching quote gets flagged.
5. **Ongoing monitoring.** Each month, have legal label a random sample of non-routed contracts (for example 50–100) and measure how many should have been routed but weren't. That is the metric that matters, and today nobody can see it.

Under this design, the routing decision does not depend on any single model being right.

## How to make the final decision

### 1. Build a better test set
- **Size:** 200–300 contracts. Comparing models on the same contracts lets you use paired tests (McNemar on per-contract correctness), which need fewer contracts than comparing independent samples.
- **Stratify** by contract type, length, cap structure (fixed, fee-based, uncapped, carve-outs, separate per-incident and aggregate caps), and **oversample caps near $1M** (for example $500k–$2M). Threshold-crossing errors only happen near the threshold.
- **Labels:** two annotators from legal, with disagreements resolved by a senior reviewer. Record the label disagreement rate. If humans disagree 3% of the time on a field, no model can be measured more precisely than that.

### 2. Measure what matters, weighted by consequence
| Metric | Why |
|---|---|
| **Routing recall:** share of contracts with aggregate cap > $1M that get routed | The safety control. This is the primary gate. |
| Routing precision / extra-review volume | Legal workload |
| Per-field accuracy (not averaged) | Averages hide systematic errors like A's |
| Consistency across 3 runs, per field | Tells you whether disagreement works as an uncertainty signal |
| JSON validity after retry | Should be 100% after retry |
| Cost and batch completion time at 40k | Confirms the system can run in production |

### 3. Decision rules (set these before you see results)
- **Hard gate:** routing recall for the full pipeline (model plus cap check plus rules) of at least 99% on the >$1M set, with zero misses on contracts above $2M. If a pipeline fails this gate, it is out.
- **Among pipelines that pass the gate:** pick the one with the fewest *material* field errors (party names, term, renewal, termination notice) per 100 contracts. Choose a more expensive model only if the difference is statistically significant (paired test, p < 0.05) **or** if it measurably cuts extra review volume.
- **Tie-breaker:** lower cost, then simpler operation.

### 4. Testing in production
Run the chosen pipeline in shadow mode next to the current process for 2–4 weeks. Compare routing decisions against what legal would have done, then switch over. After that, keep the monthly sample audit running and re-run the test set when a model version changes or when you add new contract types.

## Bottom line

- **Now:** B, with a split liability-cap schema, a second independent check on the cap, and conservative routing near the threshold.
- **Not A:** its main error weakens the legal-review control, and the savings are trivial.
- **C:** use it where it pays for itself, as the second reader on the liability cap. Make it the primary model only if a larger, stratified test shows a significant gain over B.
- **Decide** on routing recall and per-field errors weighted by business impact, measured on 200–300 stratified contracts labeled by two annotators. Don't decide on blended accuracy from 30 contracts.
