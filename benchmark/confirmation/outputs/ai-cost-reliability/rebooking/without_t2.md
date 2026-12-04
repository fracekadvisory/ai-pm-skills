# AI Rebooking Assistant: Reliability and Cost Plan for Disruption Peaks

## Bottom line

- **The airline API's rate limit is a hard ceiling.** At 4 calls per rebooking and 50 requests per second, we can complete at most **12.5 rebookings per second (45,000 per hour)**, and fewer once retries consume part of the limit. If a storm pushes demand past that, requests pile up waiting for the limit. That pile-up most likely explains the 95-second p95. Failed calls get retried, which uses more of the limit and adds model calls, and that likely explains the 11% of sessions that errored. **Confirm both from traces (section 2) before building.**
- **A free-form agent loop is the wrong design for peak load.** Disruption rebooking is mostly a fixed procedure: find the booking, find the broken segment, search alternatives, rank them by policy, confirm, book. Move the main path to a **fixed workflow with 1–2 model calls**, and keep the agent only for unusual cases.
- **Share availability lookups across passengers.** In a storm, thousands of passengers want the same city pairs on the same dates. Cache searches by route and date, and **merge identical searches that are in flight at the same time**. Only the booking call has to go live. That raises the ceiling from 12.5 to about **25–40 rebookings per second** without asking the airline for anything.
- **Start rebooking before passengers ask.** We're an airline partner, so use the airline's disruption feed to work out options for affected passengers ahead of time, then send a one-tap "accept this flight" notification. Demand gets spread over time instead of spiking.
- **Control how many sessions we accept and degrade on purpose.** A visible queue with an estimated wait beats a 95-second spinner. Turning a session away at step 0 costs nothing. Failing it at model call 6 costs money and the customer's trust.
- **Cost:** the 9× bill is a symptom of the same problem: failed sessions, retries and agent loops that run long. Track **model cost per *successful* rebooking**. The fixed workflow plus prompt caching should cut it by roughly 70–80% (illustrative model in section 5). Even so, **reliability matters more than cost here.** A failed AI rebooking becomes a call-center contact that costs far more than the model calls.

## Assumptions

| # | Assumption |
|---|---|
| A1 | The 50 requests per second limit applies to our whole account, not per instance, and it applies to every endpoint (search, hold and booking). |
| A2 | Of the 4 airline API calls in a session, about 3 are availability searches and 1 is a hold or booking. |
| A3 | Model price is $3/M input tokens and $15/M output tokens. The context window grows with every loop step (illustrative token sizes in section 5). |
| A4 | We have, or can get, an operational disruption feed (cancellations and delays, affected bookings) from the airline partner. |
| A5 | We don't know normal peak traffic. I write it as **N sessions per second**, so storm peak is **20N**. The API becomes the bottleneck once 20N > 12.5, meaning normal peak N > 0.63 sessions/s. |
| A6 | The bill was 9× while traffic was 20×. That fits several explanations: sessions that queued or were abandoned and never finished, the 20× being a peak rather than an all-day average, or fewer completed rebookings. **We can't interpret the ratio until we have cost per successful rebooking.** |

## 1. Capacity math

| Design | Live airline calls per session | Ceiling at 50 req/s | Ceiling at 45 req/s (10% kept for retries) |
|---|---|---|---|
| Today | 4 (and more with retries) | 12.5/s | 11.25/s |
| Shared cache, 70% search hit rate | 3 × 0.3 + 1 = 1.9 | 26/s | 23.7/s |
| Shared cache, 90% hit rate | 3 × 0.1 + 1 = 1.3 | 38/s | 34.6/s |
| Cache plus options worked out in advance, accepted with one tap | about 1.1 (booking only; searches run in bulk ahead of time) | 45/s | 41/s |

**Model provider limits are a second ceiling.** At 20N sessions per second × 7 calls per session, the call rate and tokens per minute can exceed our account limits with the model provider and produce rate-limit errors from that side too. Check the storm-day traces for those errors. Before storm season, reserve throughput or raise the limits.

**Our latency today versus a healthy session**

| Part | Healthy estimate | What likely happened in the storm |
|---|---|---|
| 7 model calls × 2–4 s | 14–28 s | Longer, because the context grows each step and rate-limit errors add backoff |
| 4 API calls × 0.5–2 s | 2–8 s | Waiting for the rate limit, plus rate-limit errors, retries and backoff |
| Queueing in our own workers | about 0 | Large |
| **p95 total** | **about 30 s** | **95 s** |

Even on a good day, a 7-call agent loop is too slow for a stressed traveler standing at a gate.

## 2. First, diagnose the last storm (week 1)

Use traces from the storm day to answer these questions before building anything:

1. **What caused the 11% of errors?** Split by: airline API rate-limit errors, airline API timeouts, model provider errors or rate limits, our own timeouts, the agent hitting its step limit, invalid tool arguments, and booking failures (the seat was gone when we tried to book).
2. **Where did the latency go?** Per session, compare time spent on model calls, time spent on airline calls, and time spent waiting for capacity.
3. **How many calls per session?** Compare the distribution of model calls per session on the storm day with a normal day. If p50 is 7 but p95 is 15 or more on the storm day, the loops ran long because options were sold out and the agent kept searching again.
4. **Tokens per call and per session**, storm versus normal. Availability results get longer when there are many alternatives.
5. **Cost per successful rebooking**, storm versus normal, and the share of model spend that went to sessions that failed.
6. **Did any booking go through twice, or end in an uncertain state** (we sent the book call but the session errored before confirming)? This is a safety question, not a cost question.

## 3. Target design

### 3.1 Fixed workflow for the main path, agent as fallback

```
Disruption event → affected bookings → [bulk precompute options] → push notification
User opens → load booking (no model call) → shared availability (cached) →
deterministic ranking by fare rules and policy → model call 1: understand any
free-text preference ("I need to be there by 3pm", "no red-eye") → re-rank →
model call 2 (optional): explain the top 3 options → user taps → book with an
idempotency key → confirm
```

- Code, not the model, does the ranking and policy checks (fare rules, connection times, protecting loyalty status).
- Hand off to the **agent loop only** for: multi-carrier itineraries, special service requests (wheelchair, unaccompanied minor, pets), group bookings, or when the passenger rejects every option offered. Cap it at **10 steps and a 45-second limit**, and hand off to a human when it hits either.
- Expected result: **1–2 model calls** for about 80% of sessions instead of 7. **The 80% is an estimate**; confirm it from session logs by sorting them into intents.

### 3.2 Airline API protection

- **One rate limiter shared by all workers** (a token bucket in a shared store), set to **45 requests per second** so 10% stays free for retries and health checks.
- **Priority order:** (1) booking and hold commits, (2) searches for a passenger who is in the app right now, (3) work done in advance and cache refresh.
- **Shared availability cache** keyed by origin, destination, date and cabin, kept for 30–60 seconds. Clear an entry when we book on that route. **Merge identical searches in flight** so 200 concurrent searches for the same route become one call.
- **Retries:** follow the API's Retry-After header, back off exponentially with jitter, allow at most 2 retries, and **never retry a rate-limit error immediately**. Add a circuit breaker: if more than 20% of calls fail over 30 seconds, stop calling for 15 seconds and serve cached results or a degraded mode.
- **Cached seats can be out of date:** if a booking fails because the seat is gone, offer the next option at once without another model call.
- **Ask the airline partner** for any of: a higher limit during disruptions, a bulk endpoint for re-accommodation inventory, or a pushed feed of protected inventory. A partner contract can turn the 50 requests per second into something we negotiate rather than a fixed constraint.

### 3.3 Model call protection

- **Prompt caching** on the static start of each prompt (system prompt, tool definitions, policy text).
- **Shrink tool results:** convert availability JSON into a compact table of the top 10 before it reaches the model.
- Hard limits per call: a timeout of 15 seconds, a maximum number of output tokens and a limit per session. Use **a smaller, cheaper model** to understand preferences, and keep the larger model for the agent fallback.
- **A second model provider or region** that we fail over to when error rates exceed the threshold. Run it through the same eval suite before storm season.
- **Reserve capacity ahead of forecast storms.** Weather forecasts give 24–72 hours' notice, so trigger the reservation from forecasts as well as from the disruption feed.

### 3.4 Safe bookings

- Attach an **idempotency key** (session plus chosen option) to every hold or booking call. If the session errors after the book call, reconcile against the booking record before telling the passenger anything.
- Never show "rebooked" until the airline confirms. Never let the agent call book twice in one session without a person confirming.

### 3.5 Session admission and degraded modes

| Level | Trigger | What changes |
|---|---|---|
| 0 Normal | Traffic under 3× and API use under 60% | Full experience |
| 1 Busy | Traffic 3–10× **or** API use over 60% **or** model error rate over 2% | Fixed workflow only (agent only for special cases), cache kept longer (90 s), smaller model for every non-booking step, advance work running |
| 2 Storm | Traffic over 10× **or** estimated queue wait over 30 s | **Admission queue** with a visible position and estimated wait, plus "we'll notify you." One-tap acceptance of options worked out in advance. Chat limited to disruption topics. Explanations come from templates instead of model calls. |
| 3 Outage | Airline API circuit open **or** model provider down | Show the airline's automatic re-accommodation if there is one, deep-link to the airline, offer a callback queue, save what the passenger wants and process it when service recovers |

Move between levels automatically, and put a manual override on the on-call runbook. **Turn sessions away at admission, not partway through:** if the system can't finish a session within the latency target, don't start it.

## 4. Targets for storm days

| Metric | Last storm | Target |
|---|---|---|
| Session error rate (admitted sessions) | 11% | **≤ 2%** |
| p95 time from arrival to options shown (admitted sessions) | n/a (95 s end-to-end) | **≤ 10 s** |
| p95 end-to-end rebooking (admitted sessions) | 95 s | **≤ 25 s** |
| Time until a queued user sees their status | n/a | **≤ 2 s** |
| Model cost per successful rebooking, storm ÷ normal | unknown | **≤ 1.3×** |
| Duplicate or uncertain bookings | unknown | **0** |
| Model calls per session, p95 | unknown | **≤ 4** (fixed workflow), **≤ 10** (agent) |

**Latency budget for an admitted session in the fixed workflow (p95)**

| Step | Budget |
|---|---|
| Admission and loading the booking | 1.5 s |
| Availability (cached, or one live call) | 2 s |
| Deterministic ranking | 0.2 s |
| Model call 1 (preference), small model | 3 s |
| Model call 2 (explanation), or a template in storm mode | 3 s |
| **Time to options** | **about 10 s** |
| User decides (not counted) | n/a |
| Hold, book and confirm | 4 s |
| Margin for one retry | 6 s |

## 5. Cost model (illustrative; recompute with real token counts)

Agent loop today. Assume the static start is 4,000 tokens and each step adds 1,500 tokens of context and tool results, with 300 output tokens per call.

- Input: Σ(k=1..7) [4,000 + 1,500(k−1)] = 28,000 + 31,500 = **59,500 tokens → $0.179**
- Output: 7 × 300 = 2,100 tokens → **$0.032**
- **About $0.21 per session.** At an 89% success rate, with failed sessions still costing money, that is **about $0.24 per successful rebooking** even before storm loops run long.

Fixed workflow: 2 calls, about 5,000 input tokens each with the static start cached (cache reads at about 10% of the input price), about 400 output tokens each.

- Without caching: 10,000 × $3/M + 800 × $15/M = **$0.042**. With caching on about 3,500 tokens per call, about **$0.023**.
- With a smaller model handling the preference call: about **$0.015–0.02**.
- With 80% of sessions on the fixed workflow and 20% on the agent: about **$0.06 per session, roughly 70% below today**.

For scale: if a failed AI rebooking turns into a call-center contact (agent contact costs are commonly several dollars or more; **use our partner's real number**), each point of error rate costs far more than the model bill. Rank fixes by **cost per successful rebooking including what failures push to the call center**, not by model spend alone.

## 6. Alerts and dashboards

| Alert | Threshold | Who gets it |
|---|---|---|
| Airline API use | Over 80% of the limit for 2 min | On-call page; automatically move to Level 1 |
| Airline API rate-limit error rate | Over 1% for 2 min | Page |
| Session error rate | Over 3% for 5 min | Page |
| p95 time to options | Over 15 s for 5 min | Page |
| Admission queue wait, p95 | Over 60 s | Page; consider Level 2 |
| Model calls per session, p95 | Over 1.5× baseline for 15 min | Ticket (loops running long) |
| Tokens per session, p95 | Over 1.5× baseline | Ticket |
| Model cost per successful rebooking | Over 1.5× the 7-day baseline for 1 hour | Ticket, plus a daily finance summary |
| Model provider 5xx or rate-limit rate | Over 2% for 3 min | Page; fail over |
| Availability cache hit rate | Under 50% during Level 1 or 2 | Ticket |
| Duplicate or uncertain booking | **Any** | Page immediately |
| Disruption feed: more than X cancellations in an hour | Event | Warm-up: reserve capacity, start advance work, notify on-call |

**Dashboard:** current degraded-mode level; sessions admitted, queued and turned away; success rate; latency by step; airline API use by priority class; cache hit rate; cost per successful rebooking; and handoffs to the call center.

## 7. Testing and rollout

1. **Weeks 1–2 (stop the bleeding):** finish the storm trace analysis; add the shared rate limiter, Retry-After handling and the circuit breaker; add idempotency keys; cap agent steps and time; trim tool results; add prompt caching; set up the alerts above.
2. **Weeks 2–4:** shared availability cache with merged in-flight searches; admission queue with a visible estimated wait; automatic Level 0–3 switching with a manual override.
3. **Weeks 4–8:** fixed workflow for the main path, behind an eval that compares its option quality and acceptance rate with the agent's on replayed sessions; advance option work and one-tap notifications triggered by the disruption feed; a second model provider.
4. **Before storm season:** **replay the last storm at 20× and 30×** in staging against a mock airline API that enforces 50 requests per second and injects 5% errors. Run a game day covering an airline API outage and a model provider outage. Pass condition: the section 4 targets hold at 20×, and at 30× the system queues sessions cleanly instead of failing them.
5. **In parallel:** start the conversation with the airline partner about a higher limit during disruptions or a bulk re-accommodation endpoint.
