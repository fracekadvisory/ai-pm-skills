# Cost and reliability plan: AI rebooking assistant under storm load

## What we know and what this plan assumes

**Given (measured, from the incident):** storm traffic is 20x normal; each rebooking averages 7 model calls and 4 calls to the airline availability API; that API rate-limits us at 50 requests/s; last storm p95 latency was 95 s, 11% of sessions errored, and the model bill for the day was 9x normal.

**Assumed (to be replaced with trace data, listed in section 1.4):**
- Normal volume 30,000 rebooking sessions/day for this airline; the busiest hour carries 9% of the day. Storm day = 600,000 sessions (20x).
- The "7 calls / 4 API calls" averages come from normal days. Storm-day averages were not measured separately.
- Call structure: 1 triage call (small model), 5 agent steps (large model, context grows each step), 1 final reply (large model). No prompt caching today.
- Placeholder prices per million tokens: large model $3 in / $15 out / $0.30 cached in; small model $1 / $5 / $0.10. Check current provider prices before using these figures.
- Booking/hold writes go through a different airline endpoint, outside the 50 req/s limit. If they share the limit, reserve part of the budget for them (section 3.2).
- Commercial terms: the airline pays an assumed $0.50 per completed rebooking. A failed session that ends up with the airline's contact center costs an assumed $12.
- Baseline success rate (rebooking completed with no human help): 85%.

---

## 1. Diagnosis: what moved last storm

### 1.1 Decomposing the bill
Bill = sessions × model calls per session × cost per call.

- Normal day: 30,000 × $0.2034 = **$6,103**
- Storm day, observed 9x: **$54,923**
- Storm sessions were 20x, so **model cost per storm session was 0.45x normal** ($0.0915 vs $0.2034).

The storm did not make the assistant cheaper per passenger. Calls per session or cost per call dropped by more than half, and the 11% error rate alone cannot explain it. Even if errored sessions cost nothing, cost per session would only fall to 0.89x. Something else removed model calls from most sessions.

### 1.2 Hypotheses that each reproduce the observed 9x

| # | Hypothesis | Numbers needed to reproduce $54,923 | Trace field that settles it |
|---|---|---|---|
| H1 | Many sessions never reached the agent, or stopped early: users waited in the API queue and left, or the app timed out before the first agent step | Errored sessions average ~3 calls ($0.068). Completed sessions take 7 calls (or 9 with retry re-plans). Then only **31–41% of sessions completed** and **48–58% used almost no model calls** | Model calls per session histogram; time from session start to first agent step; abandon/close events |
| H2 | Storm sessions are simpler: passengers on the same cancelled flight accept the first option | All non-errored sessions average **3.2 model calls** instead of 7 | Steps per completed session, normal vs storm |
| H3 | "20x traffic" counts app sessions, and model-invoking sessions grew far less. This includes duplicate sessions from users retrying after errors | Model-invoking sessions grew ~9x, and one PNR may have several sessions | Unique PNRs per day vs sessions per day; sessions per PNR |

H1 and H3 fit the latency and error picture best: a queue at the rate limiter makes people leave and come back. That is still a guess until the trace data comes in.

### 1.3 Why this matters for the plan
The 9x is not efficiency. It is failure that cost little. If we fix the queue and every storm session completes at today's per-session cost, the storm bill becomes:
- 600,000 × $0.2034 = **$122,052 (20x normal)**
- With 2 extra agent re-plan steps per session caused by API 429 errors surfacing to the agent ($0.2683/session): **$160,987 (26x)**

Fixing reliability without changing the cost structure will raise the bill by 2–3x compared with last storm. The plan does both.

The failed sessions cost far more than the model bill. 11% of 600,000 = 66,000 failed sessions. If half of them call the contact center at $12, that is about **$396,000**, 7x the storm-day model bill. Getting more sessions to succeed matters more than cutting token cost.

### 1.4 Capacity math: the rate limit is the root bottleneck
- Busiest storm hour: 30,000 × 9% × 20 ÷ 3,600 = **15 sessions/s** × 4 availability calls = **60 req/s demanded vs 50 allowed**. That is a structural shortfall of 17% before any retries. Peaks within the hour are spikier than the hourly average.
- With the current design (4 calls per session), the limit breaks once the normal-day peak exceeds 50 ÷ 4 ÷ 20 = **0.63 sessions/s (~2,250/hour)**. So this fails at 20x for almost any meaningful partner volume.
- If 429 responses are retried immediately, or passed to the agent as tool errors that it re-plans around, each 429 creates more requests and more model calls. That feedback loop is the most likely source of the 95 s p95 and of many of the 11% errors.
- A second possible limit is the **model provider's rate limit**. As-is input is 58,500 tokens/session × 15 sessions/s ≈ **52.7M input tokens/minute** at peak. Check this against our provider tier. Whether cached tokens count against the limit depends on the provider.

**Trace pulls needed before final sign-off:** per-session span timings (queue wait, API latency, model latency); model calls and API calls per session (histogram, normal vs storm); 429 count and what happened next (retried in code, or returned to the agent); error breakdown for the 11% (API 429 exhausted, API timeout, model timeout, model rate limit, step cap, client timeout); sessions per PNR; abandon events; measured input/output tokens per call type; share of storm sessions where the PNR already carries the airline's auto-protected flight.

---

## 2. Call map (one rebooking, as-is)

| Call | Model | Input tokens | Cached | Output tokens | Retries | User waits? |
|---|---|---|---|---|---|---|
| Triage (parse PNR and disruption, classify case) | Small | 2,500 | 0% | 150 | 3% | Yes |
| Agent step ×5 (search, compare, choose; 4 availability API calls among them) | Large | 9,000 avg (grows ~6k → 12k with raw API JSON in history) | 0% | 300 | 3% | Yes |
| Final reply (summarize options or confirmation) | Large | 11,000 | 0% | 250 | 3% | Yes |
| Availability API | n/a | n/a | n/a | n/a | Unknown; likely uncapped | Yes |

About 4,500 tokens of each prompt (system prompt plus tool definitions) are identical on every call and can be cached. Raw availability JSON is the largest variable block.

Success rate: 85% on normal days (assumed). The storm-day rate is unknown and is between 31% and 89% depending on which hypothesis holds.

---

## 3. Unit economics

### 3.1 Baseline (`cost_model.py`, as-is)
```
triage        $0.00335    2%
agent_step    $0.16223   80%
final_reply   $0.03785   19%
Cost per action            $0.20342
Cost per successful task   $0.23932   (success rate 85%)
```
The five large-model agent steps are 80% of cost. At an assumed $0.50 fee per completed rebooking, revenue per session is $0.425 and margin is 52%. That is positive, but storms multiply volume, and the per-session cost does not fall unless the work changes.

### 3.2 Levers, in order

| Lever | Change | Effect on cost | Effect on quality / reliability |
|---|---|---|---|
| 1. Cut what doesn't earn its place: fixed workflow for the common case | Common storm case: cancelled flight, same origin and destination, take the airline's auto-protected flight or pick from the next N flights. Code queries availability once (one multi-flight query) and ranks with the airline's reaccommodation rules. The small model only explains the options and confirms. **3 small calls, 1 API call.** The agent is kept for complex cases: multi-leg, split PNR, change of destination, unaccompanied minors, special service requests | Fast path **$0.0059/session** vs $0.2034 (−97%) | Must match the agent on an eval set of storm PNRs before rollout. Gate on "offered flight exists in the availability result" = 100% and acceptance rate ≥ agent's |
| 2. Prompt caching | Stable prefix first (system prompt, tool definitions, airline rules), then PNR, then history. Cache the growing history between agent steps | Agent path cached share 70%. Caching saves $0.074 per agent session (52% of model cost) | None on quality. Lower time to first token. Cache writes cost extra; add them once we measure the hit rate |
| 3. Trim context | Code reduces availability responses to the top 8 options with the fields the agent uses, instead of raw JSON in history. Agent step input 9,000 → 7,000 | Included in agent-after figure | Check with the eval suite that the right option is still in the top 8 (recall on storm PNRs) |
| 4. Route by difficulty | Final reply moves from the large model to the small one | Final reply $0.0379 → $0.0050 | Run a reply-quality eval on the small model first |
| 5. Availability cache, shared across passengers | Cache availability by (origin, destination, date) for 60 s during disruptions. One cancelled 180-seat flight creates many identical searches. The cache is only for display; the booking write is the authority on inventory | No model saving; **removes most API calls** (see 3.3) | Risk: a seat shown may already be sold. The booking call re-checks, and on failure we show the next option (failure table) |
| 6. Batch | Not useful in the live path. Use it for overnight eval runs and storm-replay load tests | n/a | n/a |
| 7. Limits | Per session: max 12 model calls, max 8 availability calls, max $0.75 model spend; when any cap is reached, hand off (section 6) | Caps the worst case at ~3.7x baseline per session | Stops loops |

Agent path after levers 2–4 (`cost_model.py`):
```
triage        $0.00148    2%
agent_step    $0.06258   91%
final_reply   $0.00503    7%
Cost per action            $0.06908
Cost per successful task   $0.08128
```
Fast path: $0.00590 per action, $0.00694 per successful task.

**Blended**, with assumed fast-path share of 30% on normal days and 60% in storms (storm cancellations are more uniform; measure this):
- Normal day: 0.3 × $0.0059 + 0.7 × $0.0691 = **$0.0501/session**. Day total $1,504 (vs $6,103 as-is, −75%)
- Storm day: 0.6 × $0.0059 + 0.4 × $0.0691 = **$0.0312/session**. Day total **$18,703** for 600,000 sessions that complete, vs $122,052–$160,987 as-is with reliability fixed, and $54,923 observed last storm with 11% failing

### 3.3 Cost per customer (one airline partner per month)

| Month | Sessions | As-is (reliability fixed) | After levers | Revenue at $0.50 × 85% success | Margin after |
|---|---|---|---|---|---|
| Normal (30 normal days) | 900,000 | $183,083 | $45,113 | $382,500 | 88% |
| Storm month (28 normal + 2 storm days) | 2,040,000 | $414,987 | $79,512 | $867,000 | 91% |

Storm-month as-is: 2.04M × $0.2034. Storm-month after: 840,000 × $0.0501 + 1,200,000 × $0.0312.

The model bill does not threaten the business at the assumed fee. It becomes a problem only if the fee is under ~$0.24 per completed rebooking (the as-is cost per successful task). Confirm the real contract terms. If it is a flat fee, set a session allowance per month and a per-session rate for storm overage.

### 3.4 API capacity after the change
Availability calls per session: fast path 1 call at an assumed 70% cache hit rate = 0.3. Agent path 4 calls at 50% cache hit = 2. Blended at storm mix 60/40: **~1.0 request/session**.
- Our internal budget is 45 req/s (90% of 50, leaving headroom for bursts and clock skew), which supports **~45 sessions/s** against a 15/s storm peak. That is 3x headroom.
- With **zero** cache hits the blend is 2.2 req/session, which supports 20 sessions/s. That still clears the peak, so the plan does not depend on the cache assumption.
- Model tokens at peak drop from ~52.7M to ~20.4M input tokens/minute (blend 22,700 tokens/session). Agree a storm-time limit increase with the provider in advance anyway.

---

## 4. Rate-limit and traffic control (the reliability core)

1. **One central token bucket** for the airline API at 45 req/s, shared by every worker. Today each worker presumably retries on its own, which makes 429 storms worse.
2. **Priority queue** at the bucket: (a) re-checks for sessions about to book > (b) searches for sessions already in progress > (c) new sessions. Finishing started work beats starting new work.
3. **429s never reach the model.** The tool layer waits for a token with exponential backoff plus jitter, capped at 3 attempts. The agent sees "pending", not an error, so no re-plan steps and no tokens are spent while waiting.
4. **Admission control.** Estimated wait = queue depth ÷ drain rate. If it exceeds 20 s, the user does not watch a spinner: they get their position, an estimated time and "we'll notify you when your options are ready". Options are pushed when computed and held for 10 minutes. This replaces a 95 s spinner and an error with a clear wait the user can leave.
5. **Pre-compute at disruption onset.** When the airline flags a cancellation, fetch availability once per affected origin/destination and pre-rank options for every PNR on the flight, inside the bucket budget, before passengers open the app. Show the airline's auto-protected flight immediately where the PNR has one.
6. **De-duplicate sessions per PNR.** A returning user resumes their existing session instead of starting a new agent run.
7. **Ask the airline** for a disruption-time limit increase, a bulk availability endpoint, or a push feed of protected inventory. Each one reduces dependence on the 50 req/s limit.

---

## 5. Latency budget

**Targets (storm and normal):** first visible response < 2 s; options shown p50 < 5 s / p95 < 12 s on the fast path and p95 < 25 s on the agent path; booking confirmed p95 < 8 s after the user taps. Any wait over 20 s turns into the queue-and-notify flow, never a spinner.

| Step (fast path) | Budget |
|---|---|
| Acknowledge with disrupted flight from PNR (no model) | 0.5 s |
| Triage (small model, cached prefix) | 0.7 s |
| Availability (cache hit 0.05 s / miss 1.5 s) | ≤1.5 s |
| Rank options (code) | 0.05 s |
| Explain options (small model, streamed; first tokens ~0.6 s) | 2.5 s |
| **Options visible** | **~3–5 s** |
| Booking write + confirm message (small model, streamed) | 3 s |

Agent path: run independent availability searches in parallel instead of one per step, stream the final reply, and with cached prefixes keep each step under ~2.5 s. 5 steps ≈ 12–15 s p50.

**Measured:** storm p95 95 s (given). Storm p50 and normal p50/p95 are not available. Pull them from traces and break p95 into queue wait, API time and model time before setting final targets.

Timeouts: model call 20 s; availability call 5 s; booking write 15 s (then reconcile, never blind retry); whole-session interactive budget 60 s, then queue and notify.

---

## 6. Failure plan

| Failure | Detection | What the user sees | Recovery |
|---|---|---|---|
| Airline API rate limit (429) | 429 count; bucket queue depth | Nothing if short; otherwise queue position and estimated time | Central bucket; backoff with jitter, max 3; never surfaced to the agent; admission control |
| Airline API timeout / 5xx | Error rate > 5% over 2 min | "Checking flights is slow right now; we'll notify you" | Retry reads only (idempotent), max 2; serve cached availability ≤ 2 min old marked "subject to confirmation"; then degradation level 4 |
| Booking write fails or outcome unknown | Write timeout / non-2xx | "Confirming your seat…" then result | **Not idempotent: never blind-retry.** Idempotency key per session + option; read the PNR to see whether the booking happened before any retry |
| Seat sold between display and booking | Booking rejected for inventory | "That seat just went; here's the next best option" | Re-query that flight and offer the next ranked option; no model call needed |
| Model timeout | Call > 20 s | Status message stays; no change | One retry on the backup model or provider; fast path falls back to a templated explanation |
| Model provider rate limit / outage | 429/5xx from provider > 5% over 2 min | Fast path unaffected (templates) | Fall back to the secondary provider for small-model calls; agent path moves to fixed workflow or queue (level 2–3) |
| Malformed tool call / output | Schema validation on every tool call and reply | Nothing | One retry with the validation error; then hand that session to the fixed workflow |
| Agent offers a flight not in availability results | Grounding check: every flight number/time offered must match a tool result | Nothing (blocked before display) | Drop the option; if none remain, rerun ranking in code; log for evals |
| Refusal / off-policy answer | Classifier on reply; empty-option replies | Fixed-workflow options | Route session to fixed workflow; log |
| Agent loop | > 12 model calls or > 8 API calls per session | "Let's get you to the right help" plus best options found so far | Hard stop; hand off with context (PNR, options found) to airline agent queue or callback |
| Cost runaway | Cost per session > $0.75; daily cost per session > 1.5x 7-day median | Nothing (user) / page on-call (us) | Per-session cap; investigate; alert on cost per session, not total bill, because storms legitimately raise totals |
| Duplicate sessions | > 1 active session per PNR | Resumes existing session | De-duplicate on PNR |
| Client disconnect | Socket close mid-session | Push notification with result | Session continues server-side; result held 10 min |

### Degradation plan

| Level | Trigger (any) | What the user sees | Back up when |
|---|---|---|---|
| 0 Full | Normal | Agent for complex cases, fast path for common | n/a |
| 1 Storm mode | Airline disruption flag, or bucket utilization > 70% for 2 min | Fast path for every case it covers; pre-computed options; availability cache TTL 60 → 120 s | Utilization < 50% for 10 min |
| 2 Queue | Estimated wait > 20 s, or model p95 > 2x target | Position, estimated time, push notification when options are ready; agent only for cases the fast path cannot handle, and those are queued | Wait < 10 s for 10 min |
| 3 No LLM | Model provider error rate > 20% on both providers | Templated messages; rules-based options; airline's auto-protected flight with Accept / See alternatives | Provider error < 2% for 10 min |
| 4 Hand-off | Airline API down or error rate > 30% | Auto-protected flight if in PNR; "request a callback" or airline self-service link; status shown | API healthy for 5 min; queued requests drain automatically |

One step at a time in each direction, with the cool-down above, so we don't flap between levels.

---

## 7. Limits we will enforce
- Per session: 12 model calls, 8 availability calls, $0.75 model spend, 60 s interactive time. Then queue or hand off.
- Per airline partner: availability at 45 req/s through the central bucket; agent concurrency cap sized so peak model tokens/min stay below 80% of the provider limit.
- Commercial: confirm the per-rebooking fee. If the partner pays a flat fee, include a monthly session allowance and charge per session above it so storm months stay profitable.

---

## 8. Dashboard and alerts

Track per airline partner and by path (fast/agent):
- Cost per successful rebooking; cost per session (median, p95); daily cost per session vs 7-day median
- Model calls and API calls per session (median, p95); cache hit rate (prompt cache and availability cache)
- Latency p50/p95 split into queue wait, API time and model time; time to first visible response
- Availability bucket utilization, queue depth, 429 rate; model provider 429/5xx
- Session error rate by cause; abandon rate; sessions per PNR; hand-off rate; degradation level over time
- Completion rate (success), option acceptance rate, grounding-check failures, weekly eval scores on a storm-PNR set

**Alerts:**
- Bucket utilization > 70% for 2 min → automatic move to level 1 and notify on-call
- Session error rate > 3% over 5 min; abandon rate > 2x baseline
- p95 time to options > 12 s (fast) or > 25 s (agent) for 5 min
- Cost per session > 1.5x 7-day median for 15 min (not total spend)
- Prompt cache hit rate < 70% of baseline
- Any grounding-check failure rate > 0.5%; any eval regression on must-pass storm cases
- Model calls per session p95 > 10

**Before the next storm:** replay last storm's traffic shape (20x, same arrival curve) against staging with a mocked 50 req/s API and the model provider. Pass criteria: error rate < 2%, fast-path options p95 < 12 s, cost per session within 20% of the $0.0312 model.

---

## 9. Reconciliation
- Normal day $6,103 × 9 = $54,923 = observed storm bill. ÷ 600,000 sessions = $0.0915/session = 0.45x of $0.2034 ✔
- H1: 0.11 × $0.068 + 0.41 × $0.2034 ≈ $0.0915 ✔ (or 0.31 × $0.2683 at 9 calls) ✔
- H2: 0.11 × $0.068 + 0.89 × 3.25 × $0.0291 ≈ $0.0915 ✔
- Storm after levers $18,703 = 3.1x today's normal day, for 600,000 sessions that complete, vs 9x last storm with 11% failing ✔
- Blended costs: 0.6 × 0.00590 + 0.4 × 0.06908 = $0.03117; 0.3 × 0.00590 + 0.7 × 0.06908 = $0.05013 ✔
- Peak API demand 15 × 4 = 60 > 50; after ≈ 15 × 1.0 = 15 (≤ 33 with zero cache hits) < 45 ✔
- The fast-path share (30%/60%), cache hit rates and the H1/H2/H3 split are the assumptions with the most effect on these numbers. The trace pulls in 1.4 replace them.
