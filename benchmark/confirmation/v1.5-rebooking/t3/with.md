# Cost and reliability: AI rebooking assistant during disruptions

## What we know, and what this plan assumes

**Given (observed):** storm traffic was 20x normal. Each rebooking runs an agent loop that averages 7 model calls and 4 calls to the airline's availability API. That API rate-limits us at 50 req/s. On the last storm day, p95 latency was 95 s, 11% of sessions errored, and the model bill was 9x a normal day.

**Assumed (placeholders until replaced with trace data):**

| Assumption | Value used | Where to get the real number |
|---|---|---|
| Model prices (placeholders, check current list prices) | Mid model M: $3 in / $15 out / $0.30 cached in per 1M tokens. Small model S: $1 / $5 / $0.10 | Provider price sheet and contract |
| Tokens per agent step | 7,500 in (about 4,000 stable: system prompt, tool definitions, policy; the rest is booking context and growing history), 250 out | Token counts from traces |
| Prompt caching today | Off | Provider usage report (cached-token field) |
| Model retry rate, normal day | 3% | Gateway logs |
| Success rate, normal day | 92% of sessions end in a ticketed rebooking or a deliberate "keep my original" | Session outcome logs |
| Normal peak arrival rate | 1 rebooking session/s, so 20/s at storm peak | Session start timestamps |
| Normal latency | p50 about 20 s, p95 about 35 s (7 model steps × about 2.5 s, plus 4 API calls × about 0.8 s) | Trace spans |
| Share of storm sessions that are simple (one cancelled or delayed flight, take an alternative, no special services) | 70% | Classify a sample of last storm's traces |
| Hit rate of a shared availability cache during a storm | 70% (thousands of passengers ask about the same few routes) | Replay last storm's availability queries against a 30 s cache |
| Accept rate when options are shown | 80% | Funnel logs |

## 1. Diagnosis: which factor moved

### Throughput: the availability API caps us below storm demand
- 50 req/s ÷ 4 calls per session = **12.5 sessions/s at most**, even if every request is perfectly paced.
- Storm peak demand (assumed 20 sessions/s) needs 80 req/s, **160% of the limit**. The backlog grows by about 7.5 sessions every second. After 10 minutes, about 4,500 sessions are waiting, which is roughly 6 minutes of queue at full throughput.
- If our client retries 429s straight away, each retry spends quota that real work needed, and throughput falls further. That would explain p95 latency reaching 95 s and sessions timing out (part of the 11% errors). **To check:** whether 429 responses count against the quota, and how the client handles retries and Retry-After.
- The model was not the bottleneck. Model calls stall while each loop waits on an availability call.

### Cost: 9x on 20x traffic doesn't add up unless something else changed
Model bill = sessions × model calls per session × cost per call.

- If "20x traffic" means 20x sessions and cost per call didn't change, the storm averaged **9 ÷ 20 × 7.21 = 3.24 model calls per session**, against 7.21 normally (7 steps × 1.03 retries).
- The 11% errors can't explain that gap by themselves. Even if errored sessions had cost nothing, the other 89% would put the bill at about 17.8x. **Something else cut the calls per session, or the number of sessions was never 20x.**

Three explanations fit the 9x. Each points to a different problem:

| Hypothesis | What it implies | How to tell from logs |
|---|---|---|
| **H1. Sessions grew much less than traffic.** "Traffic" counts app requests (status refreshes, reloads while waiting). | About 9.3x sessions at near-normal cost per session (0.89 × 7.21 + 0.11 × about 5 calls for errored sessions = 6.97 calls). The cost picture is healthy; the problem is reliability only. | Count distinct session IDs that made at least one model call, normal day vs storm day |
| **H2. Many sessions ended early and were not logged as errors.** Users closed the app while the loop waited on availability, or the client timed out without recording an error. | Worked scenario that reproduces the 9x: 18% of sessions completed (about 9 calls each, because seats sold out between search and hold and forced re-plans), 11% errored (about 5 calls), 71% abandoned (about 1.5 calls). That gives 0.18 × 9 + 0.11 × 5 + 0.71 × 1.5 = 3.24 calls per session, which matches. Completed rebookings were only 3.9x normal (20 × 0.18 ÷ 0.92), and **cost per successful rebooking rose 2.3x, from $0.206 to $0.470.** | Session outcome distribution (completed / errored / no outcome) and model calls per session, as histograms by outcome |
| **H3. Cost per call fell.** For example, caching started paying off under high concurrency. | Cost per call at about 46% of normal. Unlikely if caching is off (our assumption). | Cached-token share and tokens per call in the provider usage report, by day |

**H2 is the dangerous case.** The 9x headline makes the storm look cheaper per passenger than it was, when per-rebooking cost actually went up. The plan below fixes the throughput limit under any of the three. Which one is true decides how hard we push on abandonment and on the cost levers. **Pull these before the next storm:** sessions vs requests by hour; outcome by session; model calls per session by outcome; availability requests and 429s per second; client retry counts; cached-token share; seat-gone-at-hold failures.

## 2. Call map (one rebooking, current design)

| Call | Model | Input tokens | Cached | Output tokens | Retries | User waits? |
|---|---|---|---|---|---|---|
| Agent steps (× 7 average; storm traces may differ, see the 9-call re-plans in H2) | M | 7,500 average (grows with history) | 0% today; about 4,000 is stable and cacheable | 250 | 3% normal, unknown in storm | Yes, all 7 in sequence |
| Availability API (× 4: 2 searches, hold, ticket) | n/a | n/a | n/a | n/a | Unknown, probably immediate retries on 429 | Yes |

Success rate: 92% on a normal day (assumed). Storm value unknown; about 18% under H2.

## 3. Unit economics (from `cost_model.py`)

| Scenario | Cost per session | Cost per successful rebooking | Bill vs normal day |
|---|---|---|---|
| Normal day, current agent | $0.189 | $0.206 | 1.0x |
| Last storm, H2 scenario | $0.085 (3.24 calls) | $0.470 | 9.0x (reconciles) |
| Storm, after the levers below | $0.035 | $0.038 | 3.7x |

**Per traveler.** A typical traveler has one session per disruption. The heavy case is a party of 5 on a 3-segment itinerary. That runs about 14 agent steps at about 12,000 input tokens, which costs **$0.58** today and **$0.43** with caching. Even this case costs far less than a contact-centre rebooking. Margin per passenger isn't what's at risk. **Storm-day spend and failed rebookings are.** So limits are set per session and per storm day, not per plan.

**Limits:**
- At most 12 model steps and 6 availability calls per session. A session that reaches the cap hands off to a person with its state attached.
- A $0.75 spend cap per session.
- A storm-day spend alert when the model spend rate passes 5x the normal daily rate for 30 minutes.

## 4. Levers, in order, aimed at the factor that moved

The binding factor is availability calls per session against a fixed 50 req/s. Model cost per completed rebooking is second.

| # | Lever | Change | Effect on cost | Effect on capacity and quality |
|---|---|---|---|---|
| 1 | **Cut what doesn't earn its place** | Simple cases (assumed 70%) move from the 7-step agent to a fixed workflow. S parses the request, deterministic code ranks options from availability, and M writes the explanation. That is 2 model calls. The agent stays for complex cases: multi-segment trips, groups, special services, and cases where policy is unclear. | Fixed path $0.0117/session vs $0.189 | Latency drops from 7 sequential steps to 2. **Gate:** run the eval set (right option ranked first, policy-compliant, no invented flights) on last storm's simple-case traces. Must at least match the agent. |
| 2 | **Shared availability cache** | Search results are cached per origin-destination-date with a 30 s TTL and shared across sessions. Hold and ticket calls are never cached. If a hold fails as seat-gone, re-search once, bypassing the cache. | Fewer re-plan steps | Upstream calls per session fall from 4 to about 2.0 (fixed path 0.3 search + 0.8 × 2 commits = 1.9; agent path 0.6 + 1.6 = 2.2) |
| 3 | **Proactive offers** | When a flight is cancelled, run one search per affected flight, not per passenger. Precompute each passenger's best alternative and push a one-tap accept. | Zero model calls for passengers who accept | Moves search off the critical path. Cuts arrivals into the interactive flow. |
| 4 | **Admission control and pacing** | Our own token bucket at 45 req/s (10% headroom under 50). Commit calls (hold, ticket) take priority over searches, because finishing a booking beats starting one. Honor Retry-After. No immediate 429 retries. | Ends retry amplification | Throughput stays at the ceiling instead of collapsing below it |
| 5 | **Prompt caching** | The stable 4,000-token prefix (system prompt, tool definitions, fare rules) goes first, and variable content last | Agent path −46% ($0.168 → $0.090 at trimmed context) | Lower time to first token too |
| 6 | **Trim context** | Compact tool results to the fields the agent uses. Summarize history after step 4. Input drops from 7,500 to 6,500. | Included above | Check with the eval set |
| 7 | **Route by difficulty** | S handles intent and extraction. M is kept for the explanation and the complex agent. Prove it with `model-compare`. | Included in the fixed path | Gate with `eval-suite` |
| 8 | **Commercial** | Ask the airline for a storm quota or a bulk availability endpoint for cancelled-flight cohorts | n/a | Raises the ceiling itself |

**After levers 1 to 7, at storm peak:**
- Cost per session: 0.7 × $0.0117 + 0.3 × $0.0898 = **$0.0351**.
- Storm-day bill: 20 × $0.0351 ÷ $0.189 = **3.7x a normal day**, against 9x observed. Completed rebookings would also be about 5x higher than under H2.
- Capacity: 45 req/s ÷ 2.0 req per session = **22.5 sessions/s**, against 20/s demand. That is only about 11% headroom, before proactive offers take load off the interactive flow. **This is still tight.** The degradation plan must hold anything above it, and a storm quota from the airline (lever 8) is the durable fix.

Batch processing doesn't fit here: nothing in rebooking can wait hours. Precomputing offers (lever 3) gets the same off-critical-path benefit at normal prices.

## 5. Latency budget

| Stage | Budget |
|---|---|
| Acknowledge with the disrupted flight and "finding options" | p95 < 2 s (no model call; from booking data) |
| Options visible, fixed path | p50 4 s, p95 10 s: S parse 1 s, cached search 0.05 s (miss about 1 s), ranking 0.1 s, M explanation streams with first tokens at about 1.5 s |
| Options visible, agent path | p95 30 s, with step-by-step progress shown |
| Booking confirmed after tap | p95 6 s (hold and ticket, commit-priority tokens) |
| Waiting for an availability token | If the expected wait is over 20 s, never show a spinner. Switch to the queue-and-notify path. |

Measure p50 and p95 per path and per degradation level. **The aim is that no user waits 95 s on a spinner again.** A long wait becomes a promised notification instead.

## 6. Failure plan

| Failure | Detection | What the user sees | Recovery |
|---|---|---|---|
| Availability 429 | 429 count; token-bucket utilization | Nothing at first. Queue message if the wait would exceed 20 s. | Honor Retry-After, backoff with jitter, priority to commits. Never retry immediately. |
| Availability API slow or down | p95 > 3 s or error rate > 10% over 2 min | "Airline systems are slow. We'll notify you with options." | Serve searches from cache (TTL extended to 90 s, labeled "as of hh:mm"), queue commits, notify |
| Seat gone between search and hold | Hold returns sold-out | "That seat just sold. Here's the next best option." | One fresh search, bypassing the cache, then re-rank. At most 2 re-plans, then hand off to a person. |
| Double booking from a retried ticket call | Ticket call timeout | "Confirming your booking…" | Idempotency key per PNR and option. On timeout, read PNR state before any retry. Never blind-retry a commit. |
| Model timeout (> 10 s per step) | Request timer | Progress message continues | One retry with backoff. Then fixed workflow with a template explanation. |
| Model provider outage or rate limit | Error rate > 5% over 2 min | Options shown with a plain template explanation | Fall back to a second provider for S and M. Deterministic ranking needs no model. |
| Malformed tool call or output | Schema validation | Nothing | One retry. Then fixed workflow. |
| Ungrounded option (a flight not in the availability response) | Every option shown must match an availability record ID and fare | Never shown | Drop the option and log it as a must-pass eval failure |
| Policy-violating option (wrong fare class or waiver) | Rules check against the airline's waiver for this disruption | Never shown | Drop it. If no valid option remains, hand off to a person. |
| Refusal or confused intent | Classifier flag | "Let me connect you with an agent." | Hand off with the PNR and conversation attached |
| Agent loop | Steps > 12 or availability calls > 6 | "Connecting you with an agent." | Hard stop and hand off |
| Cost runaway | Session spend > $0.75; storm spend rate > 5x the normal daily rate for 30 min | Nothing (session: hand off) | Session cap. Storm level: force Level 2. |
| Silent abandonment | Session with no outcome after 3 min | Push notification with the precomputed offer | Count it as a failure in the success rate. Don't hide it. |

### Degradation plan

| Level | Trigger | What the user sees | Back up when |
|---|---|---|---|
| 0 Full | Normal | Agent for complex cases, fixed workflow for simple ones, proactive offers | n/a |
| 1 Lean | Token-bucket utilization > 70% or token wait p95 > 10 s | Same flows. S writes explanations; cache TTL rises to 60 s. | Below trigger for 10 min |
| 2 Fixed only | Utilization > 90%, wait > 20 s, model error > 5%, or the storm spend alert | All sessions use the fixed workflow and template explanations. Complex cases queue with a callback. One-tap offers go to every affected passenger. | Below Level 1 trigger for 10 min |
| 3 Queue and notify | Bucket saturated > 2 min or wait > 45 s | "You're in line. We'll send options within N minutes." Only commits run live. | Queue drains below 5 min of work |
| 4 Hand to people | Availability API down > 5 min or error rate > 20% | Airline contact path with the PNR and preferred option prefilled. We keep their place. | API healthy for 10 min |

Step up one level at a time, with the hold periods above as hysteresis so the product doesn't flap between levels.

## 7. Dashboard and alerts

**Tracked per path (fixed / agent / proactive), live during storms:**
- Sessions started vs app requests (settles H1)
- Outcome mix: completed, errored, abandoned, handed off
- Cost per session and per successful rebooking
- Storm-day spend rate vs normal
- Model calls and availability calls per session, as distributions
- Availability req/s, 429 rate and token-bucket utilization
- Shared-cache hit rate
- Seat-gone-at-hold rate
- Prompt-cache hit rate
- p50 and p95 time to options and time to confirmation
- Current degradation level
- Retry, fallback and handoff rates
- Eval scores on a daily sample (ranking, policy, grounding)

**Alerts:**
- Token-bucket utilization > 70% (pre-storm warning)
- Any 429s
- p95 time to options > 15 s
- Abandonment > 10%
- Session error rate > 3%
- Cost per successful rebooking up 50% vs the 7-day baseline
- Prompt-cache hit rate below 70% of baseline
- Any grounding or policy eval failure
- Degradation level ≥ 2 (page on-call)

**Before the next storm:** load-test at 25 sessions/s against a 50 req/s mock of the availability API, and confirm each degradation trigger fires.

## 8. Reconciliation
- Normal session: 7 × 1.03 × (7,500 × $3 + 250 × $15) ÷ 1M = $0.189. At a 92% success rate, that is $0.206 per successful rebooking.
- H2 storm: 0.18 × 9 + 0.11 × 5 + 0.71 × 1.5 = 3.24 calls × $0.02625 = $0.085 per session. 20 × $0.085 ÷ $0.189 = **9.0x, which matches the observed bill.** The 11% error rate is an input to the scenario. The 95 s p95 matches 160% demand on a 12.5 sessions/s ceiling.
- H1 alternative: 9 × $0.189 ÷ $0.183 = 9.3x sessions. Both can't be true; the logs listed in section 1 decide between them.
- After levers: 0.7 × $0.0117 + 0.3 × $0.0898 = $0.0351. 20 × $0.0351 ÷ $0.189 = 3.7x. Cost per session falls 81%, from $0.189 to $0.035.
- Capacity after: 0.7 × 1.9 + 0.3 × 2.2 = 1.99 availability calls per session. 45 ÷ 1.99 = 22.6 sessions/s, against 20/s demand.
- Every figure that depends on the assumptions table changes when those are replaced with trace data. Rerun `cost_model.py` with measured tokens, steps and success rates. Also rerun the capacity arithmetic with the measured cache hit rate and simple-case share.
