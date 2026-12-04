# Meeting Notes AI: Unit Economics and Recommendations

## Short answer

At the average seat the product makes a thin profit on AI costs alone. Across all seats it loses money, and the heaviest 10% of seats lose about $27 each per month. The cost per meeting is $0.327, and about 73% of it is transcription, not the language model. There are three fixes. Cut transcription cost, merge the two model calls into one, and change pricing so cost follows usage, with an included allowance and a heavy-user tier. Done together, these make the typical seat about 65% gross margin and limit the heavy-seat loss. Pricing is the only fix that removes the heavy-seat loss completely.

## Assumptions

- Prices and volumes are as given: $0.006 per transcribed minute, $3 per million input tokens, $15 per million output tokens, 40-minute average meeting.
- "Typical seat" (30 meetings/month) stands for the bottom 90% of seats, and "top 10%" use 120. The blended average is therefore 0.9 × 30 + 0.1 × 120 = 39 meetings per seat. If the real distribution has a long tail inside the top 10%, the blended figure is worse.
- Costs below are AI cost of goods only. They leave out hosting, storage, payment fees (about 3%), support, retries and failed runs. True margins are lower than shown.
- Token counts are fixed per meeting. In reality they grow with meeting length. A 40-minute meeting at about 150 words per minute is about 6,000 words, or about 8,000 tokens, plus the prompt, which is consistent with 12,000 input tokens.

## Cost per meeting today

| Component | Calculation | Cost | Share |
|---|---|---|---|
| Transcription | 40 min × $0.006 | $0.240 | 73% |
| Summary call, input | 12,000 × $3/M | $0.036 | 11% |
| Summary call, output | 800 × $15/M | $0.012 | 4% |
| Action-item call, input | 12,000 × $3/M | $0.036 | 11% |
| Action-item call, output | 200 × $15/M | $0.003 | 1% |
| **Total** | | **$0.327** | 100% |

Two points stand out:
1. Transcription is the cost. Even with free model calls, a seat at 50 meetings would still lose money.
2. The same 12,000-token transcript is sent and paid for twice. The action-item call is 92% input cost, almost all of it repeated.

## Cost and margin per seat (revenue $12/seat/month)

| Seat type | Meetings/mo | AI cost/mo | Gross profit | Gross margin |
|---|---|---|---|---|
| Typical (90% of seats) | 30 | $9.81 | +$2.19 | 18% |
| Heavy (top 10%) | 120 | $39.24 | −$27.24 | −227% |
| Blended average | 39 | $12.75 | −$0.75 | −6% |
| Break-even | 36.7 | $12.00 | $0 | 0% |

For every 100 seats: 90 typical seats earn $197, 10 heavy seats lose $272, net −$75 per month before any other cost. The 10% of heavy seats account for about 31% of AI spend ($392 of $1,275 per 100 seats).

An 18% margin on the typical seat is too low for SaaS, even before the excluded costs. Most SaaS businesses aim for 70%+ gross margin, and AI products commonly accept 50–60%. To reach 70% at $12, a seat can cost at most $3.60/month, which is 11 meetings at today's cost.

## What each call buys

Before cutting anything, check what each call is worth, using an evaluation set of 100–200 real meetings with human-labelled summaries and action items (owner, task, due date).

| Call | What it buys | Question to test |
|---|---|---|
| Transcription | Everything else depends on it. Word errors on names and numbers flow into the action items. | Does a cheaper transcription vendor or self-hosted model keep word error rate on names, numbers and jargon within an agreed limit (for example, no worse than +1 point)? |
| Summary | Most visible output. Users judge the product on it. | Faithfulness (no invented decisions) and coverage of key decisions. |
| Action items | Probably the stickiest value: it drives follow-up and retention. | Recall and precision of action items, with correct owners. Does a single merged call keep recall? |

Any change that drops action-item recall or summary faithfulness by more than an agreed margin (for example, 2 points) does not ship, whatever it saves.

## Cost-reduction levers

| Lever | New cost/meeting | Saving/meeting | Risk | Confidence |
|---|---|---|---|---|
| A. Merge summary and action items into one call (12k in, ~1,000 out) | $0.291 | $0.036 (11%) | Action-item recall may drop in a combined prompt. Use structured output with separate fields and test on the eval set. | High: plain arithmetic |
| A′. Keep two calls but cache the transcript prefix | ~$0.29–0.30 | ~$0.03 | Depends on the provider's caching terms (assumption: cached reads at about 10% of input price) | Medium |
| B. Smaller/cheaper model for the merged call (assumption: about $1/M input, $5/M output) | $0.257 (with A) | $0.034 more | Quality. Must pass the eval gate. | Medium: price varies by vendor |
| C. Cut billed transcription minutes: skip silence and pre-meeting dead air with voice-activity detection | ~$0.20–0.22 transcription | ~$0.02–0.04 | Low. Assumption: 10–15% of recorded minutes are silence. Measure it. | Medium |
| D. Negotiate volume pricing, batch (not real-time) transcription, or self-host an open speech model (assumption: about $0.002–0.003/min all-in at scale) | $0.08–0.12 transcription | $0.12–0.16 | Self-hosting adds ops work and GPU cost. Name and number accuracy must pass the eval. | Medium. Get vendor quotes or benchmark GPU cost. |

Combined optimised case (A + B + C + D at the conservative end):
transcription about $0.12 + merged call about $0.017 = **about $0.137 per meeting** (−58%).

| Seat type | Meetings | Cost at $0.137 | Margin at $12 |
|---|---|---|---|
| Typical | 30 | $4.11 | 66% |
| Heavy | 120 | $16.44 | −37% (−$4.44) |
| Blended | 39 | $5.34 | 55% |

Cost work fixes the typical seat. It does not fix the heavy seat. With flat seat pricing, heavy users will lose money at any realistic cost per meeting: at $0.137, break-even is about 88 meetings.

## Pricing changes

The cost driver is meeting minutes, so price should follow minutes.

1. **Included allowance on the $12 plan.** For example, 40 meetings or about 1,600 transcribed minutes per seat per month, which covers the typical seat with room to spare. Over the allowance, either offer an upgrade or charge overage (for example, $0.30 per meeting, or about $0.75/hour, priced above the optimised cost).
2. **Pro/Unlimited tier for heavy users** at about $30–35/seat. At 120 meetings and optimised cost ($16.44), $35 gives about 53% margin. Sales, recruiting and customer-success roles are probably the heavy users, and they are also the users who get the most value, so they can bear the price.
3. **Fair-use limit on "unlimited"**, for example 200 meetings, to cover abuse such as recording all-day calls or bots joining every meeting.
4. **Pooled minutes on team plans**, so light users fund heavy users within the same customer, and margin is managed per account rather than per seat.
5. **Communicate it as value**, not a penalty: "Pro is for people who live in meetings."

Expected result (assumption: heavy users split between upgrading and capping usage): blended AI margin around 60–65% after the cost work.

## Long meetings and per-customer exposure

- Cost grows with length. A 2-hour meeting costs about 3× an average one (about $0.98 today), and the transcript may need chunking. Model cost by minutes, not meeting count.
- Watch per-account cost. One customer with many heavy seats can turn an account unprofitable even when the blended figures look fine.
- Count failed and re-run meetings. Cost per *successful* meeting = total spend ÷ meetings that produced notes. If 3% of jobs are retried once, real cost rises about 3%.

## Latency budget

The work is asynchronous, so latency is a user-experience target rather than a cost driver. Batch transcription is acceptable if notes arrive quickly.

| Step | Target (p95) |
|---|---|
| Upload/finalise recording | ≤ 30 s after meeting ends |
| Transcription (batch) | ≤ 2 min for a 40-min meeting |
| Merged summary + action-item call | ≤ 30 s |
| **Notes delivered** | **≤ 3 min after meeting ends (p95), ≤ 10 min (p99)** |

If batch transcription is moved to cheaper off-peak or self-hosted capacity, keep the p95 within this budget, or tell users "notes in about 5 minutes".

## Failure plan

| Failure | Detection | Response | User sees |
|---|---|---|---|
| Transcription vendor error/timeout | Job error, no result within 5 min | Retry twice with backoff, then fail over to secondary vendor/self-hosted model | Notes slightly delayed |
| Model call error/timeout/rate limit | HTTP 429/5xx, timeout at 60 s | Retry with backoff (max 3), then fall back to a second model/provider | Same notes, maybe delayed |
| Malformed structured output | Schema validation fails | One repair retry, then deliver the summary with "action items unavailable, retry" | Partial notes, never nothing |
| Transcript too long for context | Token count before the call | Chunk, summarise chunks, then merge | Normal notes |
| Low-quality audio | Transcription confidence below threshold | Deliver with a "low audio quality" note | Honest quality warning |
| Duplicate processing | Idempotency key per meeting ID | Skip duplicate jobs | Nothing (prevents double cost) |

Rule: the transcript is always delivered even if every model call fails. Users keep the raw record.

## Production alerts

| Metric | Alert threshold (starting point; tune after 4 weeks) |
|---|---|
| AI cost per meeting (daily) | > $0.40 today / > 1.25× post-optimisation baseline |
| Input tokens per meeting minute | > 1.3× baseline (prompt bloat or a bug) |
| Per-seat monthly cost | Any seat > $12 (flag for upgrade outreach); any seat > 150 meetings (fair-use review) |
| Per-account AI margin | < 40% for a month |
| Notes delivered p95 | > 5 min for 15 min |
| Job failure rate (no notes) | > 1% over 1 hour |
| Fallback usage | > 10% of jobs on the secondary vendor/model |
| Schema-repair rate | > 3% |
| Weekly eval on sampled meetings | Action-item recall or summary faithfulness down > 2 points vs baseline |

## Recommended plan

| When | Action | Owner |
|---|---|---|
| Week 1 | Build the 100–200 meeting eval set. Instrument cost per meeting, per seat and per account. Confirm the real usage distribution. | PM + Eng |
| Weeks 2–3 | Merge the two model calls (A). Test a cheaper model (B). Ship only if the eval gate passes. | Eng |
| Weeks 2–4 | Get transcription quotes, benchmark self-hosted speech-to-text, add silence skipping (C, D) | Eng + Finance |
| Weeks 3–6 | Design the allowance + Pro tier. Contact current heavy seats before the change. Keep existing contracts until renewal. | PM + Sales |
| Ongoing | Alerts above. Monthly review of margin by segment. | PM |

## Decisions needed

1. Target gross margin for AI cost (proposed: ≥ 60% blended).
2. Whether to accept an increase in notes latency from about 1 to about 3–5 minutes in exchange for batch transcription savings.
3. Allowance size and Pro price, after confirming the real usage distribution (the 30/120 split here is an assumption).
