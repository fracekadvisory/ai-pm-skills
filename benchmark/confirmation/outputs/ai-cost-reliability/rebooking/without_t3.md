# AI Rebooking Assistant: Storm Reliability and Cost Plan

## Summary

The last storm failed because the assistant was designed for normal traffic. The hard limit is the airline's availability API at 50 requests/second. At 4 calls per rebooking, the system can finish at most **12.5 rebookings per second (45,000/hour)**, however much model capacity is added. When demand exceeds that, sessions wait (p95 of 95 s), time out or error (11%), and the agent loop probably keeps spending model calls on retries and re-planning. The likely result is a 9× bill for work that partly failed. That last point is a hypothesis to confirm from traces.

The plan has five parts:
1. **Use fewer airline API calls per rebooking.** Share an availability cache, merge identical requests, and precompute options for passengers on cancelled flights.
2. **Make the flow mostly deterministic.** The availability lookup and ranking do not need an agent. Use the model to understand the passenger and explain options. Target 2–3 model calls instead of 7.
3. **Admission control and an honest queue,** so sessions that cannot finish do not start, and passengers see a wait time or get a notification instead of an error.
4. **Hard limits per session:** cap model calls, retries and spend, and keep fallback paths that work without the AI.
5. **Storm mode, alerts and a 20× load test** before the next storm season.

Targets for the next storm: p95 time to options ≤ 20 s for admitted sessions, error rate ≤ 1%, model cost per *successful* rebooking ≤ 1.2× normal, and total daily bill growing no faster than successful rebookings.

## Assumptions and unknowns

| Item | Status |
|---|---|
| Normal session rate, storm peak duration | Unknown. The formulas below use N = normal sessions/second. |
| Why the bill was 9× while traffic was 20× | Unknown. A storm day averages peak and non-peak hours, so 9× may be roughly in line with volume, or cost per session may have risen while many sessions failed. Traces will show which. |
| Tokens per model call, model prices | Unknown. The cost model uses placeholders to fill in. |
| Whether the 50 req/s limit covers all our traffic or only this feature | Assumed to be shared across all our traffic to that airline. |
| Booking writes (holds/tickets) | Assumed to be a separate endpoint from availability with its own limit. Needs confirming. |
| Share of passengers asking about the same routes | Assumed high in a storm, since one cancelled flight produces many passengers needing the same alternatives. Measure it from the last storm's logs. |

## Step 0: Diagnose the last storm (week 1)

Do this before building. Pull traces for the storm day and a normal day, and answer these questions:

| Question | Why it matters |
|---|---|
| Distribution of model calls per session (p50/p95/max), storm vs normal | If storm sessions averaged well above 7, the agent loop was spinning on errors. That is the cost leak. |
| Airline API responses: share of 429/5xx/timeouts per minute | Confirms the rate limit as the bottleneck and shows when it was hit |
| p95 time split: queueing / model / airline API / our services | Shows where the 95 s went |
| Classification of the 11% errors: our timeout, model provider rate limit, airline API error, agent gave up, booking failure | Each cause has a different fix |
| Model cost spent on sessions that errored or were abandoned | Wasted spend. Probably a big part of the 9×. |
| Repeat sessions per passenger (user retries) | User retries multiply load |
| Model provider 429s / token-per-minute limits | Model capacity may be a second bottleneck |
| Any duplicate bookings or holds | Retries without idempotency keys create a safety problem, not just a cost problem |

Output: a one-page failure breakdown that sets the order of the work below.

## Capacity math

Airline API constraint:

```
required API rate = storm sessions/s × airline API calls per session × (1 − cache hit rate)
must be ≤ about 45 req/s (keep 10% headroom under the 50 limit)
```

| Scenario | API calls/session | Cache hit | Max rebookings/s | Max per hour |
|---|---|---|---|---|
| Today | 4 | 0% | 11.25 | 40,500 |
| Fewer calls | 2 | 0% | 22.5 | 81,000 |
| Fewer calls + shared cache | 2 | 60% | 56 | 202,500 |
| Precomputed for cancelled flights | about 0.5 effective | 60% | 225 | 810,000 |

(Cache hit rate and calls per session after redesign are targets to validate, not measured figures.)

The storm supports 20N sessions/s. Today it only works if 20N × 4 ≤ 45, so **N ≤ 0.56 normal sessions/s (about 2,000/hour)**. If normal traffic is above that, a 20× storm will always overload the API without the changes below.

Concurrency (Little's law): concurrent sessions = arrival rate × session duration. Long sessions (95 s) hold connections, memory and agent state, which adds to the overload. Shorter sessions free capacity.

## Workstream 1: Reduce airline API load

1. **Shared availability cache** keyed by (origin, destination, date, cabin). TTL 30–60 s during storms, shorter normally. Many passengers from the same cancelled flight need the same alternatives.
2. **Request coalescing:** if 200 sessions ask for the same route within one second, make one upstream call and return the result to all 200.
3. **Client-side token bucket** at about 45 req/s shared across all instances, with **priority**: booking confirmations first, then sessions already in progress, then new searches, then background precompute. We should never get a 429 from the airline. We throttle ourselves first.
4. **Proactive precompute:** when the airline marks a flight cancelled, a background job fetches alternatives for the affected routes once (within the rate budget) and stores ranked options for every affected passenger. A push notification ("Your flight is cancelled. Here are 3 options") turns a rush of searches into a planned batch.
5. **Recheck just before booking:** cached availability can be stale. Always check the chosen flight live (one call) immediately before the hold/ticket. If it has gone, show the next option without restarting the conversation.
6. **Airline partnership requests:** a higher limit or burst allowance during declared irregular operations, a bulk/push inventory feed or reaccommodation list for cancelled flights, and access to the airline's own pre-protected rebooking offer. This is a commercial conversation; start it now.

## Workstream 2: Make the flow mostly deterministic

Seven model calls per rebooking suggests the agent is deciding things a fixed workflow could handle. Proposed flow:

| Step | Who does it | Model calls |
|---|---|---|
| Identify the disrupted booking and passenger constraints (from booking record) | Code | 0 |
| Fetch alternatives (cache/precompute) | Code | 0 |
| Filter and rank by rules (arrival time, connections, cabin, fare rules, status) | Code | 0 |
| Understand free-text preferences ("I need to be in Denver by 6pm, no red-eye") | Model, structured output | 1 |
| Re-rank against those preferences and explain the top 3 options | Model (or code + template) | 1 |
| Confirm and book | Code, with idempotency key | 0 |
| Open-ended follow-ups / edge cases | Agent, within limits | 0–3 |

Target: **p50 2 model calls, p95 ≤ 5**, compared with an average of 7 today. Keep the full agent for unusual cases (multi-passenger, multi-segment, special assistance, partner carriers), and route those cases to it explicitly.

Gate: run the new flow against a replay set of real rebooking sessions (at least 200, including storm sessions). Compare task success (passenger accepts a valid option), option quality (arrival delay versus best available), and policy correctness (fare rules, no invalid bookings). Ship only if success and policy correctness are equal to or better than the agent.

Further cost cuts on the remaining calls:
- Cache the static prefix (system prompt, tool definitions, policy text) if the provider supports prompt caching.
- Use a smaller model for preference extraction if it passes the same gate.
- Trim conversation history passed on each turn.

## Workstream 3: Admission control and graceful degradation

1. **Admission control:** calculate live capacity from the API token bucket and model throughput. When demand exceeds it, do not start new interactive sessions that will time out.
2. **Honest waiting room:** "High demand: about 4 min wait. We'll notify you when your options are ready." The passenger can leave the app. Their request goes into a queue and is fulfilled from precomputed options.
3. **Degradation levels, triggered automatically by storm mode:**

| Level | Trigger (example) | Behaviour |
|---|---|---|
| 0 Normal | — | Full assistant |
| 1 Storm | Airline cancellation feed shows above X cancellations/hour, or sessions > 3× baseline | Precompute on, cache TTL up, deterministic flow for all standard cases, smaller model for extraction |
| 2 Saturated | Token bucket > 90% for 5 min, or queue wait > 2 min | Waiting room + notifications. Open-ended agent turns off. Precomputed top-3 options with one-tap accept. |
| 3 Model provider degraded | Model error rate > 5% or p95 > 15 s | Fail over to secondary model/provider. If both are down, show options with template explanations (no model needed). |
| 4 Airline API down | Airline API error rate > 20% | Stop booking attempts. Show the airline's own rebooking link/phone and the status. Hold the queue and notify when it is back. |

The aim: no passenger sees a raw error. They see a wait time, a non-AI option, or a handoff.

## Workstream 4: Limits per session and safety

| Limit | Value (start; tune) | On breach |
|---|---|---|
| Model calls per session | 10 | Present best current options or hand off to a human/airline channel |
| Retries per model call | 2 with jittered backoff, only for retryable errors | Fall back to secondary model |
| Airline 429 handling | **Never passed back to the agent to re-plan.** Handled in the client with backoff + queue. | Stops error loops that waste model calls |
| Per-call timeouts | Model 15 s, airline API 5 s | Retry once, then degrade |
| Session wall clock | 60 s to options | Move to the notify-me queue instead of erroring |
| Model spend per session | e.g. 3× normal average cost per session | Stop the agent, show deterministic options |
| Global storm spend | Daily budget alert at 3× normal, hard review at 5× | Turn on level 2 degradation |
| Booking actions | Idempotency key per (passenger, segment, option). One active hold per passenger. | No double-booking on retries |
| User repeat sessions | Resume the existing session/queue spot instead of starting a new one | Removes duplicated load |

## Latency budget (admitted session, storm)

| Step | p95 target |
|---|---|
| Session admission + booking lookup | 1 s |
| Alternatives (cache/precompute; live fallback within token bucket) | 2 s (cache) / 6 s (live) |
| Preference extraction model call | 4 s |
| Rank + explain model call (streamed; first token shown) | 5 s |
| Our services overhead | 1 s |
| **Time to options shown** | **≤ 15 s cached, ≤ 20 s live** |
| Live recheck + hold/ticket | ≤ 6 s after the passenger taps accept |

Sessions that cannot fit this budget go to the notify-me queue (target: options delivered within 10 minutes at p95 during level 2).

## Cost model

Fill in from billing and traces:

```
cost per session    = Σ over model calls (input tokens × input price + output tokens × output price)
cost per successful = total model spend ÷ sessions that ended in an accepted rebooking (or valid handoff)
storm bill ratio    = (storm sessions × cost per session) ÷ (normal sessions × normal cost per session)
```

Breaking down the 9×: if the storm-day session count was S× normal and cost per session was C× normal, then 9 = S × C. Traces give S. If C > 1, sessions got more expensive (agent loops, retries, longer contexts). If C ≈ 1, the bill tracked volume and the problem is the 11% wasted on failed sessions plus no cost reduction per session.

Expected effect of the plan (illustrative, using relative units; validate after redesign):
- Model calls per session 7 → about 2.5 on average: cost per session about −60% (assuming similar tokens per call. Explanation calls may be larger, so measure).
- Wasted spend on failed sessions 11% → ≤ 1%.
- Removing error-driven loops removes whatever share of C > 1 those loops caused.
- Result: storm bill ≈ storm volume × about 0.4 × normal cost per session. A 20× storm would cost about 8× a normal day at the peak rate, with almost all sessions successful, compared with 9× today with 11% failing.

Commercial angle: storm rebookings save the airline call-centre costs and passenger compensation. Use the cost per successful rebooking in the partner conversation (higher API limits, or revenue share/fee per completed rebooking during irregular operations).

## Monitoring and alerts

| Metric | Alert |
|---|---|
| Airline API token bucket use | > 80% for 5 min (warn), > 95% (page) |
| Airline API 429 count | Any (we should throttle before the airline does) |
| Cache hit rate in storm mode | < 40% |
| Queue depth / estimated wait | Wait > 3 min |
| Time to options p95 | > 20 s for 5 min |
| Session error rate (passenger saw failure) | > 1% over 10 min |
| Model calls per session p95 | > 6 |
| Model cost per successful rebooking | > 1.5× trailing 7-day normal |
| Hourly model spend | > 3× normal hour without storm mode on (means a bug or abuse) |
| Model provider errors / latency | Error > 2% or p95 > 10 s → automatic failover |
| Duplicate holds/bookings | Any (page) |
| Fallback/handoff rate | > 15% (the fallbacks are working but the main path is unhealthy) |
| Weekly quality sample | Task success or policy-correctness below baseline |

Storm runbook: who declares storm mode (automatic from the cancellation feed, with on-call override), who contacts the airline about the rate limit, and who communicates in-app.

## Testing before the next storm

1. **Replay load test at 20× and 30×** normal peak, using recorded storm sessions and a mocked airline API that enforces 50 req/s and injects 429s/timeouts.
2. **Chaos tests:** model provider outage, airline API outage, cache cold start at storm start.
3. **Pass criteria:** zero airline 429s, p95 time to options ≤ 20 s for admitted sessions, passenger-visible errors ≤ 1%, no duplicate bookings, cost per successful rebooking ≤ 1.2× normal.
4. **Game day** with on-call, using the runbook.

## Plan and order

| Weeks | Work | Why first |
|---|---|---|
| 1 | Storm trace diagnosis. Start the airline limit/feed conversation. | Confirms causes. The commercial request takes time. |
| 1–2 | Client token bucket with priorities. Stop passing 429s to the agent. Per-session limits. Idempotency keys. | Cheapest changes that stop error loops and unsafe retries |
| 2–4 | Shared cache + coalescing. Admission control + waiting room + notifications. | Biggest capacity and user-experience gains |
| 3–6 | Deterministic flow + model routing, behind the eval gate | Biggest cost reduction |
| 4–6 | Precompute from the cancellation feed. Degradation levels. Model failover. | Shifts the storm peak into a planned batch |
| 6–7 | Load and chaos tests, game day, alert tuning | Proves it before the season |

## Decisions needed

1. Whether to accept a waiting room / notify-me experience during saturation rather than trying to serve everyone live.
2. Which cases keep the full agent versus the deterministic flow.
3. Storm spend limits (proposed: alert at 3× normal daily spend, review at 5×).
4. Who owns the airline partnership request for storm-time API capacity and a cancellation feed.
