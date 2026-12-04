# Cost and reliability: meeting notes ($12/seat/month)

## Short answer

**It isn't profitable as priced. A typical seat makes money but not much. A top-10% seat loses a lot, and at the stated mix the book as a whole loses money.**

- A typical seat (30 meetings) costs **$9.81 a month** against $12, an **18% gross margin** before hosting, storage, payment fees and support. After those costs it is probably near zero. Typical SaaS margins are 75-80%.
- A top-10% seat (120 meetings) costs **$39.24 a month** against $12, a **-227% margin**. Each heavy seat loses about $27 a month.
- If the base is 90% typical and 10% heavy seats, the average cost per seat is 0.9 × $9.81 + 0.1 × $39.24 = **$12.75. That is more than the $12 price, so the book runs at about -6% gross margin.** Light and inactive seats will help, so this needs the real usage distribution. But you can't count on that.
- **Transcription is the biggest cost, at 73% ($0.24 of $0.327 per meeting).** Model work is only $0.087. Changing models alone won't fix this.

What to do, in order:
1. **Merge the summary and action-item calls into one call.** This saves $0.036 per meeting (-11%), but only if evals show quality holds.
2. **Cut transcription cost.** Get quotes from other ASR providers, look at self-hosting an open-source ASR model, or negotiate volume pricing. At $0.003/min the typical margin goes to 57%. At $0.002/min it goes to 67%.
3. **Stop processing meetings that nobody reads.** Make auto-join opt-in per calendar, skip meetings with no speech, and measure how many notes get opened.
4. **Price on minutes, not just seats.** Include 1,500 pooled minutes per seat each month (about 37 forty-minute meetings) and charge **$0.012/min** above that, or offer a higher tier. Cap any single recording at 4 hours.

Do 1-3 before relying on 4. Pooled allowances only make money once per-minute cost has come down (see the pricing section).

## Assumptions (stated, to be replaced with measured values)
- Token counts and prices are as given. Model list prices are $3/M input and $15/M output. Check current prices before deciding.
- There is no prompt caching today, retries are not counted, and both calls send the same ~12,000-token transcript plus a prompt.
- Success rate (the notes are used without regenerating) is **assumed at 95%** and has not been measured. A regeneration re-runs the model calls, not transcription. The script divides the whole meeting cost by the success rate, so its "per successful task" figure slightly overstates the cost.
- Transcript tokens and ASR minutes both scale with meeting length. Heavy users may also have longer meetings, which would make their cost worse than shown.
- Hosting, storage, bot infrastructure, payment processing and support are not included.
- "Top 10%" means 120 meetings for each of those seats. The rest of the distribution is unknown.

## Call map (one 40-minute meeting)

| Call | Model | Input tokens | Cached | Output tokens | Retries | User waits? | Cost |
|---|---|---|---|---|---|---|---|
| Transcription | ASR vendor | 40 min | n/a | n/a | not measured | No (runs during or after the meeting) | $0.2400 |
| Summary | M ($3/$15) | 12,000 | 0% | 800 | not measured | Somewhat: expects notes minutes after the meeting | $0.0480 |
| Action items | M ($3/$15) | 12,000 | 0% (same transcript as above) | 200 | not measured | Same | $0.0390 |
| **Total** | | | | | | | **$0.3270** |

The two model calls send the same 12,000 tokens twice. $0.036 of the $0.087 model cost is a duplicate transcript.

## Baseline unit economics (`cost_model.py`)

```
summary             0.04800    55% of model cost
action_items        0.03900    45%
Cost per action            $0.32700   (ASR $0.24 + model $0.087)
Cost per successful task   $0.34421   (assumed success rate 95%)
typical      30 meetings/month  cost $  9.81   margin  18.3%
top10pct    120 meetings/month  cost $ 39.24   margin -227.0%   <-- loses money
Break-even usage: 36 meetings per seat per month at $12
```

Per minute, a meeting costs $0.0082 (ASR $0.0060 + model $0.0022).

## Levers, in order tried

| Lever | Change | Cost per meeting | Typical margin | Top-10% margin | Effect on quality |
|---|---|---|---|---|---|
| Baseline | n/a | $0.327 | 18% | -227% | n/a |
| 1. Cut what doesn't earn its place | Merge summary and action items into one call with structured output (input 12,000, output 1,000) | $0.291 (-$0.036) | 27% | -191% | Must be shown on an eval set: action-item recall and owner accuracy against human-labelled meetings, summary faithfulness. Ship only if it is no worse. |
| 2. Prompt caching (if the calls stay separate) | Cache the transcript prefix and put instructions after it | About $0.065 model cost vs $0.087, so worse than merging (cache-write premium on the first call) | n/a | n/a | None |
| 3. Transcription price (biggest line) | Other vendor, volume deal or self-hosted ASR at $0.003/min | $0.171 | 57% | -71% | Must check word error rate and speaker labelling on your own audio. Bad transcripts mean bad notes. |
| 3b. Same, at $0.002/min | | $0.131 | 67% | -31% | Same |
| 4. Route by difficulty | Smaller model for the merged notes call, larger one only for long or multi-speaker meetings | Up to about -$0.03 more | n/a | n/a | Prove it with a model comparison on real transcripts. Do it last, because model cost is now the small part. |
| 5. Trim context | Drop filler and disfluencies and collapse repeated speaker turns before the model call | Some input saving; measure it | n/a | n/a | Check that action items are not lost |
| 6. Don't process unread meetings | Opt-in auto-join, skip silent or very short recordings, no notes for meetings with no transcript | Fewer meetings rather than lower cost per meeting; measure the open rate first | n/a | n/a | None, if users can still record on demand |
| Batch API | Only for re-processing and backfills. Users expect notes shortly after the meeting, so live notes don't qualify | n/a | n/a | n/a | n/a |

Batching, caching and model routing all act on the $0.087 model cost. The money is in the $0.24 transcription cost and in heavy-user volume.

## Pricing and limits

Cost scales with minutes recorded, so the limit should be in minutes too.

**Proposal:** $12/seat includes **1,500 minutes per seat per month, pooled across the workspace**. Overage is **$0.012/min** (about $0.48 per 40-minute meeting), or customers move to a "Pro" seat priced from measured heavy-user cost. There is a **hard cap of 4 hours per recording** to stop bots left running in always-on rooms.

| Case | Revenue | Cost now ($0.327/mtg) | Margin now | Cost after levers 1+3 ($0.171/mtg) | Margin after |
|---|---|---|---|---|---|
| Typical seat (1,200 min, within allowance) | $12.00 | $9.81 | 18% | $5.13 | 57% |
| Top-10% seat alone (4,800 min, 3,300 overage) | $51.60 | $39.24 | 24% | $20.52 | 60% |
| 10-seat workspace, 9 typical + 1 heavy, pooled (15,600 min, 600 overage) | $127.20 | $127.53 | 0% | $66.69 | 48% |

What this shows:
- **A per-seat overage alone gives about 24% margin on heavy seats at today's costs.** Pooling allowances, which is friendlier to buyers, brings a mixed workspace to break-even. **Pooling is only safe after transcription cost comes down.**
- Until then, either cap allowances per seat instead of pooling them, or set overage at $0.015/min or more.
- Grandfather existing customers or give notice. Tell them about the limit before the first overage bill.

Decision rule: no plan ships unless a seat at the 95th percentile of minutes has a positive gross margin after infrastructure costs.

## Latency budget
- **Target:** notes are visible **within 60 seconds of the meeting ending at p50 and within 3 minutes at p95**. Transcription status ("Transcribing…") shows immediately.
- **How to spend it:** stream transcription during the meeting, so only the final segment is processed after it ends. Run the single merged notes call right away and stream the summary into the page. Write action items after the summary in the same output, or show them as soon as their part of the JSON is valid.
- **Peaks:** meetings end on the hour and half hour, so load arrives in bursts. Queue notes jobs and do not let them exceed provider rate limits. Watch p95 at :00 and :30, not the daily average.
- **Measured:** not yet. Instrument time-to-transcript, time-to-first-summary-token and time-to-complete-notes at p50 and p95.

## Failure plan

| Failure | How we detect it | What the user sees | Recovery |
|---|---|---|---|
| Bot fails to join or record | Join webhook missing within 2 min of start | "We couldn't join this meeting. Upload a recording?" | Retry the join once. Offer upload. |
| ASR vendor outage or timeout | Error rate over 5% for 5 min, or job older than 10 min | "Transcribing is delayed. We'll email you when your notes are ready." | Keep the audio, queue it, retry with backoff, fail over to a backup ASR vendor |
| Poor audio or language mismatch | Low ASR confidence, high share of unknown words | Notes labelled "Low audio quality, check before sharing" | Produce the transcript anyway and skip action items if confidence is below the threshold |
| Very long recording (over 4 h) or bot left running | Duration counter | Recording stops at 4 h, with a notice | Hard cap. Process what was recorded. |
| Model timeout or rate limit | Request timer (60 s), 429s | "Writing notes…", then the transcript only | Queue. Up to 2 retries with backoff and jitter (the call is idempotent). Fall back to a second model or provider. |
| Malformed output (broken JSON) | Schema validation before saving | Nothing | One retry; then save the summary as plain text without structured action items |
| Hallucinated action item or wrong owner | Every action item must cite a transcript timestamp, the owner must be a detected speaker, and weekly evals sample real meetings | Each action item links to the moment it was said | Drop items with no valid citation. Track the owner-accuracy eval. |
| Refusal (sensitive content) | Refusal pattern or classifier on the output | "Notes couldn't be generated for this meeting. The transcript is available." | Show the transcript and log it for review |
| Cost runaway (one seat or workspace) | Daily minutes more than 3× that workspace's 30-day average, or over the plan allowance | Allowance banner at 80% and 100% | Alert. Enforce the allowance or overage. Apply the per-recording cap. |

## Dashboard and alerts
**Track:** cost per meeting and per minute (ASR and model shown separately); cost per seat at median, p90 and p95; gross margin by plan; minutes per seat distribution; open rate of notes; cache hit rate if caching is used; p50 and p95 time-to-notes; ASR, model error, retry and fallback rates; regeneration rate (stands in for success rate); and weekly eval scores (summary faithfulness, action-item recall, owner accuracy).

**Alerts:**
- Cost per seat at p95 up 30% week over week
- Any workspace whose minutes this month exceed the paid allowance with no overage billing configured
- ASR or model error rate over 5% for 5 minutes
- p95 time-to-notes over 3 minutes
- Regeneration rate up more than 50% (a quality regression)
- Any must-pass eval below threshold after a prompt, model or ASR change
- ASR vendor unit price changes on the invoice
