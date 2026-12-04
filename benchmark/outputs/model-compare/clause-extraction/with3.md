# Model comparison: contract clause extraction (9 fields to JSON)

## Short answer
**Use Model B for now, and don't make a final choice yet.** This test can't separate B from C. It can't fairly judge A either, because A's main failure comes from how the task is set up, not from the model. The field that matters most is the liability cap: it decides which contracts go to legal review. Before choosing a model:

1. Split "liability cap" into two fields, per-incident and aggregate.
2. Require a quote from the contract for each cap, and check by code that the quote really appears there.
3. Re-run A, B and C on a larger set that has enough liability-cap cases.

Choose on accuracy for the liability cap, not on price. At your volume the gap between the cheapest and dearest model is about $720 a month.

## Assumptions (not stated in the request)
- All three models used the same prompt, settings and gold labels, and a person wrote the gold labels.
- "Field accuracy" is averaged over all 9 fields and all 3 runs. "All-3-runs-correct" means all 9 fields were right on all 3 runs.
- The costs are list prices per contract with no caching or batch discount. Prices were current when you tested.
- The overnight window is about 8 hours.
- Today the >$1M legal-review rule reads the single "liability cap" field. The cap legal cares about is the **aggregate** cap.

## Setup (as reported)
- Prompts: 30 contracts. Trials: 3 per model, so 90 runs per model.
- Grading: field-level exact match against gold (assumed); JSON validity checked.
- Prices: as reported, date not given. Check them again before deciding.

## Results
| Model | JSON valid | Field accuracy | All 3 runs fully correct | p50 / p95 latency | $ per 1,000 (list) | $ / month at 40k | $ / month with batch (assumed ~50% off) |
|---|---|---|---|---|---|---|---|
| A (small) | 99% | 91% | 60% (18/30) | 2.1 s / 4.0 s | $0.90 | $36 | ~$18 |
| B (mid) | 100% | 95% | 77% (23/30) | 3.8 s / 6.5 s | $4.10 | $164 | ~$82 |
| C (large) | 100% | 96% | 80% (24/30) | 9.5 s / 21 s | $19.00 | $760 | ~$380 |

Annual list cost: A $432, B $1,968, C $9,120.

### What the numbers can and cannot tell you
- **Sample size.** With 30 contracts, a contract-level rate has a margin of error of about ±1/√30, or **±18 points**. B and C differ by **one contract** (23 vs 24), so that gap tells you nothing. A and B differ by 5 contracts (18 vs 23), which is also inside the margin. Field accuracy rests on 270 field values per run, but fields from the same contract are correlated. The 1-point gap between B and C (about 3 field values per run) is noise. The 4-point gap between A and B is suggestive, nothing more.
- **Use a paired comparison.** Every model saw the same 30 contracts. Count the contracts where one model was fully correct and the other wasn't (a McNemar-style comparison). That tells you more than comparing two percentages.
- **Latency doesn't matter here.** The work runs overnight. Even C fits easily. 40,000 × 9.5 s comes to about 106 hours of serial work, so about 14 requests in parallel finish it in 8 hours. Plan for about 20 to cover p95 latency and retries. B needs about 6 in parallel, A about 3. Check your tokens-per-minute limit for whichever model you choose. Overnight jobs are also a natural fit for batch processing, which usually cuts price substantially. Confirm the provider's current batch discount.
- **Cost doesn't matter much either.** B costs about $128 a month more than A, and C about $600 a month more than B. A single wrong decision about whether a contract needs legal review will likely cost more than that. The choice should rest on the liability-cap risk.

### Where the models fail, and why that matters most
- **A's errors cluster on the liability cap.** It returns the per-incident cap where the aggregate cap is wanted. This is the worst field to get wrong. Per-incident caps are usually lower than aggregate caps, so a contract with a $5M aggregate cap and a $500k per-incident cap would read as $500k. **It would never reach legal.** That is a missed review: silent and costly. A wrong field that only triggers an unneeded review just costs reviewer time.
- **B's and C's errors are "spread across fields."** That isn't enough to decide on. You need each model's **liability-cap error rate** on its own, and how many of its cap errors would have flipped the >$1M decision in either direction. Neither is in the results yet.
- **Not enough cap cases.** If only a handful of the 30 contracts have a cap above $1M, or have both cap types, no model has really been tested on the decision that matters. Zero failures in n cases only bounds the true failure rate at about 3/n. To show the missed-review rate is under 1%, you need about **300 contracts where the cap is relevant**, stratified to include separate per-incident and aggregate caps, caps near $1M, uncapped contracts and carve-outs.
- **A's 99% JSON validity can be fixed.** That is about 400 bad outputs a month at 40k. Schema-constrained output, or validating and retrying once, removes the problem. Don't count it against A.

## Fix the task before buying a bigger model
A's main failure comes from an ambiguous field. "Liability cap" covers two different caps, and the model has to guess which one you mean. Fix that before you pay more for a bigger model.

1. **Split the field.** Use `liability_cap_per_incident` and `liability_cap_aggregate`. Each gets an amount, a currency, and an "absent" or "unlimited" option. Add a short definition and one example of each to the prompt.
2. **Require a quote as evidence.** Each cap field carries the exact sentence it came from. A code check confirms the quote appears in the contract and that the amount appears in the quote. If the quote fails the check, or the model returns "absent" where the text has cap-like wording ("shall not exceed", "aggregate", "in no event"), the contract counts as unverified.
3. **Make the review rule conservative.** Send a contract to legal if the aggregate cap is over $1M, **or** either cap is unverified, **or** the two caps are inconsistent (per-incident larger than aggregate). Today a wrong answer means a missed review. With this rule, uncertainty only costs some extra review time.
4. **Optionally, add a cheap second check.** Run the cap fields twice, or on two models. If the answers disagree, send the contract up a tier (to C) or to legal. At these prices a second B pass on the cap fields costs well under $164 a month.

Then re-run all three models on the same expanded set. A may well close most of its gap, but that is a guess until you measure it.

## How to decide (decision rule)
After the fix, pick the **cheapest model that meets all of these** on the expanded, cap-stratified set (about 150 to 300 contracts, 3 runs each):

| Gate | Threshold (proposed, set with legal) |
|---|---|
| Missed reviews: aggregate cap really > $1M but not flagged, after the conservative rule | 0 observed in ≥ 300 cap-relevant cases (bounds true rate at ≈ 1%) |
| Aggregate-cap accuracy | ≥ 98%, and consistent across all 3 runs on ≥ 95% of contracts |
| Unneeded reviews: flagged but really ≤ $1M | Below whatever extra review load legal accepts (e.g. ≤ 10% of flags) |
| Other 8 fields | ≥ 95% accuracy each, reported per field |
| JSON valid after one retry | 100% |

If two models both pass, take the cheaper one. If none passes on the aggregate cap, use the routing rule below.

## Recommendation
- **Now:** run **B** in production with the split cap fields, the quote check and the conservative review rule. B's errors show no known cluster on the field that matters, it costs about $164 a month at list price, and C hasn't shown a measurable advantage. Use batch processing if available.
- **After the re-run:** choose by the gates above.
  - **A** only if it passes every gate. It would save about $1,500 a year, which isn't worth accepting any extra risk of missed reviews.
  - **C** for everything only if B fails the cap gates and C passes them.
  - Otherwise use a **routing rule**: B extracts all 9 fields, and a contract goes to C only when a cap quote fails the check or B's runs disagree on a cap. If about 10% of contracts escalate, that is about $164 + 4,000 × $0.019 ≈ $240 a month at list price.
- **Trade-off:** a small amount of extra cost and some extra legal review in return for closing the silent, missed-review failure.
- **Guarded by:**
  - A regression set: the expanded contracts, with liability cap as its own must-pass category, run on every prompt or model change.
  - Nightly monitoring of quote-check failures, escalation rate, the share flagged over $1M, and drift in the cap distribution.
  - A monthly random audit of about 50 contracts that were **not** flagged. This is the only way to catch missed reviews in production, and legal's verdicts become new labels.
- **Rollout:**
  - Run the new pipeline in shadow mode for 2 to 4 weeks alongside whatever process runs today. Compare its flags against what legal decides on the same contracts.
  - Then switch over, keeping the audit sample.
  - Volume fits the overnight window for every candidate. Confirm your rate limits for the chosen model.
- **What would change this:**
  - After the fix, A matches B on the cap gates: choose A.
  - B's aggregate-cap accuracy falls short and C's doesn't: choose C or the routing rule.
  - Legal changes the review rule, for example to include per-incident caps: re-check the gates.
- **Re-run when:** a new model version ships, prices change by more than 20%, the prompt or schema changes, or you take on a new contract type (a new jurisdiction or new paper).

## What to bring back to make the final call
- Per-field accuracy for each model, especially for the liability cap.
- The number of the 30 contracts with an aggregate cap above $1M, and how often each model got that decision wrong, both missed and unneeded.
- The paired list of contracts each model got right and wrong.
- Current prices (list and batch), and how the gold labels were made.
