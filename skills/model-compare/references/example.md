# Worked example: choosing models for Reply Assist

**Bottom line.** Use model M for both calls, and send tickets about several orders (8% of volume) to L. That costs about $22 per 1,000 drafts, against $50 with L for everything. Don't switch to S to save $1.20 per 1,000: it mislabels chargebacks, the costliest mistake here.

**Scenario (fictional).** Tandem's Reply Assist makes two model calls per draft: classify the ticket's intent (6 intents), then draft the reply. Three candidate models are compared, called S (small), M (medium) and L (large) here. The numbers below illustrate the method; run your own, because results depend on your prompts and data.

## Setup
- 40 prompts per call type from the Oakline pilot, drawn from the eval suite: 28 common, 8 edge, 4 should-escalate
- Same system prompt and a 4,000-token output cap for every model; 3 trials each (120 runs per model per call type). No run was cut off
- Every model at its default reasoning effort. M was also tried one level lower for drafting: quality fell from 88% to 82% and saved about $1 per 1,000 drafts, so it was dropped
- 40 prompts give a margin of about ±16 points, so small gaps in the averages are not proof. The decisions below rest on which cases failed
- Classification graded by code against the gold intent
- Drafts graded by the eval suite's checks, including the validated faithfulness judge (TPR 0.95, TNR 0.91)
- Costs from measured tokens at list price, and with prompt caching on the system prompt and examples

## Classification

| Model | Accuracy | Consistency | p50 / p95 latency | $ per 1,000 (list) |
|---|---|---|---|---|
| S | 92% | 85% | 0.4 s / 0.9 s | $0.40 |
| M | 96% | 93% | 0.7 s / 1.4 s | $1.60 |

S's misses were concentrated in one place: it tagged 4 of 12 chargeback-adjacent tickets as "refund request". A misrouted chargeback is a High-cost mistake in the risk map.

## Drafting

| Model | Instructions | Quality | Consistency | p50 / p95 latency | Avg output tokens | $ per 1,000 (list / cached) |
|---|---|---|---|---|---|---|
| M | 97% | 88% | 75% | 4.2 s / 7.9 s | 390 | $25 / $20 |
| L | 98% | 93% | 85% | 6.8 s / 12.4 s | 410 | $63 / $50 |

Where L beat M: 9 of the 14 cases where L passed and M failed were threads about multiple orders, about 8% of volume. On single-order tickets the two were within 2 points.

## Recommendation
- **Classification: M.** The accuracy gap is small, but S's errors land on the most expensive category. The cost difference is about $1.20 per 1,000 tickets.
- **Drafting: M**. The 5-point gap to L is inside the margin of error, but the failures are not random: they cluster in threads about multiple orders. So M gets a routing rule to send multi-order threads to L. Blended cost with caching: about $22 per 1,000 drafts (92% × $20 + 8% × $50), before the context trimming in `ai-cost-reliability`. Latency stays under the 8-second p95 target for 92% of drafts.
- **Roll out:** L takes multi-order threads in shadow mode first. Grow that category to 100 prompts before making the rule permanent.
- **Guard:** the regression suite runs on both models; multi-order cases are tracked as their own category.
- **Re-run when:** a new model version ships, list prices change by more than 20%, or multi-order threads grow past 15% of volume.
