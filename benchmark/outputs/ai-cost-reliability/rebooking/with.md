# Reliability and cost plan: AI rebooking assistant under disruption load

## Short answer

The last storm was most likely a **retry storm against the airline API's 50 req/s limit**. It was not a model problem.

The airline's availability API caps the whole system at about 11 rebookings per second (4 calls each). At 20× traffic, requests queued and got rate-limited (429). The agent then treated each 429 as a tool error to reason about. That meant more model calls, more API retries, more 429s, and longer sessions. This one loop explains all three symptoms: p95 latency of 95 seconds, an 11% session error rate, and a large cost increase per session.

The plan:
1. **Protect the bottleneck.** Put one shared rate limiter in front of the airline API. Cache and collapse duplicate availability queries. Handle 429s in code, not in the model. Set a retry budget.
2. **Move work off the critical path.** When a flight is cancelled, compute rebooking offers for every affected passenger **once per flight**, before they open the app. Most passengers then accept an offer instead of running a 7-step agent loop.
3. **Run the agent only for the hard cases, with caps.** Use a small model to route requests. Cache the system prompt and tool definitions. Cap steps, tool calls and spend per session.
4. **Admission control and storm mode.** Above capacity, users get a queue position and a "we'll notify you" option, not a spinner that times out.

Under these assumptions, model cost per successful rebooking falls from about **$0.52** in storm conditions (and $0.23 on a normal day) to about **$0.03**. A full day at 20× volume would cost about 2.7× a normal day's bill, compared with 9× last time. Availability API calls per rebooking fall from 4 (more with retries) to about 1 or fewer, which raises the throughput ceiling about 4×.

## Assumptions (no token data was provided; replace with trace data before committing numbers)

| Assumption | Value used | Source to replace it |
|---|---|---|
| Model price | Large $3/M in, $15/M out (cached reads $0.30); small $1/$5 (cached $0.10) | Provider price sheet |
| Agent step size | Normal: 9,000 input, 250 output per call. Storm: 11,000 input (longer history, error messages) | Traces |
| Stable prefix (system prompt + tool definitions) | About 4,000–5,000 tokens, re-sent on every step and **not cached today** | Prompt inspection |
| Storm session shape | About 11 model calls per session (7 planned + retries and loops) and 15% retried calls | Storm-day traces: count steps per session |
| Success rate | 97% normal; 89% storm (from the 11% error rate) | Production |
| Share of disruption rebookings that are "simple" (same origin and destination, next suitable flight, single passenger record) | 65% | Classify last storm's sessions |
| Airline API calls | All 4 per rebooking are availability/search reads. The booking commit (hold/ticket) is a separate, non-idempotent endpoint. | API contract |
| Usable API rate | 45 req/s (90% of 50, keeping headroom) | Airline contract |

**A number to reconcile:** a 20× increase in sessions combined with a higher cost per session should have produced a bill well above 9×. With about 2.1× cost per session (see below), a 9× bill suggests roughly **4–5× more sessions over the full day**. That fits "20×" being the **peak** rate rather than the daily volume, or many sessions failing before reaching the model. Pull sessions per hour and model calls per session for the storm day from traces before sizing anything. The capacity math depends on peak rate, while the bill depends on daily volume.

## Call map (one rebooking, current design)

| Call | Model | Input tokens | Cached | Output tokens | Retries | User waits? |
|---|---|---|---|---|---|---|
| Agent steps ×7 (understand request, search, compare, propose, confirm, book, summarise) | Large | about 9,000 avg, growing each step | **None** | about 250 | 3% normal; about 15% in storm, plus extra steps | Yes, all sequential |
| Airline availability API ×4 | n/a | n/a | No cache | n/a | Uncontrolled during the storm | Yes, sequential inside the loop |
| Booking commit | n/a | n/a | n/a | n/a | **Must not be blindly retried** | Yes |

## Unit economics (`cost_model.py`)

| Scenario | Model calls | Cost per rebooking | Success | **Cost per successful rebooking** |
|---|---|---|---|---|
| Normal day, current design | 7 × large, no caching | $0.222 | 97% | **$0.229** |
| Storm, as it likely ran | about 11 × large + 15% retries, longer context | $0.465 | 89% | **$0.522** (2.3× normal) |
| Redesign path A: precomputed offer (65%) | 2 × small, cached | $0.0036 | 95% (failures move to path B) | $0.0038 |
| Redesign path B: capped agent (35%) | 1 small router + 5 × large, 60% of input cached | $0.077 | 93% | $0.083 |
| **Redesign, blended** | n/a | **$0.029** | about 94% | **about $0.031** |

Caching alone saves 47% of model cost on path B, because an agent loop re-sends the same prefix on every step.

**Storm-day bill, using last storm's 9× as the reference:**
- Same daily volume as last storm (about 4–5× sessions) on the redesign: about **0.6× a normal day's bill**
- A true 20× day on the redesign: 20 × $0.029 / $0.222 ≈ **2.7× normal**

**Per-customer framing:** this product has no per-user subscription to protect. The relevant figures are cost per successful rebooking compared with **the partner airline's cost for a contact-center rebooking** (get that figure from the partner), and the cost per disruption event. Even the storm-day $0.52 is likely far below the cost of an agent call, so **cost is the secondary problem. The bigger losses were the 11% of sessions that errored, probably pushed back to an already overloaded call center, and the 95-second waits.** Report cost per successful rebooking so that failed sessions count against it.

## Capacity: the airline API is the bottleneck

| Design | API calls per rebooking | Ceiling at 45 req/s |
|---|---|---|
| Current, no retries | 4 | 11 rebookings/s ≈ 40,000/hour |
| Current in storm (429 retries without jitter, ~2–3× amplification) | 8–12 | 4–6/s. **Throughput falls as load rises**, which is the classic retry-storm collapse. |
| Redesign (per-flight precompute, shared cache, single-flight) | ≤ 1 target | ≥ 45/s ≈ 160,000/hour |

Levers on the API, in order:
1. **One shared token-bucket limiter** across all instances, set to 45 req/s, with a priority queue. Order of priority: booking-critical verification > interactive search > precompute > background refresh.
2. **Cache availability** by (origin, destination, date, cabin) with a 30–60 s TTL. During a storm, hundreds of passengers from the same cancelled flight ask the same question. **Collapse identical in-flight requests (single-flight)** so that 200 identical queries become 1 call.
3. **Precompute per cancelled flight.** Run about 10–20 searches per cancelled flight, not 4 per passenger.
4. **Always re-verify at hold time.** Cached availability can be stale because seats sell fast in a storm. The hold call is the source of truth. If the hold fails, offer the next-best option from the cached set without starting another agent loop.
5. **Retry budget.** Retries on availability reads are capped at 10% of call volume, use exponential backoff with full jitter, and respect Retry-After headers. When the budget is spent, fail fast into the queue.
6. **Commercial:** ask the airline for a disruption (IROPS) burst allowance or a bulk "alternatives for flight X" endpoint. This is cheaper than any engineering work.

## Levers on model cost and steps

| Lever | Change | Effect on cost | Effect on quality and reliability |
|---|---|---|---|
| Cut calls | Simple cases (about 65%) take a deterministic path: small model reads intent and preferences, code searches and ranks, small model writes the explanation. No agent loop. | −98% on those sessions | Fewer steps means fewer failure points and seconds instead of a minute. Guard with an eval set of storm transcripts (correct flight, constraints respected). |
| Handle tool errors in code | 429s, timeouts and empty results go to the orchestrator (wait, retry within budget, queue). The model never "reasons about" a 429. | Removes the extra storm steps (11 → 7 or fewer) | Removes the main loop trigger |
| Prompt caching | System prompt and tool definitions first, conversation last. Keep the prefix byte-identical (no timestamps or session IDs in it). | −47% on agent sessions | Also cuts time to first token on every step |
| Route by difficulty | Small model for intent classification and routing. Large model only for multi-leg itineraries, groups, special assistance, and policy edge cases. | Included above | Prove with `model-compare`; guard with `eval-suite` |
| Trim context | Compact tool results (top 5 options with only the needed fields, not raw API payloads). Summarise history after step 4. | Smaller input per step | Usually better, with less noise |
| Caps | Max 10 model steps, max 6 API calls, max $0.50 model spend per session, hard stop → human handoff | Bounds the worst case | Stops loops from running up a bill |
| Batch | Not for storm traffic, because it is too slow. Use it for post-storm replay evals and analytics. | Small | n/a |

## Latency budget

Targets during a disruption, measured at p95, not average:

| Step | Path A (precomputed offer) | Path B (agent) |
|---|---|---|
| First visible response (acknowledgement + status, or queue position) | ≤ 1 s | ≤ 2 s |
| Options shown | ≤ 3 s (already computed; one small-model call to explain) | ≤ 15 s (stream progress such as "Checking flights to ORD…") |
| Booking confirmed (hold + ticket) | ≤ 10 s | ≤ 30 s |
| **Session end to end** | **p95 ≤ 15 s** | **p95 ≤ 45 s** |

How to hit these:
- **Parallel API calls.** Search alternative routings concurrently within the per-session cap instead of one per agent step.
- **Stream** the explanation and progress messages.
- **Precompute.** Path A does no model reasoning or API search while the user waits.
- **Cached prefix** cuts time to first token on every agent step.
- **Per-call timeouts.** Small model 5 s, large model 12 s, airline API 3 s. A slow dependency then becomes a handled failure instead of a 95-second hang.

Measure p50 and p95 separately for each path, for queue wait vs. processing time, and for normal vs. storm traffic. If p95 is driven by queue wait, add capacity. If it is driven by processing, cut steps.

## Admission control and storm mode

- **Storm mode** turns on automatically when the airline flags an IROPS event or session rate exceeds 3× baseline, and can also be turned on by a person. It switches to precompute-first, uses small models wherever evals allow, turns off non-essential calls (upsell, chit-chat, optional summaries), and tightens step caps.
- **Waiting room.** When forecast wait exceeds 30 s, show the queue position and estimated time, and offer "Notify me when your new flight is ready." The offer is then precomputed and pushed. A clear queue is better than a timeout.
- **Push offers proactively.** Notify affected passengers with their precomputed option ("Accept / See other options / Talk to an agent"). This spreads demand over time and sends most users down path A.
- **Model provider capacity.** Reserve throughput or raise rate limits ahead of storm season. Configure a second provider or model as a fallback for both the small and large tiers, tested on the eval set.
- **Load test** at 20× and 30× before each storm season with the airline API mocked at 50 req/s, and run a game day for provider failover.

## Failure plan

| Failure | Detection | What the user sees | Recovery |
|---|---|---|---|
| Airline API rate limit (429) | 429 rate; limiter queue depth; Retry-After headers | Progress message, or queue position if the wait is > 30 s | Shared limiter, cache plus single-flight, retry within a 10% budget with jittered backoff, then queue and notify. **Never sent to the model as a reasoning step.** |
| Airline API slow or down | p95 > 3 s; error rate > 5% over 2 min | "Airline systems are slow. We've saved your request and will notify you." | Circuit breaker. Serve precomputed offers (re-verified at hold). Queue the rest and notify. Hand off to the airline contact center with context attached. |
| Model timeout or provider rate limit | Per-call timer; 429/5xx from provider | Progress continues, or a short delay notice | One retry with jitter, then fall back to the second provider or model. Path A can run on the fallback small model. |
| Provider outage | Error rate > 5% over 2 min | Precomputed offers still work: "Accept this flight" without chat | Deterministic offer flow needs no LLM, or uses templated text. Agent path pauses; queue and notify. |
| Agent loop or step explosion | Steps > 10, API calls > 6, repeated identical tool calls | "Let's get you to a specialist" with the conversation summary handed over | Hard stop. Hand to a person or queue for callback. Log the trace for evals. |
| Malformed tool call or output | Schema validation before execution | Nothing; retried | One repair retry, then the deterministic path or human handoff |
| Wrong or ungrounded proposal (flight not in API results, ignores the passenger's constraints) | Code checks that every proposed flight ID is in the tool results and that hard constraints hold (date, passenger count, connection time) | Only verified options are shown | Block unverified proposals; regenerate once; otherwise show the deterministic ranked options |
| **Booking commit failure or timeout (non-idempotent)** | Commit error or timeout | "Confirming your booking…", then a clear result | **Idempotency key per booking.** On timeout, **query booking status before any retry**. Never re-submit blindly (risk of double booking or an orphaned hold). Reconciliation job for unclear states. |
| Hold fails because the seat is gone (stale cache) | Hold error | "That seat was just taken. Here's the next best option." | Fall through to the next cached option and re-verify. No new agent loop. |
| Refusal or policy edge case (unaccompanied minor, medical) | Classifier flag; refusal pattern | Direct handoff to a person | Route to the human queue with context |
| Cost runaway | Spend per session > $0.50; storm-day spend > forecast × 1.5; model calls per session > 1.5× baseline | Nothing directly (caps stop sessions) | Per-session caps; alert; automatic storm-mode tightening |

## Dashboard and alerts

**Track, split by normal and storm traffic and by path A/B:** cost per successful rebooking; model calls and API calls per session (median and p95); model spend per hour and per disruption event; sessions per hour versus API ceiling; limiter queue depth and wait; availability cache hit rate and single-flight collapse ratio; prompt cache hit rate; p50/p95 time to options and to confirmation; session error rate; 429, timeout, retry, fallback and handoff rates; retry budget used; booking-commit unknown-state count; share of sessions on path A; accept rate of precomputed offers; weekly eval scores on a replay set of storm transcripts.

**Alerts:**
- API limiter queue wait > 30 s, or 429 rate > 2% → turn on storm mode and the waiting room
- Session error rate > 3% over 5 min
- p95 time to options > 20 s (path B) or > 5 s (path A)
- Model calls per session p95 > 10, or cost per successful rebooking > 2× its 7-day baseline
- Prompt cache hit rate < 70% of baseline
- Any booking-commit unknown state older than 5 minutes (sent to the ops on-call)
- Eval regression on the storm replay set

## Rollout

1. **Before the next storm (weeks):** shared API limiter with retry budget, 429 handling in the orchestrator, per-session step and spend caps, prompt caching, commit idempotency keys with a status check, and a waiting room with notify.
2. **Next:** availability cache plus single-flight, per-flight precompute and proactive push offers, small-model router, second provider fallback.
3. **Then:** load test at 20× and 30× with the API mocked at 50 req/s. Replay last storm's traces through the new design and confirm p95, error rate and cost per successful rebooking against the targets above. Then raise the IROPS burst-limit request with the airline.
