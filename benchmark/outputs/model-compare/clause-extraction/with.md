# Model comparison: contract clause extraction (9 fields to JSON)

## Short answer
- **Use Model B as the default extractor. Do not use Model A on its own.** A's errors land on the liability cap. That is the one field that decides whether legal reviews a contract.
- **Model C wins only if it beats B on the liability cap.** Your summary doesn't show that yet. You need a per-field breakdown before choosing between B and C. If C is clearly better on the cap, pay for it. The extra cost is a few hundred dollars a month, which is small next to one missed legal review.
- **Latency doesn't matter here.** The work runs overnight, so C's 21 s p95 is fine. Use batch processing for whichever model you pick.
- **Add a cap check that runs regardless of model**, described below. It also makes a two-model routing setup an option to test.

## Assumptions
- "Field accuracy" means correct fields out of all field extractions (30 contracts × 9 fields × 3 runs = 810 per model).
- Costs are per contract, at list price, with no caching or batch discount.
- A batch discount of about 50% is assumed for overnight work, which is common. Check your provider's current batch and cached-input prices.
- A per-incident cap is usually lower than the aggregate cap. So A's typical mistake reports a smaller number than the real one.

## Results as reported, with monthly cost at 40,000 contracts

| Model | JSON valid | Field accuracy | All 3 runs fully correct | p50 / p95 latency | $ per 1,000 | $ per month (list) | $ per month (batch, assumed −50%) |
|---|---|---|---|---|---|---|---|
| A (small) | 99% | 91% | 60% (18/30) | 2.1 s / 4.0 s | $0.90 | $36 | ~$18 |
| B (mid) | 100% | 95% | 77% (23/30) | 3.8 s / 6.5 s | $4.10 | $164 | ~$82 |
| C (large) | 100% | 96% | 80% (24/30) | 9.5 s / 21 s | $19.00 | $760 | ~$380 |

How to read these numbers:
- **Cost doesn't decide this.** Even C costs under $800 a month at list price. One liability cap error on a large contract that skips legal review probably costs far more. The yearly cost gap between B and C is about $7,100 at list price, or about $3,600 with batch.
- **B and C are statistically the same on this sample.** 77% vs 80% is one contract (23 vs 24 of 30). 95% vs 96% field accuracy is about 8 field errors out of 810. Thirty contracts can't separate them.
- **A's gap is real and lands in the wrong place.** It has 13 percentage points fewer contracts fully correct, and its errors cluster on the liability cap. That is the field that sets the >$1M review rule.
- **Consistency is low for every model.** Even C gets 20% of contracts wrong in at least one of three runs. So whichever model you pick, any single overnight run will contain errors. The process has to catch them.

## Why A is out, even with routing
If A reports the per-incident cap (say $500K) when the aggregate cap is $5M, the contract falls under the $1M rule and **skips legal review**. That error produces a false negative on the rule that exists to catch risky contracts. Other field errors are cheaper: a wrong renewal date is annoying but visible. A routing rule like "A for everything, B for the cap" saves at most about $100 a month at list price. It also adds a second pipeline to maintain. Not worth it.

## How to decide between B and C: what to measure next
The 30-contract run is a good start, but it can't answer the question that matters. Extend it:

1. **Break accuracy down by field for B and C**, the liability cap first. You said B's and C's errors are "spread across fields". Check whether either one gets the cap wrong at all, and how often.
2. **Score the decision, not just the field.** For each contract, compute "should go to legal (aggregate cap > $1M)" from your gold labels and from each model's output. Report the following for each model:
   - **Missed reviews (false negatives):** contracts over $1M that the model put under. This is the number that decides the choice. The target is zero.
   - **Extra reviews (false positives):** contracts under $1M that the model put over. These cost reviewer time but carry little risk.
3. **Add 30 to 50 hard cap cases** to the eval set, since that is where risk sits:
   - Contracts with both a per-incident and an aggregate cap
   - Caps stated as a fee multiple ("12 months of fees paid"), which need contract value to work out
   - Different caps for different claim types, with carve-outs (e.g. uncapped for IP indemnity or data breach)
   - Unlimited or uncapped liability, and no cap clause at all
   - Caps near the threshold ($900K to $1.2M), and caps in other currencies
   - Caps changed by an amendment or an exhibit
4. **Keep 3 runs per contract**, the same prompt and the same settings for both models. If B needs a prompt tweak (e.g. "return the aggregate cap; if several caps exist, list them all"), test that as a separate variant. Give C the same prompt so the comparison stays fair.
5. **Pick C only if it clearly reduces missed reviews**, for example zero missed reviews against B's one or more across the hard set. Otherwise pick B.

## Guardrail to add whatever model you choose
Change the schema so the model returns **every** liability cap it finds, each with its type (aggregate, per-incident, per-claim-type, carve-out) and the source text. Don't ask for a single number. Then route by code:
- Any cap over $1M, any unlimited or uncapped carve-out, a cap stated as a formula, or no cap found → **send to legal**.
- Run the cap extraction twice. If the two runs disagree on the aggregate value → **send to legal**, or rerun with C. With batch pricing, a second B run for the cap costs less than a single C run. Test whether this catches the cases where runs disagree, which your consistency numbers suggest happens.
- Retry and validate any output that fails the JSON schema. This matters most if A is ever used, where 1% is about 400 contracts a month.

This changes the question from "which model never gets the cap wrong" (none of them will) to "does an uncertain cap reach a person".

## Recommendation
- **Model:** B, run in batch, with the multi-cap schema and the disagreement check above. Switch to C if the per-field and decision-level breakdown shows fewer missed reviews. At about $300 to $600 a month extra, cost shouldn't block that.
- **Trade-off:** you pay about 4.5× A's cost to avoid A's tendency to under-report the cap. You skip C's further 4.6× cost unless the data shows it buys fewer missed reviews.
- **Failure that decides it:** A returns the per-incident cap instead of the aggregate cap, which can skip a contract past legal review.
- **Guarded by:** a regression set of at least 60 contracts that includes the hard cap cases above. Track missed reviews as their own metric, plus a monthly audit. Have legal check a random sample of contracts that skipped review (e.g. 50 a month) to catch errors the eval set doesn't contain.
- **Re-run when:** a new model version ships, prices change by more than 20%, contract templates or sources change (e.g. a new region or paper type), or the monthly audit finds a missed review.
