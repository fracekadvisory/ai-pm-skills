# Reliability and cost plan: AI rebooking assistant during disruptions

## Short answer
**The airline API is the main constraint, not the model.** Each rebooking makes 4 calls to the airline's availability API, which is capped at 50 requests per second. That limits the whole system to **12.5 rebookings started per second**, and it fails before that point. Once demand passes the cap:
- Calls get 429 responses.
- The agent loop reacts to each tool error with another model turn, which adds steps and cost.
- Sessions queue until they time out.
- Users retry, which adds load.

This one spiral explains all three symptoms from the last storm: p95 latency of 95 s, 11% of sessions erroring and a 9x model bill. The traces still need to confirm it.

**Plan:**
1. Stop spending the API quota one passenger at a time. Precompute and cache options per disrupted flight, and put a global rate limiter and priority queue in front of the API.
2. Replace the open-ended agent loop with a fixed workflow for the common case: one flight cancelled or delayed, pick a new one. Keep a capped agent for the complex cases.
3. Add a "storm mode" that admits sessions at the rate we can serve. Everyone else gets a place in a queue and a push notification, not a spinner that ends in an error.
4. Cap steps and spend per session. Use idempotency keys on bookings. Add alerts that fire before the next storm turns into an incident.

## What we know vs. what we're assuming
**Known (from the brief):**
- 20x traffic in storms
- 7 model calls and 4 availability-API calls per rebooking on average
- API limit of 50 requests per second
- Last storm: p95 of 95 s, 11% sessions errored, model bill 9x normal for the day

**Assumed (replace with trace data):**
- Model tokens: about 9,000 input per agent step (system prompt and tool definitions of about 4,500 tokens, cached, plus growing history) and 300 output.
- Prices: $3/M input, $15/M output, $0.30/M cached input. Check them with the provider.
- The 4 API calls split into roughly 2 searches (cacheable), 1 fare/seat hold and 1 booking (not cacheable).
- Normal p95 is about 20 s: 7 sequential model calls at about 2.5 s each, plus API calls.

**Not attributable without traces.** 9x bill on 20x traffic means "20x" was a peak rate, not the day's volume. Otherwise the bill would be at least 20x. The bill is sessions × steps per session × tokens per step. Pull last storm's traces to split the 9x across those three factors. Also count model spend on sessions that ended in an error: that money bought nothing.

## Call map (one rebooking, today)
| Call | Model / system | Input tokens | Cached | Output tokens | Retries | User waits? |
|---|---|---|---|---|---|---|
| Agent steps (×7 average) | Large model | ~9,000 (assumed; grows each step) | ~50% if cache stays warm | ~300 | Normal ~3%; storm unknown, likely high | Yes, all sequential |
| Availability API (×4) | Airline API, 50 req/s shared | n/a | none today | n/a | Agent re-calls after 429s | Yes |
| Hold / book | Airline API (inside the 4) | n/a | n/a | n/a | **Not idempotent: must not blind-retry** | Yes |

Success rate: about 95% normally (assumed); 89% in the last storm (measured from the 11% errors).

## Unit economics (`cost_model.py`, assumed tokens; illustrative)
| Scenario | Model calls/session | Cost per session | Cost per successful rebooking |
|---|---|---|---|
| Normal day, today's agent | 7 (+3% retries), 50% cached | $0.140 | **$0.147** |
| Storm, hypothesis: 429s add ~4 steps, longer history, cold cache, 10% retries | 11 | $0.346 | **$0.389** (2.6x normal) |
| Redesign (below): fixed workflow for 80%, capped agent for 20% | 1 small + 0.8 large + 1.4 agent-step equivalents | $0.039 | **$0.041** (−72% vs. normal today) |

Caching already saves about 39% of model cost on a normal day (assumed 50% prefix hit). In a storm, more instances start and the history grows, so the hit rate drops just when volume peaks.

There is no per-user plan price; the airline partner pays. The useful comparison is what each successful rebooking saves the airline in call-centre contacts. That figure isn't given; get it from the partner. Even the storm figure of ~$0.39 is very likely far below the cost of an agent phone call. Cost here is a runaway risk to bound, not a margin problem. **Reliability is the problem.**

## Capacity: the airline API is the ceiling
| Design | Cacheable API calls / session | Uncacheable | API calls / session in storm | Max sessions/s at 50 req/s |
|---|---|---|---|---|
| Today | 0 | 4 | 4 + re-calls after 429 | ≤ 12.5, effectively less |
| Per-flight precompute plus 60 s search cache | 2 → ~0.1 (one search serves a whole flight) | 2 (hold, book) | ~2.1 | ~24 |
| Plus offering holds only after the user picks (no speculative holds) | — | ~1.5 | ~1.6 | ~31 |

What we need to know: normal peak sessions/s × 20 must stay under these ceilings, with 20% headroom. If it doesn't, admission control (below) has to absorb the rest. We should also ask the airline for one of these:
- A temporary higher limit during irregular operations
- A bulk "options for flight X" endpoint
- A push feed of protected re-accommodation inventory

Any of these is worth more than all the model changes combined.

## Levers, in order
| Lever | Change | Effect on cost | Effect on reliability / quality |
|---|---|---|---|
| 1. Cut calls that don't earn their place | Fixed workflow for single-segment cancel or delay (expected ~80% of storm sessions; measure). Small model extracts intent. Options come from the precomputed list. One large-model call explains and ranks the top 3. User taps to confirm. 7 model calls → ~2. Agent only for multi-leg, groups, special-service requests and unclear cases, capped at 8 steps. | −72% per session (model) | Fewer steps, so fewer chances to fail. Must pass evals: correct options shown, no option the user is ineligible for, confirmation matches booking. |
| 2. Prompt caching | Stable prefix first (policy, tool definitions, fare rules), passenger context last. Warm the cache when storm mode turns on. | Already ~39%; protect it in storms | Lower time to first token |
| 3. Precompute (instead of batch) | When the airline cancels a flight, a background job fetches options once per flight and drafts per-passenger offers. The model's explanation can be generated before the user opens the app. | Moves work off the critical path | Users see options in seconds, and the API is hit once per flight, not once per passenger |
| 4. Route by difficulty | Small model for intent and slot extraction. Large model only for explanation and complex cases. Prove with `model-compare`, guard with `eval-suite`. | Included above | Same quality on the simple path, if evals confirm |
| 5. Trim context | Summarise tool results (send the 5 best itineraries, not raw availability JSON). Compact the agent history every 3 steps. | Input per step down (estimate 30–40%; measure) | Often better choices with less noise |
| 6. Product limits | Max 8 model calls, 6 API calls and $0.50 spend per session (about 3x normal; tune from traces). Stop with a handoff, not a loop. | Bounds storm bill | Loops can't run up the bill |

## Storm mode (switched on automatically)
**Trigger:** the airline's disruption feed reports more than N cancellations per hour, or sessions/s exceed 3x the normal peak. Ops can also switch it on by hand.

Storm mode does the following:
1. Starts precompute for every affected flight.
2. Sends **proactive push offers** to affected passengers: "Your flight was cancelled. Here are 3 options." Each push is one tap to accept, so many users never start a chat. That removes demand at the source.
3. Routes the fixed workflow by default. The agent only handles cases tagged complex.
4. Applies **admission control.** A global token-bucket limiter sits on the airline API at 45 req/s, keeping 10% headroom. A priority queue serves hold and book calls first, because they finish sessions, and searches second. New sessions above capacity get a queue position and an estimated wait: "You're #340, about 4 min; we'll notify you." They don't get a spinner.
5. Shortens outputs and turns off non-essential calls (e.g., upsell suggestions).
6. Runs a provider-side check: raise model TPM limits ahead of storm season, and keep a secondary provider configured for the intent and explanation calls.

## Latency budget
| Step | Target (storm mode) |
|---|---|
| Acknowledgement / queue position | < 1 s |
| First options visible (precomputed path) | p50 < 3 s, p95 < 8 s |
| Options visible (live search path) | p95 < 15 s |
| Booking confirmed after tap | p95 < 10 s |
| Complex agent path | First visible progress < 2 s (stream "checking flights via Chicago…"), done p95 < 45 s |

Spend the budget deliberately:
- Run independent searches in parallel.
- Stream the explanation.
- Precompute options before the user arrives.
- Keep the expensive 7-step sequential loop off the common path.

Measure p50 and p95 per path, and separately for queue wait vs. processing time. Today's p95 of 95 s is almost certainly mostly queueing and retries; confirm this from traces.

## Failure plan
| Failure | Detection | What the user sees | Recovery |
|---|---|---|---|
| Airline API 429 / rate limit | 429 rate; limiter queue depth | Queue position and wait estimate | Global limiter keeps us under 50 req/s, so 429s should be rare. On a 429, back off with jitter at the limiter. **The agent never sees raw 429s and never re-plans because of them.** |
| Airline API slow or down | p95 latency > 3 s; error rate > 5% over 2 min; circuit breaker | "Live availability is delayed; here are options from 2 min ago. We'll confirm before booking." | Serve cached options marked with their age. Circuit breaker stops calls. Queue and notify. Hand to a human agent or the airline's own app link. |
| Booking timeout (unknown outcome) | Timer on hold/book | "Confirming your booking…" | **Idempotency key per session + itinerary.** On timeout, query the booking status. Never resend the booking without a status check. Never let the model call book twice. |
| Seat no longer available at booking | Booking API rejects the fare | "That seat just went; here are the next best" | Re-offer from cache with a fresh check on that one flight. Cap at 2 re-offers, then hand off. |
| Model timeout | Per-call timer (10 s small, 20 s large) | Progress message, then options without the explanation text | Retry once (model calls are idempotent). Fall back to the secondary provider. The fixed workflow can show options with a templated explanation, so the model is not needed to rebook. |
| Model provider outage or rate limit | Error rate > 5% over 2 min; 429s from provider | Same as above | Switch provider. Run the fixed workflow on templates only. Pause the agent path and queue complex cases for humans. |
| Malformed tool call / output | Schema validation before any action | Nothing | One repair retry. Then fall back to the fixed workflow or hand off. |
| Wrong rebooking (ineligible fare, wrong date or passenger, policy violation) | Rule check before the booking call: passenger, eligibility and protection rules. Post-booking eval sampling. | Confirmation screen with exact details before booking | **User confirms every booking.** Rules engine checks deterministically; the model cannot override. Book only from options the system returned, never from model-written flight numbers. |
| Agent loop | Steps > 8 or the same tool call with the same args twice | "Let me connect you with an agent" | Hard stop and hand off with a summary. Log for error analysis. |
| Cost runaway | Spend per session > $0.50; storm-day projected spend > budget; cost per successful rebooking > 2x baseline | Nothing (session capped → handoff) | Per-session cap. Storm mode forces the fixed workflow. Page on-call. |
| User retries / duplicate sessions | Same passenger, more than one active session | The existing session resumes | Dedupe by passenger record locator. Don't start a second agent loop. |
| Human handoff overflow | Handoff queue > capacity | Callback time estimate | Callback queue. Push the self-serve link from the airline. |

## Limits we'll enforce
- Per session: at most 8 model calls, 6 airline-API calls and $0.50 of model spend. One active session per record locator.
- Global: airline API limited at 45 req/s with booking priority. Model concurrency kept within provider TPM limits with a 20% margin.
- Storm mode: fixed workflow by default, agent path for complex cases only, admission queue above capacity.

## Dashboard and alerts
**Per path (fixed, agent, handoff), normal vs. storm, track:**
- Sessions/s
- Cost per successful rebooking
- Cost per session (median and top 5%)
- Model calls and API calls per session (median and p95)
- Cache hit rate (prompt and availability cache)
- p50 and p95 latency, split into queue and processing
- Airline API req/s vs. 50 and its 429 rate
- Model error, retry and fallback rates
- Session error rate
- Handoff rate
- Booking success and idempotent-replay rate
- Eval scores: correct-option rate, eligibility violations (must be 0), confirmation-matches-booking (must be 100%)

**Alerts:**
- Airline API above 40 req/s sustained (80% of limit)
- Any 429s above 1%
- Session error rate above 3% for 5 min
- p95 above 20 s on the fixed path
- Calls per session p95 above 10
- Cost per successful rebooking above 2x the 7-day baseline
- Cache hit rate below 70% of baseline
- Projected daily spend above storm budget
- Storm trigger fired without storm mode turning on
- Any eligibility violation or double booking (page immediately)

## Rollout
1. **Week 1:** pull last storm's traces. Split the 9x bill into sessions × steps × tokens. Confirm the 429 → re-plan → timeout spiral. Measure the share of simple vs. complex sessions.
2. Ship the global limiter, idempotency keys, step and spend caps and dedupe. These are cheap and the most urgent.
3. Build per-flight precompute and the fixed workflow behind an eval gate. Ship storm mode with proactive push.
4. **Load test:** replay last storm at 20x and 30x against an API mock limited to 50 req/s. Pass criteria: session error rate < 2%, fixed-path p95 < 15 s, zero double bookings.
5. Raise the higher-rate-limit, bulk-endpoint and push-feed asks with the airline partner, backed by the capacity table above.
