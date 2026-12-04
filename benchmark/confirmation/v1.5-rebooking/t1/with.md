# Cost and reliability plan: AI rebooking assistant during disruptions

## What we know and what we are assuming

| Figure | Status |
|---|---|
| Storm traffic 20x normal | Measured (but the unit "traffic" is undefined: session starts, unique travelers or front-door requests) |
| Agent loop averages 7 model calls and 4 airline availability API calls per rebooking | Measured (normal days; storm-day distribution unknown) |
| Airline API limit 50 req/s | Known contract term |
| Storm p95 latency 95 s, 11% of sessions errored, model bill 9x normal | Measured |
| Normal day 5,000 rebooking sessions; storm day 100,000 starts | **Assumed** to make dollar figures concrete; every ratio below holds at any volume |
| Worst 5 minutes of a storm carry 10% of the day's starts (33 sessions/s) | **Assumed**; mass cancellation notifications go out in bursts. This is the most important number to pull |
| Token counts per call (below), model prices L $3/$15 in/out per M tokens, cached input $0.30; S $1/$5, cached $0.10 | **Assumed** placeholders; replace with traced tokens and current provider prices |
| Normal success rate 88% (rebooked with no human); a failed session that reaches the call center costs $8 | **Assumed** |
| Revenue per rebooking | Unknown; margins are stated against cost only |

## 1. Diagnosis: what the storm numbers say

**Decompose the bill.** Model bill = sessions × calls per session × cost per call. If 20x the sessions had each run the normal 7-call loop, the bill would be about 20x. It was 9x. So cost per started session fell to about 9 / 20 = 45% of normal: most of the extra demand never ran the full loop. A failure that ends sessions early lowers the bill; the 9x is not evidence that the system was efficient.

**Two explanations reproduce all three observations; the logs decide which.** (Normalized to the assumed volumes: normal day = 5,000 sessions × 7 = 35,000 call-equivalents; 9x = 315,000.)

| Hypothesis | Scenario that reproduces 9x | What it implies |
|---|---|---|
| A. Sessions were abandoned before finishing, and abandonment is not counted as an error | 100,000 starts: 11,000 errored after ~3.5 calls (38,500), 63,000 abandoned after ~1.5 calls (94,500), 26,000 completed at 7 calls (182,000). Total 315,000 | Only ~5.2x normal completions against 20x demand. The 11% error rate understates the failure; ~74% of travelers were not served |
| B. "20x" counts front-door requests, including re-taps and refreshes after long waits | Unique sessions U × (0.89 × 7 + 0.11 × 3.5 = 6.615 calls) = 315,000 gives U = 47,600 (9.5x normal), i.e. ~2.1 requests per traveler | Real demand ~9.5x; duplicate sessions for the same booking waste API budget and inflate the load |

The truth is probably a mix. Either way, completed rebookings grew far less than demand, and the cost per completed rebooking rose: $10,376 storm-day bill / 26,000 completions = $0.40 under A, / 42,400 completions = $0.24 under B, against $0.26 normally.

**The binding constraint is the airline API, and latency is queueing.** At 4 calls per rebooking, 50 req/s serves at most 12.5 rebookings/s, and less once 429 retries consume budget. At the assumed storm peak of 33 sessions/s, demand is 133 req/s, 2.7x the limit. In those 5 minutes 10,000 sessions arrive and at most 3,750 get through; the backlog takes another ~8 minutes to drain even if arrivals stop. Normal p95 is plausibly ~20 s (7 model calls plus 4 API calls); a single availability call that is rate-limited six times with exponential backoff (1+2+4+8+16+32 s) adds 63 s, which on its own accounts for most of the jump to 95 s. The p95 is also likely measured only on sessions that finished, so the real wait for those who gave up was longer.

**A second bottleneck to check: our own model quota.** At 33 sessions/s × 7 calls × ~9,600 input tokens per call, peak demand is ~133M input tokens per minute. If that exceeds our provider quota, some of the 11% errors are model-side 429s, and fixing the airline API alone will move the failure to the model.

**Pull from logs before committing to fixes:**
1. Per-session end state (completed, errored, abandoned, timed out) and how "errored" is defined
2. Unique travelers and bookings versus sessions and requests, per minute, to settle A versus B
3. Histogram of model calls and tokens per session, normal day versus storm day
4. Airline API 429 and timeout counts per minute, and time spent in backoff per session
5. Model provider 429s and timeouts per minute against our tokens-per-minute quota
6. Whether 429 responses were returned to the agent as tool errors (each one costs an extra model call and an extra API attempt)
7. Arrivals per second in the worst 5 minutes versus cancellation notification send times

The plan below works under both hypotheses; the log results change the sizing, not the direction.

## 2. Call map (one rebooking, current design)

| Call | Model | Input tokens | Cacheable | Output tokens | Retries | User waits? |
|---|---|---|---|---|---|---|
| Intake: understand the disruption and the traveler's request | L | 6,000 | ~80% (system prompt, tool definitions, rebooking policy) | 150 | 3% | Yes |
| Tool steps: decide and read 4 availability API calls | L | 9,000 avg (growing history) | ~75% (prefix plus previous steps) | 120 | 3% | Yes |
| Compose options for the traveler | L | 12,000 | ~75% | 500 | 3% | Yes |
| Confirm and book | L | 13,000 | ~85% | 200 | 3% | Yes |
| Airline availability API | n/a | 4 calls | n/a | n/a | Unbounded today on 429 | Yes |

Success rate: 88% assumed (completed without a human). Caching is not on today.

## 3. Unit economics (from `cost_model.py`, placeholder prices)

| Design | Cost per session | Cost per successful rebooking | Normal month (150,000) | Heavy month (3 storm days, 435,000) |
|---|---|---|---|---|
| Today: agent loop, no caching | $0.2306 | $0.2620 | $34,587 | $100,302 |
| Agent loop with prompt caching (incl. ~$0.012 cache writes) | $0.0984 | $0.1118 | $14,758 | $42,797 |
| Storm mode: fixed workflow (S intake + one L rank-and-explain call) | $0.0217 | $0.0247 | $3,259 | $9,451 |

Tool steps are 52% of today's model cost; caching cuts model cost 63% because each agent step re-sends the previous step's whole context.

**The success case raises the bill.** If we fix throughput and all 100,000 storm sessions complete on today's design, the storm-day bill is $23,058 (20x the normal $1,153), not 9x. Budget for that, and make the cost levers ship with the reliability work. With caching it is $9,838; in storm mode, $2,173.

**The model bill is not the main cost.** On a normal day, 12% failures × 5,000 × $8 = $4,800 of call-center handling against $1,153 of model spend. Under hypothesis A, the storm left ~74,000 travelers unserved; if half called, that is ~$296,000 against a $10,376 model bill. Reliability is the cost lever that matters most.

## 4. Levers, in order

| Lever | Change | Effect on cost | Effect on quality and reliability |
|---|---|---|---|
| 1. Cut calls that do not earn their place | Handle 429s and timeouts in the tool layer, never as tool errors the model reasons about. Show the airline's own protected rebooking first with one-tap accept (no model call) | Removes the extra model calls per 429; accepted offers cost ~$0 | Must confirm by eval that the accept rate does not hide wrong offers |
| 2. Prompt caching | Stable prefix first (system prompt, tool definitions, policy); incremental caching of loop history | −63% of model cost ($0.2306 → $0.0984 per session) | No quality change expected; also cuts time to first token |
| 3. Cut airline API calls (the reliability lever) | Cache availability by origin, destination and date for 30–60 s: one cancelled flight sends ~150+ travelers to the same few alternatives. Prefetch alternatives once per cancelled flight from the airline's disruption feed, before travelers open the app. Re-check live inventory only at hold and book | Estimated 4 → ~1.3 API calls per session (≈0.3 fresh reads plus 1 write). At 33 sessions/s that is ~43 req/s, under the 50 cap | Stale seats: handled by the live check at hold; measure "option no longer available" rate |
| 4. Route by difficulty | Storm mode: fixed workflow for "rebook me on the next flight" (S classifies the request; L ranks and explains prefetched options); the full agent only for complex itineraries | −78% vs cached agent ($0.0984 → $0.0217) | Prove with `model-compare` and `eval-suite` that storm-mode success holds at 88% before relying on it |
| 5. Trim context | Pass only the traveler's itinerary, the top 5 valid options and the fare rules that apply | Smaller input on the remaining L call | Fewer options to hallucinate between |
| 6. Product limits | One active session per booking (resume, don't restart, on a re-tap); per-session cap of 12 model calls and $0.60; priority by departure time | Stops duplicates (hypothesis B) and loops | Re-taps return to the same place in line |

Also ask the airline for a burst allowance or a higher limit during declared disruptions; the prefetch-per-cancelled-flight design is easier for them to grant because the load is predictable.

## 5. Limits we will enforce

- Airline API: client-side token bucket at 45 req/s (10% headroom), shared across all sessions, with writes (hold, book) ahead of reads and reads ordered by departure time
- Model: max 12 calls and $0.60 per session; above either, stop the loop and hand off with a summary
- One active session per booking; a new request for the same booking resumes the existing one
- Admission control: if the estimated wait exceeds 60 s, take the request into a queue and promise a notification instead of holding the screen
- Storm-day spend alert at 25x the trailing normal-day spend (the expected 20x plus headroom)

## 6. Latency budget

| Stage | Normal target | Storm target |
|---|---|---|
| First visible response (disruption status, airline's protected option if any) | < 2 s, served from cache, no model call | < 2 s |
| Queue position and ETA when admission control is on | n/a | < 3 s |
| Options shown | p95 < 15 s | p95 < 30 s for admitted sessions |
| Booking confirmed after tap | p95 < 10 s | p95 < 15 s |

How we spend it: availability served from the O&D cache (~0.2 s; ~1.5 s live); intake and availability lookup run in parallel; the rank-and-explain call streams, first tokens at ~1.5 s; the live inventory check at hold ~2 s. Measure p50 and p95 per stage, and count abandoned sessions in the latency figures so they are not dropped from the p95.

## 7. Failure plan

| Failure | Detection | What the traveler sees | Recovery |
|---|---|---|---|
| Airline API 429 | Response code; bucket utilization > 90% | Position in line and ETA, or "we'll notify you" | Retry reads only, with backoff, jitter and Retry-After; capped at 3; never surfaced to the model |
| Airline API timeout or outage | Error rate > 5% over 2 min | Airline's protected rebooking if one exists; otherwise "we'll notify you" and a callback option | Serve cached options marked as not yet confirmed; queue booking until the API recovers |
| Seat gone at booking (stale cache) | Live check at hold fails | "That seat just went; here's the next best" | Re-fetch live, offer next option; alert if rate > 5% (shorten the cache TTL) |
| Ambiguous booking write (timeout on hold or ticket) | No response within 10 s | "Confirming your booking…" | Never retry blindly: idempotency key per booking change, query the booking's state, then retry only if nothing was written |
| Model provider 429 or quota exhaustion | Provider error rate; tokens per minute vs quota | Nothing at first; then storm-mode workflow | Backoff; fail over to a second region or provider; step down to the fixed workflow |
| Model timeout (> 20 s) | Request timer | "Still working…" | One retry; then fixed workflow with the options already fetched |
| Malformed tool call or output | Schema validation | Nothing | One retry; then fixed workflow |
| Ungrounded option (flight not in the fetched availability) | Validate every proposed flight against the fetched results | Never shown | Drop it; if no valid option remains, regenerate once, then hand off |
| Refusal or policy confusion (fare rules, waivers) | Classifier on output; no option produced | "An agent will finish this with you" | Hand off with summary and options already found |
| Agent loop | > 12 calls in a session | Options found so far, or handoff | Hard stop; switch to fixed workflow |
| Cost runaway | Session > $0.60; hourly spend > 2x forecast for the current traffic | Nothing | Stop the session; page on-call; force storm mode |
| Duplicate sessions (re-taps) | Second session for the same booking | Returned to the existing session | Resume; do not restart |

## 8. Degradation plan

| Level | Trigger | What the traveler sees | Back up when |
|---|---|---|---|
| 0. Normal | Default | Full agent with caching | n/a |
| 1. Elevated | Airline flags > 20 cancellations in an hour, or API utilization > 60% | Same experience; prefetch per cancelled flight, O&D cache, priority queue on | Utilization < 40% for 30 min |
| 2. Storm mode | Projected API demand > 45 req/s, p95 to options > 30 s, or model 429s > 2% | Airline's protected option first; fixed workflow for simple rebookings; agent only for complex itineraries | Below triggers for 15 min |
| 3. Queue and notify | Estimated wait > 60 s | Position in line, ETA, push notification when options are ready (precomputed in the background) | Wait < 30 s for 10 min |
| 4. Hand off | Airline API down > 5 min or model provider down | Protected option if any, self-service links, callback request; agents get the summary | Dependency healthy for 10 min |

Each step back up uses the gap between triggers so the product does not flip between levels.

## 9. Dashboard and alerts

Track, per minute during disruptions and daily otherwise:
- Cost per successful rebooking; cost per session (median and top 5%); storm-day spend vs forecast
- Sessions by end state (completed, errored, abandoned, handed off) and unique bookings vs sessions
- Airline API: request rate vs 45 req/s budget, 429 rate, O&D cache hit rate, API calls per session
- Model: calls and tokens per session, prompt cache hit rate, provider 429 and timeout rates, tokens per minute vs quota
- p50 and p95 per latency stage, including abandoned sessions
- Fallback rate, degradation level over time, handoff rate, "seat no longer available" rate
- Eval scores for the agent and the storm-mode workflow, run before each storm season and after any prompt or model change

Alerts: API utilization > 90% for 1 min; abandonment > 10%; error rate > 5% for 2 min; prompt cache hit rate below 70% of baseline; cost per session up 50% hour over hour; storm-day spend above 25x normal; any must-pass eval category (wrong date, wrong passenger, unvalidated flight) below 100%.

## 10. Reconciliation check

- Normal day: 5,000 × $0.2306 = $1,153; 9x = $10,376. Scenario A: 182,000 + 94,500 + 38,500 = 315,000 call-equivalents = 9 × 35,000. Scenario B: 47,600 × 6.615 = 315,000. Both match the observed 9x.
- API: 12.5 rebookings/s × 4 = 50 req/s; storm peak 33 × 4 = 133 req/s (2.7x); after caching and prefetch, 33 × 1.3 = 43 req/s, under the 45 req/s budget.
- Fixing throughput on today's design: 100,000 × $0.2306 = $23,058 = 20x normal; with caching $9,838; in storm mode $2,173.
- Caching saving: model cost per session $0.2276 → $0.0834, so $0.1442 saved = 63% (the $0.0984 total adds $0.003 other costs and ~$0.012 cache writes).
- Still open: the absolute volumes and the peak rate are assumed; scenario A versus B and the model quota question must be settled from the logs in section 1 before sizing the token bucket and the provider quota.
