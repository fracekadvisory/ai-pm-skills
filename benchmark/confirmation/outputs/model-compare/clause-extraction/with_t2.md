# Model comparison: contract clause extraction (9 fields to JSON)

## Short answer
- **Use Model B now, and fix the liability cap field before you compare again.** Don't move to C. It costs about $7,150 a year more than B, and its advantage (1 point on field accuracy, 3 points on consistency) is too small for 30 contracts to show.
- **Don't drop to A yet.** A's errors fall on the liability cap, the one field that decides whether legal reviews a contract. A also saves only about $1,540 a year compared with B. If you split the field and verify the quote it is based on, A may become usable. Check that with a re-run before you trust it.
- **Choose on liability cap errors, not on cost or latency.** All three models cost under $800 a month at this volume, and the job runs overnight, so latency hardly matters. What does matter is how often each model lets a contract with an aggregate cap over $1M slip past legal review.

## Assumptions
- The costs you gave ($/1,000 contracts) are measured list prices. I have not checked current provider prices.
- "Processed overnight" means latency does not affect users. Each night's batch only has to finish before morning.
- Contract text differs on every call, so prompt caching only helps with the system prompt and the schema. The savings come mostly from batch processing, not caching.
- Batch APIs are commonly about 50% cheaper. That figure is an assumption, so check it with your provider.
- "Field accuracy" means the share of the 270 field values (30 contracts × 9 fields) that exactly match a human-labeled gold answer, averaged over the 3 runs.

## Setup (as tested)
- Prompts: 30 contracts × 9 fields; 3 runs per model
- Grading: JSON validity by code; field accuracy against gold labels; consistency = share of contracts where all 3 runs were fully correct
- Prices used: the measured $/1,000 contract figures you supplied

## Results
| Model | Instructions (valid JSON) | Quality (field accuracy) | Consistency (all 3 runs fully correct) | p50 / p95 latency | Avg output tokens | $ per 1,000 (list / batch est.) | $ per month at 40k (list) |
|---|---|---|---|---|---|---|---|
| A (small) | 99% | 91% | 60% | 2.1 s / 4.0 s | not reported | $0.90 / ~$0.45 | $36 |
| B (mid) | 100% | 95% | 77% | 3.8 s / 6.5 s | not reported | $4.10 / ~$2.05 | $164 |
| C (large) | 100% | 96% | 80% | 9.5 s / 21 s | not reported | $19.00 / ~$9.50 | $760 |

Per year at list price: A $432, B $1,968, C $9,120. B costs $128 a month ($1,536 a year) more than A. C costs $596 a month ($7,152 a year) more than B.

### Where models differed
- **A fails on the field that matters most.** A averages about 0.81 field errors per contract (9% × 9 fields), and you say most of them are liability cap. If half of them are, A gets the liability cap wrong on about 40% of contracts. If two-thirds are, it's about 54%. B and C spread their errors across fields, which puts them at roughly 5% and 4% per field, liability cap included. This is inferred from your summary, so pull the actual per-field error table before relying on it.
- **The direction of A's error is the dangerous one.** A per-incident cap is usually lower than the aggregate cap. When A reports the per-incident figure, a contract with a $5M aggregate cap can show up as $500k and skip legal review. That's a missed review, not a wasted one.
- **B and C cannot be told apart.** With 30 contracts, contract-level rates such as consistency carry a margin of error of about ±18 points (1/√30). The 3-point consistency gap between B and C is well inside that. A vs B on consistency (60% vs 77%, a 17-point gap) is at the edge of the margin. Field-level accuracy rests on 270 values, which gives about ±6 points, but fields within the same contract are correlated, so the real margin is wider. The B-over-A result is suggestive, not proven.
- **Latency does not decide this.** Assume 40,000 contracts a month is about 1,300 to 1,900 a night (30 nights or 21 business nights). At C's p50 of 9.5 s, an 8-hour window needs only about 1 call running at a time (1,900 × 9.5 s ≈ 5 hours). Even with retries and p95 tails, a concurrency of 2 to 4 is enough. Confirm your rate limits, but any of the three fits the window.

## What to fix before re-running (cheaper than a bigger model)
A's failures cluster on one field because the field is ambiguous. "Liability cap" covers two different numbers. Fix the task design first.
1. **Split the field.** Replace `liability_cap` with `liability_cap_per_incident`, `liability_cap_aggregate`, `cap_basis` (fixed amount / multiple of fees / uncapped / not stated) and `cap_carve_outs` (e.g., IP indemnity, confidentiality, gross negligence). Define each one in the prompt with a short example.
2. **Require evidence.** For every field, return a verbatim quote and a section reference.
3. **Verify the quote in code.** Check that the quote appears in the contract text, allowing for whitespace normalization, and that the extracted number parses from the quote. If the check fails, mark the field "unverified".
4. **Make the review rule conservative.** Send a contract to legal if the aggregate cap is ≥ $1M, or the cap is uncapped or not found, or the cap quote fails verification, or the extracted cap is based on a multiple of fees that can't be resolved to a dollar figure.
5. **Add a cheap second check on the threshold field only.** Run the liability cap extraction twice, or with a second model. If the two disagree, send the contract to review. On B, a second full run adds $164 a month. A cap-only call would cost less.

## Re-run plan (to decide A vs B and to guard the threshold)
- **Expand the set to about 150 contracts**, 3 runs each, all models, same settings. Oversample the hard cases: contracts that state both caps, uncapped contracts, caps expressed as a multiple of fees, caps changed by amendment, carve-outs, and contracts with an aggregate cap near $1M. With 150 contracts the contract-level margin is about ±8 points.
- **Get gold labels from legal**, and have a second reviewer double-label about 30 contracts so you know how much reviewers themselves disagree on fields such as renewal and termination notice.
- **Report liability cap as its own category.** Report the review-threshold miss rate separately too: the share of contracts with an aggregate cap ≥ $1M that the pipeline would *not* route to legal. That's the metric that decides this. With about 100 contracts above $1M, zero misses bounds the true miss rate at about 3%. To claim under 1%, you need about 300 such contracts, which you can collect over the first months of shadow running.
- **Run the variants separately.** Test A and B both before and after the field split and quote verification, so you can see how much the fix bought. That is the "change one thing at a time" rule.

## Recommendation
- **Model or routing rule:** B for all 9 fields, starting with the fixes above. If A with the fixes matches B on the liability cap threshold miss rate (zero or near-zero misses on the expanded set), you can consider a route: A for every field, B re-checks the liability cap, and disagreements go to legal. At current volume that saves too little to be worth the extra moving part. Revisit it only if volume grows about 10×.
- **Trade-off:** B costs $128 a month more than A in exchange for errors that don't concentrate on the threshold field. C costs $596 a month more than B, and so far no measured benefit justifies it.
- **Guarded by:**
  - quote verification on every field
  - the conservative review rule
  - a regression set of at least 150 contracts, with liability cap and threshold misses tracked as their own categories
  - a weekly audit of about 50 production contracts against legal's review outcomes
- **Rollout:** Run B with the fixes in shadow mode for 2 to 4 weeks. During that time, extract every contract but keep the current process in place, and compare the results with what legal finds. Cut over once the threshold miss rate on shadow data is zero or within the agreed bound. Use the batch API for the overnight job.
- **What would change this:**
  - C beating B by more than the margin on the expanded set, especially on liability cap
  - the fixed A matching B on threshold misses together with a large volume increase
  - a field other than liability cap turning out to drive costly downstream errors (e.g., auto-renewal dates)
- **Re-run when:**
  - any candidate ships a new version
  - prices change by more than about 20%
  - the contract mix shifts (new templates, new jurisdictions)
  - the threshold miss rate in the weekly audit goes above zero
