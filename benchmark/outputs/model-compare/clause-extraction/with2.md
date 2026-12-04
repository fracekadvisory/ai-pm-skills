# Model comparison: contract clause extraction (9 fields to JSON)

## Short answer
- **Don't use Model A for the liability cap.** Its errors fall on the one field that decides whether legal reviews a contract.
- **Use Model B as the default extractor.** Add a run-agreement check on the liability cap, and send any contract where that check fails to legal review.
- **The 30-contract test can't tell B and C apart.** On the strictest measure, they differ by one contract. Before committing to B or C long term, run a test of 150 to 300 contracts focused on liability caps.
- **Cost and latency barely matter here.** The gap between the cheapest and most expensive option is about $724 a month, and the job runs overnight. The decision depends on how many liability caps above $1M each option misses.

## Setup (as reported)
- Prompts: 30 commercial contracts; trials: 3 per model (90 runs per model)
- Grading: JSON validity; field accuracy against gold values on 9 fields; consistency = share of contracts where all 3 runs were fully correct
- Prices: the cost per 1,000 contracts you reported. Batch or cached prices weren't given.

Assumptions I made:
- The gold labels came from someone with legal training, and "liability cap" in the gold set means the **aggregate** cap.
- All models used the same prompt, settings and schema.
- 40,000 contracts a month, spread evenly over about 30 nights, is about 1,333 contracts a night.

## Results
| Model | Instructions (JSON valid) | Quality (field accuracy) | Consistency (all 3 runs correct) | p50 / p95 latency | Avg output tokens | $ per 1,000 (list) | $ per month at 40k |
|---|---|---|---|---|---|---|---|
| A (small) | 99% | 91% | 60% (18/30) | 2.1 s / 4.0 s | not reported | $0.90 | $36 |
| B (mid) | 100% | 95% | 77% (23/30) | 3.8 s / 6.5 s | not reported | $4.10 | $164 |
| C (large) | 100% | 96% | 80% (24/30) | 9.5 s / 21 s | not reported | $19.00 | $760 |

### What the sample can and can't tell you
- With 30 contracts, a contract-level rate has a margin of error of about ±1/√30, or **±18 points**.
- **B vs C:** 77% vs 80% is a difference of **one contract** (23 vs 24). Field accuracy differs by 1 point. These models are not distinguishable on this data.
- **A vs B:** 60% vs 77% is 5 contracts, which is inside the ±18-point margin. On averages alone, A being worse is suggestive but not proven. The failure pattern below is what settles it.
- The 3 runs of the same contract are not independent samples. The effective sample size is 30, not 90 or 810.

### Where the models differed
- **A's errors are concentrated on the liability cap.** There are 270 field values per run (30 contracts × 9 fields), or 810 across 3 runs. At 91% accuracy, A got about 73 of them wrong. If "mostly" means more than half, at least 37 of those errors are on the cap. That works out to A getting the cap wrong in **more than 40% of its 90 cap extractions**.
- **The error is the costly kind.** A returns the per-incident cap instead of the aggregate cap. A per-incident cap is usually the same as or lower than the aggregate. So A will often report a contract with an aggregate cap above $1M as being under $1M, and that contract **skips legal review**. Of all the possible errors, this one causes the most harm.
- **B's and C's errors are spread across fields.** The breakdown doesn't say how accurate either model is on the liability cap specifically. That number is the one the decision needs (see next steps).
- **A's 1% invalid JSON** is about 400 failed calls a month. This is fixable with schema-constrained output and a retry, so it isn't the reason to reject A.

### Cost and throughput
- Monthly cost:
  - A: $36
  - B: $164
  - C: $760
- **B vs C:** C costs $596 a month more, or about $7.2k a year. One missed legal review on a contract worth more than $1M could cost more than that.
- **A vs B:** A saves only $128 a month. That doesn't justify running a two-model pipeline that uses A for the 8 easier fields.
- **Latency doesn't matter for an overnight job.** Even C at 9.5 s p50, run one contract at a time, takes about 3.5 hours for 1,333 contracts. At a concurrency of 10, it takes about 20 minutes.
  - Check your rate limits (requests and tokens per minute) against contract length.
- **Batch processing fits this workload.** If your provider offers a batch discount, all of these costs drop.
  - Check the current batch price and its completion window against your overnight cutoff before you count on it.

## Recommendation

### Model or routing rule
**B for all 9 fields**, with a liability-cap guard:
1. Run B **3 times** on each contract. You already did this in the eval, so you have the agreement data.
2. Send a contract to legal review if any of these is true:
   - Any run's aggregate cap is **≥ $1M**.
   - The runs **disagree** on the cap.
   - The cap is **uncapped, missing, or expressed as a formula**, for example "12 months of fees" with no amount stated.
3. Otherwise, use the majority value.

Cost is 3 × $4.10 = **$12.30 per 1,000 contracts, or about $492 a month**. That is still below C run once.

### Before relying on the guard, measure it on data you already have
- Of the contracts where B got the cap wrong in the 30-contract test, how many showed disagreement between runs?
- If B's cap errors are mostly **consistent** (the same wrong answer in all 3 runs), the agreement check won't catch them. In that case, use B plus a second model on the cap only. C is the candidate: about $23 per 1,000, or about $924 a month.

### How to decide B vs C
Run a test focused on liability caps:
- **Size: 150 to 300 contracts**, with legal labeling the aggregate cap and whether the contract should go to review.
- **Over-sample the hard cases:**
  - Per-incident and aggregate caps in the same contract
  - Uncapped liability
  - Caps as a multiple of fees
  - Carve-outs (IP, confidentiality, indemnity)
  - Caps changed by amendments
  - Caps in different currencies
  - Values close to $1M
- **Primary metric: review-routing miss rate.** This is the share of contracts that should go to legal (aggregate cap above $1M or uncapped) but that the pipeline lets through.
  - Treat it as a must-pass. Zero misses across n of these contracts bounds the true miss rate at about 3/n.
  - **To claim a miss rate of 2% or lower, include at least 150 contracts that should go to legal.**
- **Secondary metrics:**
  - Accuracy on each of the other 8 fields
  - Extra contracts flagged for legal, which uses up legal's review time
- **Decision rule, set in advance:**
  - Choose the cheapest setup with zero routing misses and a flag rate legal can handle.
  - If B with the guard and C are tied on misses, choose B. If only C reaches zero, choose C. At $760 a month, cost isn't a reason to accept misses.

### Trade-off
- You get B's lower cost and near-C accuracy.
- In return, legal reviews more contracts (every disagreement or unclear cap gets flagged). That load needs to be measured.
- We're also relying on B's run disagreement to signal its errors. That hasn't been verified yet.

### Guarded by
- A regression set of contracts with tricky caps, run on every prompt or model change, with routing misses tracked as their own category
- A weekly audit: legal checks a random sample of contracts that were *not* flagged, to catch misses in production

### Rollout
1. Run the new pipeline in shadow mode for 2 to 4 weeks, alongside your current process.
2. Compare its routing decisions with legal's on the audited sample.
3. Switch over once there are zero misses and the flag rate is acceptable.

### What would change this
- B's cap errors turn out to be consistent across runs: add C as a second check on the cap.
- C clearly beats B on routing misses in the larger test: switch to C.
- Legal can't handle the flag rate: change what triggers a flag, not the miss target.

### Re-run when
- A new model version ships
- Prices change by more than 20%
- The mix of contract types changes, for example new templates or jurisdictions
- The $1M review threshold changes
