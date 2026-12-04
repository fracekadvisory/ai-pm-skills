# Contract Clause Extraction: Model Choice and Decision Rule

## Short answer

- **Do not use Model A on its own.** Its main error is in the liability cap, the one field that decides whether legal reviews a contract. It returns the per-incident cap instead of the aggregate cap. The per-incident cap is usually the lower figure, so this error is likely to push contracts that should go to legal below the $1M line, where they get missed.
- **Provisional choice: Model B as the main extractor, plus a liability-cap safeguard** (details below). Do not finalize it until the larger eval described here confirms it.
- **Model C is not clearly better than B.** On 30 contracts, the gap between them (96% vs 95% field accuracy, 80% vs 77% all-runs-correct) comes to about one contract. That is noise. C costs about 4.6x as much and runs 2.5–3x slower. If the larger eval shows C is meaningfully better on the liability cap, switch to C. The cost is low enough that it should not hold you back.
- **Cost and latency barely matter here.** Let liability-cap correctness decide.

## What the numbers say

### Cost at 40,000 contracts/month

| Model | $/1k | Monthly | Annual |
|---|---|---|---|
| A | $0.90 | $36 | $432 |
| B | $4.10 | $164 | $1,968 |
| C | $19.00 | $760 | $9,120 |

The biggest gap, C vs A, is about $725/month. One missed review of a contract with an uncapped or high-cap liability exposure could easily cost more than a year of the most expensive model. A few hours of lawyer time spent on false-positive reviews could too. Don't pick a model to save money.

### Latency

The work runs overnight in a batch, so p50 and p95 latency don't affect users. They matter only for throughput. For 40k contracts in an assumed 8-hour window:

- A: 40k × 2.1s ≈ 23 hours of sequential compute, so about 3 parallel workers
- B: 40k × 3.8s ≈ 42 hours, so about 6 workers
- C: 40k × 9.5s ≈ 106 hours, so about 14 workers, with more headroom needed for the 21s p95 tail and retries

All three are feasible. For C, confirm that your rate limits (requests and tokens per minute) can sustain about 15–20 concurrent calls. Also confirm how the batch recovers if it doesn't finish by morning.

### How much the eval can tell you (30 contracts)

- 30 contracts × 9 fields = 270 field values per run, or 810 across 3 runs. A 1-point gap in field accuracy is about 3 fields per run.
- "All 3 runs fully correct": 60% / 77% / 80% means about 18 / 23 / 24 contracts. B and C differ by one contract.
- The 95% confidence interval on 80% with n = 30 runs from roughly 63% to 91%. B and C can't be told apart. A vs C (60% vs 80%) is a likely real gap, but not a certain one.
- Overall field accuracy hides the field that matters. The results don't give B's or C's liability-cap accuracy separately. That number is the one the decision depends on.

### Why A's error pattern is disqualifying, not just "slightly worse"

A's errors aren't random. They're systematic, and they hit the routing field. The likely direction (per-incident < aggregate) causes **false negatives in legal review**: a contract with a $5M aggregate cap and a $500k per-incident cap gets read as $500k and skips legal. A false positive costs some lawyer time. A false negative is a risk nobody reviewed. Treat these as different costs.

One caveat: this direction is an inference. Check the A error cases to confirm the per-incident value was lower than the aggregate in most of them, and to see how many crossed the $1M line.

## Recommended setup (provisional)

1. **Main extractor: Model B** for all 9 fields.
2. **Liability-cap safeguard**, choosing one of these by eval results:
   - **Option 1 (preferred to test first):** run a second, independent extraction of the liability cap only, using Model C or a second B call with a cap-specific prompt. If the two values disagree, send the contract to legal.
   - **Option 2:** change the schema to ask for `per_incident_cap`, `aggregate_cap`, `cap_carve_outs` and `cap_is_uncapped_or_unclear` as separate fields. Route to legal if the aggregate cap is > $1M, if it's missing or unclear, if there are carve-outs (for example, uncapped indemnity or data breach), or if any cap value falls within ±20% of $1M.
   - Option 2 is a prompt and schema change and works with any model. Do it regardless. It also fixes the specific confusion Model A shows.
3. **Conservative routing rule:** when in doubt, review. The rule should accept false positives (extra reviews) and avoid false negatives (missed reviews). Track the false-positive rate so it doesn't swamp legal.
4. **Validation and retry:** schema-validate every output. On invalid JSON, retry once, then fall back to the next model. A's 99% JSON validity would mean about 400 failures a month, which is manageable with a retry. B and C were at 100% on this small set, but keep the retry.
5. **Normalization layer** in code, not in the model: currency, amounts ("two million dollars" → 2000000), dates, term units, and governing-law jurisdiction names. Many "accuracy" errors in this kind of task are really formatting differences. Score after normalization.

Expected cost: B for all fields plus a C cap-only check is roughly $164 + $760 ≈ $924/month, because the whole contract is still read. B + B is about $330/month. Both are negligible next to legal review time.

## How to decide: the eval to run before committing

### 1. Build a bigger, targeted test set

- **Size:** about 200–300 contracts. 30 is fine for a first look but too small to separate B from C or to establish a safety rate.
- **Sampling:** a random sample from real volume, plus an oversample of hard cases:
  - contracts with both per-incident and aggregate caps
  - caps near $1M ($500k–$2M)
  - caps expressed as a multiple of fees ("12 months of fees paid") rather than a dollar amount
  - carve-outs and super-caps (uncapped indemnity, separate data-breach caps)
  - no cap, or a mutual cap that differs by party
  - amendments, order forms, or MSAs where the cap is in a different document or section
  - auto-renewal with notice windows, and evergreen terms
  - non-USD currencies and non-US governing law
  - scanned/OCR documents, if you process them
- **Labels:** two people label the liability-cap fields and routing decision independently, and a lawyer resolves disagreements. Write the labeling guide first, covering things like how to record "fees paid in prior 12 months". If your labelers don't agree on a field, the model can't be scored on it.
- **Routing positives:** make sure the set includes at least 100 contracts that truly need legal review. If there are zero misses on 100 positives, the 95% upper bound on the miss rate is about 3%. Getting below 1% would need about 300 positives.

### 2. Measure what matters, per model and per setup

Run each candidate setup (A alone, B alone, C alone, B + cap check, A + new schema, B + new schema) 3 times per contract.

| Metric | Why |
|---|---|
| **Legal-review recall:** share of contracts that truly need review that get routed to legal | The safety metric. It's the gate. |
| Legal-review false-positive rate | Cost to the legal team |
| Liability-cap exact accuracy (after normalization) | Shows why routing is right or wrong |
| Per-field accuracy for the other 8 fields | Overall quality; find any weak field |
| Per-contract all-fields-correct, and consistency across the 3 runs | How much downstream trust and spot-checking you need |
| JSON validity after one retry | Pipeline reliability |
| Cost/month at 40k, throughput vs. the overnight window | Feasibility, not a decision driver |

Also categorize errors by type (wrong value, wrong cap type, missed carve-out, hallucinated value, missing field, formatting), not just as right or wrong.

### 3. Decision rule (agree with legal before seeing results)

1. **Gate: legal-review recall.** Agree a target with legal, for example zero misses on the routing positives, or at most 1 in 100. Any setup that fails is out, whatever it costs.
2. **Gate: JSON validity ≥ 99.9% after retry**, and the batch finishes within the overnight window with margin, including the p95 tail and retries.
3. **Gate: no field below an agreed floor**, for example ≥ 95% on each of the 9 fields. Set it lower for genuinely ambiguous fields if legal agrees.
4. **Among setups that pass,** pick the one with the fewest false-positive legal reviews. If those are close, pick the most consistent across runs, then the cheapest.
5. Treat differences under about 2–3 points on a few hundred contracts as ties. Don't choose on noise.

With costs this low, the likely result is "B or C plus the cap check". Choose B unless C clearly reduces liability-cap errors or false-positive reviews.

### 4. In production

- Shadow-run the chosen setup on one week of real volume next to your current process, if there is one. Have legal spot-check a sample of contracts that were **not** routed (for example, 20–50 a week), because that is where misses hide.
- Log the model version, prompt version and raw output for every contract. Re-run the eval set on any model or prompt change before it ships.
- Monitor drift: watch the share of contracts routed to legal each week, cap-extraction disagreement rates (if you run the dual extraction), and JSON retries. A sudden change in the routed share is the earliest warning sign.

## Assumptions

- "Field accuracy" is averaged over all 9 fields and all runs. "All-3-runs-correct" means all 9 fields correct in each of the 3 runs.
- The $1M review threshold applies to the aggregate liability cap. Contracts with no cap or an unclear cap should also go to legal. Confirm this with legal.
- Costs scale linearly with volume, and the same contract length mix applies in production.
- The overnight window is about 8 hours.
- A's per-incident value is usually lower than the aggregate. This is inferred from how such clauses are normally structured and needs checking against the actual error cases.

## Open questions to close

1. What are B's and C's liability-cap accuracies specifically, and which way do their errors go?
2. In how many of A's cap errors did the wrong value move the contract across the $1M line?
3. What miss rate will legal accept, and what false-positive rate can they absorb?
4. Do contracts arrive as clean text or as scans? OCR quality may matter more than which model you pick.
