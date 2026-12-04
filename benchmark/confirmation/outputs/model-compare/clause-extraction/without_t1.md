# Contract clause extraction: which model to use and how to decide

## Short answer

- **Do not use Model A alone.** Its main error, returning the per-incident liability cap when we want the aggregate cap, breaks the one rule with legal consequences: contracts with a liability cap over $1M go to legal review. A per-incident cap is almost always lower than the aggregate cap, so A will understate caps and quietly let high-exposure contracts skip review.
- **Cost and latency don't decide this.** At 40,000 contracts a month, the most expensive model costs about $760 a month, and the overnight batch window makes C's 21s p95 irrelevant. The decision is about quality, and specifically about how accurate the liability cap is around the $1M line.
- **Recommended setup (to confirm with the larger eval below):** run **Model B as the primary extractor** and **Model C as a cross-check on liability cap** (or on every field, since that still costs under $1,000 a month). Any disagreement on the cap, any cap within ±25% of $1M, and any "no cap found" result goes to legal review. If the bigger eval shows C is clearly better than B on the cap field, make C the primary. The extra $600 a month is small next to one missed review.
- **The current test can't separate B from C.** With 30 contracts, 77% vs 80% "all 3 runs correct" is 23 vs 24 contracts, a difference of one contract. Before committing, collect per-field results and a larger, cap-focused test set.

## What the numbers say

| | A (small) | B (mid) | C (large) |
|---|---|---|---|
| JSON valid | 99% | 100% | 100% |
| Field accuracy | 91% | 95% | 96% |
| All 3 runs fully correct (of 30) | 60% (18) | 77% (23) | 80% (24) |
| Rough 95% interval on that figure | ~42–75% | ~59–88% | ~63–90% |
| p50 / p95 latency | 2.1s / 4.0s | 3.8s / 6.5s | 9.5s / 21s |
| Cost per contract | $0.0009 | $0.0041 | $0.019 |
| Monthly cost at 40k | ~$36 | ~$164 | ~$760 |
| Approx. wrong fields per month (9 fields × 40k × error rate) | ~32,000 | ~18,000 | ~14,400 |

What this tells us:

1. **A is clearly worse.** Its consistency gap (18 vs 23–24 contracts) is large enough to matter even at n=30, and its errors land on the most important field.
2. **B and C are statistically tied** on this sample. 95% vs 96% field accuracy is about 8 field errors out of 810 field extractions (30 contracts × 9 fields × 3 runs).
3. **Even the best model makes many field errors at volume.** Roughly 14,000 wrong fields a month means downstream users can't treat any single field as ground truth. That's why a check on the high-stakes field matters more than choosing between B and C.
4. **Latency isn't a constraint.** C at a 9.5s median works out to ~105 hours of sequential compute a month, or about 3.5 hours a night. With 10–20 parallel requests (or a provider batch API, which is often discounted), it finishes easily overnight.

## Why liability cap deserves separate treatment

The $1M rule turns one extracted number into a yes/no decision about legal review. The errors are not equally costly:

- **Missed review (cap understated or missing, but the true aggregate cap is above $1M):** high cost. Legal never sees a contract with material exposure.
- **Unneeded review (cap overstated):** low cost, some reviewer time.

So the main metric for model choice is **the false-negative rate on the review flag**: the share of contracts that should be flagged but aren't. Overall field accuracy comes second. A's specific failure produces exactly these false negatives, which is why A is ruled out even though it would save ~$130–720 a month.

The 30-contract results don't report per-field accuracy for B and C, so we don't yet know their review-flag false-negative rate. That number is the missing input.

## How to decide: evaluation plan

### 1. Fix the schema before comparing models further
A's error suggests the field definition is ambiguous. Split it into `liability_cap_aggregate`, `liability_cap_per_incident`, `cap_currency`, `cap_is_uncapped` (true/false) and `cap_source_text` (the quoted clause). Apply the review rule to the aggregate cap only. This will probably help all three models, and the quoted source text lets reviewers and tests check the answer quickly. Re-run all three models after the change. A small model with a clearer schema could become viable for the low-risk fields.

### 2. Build a larger, cap-focused test set
- **Size:** about 150–200 contracts with human-verified labels. That's enough to separate models by a few points on the cap field and the review flag.
- **Stratification:** deliberately oversample hard cases:
  - both per-incident and aggregate caps present
  - caps stated as a multiple of fees ("12 months of fees paid"), which need a number or a flag
  - caps near $1M (e.g., $750k–$1.5M)
  - non-USD currencies
  - carve-outs (uncapped indemnity, IP, confidentiality)
  - no cap clause at all
  - amendments that override the main agreement
  - scanned or poorly formatted contracts
- **Labels:** two reviewers on the cap fields, with disagreements resolved by legal. Record the correct review flag for each contract.
- **Runs:** 3 runs per model per contract at production settings.

### 3. Metrics, in priority order
1. **Review-flag false-negative rate** (should be flagged, wasn't). Target: 0 on the test set, and no more than ~1% after including the cross-check.
2. **Aggregate cap accuracy** (exact value and currency).
3. **Per-field accuracy for the other 8 fields**, reported separately. Weight them by how much each matters downstream (e.g., renewal and termination notice likely matter more than party-name formatting).
4. **Consistency:** share of contracts where all 3 runs agree. Disagreement between runs is also a useful uncertainty signal in production.
5. **JSON validity after one retry:** must be 100%. A's 1% failure is easy to handle with a validator and retry, so it isn't decisive.
6. **Cost and throughput:** only needs to fit the overnight window.

### 4. Test the combinations, not just single models
Evaluate these setups on the new test set:
- B alone
- C alone
- B primary + C cross-check on cap (disagreement → review)
- B primary + C on all fields (disagreement → flag field)
- A for the low-risk fields + B or C for the cap (only if A passes the low-risk fields after the schema fix)

For each, report the review-flag false-negative rate, the share of contracts sent to review (reviewer workload), and monthly cost.

### 5. Decision rule
Choose the cheapest setup that:
- has a review-flag false-negative rate at or below the agreed target (set with legal; proposed: zero misses on the test set),
- adds no more than an agreed amount of extra review volume (proposed: ≤10% more contracts than the true >$1M share),
- meets per-field accuracy targets for the fields downstream users depend on,
- finishes within the overnight window.

Given the costs above, any setup that meets the quality targets is affordable. Favor whichever has the fewest missed reviews and stop optimizing on cost.

## Production safeguards (whichever model wins)
- **Validator and retry** for JSON shape, currency codes, and numeric parsing.
- **Rule-based review triggers on top of the model:** cap ≥ $750k, cap missing, uncapped carve-out detected, non-USD currency, run-to-run disagreement, or B/C disagreement → legal review.
- **Ongoing audit:** each month, legal re-checks a random sample (e.g., 50 contracts that were *not* flagged) to measure real-world missed reviews.
- **Regression gate:** re-run the test set before any prompt, schema or model version change, and block the change if the false-negative rate rises.

## Assumptions
- Missing a legal review costs far more than an unneeded one, and a reviewer's time on one contract costs far more than the $0.02 model cost.
- The reported "field accuracy" is averaged across all 9 fields and all runs.
- Prices are list prices, with no batch discount applied.
- No data-residency or vendor constraint rules out any of the three models.
