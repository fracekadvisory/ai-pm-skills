# AI Rebooking Assistant: Storm Reliability and Cost Plan

## Summary

Last storm: **p95 latency 95 s, 11% of sessions errored, model bill 9x a normal day.** The most likely main cause is the airline availability API. At **50 req/s with 4 calls per rebooking, the system cannot complete more than 12.5 rebookings/s (45,000/hour)**, however many servers or model calls we add. When demand passes that ceiling, calls get rate-limited (HTTP 429). If those errors go back into the agent loop, the loop retries and re-plans. That adds model calls and context, which explains the higher latency and cost.

This is a hypothesis until the storm logs confirm it (section 2). The plan does not depend on it being exactly right:

1. **Control the bottleneck:** one global rate limiter for the airline API, a queue with admission control in front of it, and a clear wait time shown to users.
2. **Make fewer airline calls per rebooking:** short-lived shared caching and request coalescing for availability lookups (many stranded passengers ask for the same routes).
3. **Make fewer model calls per rebooking:** a fixed workflow for the common "my flight was cancelled, rebook me" case (about 2 model calls) instead of a 7-call agent loop. Keep the agent for complex cases.
4. **Contain failures:** retry budgets, loop caps, per-session token budgets, circuit breakers and idempotent booking.
5. **Degrade on purpose:** a storm-mode ladder from full interactive service down to "we'll notify you with options", instead of timing out or failing.
6. **Act before the surge:** when the airline cancels a flight, compute rebooking options for affected passengers before they open the app.

Targets for the next storm (proposed): **session error rate under 2%, p95 time to options under 20 s on the interactive path, and cost per successful rebooking no higher than normal days.**

---

## 1. Assumptions

| # | Assumption |
|---|---|
| A1 | The 50 req/s limit is one shared limit for our whole account, not per instance |
| A2 | The 4 airline calls are availability lookups; the booking/ticketing write call is separate and has its own limit or shares this one (confirm with the airline) |
| A3 | The 7 model calls run in sequence, and each one resends the growing conversation, so input tokens per call rise through the loop |
| A4 | Most storm sessions are simple: one cancelled or badly delayed flight, one passenger or a small party, same origin and destination |
| A5 | Token counts and model prices per call are not given. Cost examples below use clearly marked example numbers |
| A6 | Normal-day traffic in rebookings/s is not given, so it is unknown whether 20x normal is above the 12.5/s ceiling. Section 2 shows how to check |

## 2. Diagnosis: what last storm's numbers do and do not tell us

**Capacity ceiling (computed):** 50 req/s / 4 calls = **12.5 rebookings/s**. If 20x normal traffic was above 12.5 sessions/s at peak, the airline API was overloaded by design. Compare peak storm sessions/s with 12.5 first.

**The 9x bill does not show on its own whether each rebooking got cheaper or more expensive.** It is a daily total against traffic that was 20x only during the storm:
- If the surge lasted the whole day, a 9x bill on 20x traffic means *lower* cost per session. That would fit sessions that errored early and stopped spending.
- If the surge lasted a few hours, a 9x daily bill means cost per session *rose* sharply. That would fit retries, re-planning and longer loops.

**Pull from storm-day logs before building (1-2 days of work):**

| Question | Data |
|---|---|
| Did we pass the airline ceiling? | Airline calls/s over time; count of 429s and their timing |
| Where did latency go? | Per-session breakdown: airline-call time, model time, retry/backoff wait, queueing |
| Did the loop grow? | Distribution of model calls per session (normal vs storm), p50/p95/max; input tokens per call by loop step |
| What were the 11% errors? | Split by cause: airline 429/5xx, model provider 429/5xx/timeouts, our timeouts, loop cap, booking failures |
| What did a successful rebooking cost? | Model spend per completed rebooking, normal vs storm, including spend on sessions that failed |
| Did we hit model provider limits? | Provider 429s, tokens per minute against our quota |

## 3. Unit economics: cost per successful rebooking

The metric is **cost per successful rebooking**, not cost per session. Failed sessions still spend money.

```
cost per successful rebooking =
  (model calls per session x avg cost per call
   + spend on retries and failed sessions)
  / sessions that ended in a confirmed rebooking
```

**Worked example (example inputs, not measured):** assume each agent call averages 6,000 input and 400 output tokens at $3/M in and $15/M out, so **$0.024/call**.

| Scenario | Model calls | Cost/session | Success rate | Cost per successful rebooking |
|---|---|---|---|---|
| Normal day, agent loop | 7 | $0.168 | ~98% (assumed) | ~$0.17 |
| Storm, loop grows with retries to 11 calls with larger context (assumed 8k input) | 11 | ~$0.33 | 89% | **~$0.37 (about 2.2x)** |
| **Fixed workflow** (intent/extraction + rank/explain), cached availability | 2 | ~$0.05 | 98% target | **~$0.05 (about 70% below normal)** |
| Agent loop with caps, for the ~20-30% complex cases (assumed share) | 7 (cap 12) | $0.168 | 95% target | ~$0.18 |
| **Blended plan** (75% fixed / 25% agent, assumed) | | | | **~$0.08** |

Replace the example inputs with logged token counts and current model prices. Section 6 sets the quality bar the cheaper path must meet. The important point: **the cost driver is calls per session times context size, divided by success rate.** All three get worse in a storm under the current design, and the plan improves all three.

Airline API cost: if the airline charges per call (confirm), caching (section 4.2) cuts that cost too.

## 4. The plan

### 4.1 Control the bottleneck (airline API)

- **Global rate limiter** (shared token bucket, e.g. in Redis) set to **45 req/s** (90% of limit) for all instances. Leave room so we do not hit 429s.
- **Priority lanes inside the limiter:** booking/confirmation calls first (a user has chosen and we must not lose the seat), then availability for sessions closest to departure or already cancelled, then everything else.
- **Admission control:** a session starts its airline calls only when it can get capacity. Otherwise it waits in a **queue with a visible position and estimated wait**, instead of starting, running half its model calls, and then failing.
- **Honor Retry-After on 429s.** Retry with exponential backoff and jitter, up to 2 times, within a **global retry budget** (retries no more than 10% of airline traffic). If the budget is spent, fail fast into the degradation ladder (4.5).
- **Ask the airline** for: a higher burst limit during disruption events, a bulk or multi-route availability endpoint, and a push feed of cancellations and re-accommodation. Each of these raises the ceiling more than anything on our side.

### 4.2 Fewer airline calls per rebooking

- **Shared availability cache** keyed by (origin, destination, date, cabin), with a **30-60 s TTL** during storms. Passengers from one cancelled flight query the same few routes.
- **Request coalescing:** concurrent identical lookups share one in-flight request.
- **Always re-check live availability at confirm**, so a stale cache can never produce a booking that fails. If the seat has gone, show the next option immediately.
- Target: **4 to 1.5 airline calls per rebooking** in storms (cache hit rate to be measured). That raises the ceiling from **12.5 to about 30 rebookings/s** at 45 req/s.

### 4.3 Fewer model calls per rebooking: fixed workflow first, agent second

Most storm requests follow the same steps. They do not need the agent to plan its own path.

**Fixed workflow (default for simple cases):**
1. Model call 1: extract intent and constraints (date flexibility, cabin, party, "earliest possible" vs "same day") from the message and booking record. Use a small, fast model if evals allow.
2. Code: fetch availability (cached), apply fare and eligibility rules, rank options deterministically.
3. Model call 2: explain the top 3 options in plain language.
4. Code: the user taps to confirm, then an idempotent booking call.

**Route to the agent loop only when:** multi-leg or interline itineraries, groups with split needs, special service requests, unclear intent after call 1, or the user rejects every option twice.

**Guardrails on the agent loop:**
- **Hard cap of 12 model calls per session**, then hand off (4.5).
- **Per-session token budget** (e.g. 3x the normal p50). Stop or hand off when it is reached.
- **Tool errors do not trigger re-planning.** A 429 or 5xx is handled by the retry layer, not passed back to the model as "try something else". This is likely the main source of loop growth.
- **Trim context:** pass summarized tool results (top N options, not raw API payloads) to keep input tokens flat through the loop.

### 4.4 Model provider resilience

- Check our **tokens-per-minute and requests-per-minute quotas** against storm peak (20x normal, or more at the next storm). Request quota increases ahead of storm season.
- **Fallback model or provider** for each step, eval-qualified in advance, behind a circuit breaker (opens on more than 20% errors or timeouts over 30 s).
- **Timeouts per call** (e.g. 10 s for extraction, 15 s for the explanation call), with one retry.

### 4.5 Degradation ladder (storm mode)

Triggered automatically by queue wait, airline limiter saturation or error rate. Also triggered manually by the on-call team when a major weather event is forecast.

| Level | Trigger (starting point) | Behavior |
|---|---|---|
| 0 Normal | — | Full experience; agent loop for any case |
| 1 Storm | Limiter above 70% for 2 min, or the airline's disruption feed reports mass cancellations | Fixed workflow for all simple cases; cache TTL 60 s; loop cap reduced to 8 |
| 2 Surge | Estimated queue wait over 2 min | Async mode: "We're finding options; we'll notify you within N minutes." Push or SMS with one-tap options |
| 3 Overload | Airline API circuit open, or estimated wait over 15 min | Stop new AI sessions; show the airline's own rebooking link or call-back option with clear wording; keep queued sessions |

At every level, a user never loses a seat they confirmed, and never gets a silent failure.

### 4.6 Get ahead of the surge: proactive rebooking

When the airline's feed marks a flight cancelled, **run the fixed workflow in the background** for all affected passengers who use the app. Schedule it within the rate limiter, closest departures first. Push a notification with "accept this rebooking" options. This moves work from the peak into the minutes after the cancellation and turns many sessions into one tap. Agree with the airline how this interacts with its own automatic re-accommodation, so we do not compete for the same seats or double-book.

### 4.7 Booking correctness

- **Idempotency key per rebooking** on the booking call. Never blind-retry a booking. On a timeout, **check booking status** before retrying.
- Uncertain outcome (timeout with unknown status): show "confirming", reconcile in the background, and alert if unresolved after 2 min.
- **Log every booking action** with session ID, options shown and the user's confirmation, for support and disputes.

## 5. Latency budget

Proposed p95 targets, measured separately from queue wait (queue wait has its own target and is shown to the user):

**Fixed workflow (target p95 under 20 s to options; current storm 95 s):**

| Step | p95 budget |
|---|---|
| Load booking and context | 1 s |
| Model call 1: intent extraction | 3 s |
| Availability (cache hit about 0.1 s; miss up to 2 lookups in parallel) | 3 s |
| Rules and ranking (code) | 0.5 s |
| Model call 2: explanation (stream to the user) | 6 s (first tokens under 2 s) |
| Slack for one retry | 6 s |
| **Total** | **under 20 s** |

Confirm step: **p95 under 5 s** for the booking call.

**Agent path:** p95 **under 45 s**, with streamed progress messages ("Checking flights to Denver...").

**Queue wait:** p95 under 2 min in storms. Above that, switch to async (level 2) instead of making users wait in the app.

## 6. Quality gates

Cheaper and faster must not mean worse rebookings. Before storm mode ships:
- Build a **replay set from last storm's sessions** (several hundred, stratified by simple vs complex) and from normal days.
- Compare the fixed workflow with the agent loop on: **valid itinerary rate** (bookable and within fare rules; target 100%), **option quality** (the agent's chosen option appears in the fixed workflow's top 3 at least 90% of the time; arrival-time delta), **correct routing to the agent** for complex cases, and **constraint following** (party size, cabin, date limits).
- Validate any LLM judge against human labels on a sample before trusting it.
- In production, track **acceptance rate of the first set of options**, rebook-again rate within 24 hours, and handoff-to-human rate, broken down by path.

## 7. Production alerts

| Metric | Alert |
|---|---|
| Airline limiter utilization | Over 80% for 2 min: warn; 95% for 1 min: page and auto-enter level 1 |
| Airline 429 rate | Over 1% of calls in 5 min: page (the limiter is mis-set or the limit changed) |
| Session error rate (by cause) | Over 2% over 10 min: page |
| p95 time to options (by path) | Over 20 s fixed / 45 s agent for 10 min: page |
| Queue wait p95 | Over 2 min: auto-enter level 2 |
| Model calls per session p95 | Over 10 (agent) or over 3 (fixed): warn; loop cap hits over 2% of sessions: page |
| Input tokens per session p95 | 50% above baseline: warn |
| **Cost per successful rebooking** (hourly) | 1.5x the 7-day baseline: warn; 2x: page |
| Model spend per hour | Forecast to pass the daily storm budget: warn the finance owner and on-call |
| Model provider 429s / 5xx | Over 2%: page; circuit breaker state changes are logged |
| Booking commits with unknown outcome | Any unresolved after 2 min: page |
| Cache hit rate in storm mode | Under 50%: warn (TTL or cache key problem) |

Dashboards show **sessions started, completed, abandoned and errored per minute**, so the next post-incident review has real per-session numbers.

## 8. Rollout before the next storm

| When | Work |
|---|---|
| Week 1 | Log analysis (section 2); per-session cost and error attribution; alerts on limiter, 429s and cost per successful rebooking |
| Weeks 1-3 | Global rate limiter, retry budget, Retry-After handling, loop cap, token budget, tool errors not fed back to the model, idempotent booking |
| Weeks 2-4 | Availability cache plus coalescing; fixed workflow; replay eval set and gates |
| Weeks 3-5 | Queue with wait time shown; degradation ladder; async notify path; fallback model |
| Weeks 4-6 | Proactive rebooking on cancellation feed (with airline agreement); talks with the airline on burst limits and bulk endpoints |
| Week 6 | **Load test at 25x normal** against a mock airline API that enforces 50 req/s and returns realistic 429s; game-day drill of every ladder level |

**Exit criteria for "storm-ready":** in the load test, session error rate under 2%, zero bookings lost or duplicated, fixed-path p95 under 20 s excluding queue time, no airline 429s beyond 1%, and cost per successful rebooking at or below the normal-day baseline.
