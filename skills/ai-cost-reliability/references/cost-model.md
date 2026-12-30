# Cost model file

`model.json` describes one user action and the plan it is sold on. All prices are dollars per million tokens and are placeholders: look up current prices before use.

```json
{
  "action": "Draft a support reply",
  "success_rate": 0.85,
  "plan_price_per_month": 49,
  "actions_per_month": {"typical": 300, "heavy": 2500},
  "other_cost_per_action": 0.0004,
  "calls": [
    {
      "name": "classify",
      "price_in": 1.0, "price_out": 5.0, "price_cached_in": 0.1,
      "input_tokens": 1500, "cached_share": 0.8, "output_tokens": 20,
      "calls_per_action": 1, "retry_rate": 0.02, "batch": false
    },
    {
      "name": "draft",
      "price_in": 3.0, "price_out": 15.0, "price_cached_in": 0.3,
      "input_tokens": 6000, "cached_share": 0.6, "output_tokens": 400,
      "calls_per_action": 1, "retry_rate": 0.05, "batch": false
    }
  ],
  "batch_discount": 0.5
}
```

- `cached_share`: share of input tokens read from the prompt cache. Leave `price_cached_in` out if caching is not used. Cache writes cost more than normal input; if the cache is rewritten often, add that cost to `other_cost_per_action`.
- `output_tokens`: output tokens as billed. Usage figures from the API normally include reasoning tokens already; if yours do, use them as they are and leave `reasoning_tokens` out.
- `reasoning_tokens` (optional): reasoning tokens per call, only when `output_tokens` counts the visible answer alone. They are added at the output price. Never enter them in both places. Take the number from measured usage at the effort level you will ship; the visible answer does not reveal it.
- `retry_rate`: extra calls caused by retries, as a share of calls.
- `batch`: true if this call can run through a batch API; `batch_discount` is applied to it.
- `success_rate`: share of actions that produce a usable result without a person redoing the work. Take it from evals or production.
- `other_cost_per_action`: retrieval, embeddings, hosting, tool calls.

Run `python cost_model.py model.json` to get the per-call breakdown, cost per action, cost per successful task, the share spent on reasoning when it is listed separately, monthly cost per customer and margin for each usage level.
