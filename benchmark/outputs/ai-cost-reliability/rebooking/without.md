# AI Rebooking Assistant: Storm Reliability and Cost Plan

## Summary

The airline availability API is our hard ceiling. At 50 requests per second and 4 calls per rebooking, we can complete at most **12.5 rebookings per second**, however many servers or model capacity we add. During a storm, demand goes over that ceiling. Requests then pile up in queues (95s p95), time out and get retried (11% errors), and every retry re-runs part of a 7-call agent loop (9x model bill). The plan has five parts:

1. Use fewer airline calls per rebooking: shared caching, merging duplicate requests, and computing options up front for each disrupted flight.
2. Control admission so the backlog becomes a managed queue with honest wait times and notify-me-later, instead of hanging sessions.
3. Use a cheaper, bounded path for the common case: a fixed workflow with a hard step cap, with the full agent loop only for complex cases.
4. Make retries safe and limited: retry budgets, backoff, idempotency keys and circuit breakers.
5. Add cost guardrails and a storm-mode runbook, then test it all with a load test before the next storm.

## Assumptions

- "20x normal traffic" means 20x the arrival rate of new rebooking sessions at peak.
- The 4 airline calls are availability lookups (plus possibly a hold/confirm call), and the 50 req/s limit is shared across all our instances.
- The 9x bill covers a full calendar day, and the storm took up only part of it. If a storm runs about 8 hours at 20x and the other 16 hours are normal, daily volume is about 7.3x normal. A 9x bill then suggests each session cost about **20–25% more** during the storm. Retries, repeated agent steps, longer contexts and abandoned or duplicate sessions are the likely causes. This is an inference to confirm from traces, not a measured fact.
- We don't know normal peak throughput. If normal peak is above about 0.6 sessions/s, then 20x of it (12.5 sessions/s) goes past the airline limit. That fits what we saw.

## Phase 0: Diagnose the last storm (week 1)

Confirm these before building. Each one changes how much the related fix is worth.

| Question | Data source | Why it matters |
|---|---|---|
| Where did the 95s go? (waiting for the airline API, airline API latency, model latency, waiting for model-provider rate limits, our own queue) | Distributed traces, per-span timings | Shows which bottleneck to fix first |
| What were the 11% errors? (airline 429s/timeouts, model 429s/5xx, step-limit hits, booking failures from stale inventory, client timeouts) | Error logs grouped by cause | Separates rate-limit problems from logic problems |
| How many model calls per session during the storm vs. normal, as a distribution | Agent traces | Measures loop inflation from retries and re-planning |
| Retry volume to the airline API and the model; retry storms after 429s | Gateway logs | Retries may have used a large share of the 50 req/s |
| Duplicate sessions per passenger (users refreshing or retrying) | Session + passenger ID | Wasted capacity and spend |
| Share of requests asking for the same origin, destination and date | Airline API request logs | Sets the expected cache hit rate |
| Cost per *successful* rebooking, storm vs. normal | Billing + outcomes | The cost metric that actually matters |

## Phase 1: Before the next storm (weeks 1–4)

### 1. Protect and stretch the airline API budget

- **Global rate limiter** (a shared token bucket, e.g. Redis-backed) set at about 45 req/s to leave headroom. Today each instance likely sends independently and finds out about the limit through 429s.
- **Priority lanes inside the limiter.** Booking/confirm calls come first (they finish a rebooking). Availability lookups for passengers already in a session come second. Speculative or browse lookups come last.
- **Shared availability cache** keyed by origin, destination, date and cabin, with a short TTL (assume 30–60s, tuned to how fast seats sell out). In a storm, hundreds of passengers from the same cancelled flight ask about the same few routes, so the hit rate should be high (to be confirmed by Phase 0).
- **Merge duplicate requests (single-flight).** Concurrent identical lookups share one upstream call.
- **Always check freshness at commit.** The booking/hold step skips the cache and makes one live availability or hold call. If the seat is gone, show the next option instead of an error.
- **Retry discipline.** Honor Retry-After. Use exponential backoff with jitter. Set a retry budget (for example, retries can't exceed 10% of traffic). Add a circuit breaker that stops sending when the API is clearly saturated.

Effect: if caching and merging cut real upstream calls from 4 to about 1.5–2 per session, capacity goes from 12.5 to about 25–33 rebookings/s.

### 2. Admission control and storm UX

- **Bounded queue in front of the agent.** Sessions beyond capacity are queued, not started. A started session should be able to finish.
- **Honest waiting.** Show queue position and estimated wait. Offer "we'll notify you when your options are ready" (push/SMS) so the user doesn't have to keep a session open for 95s. Async completion takes most of the pressure off latency.
- **Prioritize by urgency.** Passengers whose flight is already cancelled or who depart soonest go ahead of "is my flight going to be affected?" questions.
- **Non-AI fallback.** A simple list of rebooking options built from cached availability, with one-tap rebook. Use it automatically when the model or airline API is degraded. Users still rebook, just without conversation.
- **De-duplicate sessions.** One active rebooking session per passenger/PNR. A reconnect resumes the existing session instead of starting a new one.

### 3. Bound the agent loop

- **Hard step cap** (for example, 10 model calls) and a per-session token budget. When either is reached, hand off to the fallback list or a human agent. Never loop without limit.
- **Per-call timeouts** plus an overall session deadline.
- **Idempotency keys** on every booking/modify call, so a retry can never double-book or double-cancel.
- **Model-provider resilience.** Confirm our provider rate limits (tokens and requests per minute) cover 20x. Buy reserved or priority capacity for storms if it's offered. Set up a fallback model or region.
- **Prompt caching** for the system prompt and tool definitions, which are re-sent on all 7 calls.

### 4. Cost guardrails

- Track **cost per successful rebooking** in real time, with storm alerts at 1.5x and 2x normal.
- **Spend circuit breaker that degrades the service, not stops it.** Above a set hourly spend, route new sessions to the fixed workflow or fallback list instead of the full agent.
- Per-session token ceiling (see above).

## Phase 2: Structural changes (weeks 4–10)

### 5. Fixed workflow for the common case

Most storm rebookings probably follow one simple pattern: "my flight is cancelled, show me the next options, book one." That pattern doesn't need a 7-call agent loop.

- **Fixed pipeline:** load the PNR, then fetch alternatives (from cache), then rank them with rules (arrival time, connections, cabin, loyalty status), then show the top 3 and confirm. Use **1–2 model calls**: understand the request and write the response. Use a smaller, cheaper model for intent and slot extraction.
- **Full agent only for complex cases:** multi-city trips, groups, special-assistance needs, partner-carrier itineraries, or unclear requests.
- Illustration: if 70% of sessions take the fixed path at 2 calls and 30% use the agent at 7, the average is **3.5 model calls per session, half of today's**. Shorter contexts cut cost per call too. Confirm the 70% from Phase 0 data.

### 6. Compute options before passengers ask

- Subscribe to the airline's disruption/irregular-operations feed (or poll for flight status). When a flight is cancelled, fetch alternatives **once per flight** and compute options for every affected passenger on it.
- This turns N passenger lookups into about 1 per disrupted flight. It also lets us **push** options to passengers before they open the app, which spreads out the demand spike.
- Use seat holds if the airline supports them. Without holds, show "options as of [time]" and check them live at commit.

### 7. Work with the airline partner

- Ask for a higher rate limit during irregular operations, a bulk/batch availability endpoint, or a push feed of re-accommodation inventory. Present it as fewer, better calls: caching and pre-computation already cut our call volume.
- Agree on behavior during their own degradation: error codes, Retry-After, and maintenance windows.

## Phase 3: Prove it (before storm season, then ongoing)

- **Load test** by replaying last storm's traffic shape at 20x and 30x against staging, with a mock airline API enforcing 50 req/s and realistic latency. Inject model-provider 429s and slowdowns.
- **Game day:** run the storm-mode runbook end to end, including the switch to the fallback flow.
- **Storm-mode runbook:** a trigger (weather alerts, disruption count above a threshold, or traffic above 5x) that pre-scales workers, warms the cache for affected airports, turns on priority lanes, sends affected passengers proactively, and puts on-call staff on standby.

## Targets (proposed; adjust after Phase 0)

| Metric | Last storm | Target |
|---|---|---|
| p95 time to first rebooking options (sync path) | 95s | ≤ 15s; if longer, offer async notify-me |
| Session error rate | 11% | ≤ 2% (excluding sold-out inventory, which is shown as "pick another option") |
| Airline API 429 rate | Unknown | < 1% of calls |
| Upstream airline calls per session | 4 | ≤ 2 |
| Model calls per session (average) | 7+ | ≤ 4 |
| Cost per successful rebooking, storm vs. normal | About 1.2x+ (inferred) | ≤ 1.0x |
| Storm-day model bill vs. normal | 9x | Grows roughly in line with completed rebookings, not attempts |
| Double-booking incidents | Unknown | 0 |

## Risks and trade-offs

- **Stale cache leads to failed bookings.** Mitigate with a short TTL, the live check at commit, and showing the next-best option immediately.
- **The fixed path is too rigid for edge cases.** Detect complexity early and hand off to the agent. Track how often users drop out of the fixed path.
- **Queueing feels like an outage.** Reduce this with clear wait times and async notifications. Measure abandonment.
- **Pre-computing options uses airline calls on passengers who never open the app.** Limit it to flights with a high share of app users, and run it at a lower priority than live sessions.
- **The airline may not raise limits.** The plan has to work at 50 req/s on its own. Caching, merging duplicates and pre-computation are designed to make that possible.

## Owners and sequencing

| Weeks | Work | Owner |
|---|---|---|
| 1 | Phase 0 diagnostics, metrics dashboard, cost-per-rebooking metric | Eng lead + data |
| 1–4 | Global limiter, cache and duplicate merging, retry and idempotency fixes, step cap, queue and async notify, fallback flow | Platform + app eng |
| 4–10 | Fixed workflow and smaller model (with evals), pre-computation per disrupted flight, airline negotiation | AI eng, partnerships |
| Before storm season | Load test, game day, runbook sign-off | SRE + PM |
