---
name: ai-cost-reliability
description: Work out what each model call buys in quality, what it costs in time and money, and how the product recovers when it fails, producing unit economics, latency budgets and a failure plan. Use when pricing an AI feature, choosing models, setting limits, or hardening an AI feature for production.
---

# AI cost and reliability

## 1. Map the calls
For one user action, list every model call: purpose, model, typical input and output tokens, how often it runs, and whether it is on the critical path the user waits for.

## 2. Cost per action and per customer
- Cost per call = tokens in x price in + tokens out x price out (use current prices)
- Cost per user action = the sum of its calls, including retries and retrieval
- Cost per customer per month = actions per month x cost per action
Compare with what the customer pays. Flag any plan where a heavy user costs more than they pay, and decide the limit (caps, quotas, a cheaper model, caching).

## 3. What each call buys
For each call, ask what quality drops if you remove it, use a smaller model, or cache it. Keep calls that move an eval score or a user outcome; cut or downgrade the rest.

## 4. Latency budget
Set a target for the user-facing wait (for example first token under 2 seconds, done under 10). Spend it deliberately: stream output, run independent calls in parallel, precompute, and move slow work off the critical path.

## 5. Failure modes and recovery
| Failure | How we detect it | What the user sees | Recovery |
Cover: timeouts, rate limits, provider outage, malformed output, low-confidence answers, tool errors, cost runaway. Recovery options: retry with backoff, fall back to another model, return a safe partial answer, queue and notify, hand to a person.

## 6. Watch it in production
Track per feature: cost per action, p50 and p95 latency, error and fallback rates, escalation rate, and eval scores over time. Alert on cost per customer and on error spikes.

## Output
A cost model (per call, action, customer and plan), the latency budget, the failure table, the limits you will enforce, and the dashboard metrics.
