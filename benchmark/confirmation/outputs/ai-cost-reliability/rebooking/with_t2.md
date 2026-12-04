# Cost and reliability: AI rebooking assistant under storm load

## Short answer
The last storm was most likely a **capacity failure at the airline's availability API**, made worse by an agent loop that turns every rate-limit error into more model calls.

The numbers:
- Each rebooking needs 4 availability calls. At 50 req/s, the most we can serve is **12.5 rebookings per second (750/min)**, before counting any retries.
- Once storm arrivals pass that ceiling, the queue grows without bound. That fits a 95 s p95.
- As requests time out and get retried, more of the 50 req/s goes to retries, so useful capacity falls exactly when demand is highest. That fits 11% of sessions erroring.

If 429s and timeouts were returned to the agent as tool errors, each one bought another model step on a longer context. Errored sessions still incurred cost. That is one way a bill rises by more per session than traffic alone explains. **I can't confirm this from three numbers. The traces can, and the first step below pulls them.**

**The plan:**
1. Stop asking the airline the same question thousands of times. Fetch alternatives once per disrupted flight, cache them for a short time, and coalesce identical requests.
2. Put a client-side rate limiter and a priority queue in front of the API, and admit only as many sessions as it can serve. Everyone else gets an honest "you're in line, we'll notify you" path instead of a 95 s spinner.
3. Handle 429s and timeouts in code, never in the model.
4. In storm mode, replace the open agent loop with a fixed workflow for the common case: a cancelled or delayed flight with a single passenger. Keep the agent for the complex cases.
5. Turn on prompt caching for the agent's repeated prefix, and cap steps and spend per session.

## Assumptions (replace with trace data)
| Item | Assumed | Why it matters |
|---|---|---|
| Normal volume | 2,000 sessions/day; storm 20× = 40,000/day | Only scales the daily dollar figures. The per-session analysis holds at any volume. |
| Model price | $3/M input, $15/M output, $0.30/M cached read (placeholder; check current prices) | Dollar amounts |
| Tokens per agent step | ~4,000-token stable prefix (system prompt and tool definitions) plus a growing history. Average input 5,800, output 250. | Context grows every step, so extra steps cost more than the first ones |
| Prompt caching today | Off | Largest model-cost lever if true |
| The 4 airline calls | 3 reads (search alternatives, seat availability, fare/eligibility rules) + 1 write (hold or rebook) | Reads can be cached and shared. The write can't be cached and is **not safe to retry without an idempotency key.** |
| Passengers per disrupted flight | Tens to 150+ | Sets how much per-flight caching saves |
| The 50 req/s limit | One key for all our traffic, including non-AI features | If other features share it, real capacity for rebooking is lower than 12.5/s |
| Normal success rate | 97%; storm 89% (from the 11% error rate) | Cost per successful rebooking |

## Step 0: diagnose the last storm from traces (before building anything)
Model bill = sessions × steps per session × tokens per step × price. The 9× bill against 20× traffic can't be read until each factor is measured for the storm day and a normal day:
- **Sessions per hour across the storm day.** If the 20× surge covered only part of the day, 9× for the whole day can mean *higher* cost per session at the peak.
- **Model steps per session (p50, p95, max)** and **input tokens per step**, for successful and for errored sessions.
- **Tool results fed to the model:** count the 429, timeout and 5xx responses the agent saw, and the model steps that followed each.
- **Airline calls per session**, including retries, and the 429 rate by minute. Compare offered load with the 50 req/s limit by minute.
- **Duplicate queries:** how many availability calls asked the same (origin, destination, date) within 60 s.
- **Model provider 429s and timeouts:** check whether we also hit our model rate limits.
- **Cost of errored sessions:** money spent with no rebooking.

The output of this step is **model cost per successful rebooking** on a normal day and on the storm day. That is the number the plan is judged by.

## Call map (one rebooking, today)
| Call | Model / system | Input tokens | Cached | Output tokens | Retries | User waits? |
|---|---|---|---|---|---|---|
| Agent steps (avg 7) | Large model | ~5,800 avg (4k stable prefix + growing history) | 0% (assumed) | ~250 | Unknown. Likely high in storms, when tool errors are returned to the agent. | Yes, the whole loop |
| Availability reads (3) | Airline API, 50 req/s shared | n/a | n/a | n/a | Unknown; measure the 429 retry rate | Yes |
| Hold/rebook write (1) | Airline API | n/a | n/a | n/a | **Must be idempotent before any retry** | Yes |

## Unit economics (`cost_model.py`, assumed tokens)
| Scenario | Cost per session | Success | **Cost per successful rebooking** | Storm day (40k sessions) |
|---|---|---|---|---|
| A. Today, normal conditions (7 steps, no cache) | $0.148 | 97% | **$0.153** | $5,922 if cost per session held |
| B. Hypothesis for the storm: errors fed back to the agent (11 steps, 8k avg input, 10% call retries) | $0.336 | 89% | **$0.377** | $13,431 |
| C. Same agent, prompt caching on (80% of input cached), 429s handled in code, 2% retries | $0.068 (incl. ~$0.006 of cache writes) | 97% | **$0.070** | $2,702 |
| D. Storm mode: fixed workflow for 80% of sessions (small model to parse + one large call to present options), agent for 20% complex cases, caching on | $0.022 | 95% (target; must be proven by eval) | **$0.023** | $871 |

**What this shows (with the assumed tokens):**
- Cost per successful rebooking can more than double in a storm without any change in price or model. All it takes is more steps, longer context and failed sessions.
- Prompt caching alone cuts model cost by about 59%, because an agent loop sends the same prefix and growing history on every step.
- The fixed workflow cuts it by about another two-thirds, but **only if it holds the success rate**. Test it against the eval set and replayed storm traffic before turning it on.

**On price:** we don't know how the partner pays us, whether per rebooking, flat or rev-share. Compare scenario D's cost per successful rebooking against the revenue per rebooking. A storm is when this feature earns its keep, so the aim is a predictable cost per success, not the cheapest per-call price.

## Capacity plan for the availability API (the actual bottleneck)
Ceiling today: 50 req/s ÷ 4 calls = **12.5 rebookings/s**. With 25% of calls spent on retries, it is about 10/s.

| Lever | Change | Airline calls per rebooking | Ceiling (rebookings/s) | Risk and guard |
|---|---|---|---|---|
| Today | 4 calls, retries uncapped | 4 + retries | ≤ 12.5, falls under load | Retry storm |
| Retry discipline | Respect `Retry-After`. Exponential backoff with jitter. A retry budget of at most 10% of calls. Never retry the write without an idempotency key. | ~4.2 | ~12 and **stable** | Some requests wait instead of failing |
| Coalescing + short cache | Identical reads in flight share one request. Cache availability for 30–60 s per (flight/route, date, cabin). | ~1.5–2 (depends on overlap; measure) | ~25–33 | Stale availability. The write is the source of truth; if a hold fails, refresh and offer the next option. **Confirm the partner agreement allows caching.** |
| **Per-flight pre-compute** | When the airline signals a cancellation or major delay, fetch alternatives **once per disrupted flight** and attach them to every affected passenger. Each passenger then needs mostly the write. | ~1.1 (1 write + share of the per-flight reads) | **~45** | Options go stale as seats fill. Re-fetch every 60 s while the flight has open sessions, and show "seats are going fast". |
| Priority lanes | Token bucket at 45 req/s (headroom under 50). Order of priority: writes for sessions with a chosen option, then reads for new sessions, then background refresh. | n/a | Completed rebookings come first | Background refresh slows down first |
| Ask the partner | Raise the limit during declared disruptions, or get a bulk "alternatives for flight X" endpoint or a disruption feed | n/a | Raises the ceiling itself | Needs a commercial conversation; start it now |

**Admission control:**
- Estimate queue wait from the token-bucket backlog (Little's law: wait ≈ queue length ÷ service rate).
- If the estimated wait is over 20 s, don't start an agent session. Collect the passenger's preferences (earliest flight, same day only, airport flexibility) in one cheap turn.
- Queue the rebooking and notify the passenger by push or SMS when a seat is held.
- Always show the airline's own self-service or auto-rebooking link as an alternative.

**Model provider capacity:** 20× sessions × 7 steps × ~5,800 tokens is a large jump in tokens per minute.
- Check our model rate limits against storm-peak tokens per minute and request headroom ahead of storm season.
- Caching and storm mode lower this too.
- Keep a second model or provider configured as a fallback.

## Latency budget
**Targets (user-facing, p95 under storm load):**
- First visible response under 2 s: "Your flight XX123 is cancelled. Finding options…"
- Options shown under 10 s.
- Seat held and confirmed under 20 s after the user picks.
- When the queue wait would exceed 20 s, switch to the queue-and-notify path instead of making the user wait.
- Measured last storm: p95 of 95 s. p50 is unknown; pull it.

**How we spend it:**
- **Pre-computed per-flight options** take availability off the critical path, so options appear in about 2–4 s.
- Fixed workflow: a small-model parse (~0.5 s), then one large call that streams the options (first tokens about 1 s).
- Run the remaining reads in parallel, not one after another.
- Caching the prefix also cuts time to first token on each agent step.
- Agent path (20%): cap at 10 steps, stream progress, and show "working on a multi-leg itinerary".
- Track p50 and p95 separately for each path (fixed and agent) and for normal and storm periods.

## Failure plan
| Failure | Detection | What the user sees | Recovery |
|---|---|---|---|
| Airline API rate limit (429) | 429 rate > 2% over 1 min; token-bucket backlog | Queue position or "we'll notify you" | Handled in code, never returned to the model. Backoff with jitter, honour `Retry-After`, retry budget at most 10%. Admission control switches new sessions to queue-and-notify. |
| Airline API timeout or outage | Timeout > 8 s; error rate > 10% over 2 min | "The airline's system is slow. We've saved your preferences and will notify you." Plus a link to the airline's own rebooking. | Circuit breaker opens after N failures and probes every 30 s. Serve cached per-flight options marked "availability being confirmed". Queue the writes. |
| Hold/rebook write fails or its outcome is unknown | Error or timeout on the write | "Confirming your seat…", then success or "that seat just went, here are the next options" | **Idempotency key on every write.** When the outcome is unknown, read the booking status before any retry, and never double-book. If a hold fails because the seat is gone, refresh and offer the next option. |
| Model rate limit or timeout | 429s; step timer > 15 s | Progress continues, or "taking a little longer" | Up to 2 retries with backoff (model calls are idempotent), then fall back to another model or provider, then queue and notify |
| Model provider outage | Error rate > 5% over 2 min | Pre-computed options shown with buttons, no chat | Storm mode without the model: rules-based ranking of the per-flight options, one-tap rebook |
| Agent loop or runaway steps | Steps per session > 10; repeated identical tool calls | "Let me hand this to an agent" or a link to the airline's own rebooking | Hard cap of 10 steps and $0.50 of model spend per session. Detect repeated calls (same tool and arguments twice in a row) and stop. |
| Malformed tool call or output | Schema validation before any API call | Nothing | One retry with the validation error; then the fixed workflow or a handoff |
| Wrong or ungrounded option (a flight that doesn't exist or breaks fare rules) | Every offered option must match a record returned by the availability API. Fare rules are checked in code, not by the model. | Only valid options are ever shown | Drop ungrounded options; log them as an eval failure |
| Refusal or off-policy request (comp demands, upgrades the fare doesn't allow) | Classifier or refusal pattern | Clear statement of what the app can do, and a link to the airline's agent | Hand off to a person or the airline's channel |
| Storm-day cost runaway | Model spend per hour > 3× the forecast for current session volume; cost per successful rebooking > 2× its 30-day median | Nothing | Auto-switch to storm mode (fixed workflow, smaller model for parsing). Page on-call. A global daily spend cap with alerting at 50% and 80%. |
| Abuse or repeat sessions (refresh spam, bots) | Sessions per user per hour > 5 | Resume the existing session | Deduplicate to one active session per booking reference |

## Limits we enforce
**Per session:**
- At most 10 model steps and $0.50 of model spend.
- At most 6 airline calls (excluding cached reads).
- One active session per booking reference.

**Global, in storm mode:**
- **Triggers:** the airline declares a disruption, *or* session arrivals exceed 60% of the API-derived ceiling, *or* the 429 rate is above 2%.
- **Switch:** fixed workflow by default; admission control; queue-and-notify beyond a 20 s estimated wait.
- **Spend:** a daily model spend cap with alerts at 50% and 80% and an on-call decision at 100%. Don't hard-stop customers mid-storm without a person deciding.

## Rollout
1. Pull the step 0 traces. Build a **storm replay**: last storm's arrival curve at 1×, 2× and 3× its traffic, against a mock airline API limited to 50 req/s.
2. Ship the safety fixes first, as they need no model changes:
   - Handle 429s in code
   - Retry budget
   - Idempotency keys
   - Circuit breaker
   - Step and spend caps
   - Prompt caching
3. Ship per-flight pre-compute, coalescing and the cache (after the partner confirms caching is allowed), the priority token bucket and admission control.
4. Build the storm-mode fixed workflow. Gate it on the eval set: rebooking correctness, fare-rule compliance, success rate ≥ the agent's on the common case. Compare models with `model-compare` before routing the parse step to a small model.
5. Exit criteria in replay at 20× normal:
   - p95 time to options < 10 s
   - Session error rate < 2%
   - Airline 429 rate < 1%
   - Cost per successful rebooking within 1.5× of a normal day
6. Start the commercial conversation with the airline about a disruption rate limit or a bulk alternatives feed.

## Dashboard and alerts
**Track (split by normal and storm):**
- Sessions per minute against the API-derived ceiling
- Airline req/s against 50, the 429 rate, the cache hit rate and the coalescing ratio
- Model steps per session (p50/p95/max) and input tokens per step
- Prompt cache hit rate
- **Model cost per successful rebooking**, plus cost spent on failed sessions
- p50 and p95 time to first response, to options and to confirmed seat
- Session error rate by cause
- Fallback, queue-and-notify and handoff rates
- Double-booking and write-failure counts
- Eval scores (correctness, fare-rule compliance)

**Alerts:**
- Session arrivals > 60% of ceiling (switches storm mode on and pages)
- Airline 429 rate > 2% for 1 min
- p95 time to options > 15 s
- Session error rate > 3%
- Steps per session p95 > 10
- Cache hit rate below 70% of baseline
- Model spend per hour > 3× forecast
- Cost per successful rebooking > 2× its 30-day median
- Any double-booking (page immediately)
- Any eval regression after a prompt, model or workflow change
