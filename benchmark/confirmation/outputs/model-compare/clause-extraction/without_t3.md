# Clause extraction: which model to use, and how to decide

## Short answer

- **Don't use Model A for this job as it stands.** Its main error is on the liability cap, which is the one field that decides whether legal sees a contract. It also errs in the unsafe direction: a per-incident cap is normally no larger than the aggregate cap, so A will under-report caps and send contracts that should go to legal straight past them.
- **Cost and latency shouldn't drive this decision.** At 40,000 contracts a month, A costs about $36/month, B about $164 and C about $760. The B-to-C gap is roughly $600/month (~$7k/year), which is less than the cost of one bad miss on a high-value contract. The batch runs overnight, so latency only has to fit the window, and all three models fit (see below).
- **The current test can't tell B and C apart.** With 30 contracts, 77% vs 80% "all 3 runs correct" is 23 vs 24 contracts, a one-contract difference. The 95% interval on 24/30 runs from about 63% to 90%.
- **Recommendation:** run **B now** with the guardrails below, and run a larger eval weighted toward the liability cap. Decide in advance that you'll switch to **C** if it is clearly better on the fields that matter, because the price difference is too small to justify keeping a less accurate model.
- **The bigger risk is the pipeline, not the model choice.** Even the best model gets about 1 field in 25 wrong. At 40k contracts × 9 fields = 360k fields a month, that's on the order of 14,000 wrong fields a month whichever model you pick. You need checks that catch errors, especially the ones that keep a contract away from legal.

## What the numbers say

| | A (small) | B (mid) | C (large) |
|---|---|---|---|
| JSON valid | 99% | 100% | 100% |
| Field accuracy | 91% | 95% | 96% |
| All 3 runs fully correct | 60% (18/30) | 77% (23/30) | 80% (24/30) |
| p50 / p95 latency | 2.1s / 4.0s | 3.8s / 6.5s | 9.5s / 21s |
| Cost per month (40k) | ~$36 | ~$164 | ~$760 |
| Cost per year | ~$430 | ~$2,000 | ~$9,100 |

What follows from this:

1. **A is clearly worse, and its errors are concentrated in one place.** The 4–5 point accuracy gap is real, and the errors aren't random. They come from a misunderstanding about which cap the field means. That makes A predictable but also dangerous, because the error lines up exactly with the legal-review rule.
2. **B vs C is within noise.** One point of field accuracy is about 3 fields out of 270 per run. B's and C's errors are "spread across fields," so there's no single fix that would separate them either.
3. **JSON validity isn't a differentiator.** A's 1% is about one bad output in 90. A retry with schema validation handles it.
4. **Latency fits the overnight window for all three.** 40k a month is about 1,300 contracts a night if processing runs every day (about 1,800 on weekdays only). For C, that's about 3.5 hours sequentially at p50, or about 20 minutes with 10 parallel requests. Check the provider's rate limits, but this isn't a constraint.
5. **Unit cost is too small to matter.** Even a routing setup that sends easy fields to A and only the liability cap to B or C would save tens of dollars a month and add a second code path. That isn't worth it.

## Why the liability cap needs special handling

The legal-review rule (cap > $1M → legal) turns one extracted field into a routing decision. That routing can go wrong in two ways, and they cost very different amounts:

- **False negative (worse):** the real aggregate cap is over $1M, or the contract is uncapped, but the extracted value is ≤ $1M or missing. The contract skips legal review and **nobody ever sees the error.** This is A's typical failure.
- **False positive (cheaper):** a contract goes to legal when it didn't need to. That costs reviewer time and gets noticed.

Field accuracy treats these two errors as the same. The decision should be based on the **false-negative rate on the routing decision**, not on overall accuracy.

Cases the current 9-field schema probably handles badly (assumed, so check them in the eval):

- Separate per-incident and aggregate caps (A's known problem)
- Caps written as a formula ("fees paid in the prior 12 months", "2× annual contract value") that can't be turned into a dollar figure without outside data
- Uncapped liability, or carve-outs (IP indemnity, data breach, confidentiality) that are uncapped or have a higher "super-cap"
- Non-USD caps
- Caps changed by amendments or order forms
- Values just around $1M

## Changes to make no matter which model you pick

1. **Split the field.** Replace `liability_cap` with `aggregate_cap`, `per_incident_cap`, `cap_type` (fixed amount / formula / uncapped / not found), `currency`, and `carve_outs`. Base routing on the aggregate cap and carve-outs. This may also fix most of A's problem. It's still worth retesting A afterwards, even though the savings are small.
2. **Require the source text.** For each field, have the model return the clause text it used. Check in code that the quote actually appears in the contract. Show the quote to legal reviewers so they can verify it quickly.
3. **Route conservatively.** Send the contract to legal if any of these is true: cap > $1M, uncapped, formula-based cap, high-value carve-out, non-USD, cap not found, or the quote check fails. Measure how much this adds to legal's workload before going live.
4. **Cross-check the liability cap.** Running both B and C on the cap and flagging any disagreement costs under $1k/month total and gives a strong uncertainty signal. Use it if the eval shows the disagreements contain most of the errors.
5. **Use deterministic settings.** Temperature 0, schema-constrained output, and one retry on invalid JSON.
6. **Audit contracts below the threshold.** Each week, have a reviewer check a random sample (for example 50) of contracts that were *not* sent to legal. This is the only way to see false negatives in production.

## How to decide between B and C (and whether a fixed A is viable)

**Build a better eval set.**
- About 300 contracts, not 30. Stratify so roughly half include something difficult on the cap: tiered caps, formula caps, uncapped or carve-outs, amendments, non-USD, or values near $1M. Draw the rest at random from real volume.
- Have legal create the gold labels, with two annotators on the liability cap and termination fields and a tiebreak when they disagree. Write down field definitions first ("aggregate cap" means X; "no cap stated" vs "uncapped" means Y).
- Score per field, with written rules for null and formula values, and for the cap field as a routing confusion matrix (false negatives and false positives against the $1M rule).
- Run 3 times per model at production settings and report both single-run accuracy and consistency.

**Set the decision rule before you run it:**
1. **Gate:** the routing false-negative rate (with the conservative routing above) must have a 95% upper bound at or below an agreed target, for example ≤ 1%. That requires roughly 300 cap-bearing contracts with zero or very few misses (rule of three: 0 failures in 300 gives an upper bound of about 1%). Legal should own this threshold.
2. **Then:** compare per-field accuracy on the fields that have known downstream uses, weighted by who uses them.
3. **Tie-break:** if B and C are within the confidence interval on both, keep B. If C is clearly better on any field that matters, switch to C. The $600/month isn't a meaningful reason to accept more errors.
4. **Model A:** treat it as viable only if it passes gate 1 after the schema split. Even then the savings over B are about $130/month, so prefer B unless there's another reason, such as a data-residency or self-hosting requirement.

**After launch:** log every correction legal makes along with the field and model, add the corrected contracts to the eval set, and rerun the eval before changing any prompt, model version or schema.

## Assumptions

- Costs scale linearly from the per-1k figures, and token counts are similar across contract lengths.
- "Field accuracy" is exact or normalized match against a human label. "All 3 runs correct" means all 9 fields were correct on every run.
- A per-incident cap is usually ≤ the aggregate cap, so A's error tends to under-report the cap. Confirm this in the eval.
- Downstream use of the other 8 fields is unknown. If termination notice or renewal dates feed automated reminders, add them to the gate alongside the liability cap.
