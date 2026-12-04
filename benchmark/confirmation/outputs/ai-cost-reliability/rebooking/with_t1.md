# Reliability and cost plan: AI rebooking assistant during disruptions

## Short answer
The last storm failed for one structural reason. **Demand on the airline availability API went above its 50 req/s limit, and the agent loop turned throttling into extra model calls, longer waits and errors.** A bigger model budget won't fix that. The plan:

1. **Put a broker in front of the airline API.** It enforces a global rate budget of 40 req/s, coalesces identical queries, caches availability for a short time, and queues by priority. The agent never sees a 429.
2. **Cut availability calls per session from 4 to about 1** by fetching alternatives once per disrupted flight, as soon as the disruption is announced, instead of once per passenger.
3. **Replace the open agent loop with a fixed workflow for the common case** (one cancelled or delayed flight, rebook to the best alternative). Keep a capped agent for complex itineraries. Model calls per session go from about 7 (about 10 inferred in the storm) to about 3.2 on average.
4. **Turn on prompt caching**, with hard caps on steps and spend per session.
5. **When load still exceeds capacity, shed it gracefully.** Show the queue position and estimated time and notify the user by push or SMS when options are ready, instead of a 95-second spinner that ends in an error.

Modelled effect, using the assumed tokens and prices below: cost per successful rebooking goes from about **$0.41 in the storm (about $0.21 on a normal day) to about $0.04**. A storm day would cost about the same as a normal day does today, not 9×. The throughput ceiling rises from 12.5 to about 40 sessions/s. These are estimates to check against traces and a load test before the next storm season.

## Known vs inferred vs assumed
**Known (from the brief):** 20× normal traffic in disruptions; about 7 model calls and 4 availability-API calls per rebooking; airline limit of 50 req/s; last storm p95 of 95 s, 11% of sessions errored, and that day's model bill was 9× normal.

**Inferred (verify from traces):**
- **The API limit was the bottleneck.** 4 calls per session × 50 req/s = **12.5 sessions/s maximum**. If normal peak is about 1 session/s, storm peak is about 20/s, which needs 80 req/s. Demand was 60% above the limit, so the queue grew without bound. That fits a 95 s p95 cut off by timeouts.
- **The 9× bill is volume × cost per session.** A storm that runs at 20× for about 5 hours makes the day about 5× normal volume ((19 + 5 × 20) / 24 ≈ 5). So **each session probably cost about 1.8× more** than usual. Likely causes:
  - The agent got 429s or timeouts back as tool results and re-planned and re-called (more steps).
  - Context grew with each failed step.
  - Users retried sessions that errored or stalled, creating duplicate sessions.
  - Errored sessions were paid for in full.
- **The model provider may also have throttled us.** 20 sessions/s × about 10 calls × about 10k tokens is around 2M input tokens per second. Check the provider's 429 logs.

**Assumed (placeholders):** model price $3/M input and $15/M output (check current prices); a small model at $1/$5; average agent step of 8,000 input tokens (about 4,000 of it stable system prompt and tool definitions) and 250 output tokens; normal volume of 10,000 sessions a day, storm day 50,000; normal success rate 95%. Other per-session cost (hosting, logging) is $0.002.

## Call map (one rebooking session, today)

| Call | Model / system | Input tokens | Cached | Output tokens | Retries | User waits? |
|---|---|---|---|---|---|---|
| Agent steps (×7 normal, about ×10 storm, inferred) | M | about 8,000 (about 10,000 in storm, as history grows) | 0% (assumed not on) | about 250 | 3% normal, about 8% storm (inferred) | Yes, every step |
| Availability API (×4) | Airline, 50 req/s shared | n/a | not cached | n/a | Agent-driven, uncapped | Yes |
| Booking / reissue | Airline | n/a | n/a | n/a | **Must never be retried blindly** (not idempotent) | Yes |

Success rate: normal assumed at 95%; storm at most 89% (11% errored, plus unknown abandonment).

## Baseline unit economics (`cost_model.py`, placeholder prices)

| Scenario | Cost per session | Success | Cost per successful rebooking | Model bill per day |
|---|---|---|---|---|
| Today, normal day (7 calls) | $0.202 | 95% | $0.213 | $2,021 (10k sessions) |
| Today, storm as inferred (10 calls, 10k context, 8% retries) | $0.367 | 89% | **$0.412** | $18,325 (50k sessions), **9.1× normal**, which matches the reported bill |
| Redesigned (below) | $0.039 | 95% (target) | **$0.041** | $389 normal / **$1,944 storm** |

Most of the cost is in uncached agent steps, and every extra step adds about $0.03.

Pricing: the brief gives no revenue per rebooking or airline contract terms. **Report cost per successful rebooking and cost per storm day to whoever owns the airline contract.** If the contract is a flat fee, a storm is pure margin risk, and the step and spend caps below are what limit it. If it is per rebooking, the fee needs to sit well above about $0.41 today, or about $0.04 after the redesign.

## Levers, in order

| Lever | Change | Effect on cost | Effect on reliability / quality |
|---|---|---|---|
| 1. Cut what doesn't earn its place: workflow over agent | Fixed path for the common case (assumed 80% of sessions; measure it): **small model** extracts intent and constraints → broker returns options → **one M call** ranks and explains them → user confirms → booking. Capped agent (at most 8 steps) only for multi-leg, multi-airline, special-assistance or group cases. | Model calls per session about 7 → about 3.2 on average | Predictable latency. Fewer places for the loop to wander. Run a model comparison and an eval on recorded disruption sessions before switching, especially option correctness and policy adherence such as fare rules and waivers. |
| 2. Prompt caching | Put the system prompt, tool definitions and waiver policy first, so the prefix is identical. Put the session history last. | Saves about $0.025 per session (41% of the remaining model cost) | Cuts time to first token on every step |
| 3. API call reduction: per-flight prefetch and coalescing | When the airline flags a disruption, fetch alternatives once per affected flight / origin-destination and cache them for 30-60 s. Identical concurrent queries share one upstream call. | Availability calls per session 4 → about 1 (inferred: many passengers share the same broken flight; measure the hit rate) | The main throughput fix: capacity goes from 12.5 to about 40 sessions/s at a 40 req/s budget |
| 4. Route by difficulty | Small model for intent and classification, M for ranking and explaining, agent only for hard cases | Already included above | Guard with the eval suite |
| 5. Trim context | Summarise tool results (top 5 options, not raw availability payloads). Compact the history after each step. | Lower input per step | Fewer "lost in context" errors |
| 6. Batch | Not for live rebooking. Use it for offline evals and post-storm replay analysis. | Halves eval cost | n/a |
| 7. Product limits | At most 8 model steps, 6 API calls and about $0.25 model spend per session. One active session per booking reference (dedupe). | Hard ceiling on a runaway | Sessions that hit a cap go to a person or to the airline's own self-service rebooking |

## Capacity plan (the airline API)
- **Budget:** global token bucket at **40 req/s (80% of the 50 limit)**, enforced centrally for all instances. Reserve 5 req/s for booking verification.
- **Formula to monitor:** required req/s = sessions/s × availability calls per session. The target is **≤ 40 at 20× peak**. With about 1 call per session plus prefetch, 20 sessions/s needs about 25 req/s.
- **Priority queue:** passengers departing soonest and already at the airport first, then same-day, then later travel.
- **Ask the airline** for a temporary limit increase during declared disruptions, and whether they offer a bulk or push re-accommodation feed. Either would remove the bottleneck at the source.
- **Load test before storm season:** replay last storm's traffic at 20× and 30× against a mock that throttles at 50 req/s. The pass criteria are the latency and error targets below.
- **Model provider:** confirm rate-limit headroom for storm peak tokens per minute after the redesign. Set up a second provider or region as a fallback for the small-model and ranking calls.

## Latency budget
**Targets (storm, p95):** acknowledgement **< 2 s**; options shown **< 15 s**; booking confirmed **< 30 s**. If the estimated wait is over 20 s, switch to queue-and-notify.

| Step | Budget (p95) |
|---|---|
| Acknowledge and show the disrupted flight ("Your flight AB123 is cancelled. Finding options…") from our own data | 1 s |
| Intent extraction (small model, cached prefix) | 1 s |
| Options from the broker (cached or prefetched; on a miss, one upstream call) | 0.2 s hit / 3 s miss |
| Rank and explain (M, streamed, first option visible at about 2 s) | 6 s |
| User confirms | (user time, excluded) |
| Re-check availability and book with an idempotency key | 5 s |

**Measured now:** p95 95 s in the storm; p50 not given. Measure p50 and p95 separately for normal and storm, broken down by step, from traces.

## Failure plan

| Failure | How we detect it | What the user sees | Recovery |
|---|---|---|---|
| Airline API rate limit (429) | Broker counts 429s; bucket saturation | Never a raw error. Queue position and ETA. | The broker absorbs it: no 429 reaches the agent. Backoff with jitter on the read-only availability call. Serve cached results. |
| Demand above capacity (queue wait > 20 s) | Queue depth × service rate | "You're #312, about 4 min. We'll notify you when options are ready." Plus the airline's self-service link. | Queue and notify by push or SMS. Process in priority order. |
| Airline API outage or timeout (> 3 s) | Error rate > 10% over 1 min | "Live availability is unavailable. We'll notify you." | Circuit breaker opens. Stop calling and stop running agent steps (no paid model calls against a dead API). Notify on recovery. |
| Stale cache: offered seat already gone | Re-check before booking fails | "That seat just went. Here are the next best options." | Re-check at booking is mandatory. Show the next options from the same list. |
| Booking call fails or times out | Booking API error / timer | "Confirming your booking…", then a definite status | **Never retry blindly.** Use an idempotency key, query the booking status by reference, and retry only if no booking exists. Otherwise hand to a person. |
| Double session for one booking reference | Dedupe by booking reference | Resumes the existing session | One active session per booking reference |
| Model timeout or rate limit | Timer (10 s per call), 429s | "Still working…" | One retry with backoff and jitter. Fall back to the secondary model or provider. For the ranking step, fall back to deterministic ranking (earliest arrival, same cabin). |
| Provider outage | Error rate > 5% over 2 min | Options shown without the AI explanation | The fixed workflow runs on rules-based ranking. The agent path is paused and complex cases go to people. |
| Malformed tool call or output | Schema validation | Nothing | One repair retry; then the deterministic path |
| Ungrounded option (a flight not in the availability data, or a waiver the policy doesn't allow) | Every offered option is checked against the broker's returned inventory and the policy rules before it is shown | Nothing; invalid options are dropped | Block it and log it as an eval failure. Must-pass eval category. |
| Refusal or unsupported case | Refusal detection; case classifier | "This one needs an agent. Here's the airline's priority line / chat." | Hand off to a person with a summary |
| Agent loop | Step counter, repeated identical tool calls | Handoff message | Hard stop at 8 steps / 6 API calls |
| Cost runaway | Spend per session > $0.25; spend per hour > 3× the forecast for current volume | Nothing (session caps) | Alert on-call. Degrade to the workflow-only path (agent off) until spend per session is normal. |

## Dashboard and alerts
**Track, split into normal and disruption mode:**
- Sessions per second
- Availability calls per session
- Broker cache and coalesce hit rate
- Upstream req/s against the 40 budget, and the 429 count
- Queue depth and wait
- Model calls per session (p50, p95)
- Cost per successful rebooking
- Model spend per hour against forecast
- Prompt cache hit rate
- Acknowledgement / options / booking latency at p50 and p95
- Error, fallback, handoff and abandonment rates
- Duplicate-session rate
- Eval scores: option validity, policy adherence, booking success

**Alerts:**
- Upstream rate above 40 req/s for 30 s, or any 429 reaching the agent
- Queue wait p95 over 60 s
- Options-shown p95 over 15 s
- Session error rate over 3%
- Model calls per session p95 over 8
- Spend per hour over 3× forecast
- Cache hit rate below 60% during a declared disruption
- Any ungrounded option or failed must-pass eval after a prompt or model change

**Disruption runbook trigger:** an airline disruption event (or traffic over 5× baseline) switches the system into storm mode:
- Prefetch on
- Agent path limited to complex cases
- Priority queue on
- On-call paged
- Spend forecast reset for the expected volume
