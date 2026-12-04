# Meeting-Notes SaaS: Unit Economics and What to Do

## Bottom line

- **A typical seat makes money, but not much.** At 30 meetings a month, variable cost is **$9.81 against $12 of revenue**. That leaves an **18% gross margin before** payment fees, hosting, storage and support. After those costs, the margin is probably in the low teens or lower.
- **A heavy seat loses money.** At 120 meetings a month, variable cost is **$39.24**, so each one **loses about $27 a month**.
- **The total depends on how heavy the heavy users are.** If the top 10% really average 120 meetings and everyone else averages 30, the average seat costs **$12.75. That is more than the $12 price, so the business loses money overall.**
- **Transcription is 73% of the cost per meeting.** The two model calls make up the other 27%, and they send the same 12,000-token transcript twice.
- **What to do:** (1) make sure we don't process a meeting more than once when several seats attend it; (2) merge the two model calls into one; (3) cut the transcription cost per minute; (4) test a smaller model against an eval set; (5) add included hours to each plan and a heavy-user tier. Levers 2–4 bring a typical seat to roughly **57–64% gross margin**, and higher once deduplication and real vendor quotes are in. Heavy seats still lose money unless pricing changes, so lever 5 is required.

## Assumptions

| # | Assumption | Why it matters |
|---|---|---|
| A1 | Costs are charged **per processed meeting**. If 3 seats from one company attend the same call, I assume we process it 3 times today unless we deduplicate. Verify this. | If it's true, deduplicating could be the single biggest saving. |
| A2 | "Typical seat" means the median or the middle of the bulk. For the blended figure I model the bottom 90% at 30 meetings and the top 10% at 120. | This sets whether the business as a whole is profitable. |
| A3 | Payment processing is about 3% of revenue ($0.36/seat). Hosting, storage and support add about $0.50/seat/month. **Both are placeholders.** Replace them with actuals. | Puts gross margin on a full-cost basis. |
| A4 | Retries, failed jobs and user-triggered regenerations add about 5% to model and transcription spend. This is unknown, so measure it. | Cost per *delivered* note is higher than cost per *attempted* note. |
| A5 | Prompt caching (where offered) charges about 1.25× the input price to write the cache and about 0.1× to read it. This matches common provider pricing; check it against our provider. | Needed to compare caching with merging the calls. |

## 1. Cost per meeting today

| Component | Calculation | Cost | Share |
|---|---|---|---|
| Transcription | 40 min × $0.006 | $0.2400 | 73.4% |
| Summary call: input | 12,000 × $3/M | $0.0360 | 11.0% |
| Summary call: output | 800 × $15/M | $0.0120 | 3.7% |
| Action-item call: input | 12,000 × $3/M | $0.0360 | 11.0% |
| Action-item call: output | 200 × $15/M | $0.0030 | 0.9% |
| **Total** | | **$0.3270** | 100% |

Model cost is $0.087 per meeting. Of that, **$0.072 (83%) is input**, and half of the input is the same transcript sent a second time.

With A4's 5% for retries and regenerations, the cost per delivered note is about **$0.343**.

## 2. Cost and margin per seat today

| Seat type | Meetings/mo | Variable AI cost | Other COGS (A3) | Total COGS | Revenue | Gross profit | Gross margin |
|---|---|---|---|---|---|---|---|
| Typical | 30 | $9.81 | $0.86 | $10.67 | $12.00 | **$1.33** | **11%** |
| Heavy (top 10%) | 120 | $39.24 | $0.86 | $40.10 | $12.00 | **−$28.10** | **−234%** |
| Blended (90/10) | 39 avg | $12.75 | $0.86 | $13.61 | $12.00 | **−$1.61** | **−13%** |

Break-even at today's cost per meeting is **about 34 meetings per seat per month** ($11.14 ÷ $0.327, after A3). The typical seat sits just under that line. Any growth in usage, such as people recording more meetings once they trust the product, pushes typical seats into loss.

**Is it profitable? No.** It loses money overall if the heavy tail is as described, and it is only barely profitable for typical seats even with no heavy tail. Most SaaS businesses aim for 70–80% gross margin, and AI products usually need at least 60% to fund sales and R&D. We are well below both.

## 3. Levers, ranked by impact and effort

### Lever 1: Process each meeting once (check this week)
If several seats from one company attend the same meeting, transcribe and summarize it once and share the result with each attendee who is entitled to it. Also stop the recorder from joining meetings nobody asked it to record, and skip meetings with no speech or under 2 minutes.
- **Saving:** depends on how many attendees per processed meeting are seats today. If the average is 1.5 seats per meeting, cost per seat falls by a third. **This is the first number to pull from the data.**
- **Effort:** low to medium. It needs a meeting identity key (calendar event ID plus organizer) and rules about who may see the notes.

### Lever 2: Merge the two model calls into one
Send one call that returns structured output with both the summary and the action items.
- New model cost: 12,000 × $3/M + 1,000 × $15/M = **$0.051** (down from $0.087), saving **$0.036/meeting** (11% of total cost).
- Caching instead: $0.045 to write + $0.0036 to read + $0.015 output = $0.064. **Merging is cheaper and simpler.** Use caching only if the eval shows that the separate action-item prompt finds more action items.
- Also remove timestamps and filler words from the transcript before the model call. A 40-minute meeting is about 6,000 words, or roughly 8,000 tokens. Getting from 12,000 to about 9,000 input tokens saves another ~$0.009.
- **Guardrail:** action-item recall must not drop. Gate the change on the eval in Lever 4.

### Lever 3: Cut the transcription cost per minute (largest dollar lever)
Transcription is $0.24 of the $0.327 per meeting.
- **Renegotiate or switch vendors.** Volume pricing from transcription vendors is often well below $0.006/min. **This is an assumption; get real quotes.** Test on 100 of our own recordings for word error rate, speaker labeling and accents before switching.
- **Self-host an open-source model** (for example Whisper-class on rented GPUs). Rough estimate: one GPU at about $1/hour that transcribes 30–60× faster than real time costs about **$0.0003–0.0006/min** before engineering and on-call time. That only pays off at large volume. Revisit when monthly transcription spend clearly exceeds the cost of an engineer.
- **Trim silence** with voice activity detection before sending audio. Meetings include waiting rooms, silences and "you're on mute." Assume a 10–20% reduction and measure it.
- Planning figure: $0.003/min effective after negotiation, plus 15% silence trimmed, gives **$0.102 per meeting** (down from $0.24).

### Lever 4: Use a smaller model, but only if the eval passes
- Build an eval set of about 200 real meetings (with consent, de-identified) with labeled action items and reference summaries. Track four things: action-item recall, action-item precision, faithfulness (no invented decisions or owners) and a human preference rate for the summary.
- Example cheaper tier at $1/M input and $5/M output: 9,000 × $1/M + 1,000 × $5/M = **$0.014** for the merged call (down from $0.051).
- Ship it only if action-item recall is within 2 points of the current model and faithfulness errors don't increase. A missed action item breaks users' trust much faster than a slightly weaker summary.

### Lever 5: Change pricing and packaging (required for heavy users)
Even after levers 2–4, a 120-meeting seat costs about $14–18 a month. Cost-cutting alone cannot make a flat $12 price cover that seat.
- **Include hours in every plan:** for example, **30 recorded hours per seat per month** (about 45 forty-minute meetings), pooled across the team. Pooling means light users cover heavy users inside the same customer, so the cap rarely bites.
- **Add a Pro/Power tier at about $30–35/seat** with a much higher included amount, aimed at sales, recruiting and customer success roles that live in meetings.
- **Charge overage by the hour** (for example $0.50/hour) or prompt an upgrade. Don't slow down processing without saying so, because that destroys trust.
- Make the price change at renewal for existing customers. Give the top-10% accounts advance notice and an annual-plan discount.

## 4. Projected economics after the levers

Per meeting:

| Scenario | Transcription | Model | Total/meeting |
|---|---|---|---|
| Today | $0.240 | $0.087 | **$0.327** |
| Levers 2 + 3 (merge, trim transcript, cheaper STT, voice activity detection) | $0.102 | $0.042 | **$0.144** |
| Levers 2 + 3 + 4 (smaller model passes eval) | $0.102 | $0.014 | **$0.116** |

Per seat (including the $0.86 other-COGS placeholder; Lever 1 deduplication **not** included, so this is conservative):

| Seat | Plan | Meetings | COGS | Revenue | Gross margin |
|---|---|---|---|---|---|
| Typical | $12 | 30 | $4.34 to $5.18 | $12 | **57–64%** |
| Heavy, stays on $12 | $12 | 120 | $14.78 to $18.14 | $12 | **−23% to −51%** |
| Heavy, moved to Pro | $32 | 120 | $15.38 to $18.74 (payment fee scales with price) | $32 | **41–52%** |
| Blended, heavy on Pro | 90% $12, 10% $32 | 39 avg | $5.44 to $6.54 | $14.00 | **53–61%** |

This reaches an acceptable margin for typical seats and a positive blended margin, though still below the 70% SaaS norm. Lever 1 and real vendor quotes are what push it to 65% or higher.

## 5. Reliability and cost controls in production

The pipeline runs in the background after the meeting, so latency is a freshness goal rather than an interactive one.

**Latency target:** notes delivered within **5 minutes of meeting end at p95** for a 40-minute meeting.

| Step | p95 budget |
|---|---|
| Audio upload and finalize | 60 s |
| Transcription (batch) | 150 s |
| Merged model call | 30 s |
| Retries and delivery (email, Slack, app) | 60 s |

**Failure plan**

| Failure | Response |
|---|---|
| Transcription vendor error or timeout | Retry twice with jittered backoff, then send to a second vendor. Keep the audio so the job can be rerun. |
| Model call fails or returns invalid structured output | Retry once with a schema-repair prompt. If it fails again, deliver the transcript with "Summary is being generated" and queue a retry. Never send an empty or invented summary. |
| Very long meeting (over 2 hours, or input over the model's context limit) | Summarize in chunks and then combine the chunk summaries. Cost grows linearly with length, so long meetings count against included hours. |
| Model provider outage | Queue jobs with a dead-letter queue and an SLA timer. Send a status banner and a catch-up summary when the provider recovers. |
| Regenerate abuse | Limit to 3 regenerations per meeting and record them as cost. |

**Metrics to add now:** cost per delivered note, cost per seat per month, cost per account per month, gross margin by plan, meetings per seat (p50, p90 and p99), attendee-seats per processed meeting, retry rate and regeneration rate.

**Alerts**

| Alert | Threshold |
|---|---|
| Cost per delivered note | More than 1.3× the 7-day median for 1 hour |
| Account monthly AI cost | More than 1.5× its revenue (sent to a CS/finance review queue, not to on-call) |
| Model input tokens per meeting, p95 | More than 1.5× baseline (catches prompt or transcript bloat) |
| Transcription or model error rate | More than 2% for 15 minutes |
| Notes freshness, p95 | More than 10 minutes for 15 minutes |
| Action-item eval score on the weekly sample | Drops more than 3 points |

## 6. Sequence

1. **Week 1:** instrument cost per meeting and per seat, measure the real usage distribution and the number of seats per meeting, and switch on deduplication if it's missing. Request quotes from 2–3 transcription vendors.
2. **Weeks 2–3:** build the 200-meeting eval set. Ship the merged call and transcript trimming behind the eval gate. Turn on voice activity detection to trim silence.
3. **Weeks 3–6:** run the vendor test and switch transcription. Test the smaller model.
4. **Weeks 4–8:** launch included hours and the Pro tier for new customers, and apply them to existing customers at renewal. Contact the top-10% accounts directly.
5. **Ongoing:** review gross margin by plan monthly. Revisit self-hosted transcription when transcription spend justifies the engineering cost.
