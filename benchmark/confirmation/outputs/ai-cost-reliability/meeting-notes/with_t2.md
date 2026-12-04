# Cost and reliability: meeting notes ($12/seat/month)

## Short answer
**For a typical seat this is profitable, but barely. On average it is not, and for heavy seats it loses a lot.**

- One 40-minute meeting costs **$0.327**: $0.24 for transcription (73%) plus $0.087 for the two model calls (27%).
- A typical seat with 30 meetings costs $9.81, an **18% gross margin before hosting, storage and payment fees**.
- The top 10% of seats, at 120 meetings, cost **$39.24, which is 3.3× what they pay** (−227%).
- If the other 90% of seats look like the typical seat, the average seat runs 39 meetings and costs **$12.75. That is more than the $12 price, so the seat base as a whole loses money today.**
- Break-even is 36 meetings per seat per month.

Model choice is not the main problem. **Transcription is.** On transcription alone, a heavy seat costs $28.80 a month. No change to the model calls can make that seat profitable at $12. The fix has three parts, in order:
1. Stop sending the transcript twice.
2. Cut the transcription cost per minute.
3. Price by transcribed hours with a pooled allowance, not as an unlimited flat seat.

## Assumptions (stated, to replace with measured data)
- The prices and token counts are the ones you gave. I treat them as measured averages; they should come from traces, not estimates. Model prices are $3/M input and $15/M output. Prices change, so check them with the provider.
- 12,000 input tokens per 40 minutes is about 300 tokens per minute. Cost scales with meeting length, so a seat's cost depends on its **hours**, not its meeting count.
- Usable-result rate is assumed at 90%. A failed result only reruns the model call (about $0.05), not transcription, so regenerations add under $0.01 per meeting. I left them out of the monthly figures.
- The "blended" seat (39 meetings) assumes the other 90% of seats look like the typical seat: 0.9 × 30 + 0.1 × 120.
- Margin here is **AI COGS only**. The real gross margin is lower once hosting, audio storage, support and payment processing are included.

## Call map (one 40-minute meeting)
| Call | Model | Input tokens | Cached | Output tokens | Retries | User waits? |
|---|---|---|---|---|---|---|
| Transcription | STT vendor, $0.006/min | 40 min of audio | n/a | ~12k tokens of transcript | unknown, measure | Partly. Can stream during the meeting |
| Summary | $3/$15 model | 12,000 | 0% | 800 | unknown | Yes, right after the meeting ends |
| Action items | $3/$15 model | 12,000 (same transcript) | 0% | 200 | unknown | Yes, right after the meeting ends |

The two model calls send the **same 12,000-token transcript twice**. That is 41% of the model spend buying nothing new.

## Baseline unit economics (`cost_model.py`)
```
summary         $0.04800   55% of model cost
action_items    $0.03900   45%
transcription   $0.24000   (other cost per action)

Cost per meeting               $0.32700
Cost per successful meeting    $0.36333   (90% assumed)

typical   30 meetings  cost $ 9.81   margin  18.3%
blended   39 meetings  cost $12.75   margin  -6.3%   <-- loses money
heavy    120 meetings  cost $39.24   margin -227.0%  <-- loses money
Break-even: 36 meetings per seat per month
```

## Levers, in order
| # | Lever | Change | Cost per meeting | Typical / blended / heavy margin at $12 | Effect on quality |
|---|---|---|---|---|---|
| 0 | Baseline | Two calls, $0.006/min | $0.327 | 18% / −6% / −227% | Today's quality |
| 1 | Cut what doesn't earn its place | Merge summary and action items into one call with structured output (`{summary, action_items[]}`), so the transcript is sent once. Input 24k → 12k, output 1,000 | $0.291 | 27% / 5% / −191% | Must be tested. Run the eval set on action-item recall and owner/date accuracy before and after. If merging hurts action items, keep two calls and **cache the transcript** for the second call. That saves about $0.023 per meeting instead of $0.036. |
| 1b | Skip empty meetings | No model calls when the transcript is under ~150 words (no-shows, bots left in empty rooms). Stop recording after N minutes of silence. | Saves the full cost on those meetings | Measure share of meetings | None |
| 2 | Caching | The system prompt is small relative to the 12k transcript, and transcripts never repeat across meetings. Caching only matters if lever 1 fails. | Small | n/a | None |
| 3 | Batch | Users expect notes within minutes, so the default path can't go to batch. Use batch for re-summaries, backfills, weekly digests and offline evals. | Off the per-meeting path | n/a | None |
| 4 | **Transcription cost (the big one)** | (a) Voice-activity detection to drop silence and hold music. Assume 10% fewer billed minutes; measure it. (b) Negotiate committed-volume STT pricing, or benchmark a cheaper or self-hosted STT on your own audio for word error rate and speaker labelling. The modelled target is $0.0036/min (−40%). | **$0.181** | 55% / 41% / −81% | Word error rate and diarization must hold. Speaker errors break action-item owners. Gate on WER and owner accuracy against a labelled set of your meetings. |
| 5 | Route by difficulty | Run the merged call on a smaller model (modelled at $1/$5 placeholder), only if it passes the summary and action-item evals. Keep the large model for long or multi-speaker meetings. | $0.147 | 63% / 52% / −47% | Unknown until `model-compare` runs on real transcripts |
| 6 | Trim context | Strip filler, timestamps on every line and repeated speaker labels from the transcript before the model call. Probably 10–20% fewer input tokens; measure it. | ~−$0.004 | Marginal | Check that action items keep their speaker attribution |

**What the levers can and can't do:**
- Levers 1 and 4 bring typical and blended seats to a reasonable but still not great margin.
- **No lever makes the heavy seat profitable at a flat $12.** Even fully optimised, 120 meetings cost $17.59 against $12 of revenue.
- So the heavy-seat problem must be solved by pricing.

## Pricing and limits
Price on **transcribed hours, pooled across the workspace**. Hours track cost, and they cover both long meetings and many meetings.

**Recommended:**
- **$12/seat includes 25 transcribed hours per seat per month, pooled across the workspace.** A typical seat uses 20 hours, so 25 leaves headroom. Most workspaces never hit the pool, because heavy seats are absorbed by lighter ones.
- **Overage at $0.75 per hour** above the pool, or a **Pro seat at $39 with 100 hours** for teams that would rather not see overage. Cost per hour after levers 1 and 4 is about $0.27, so overage earns about 64%.
- **Guardrails:**
  - Cap a single recording at 4 hours.
  - Auto-stop after 15 minutes of silence.
  - Limit the bot to one concurrent meeting per seat.
  - These stop bots left running in rooms and "record every meeting I'm invited to" setups.

Workspace example (9 typical seats + 1 heavy seat; pool 250 h, used 260 h):

| Scenario | Revenue | AI cost | Margin |
|---|---|---|---|
| Today, flat $12 | $120.00 | $127.53 | −6% |
| Levers 1+4, pooled 25 h + $0.75 overage | $127.50 | $70.45 | 45% |
| Levers 1+4+5, pooled 25 h + $0.75 overage | $127.50 | $57.19 | 55% |

**Decision rule:**
1. Set a target of AI COGS at or below 30% of seat revenue (about 70% gross margin on AI).
2. If levers 1 and 4 and either 5 or a better STT price can't reach that target for the blended seat within a quarter, raise the seat price to $15–16. Do this rather than cutting the included hours below the typical seat's usage.
3. For existing customers, grandfather the price for one renewal cycle and **turn on the hour metering now**, so you see each workspace's real usage before you enforce anything.

## Latency budget
"Done" means notes are visible after the meeting ends.

**Targets:**
- Transcript is ready within 15 s of meeting end, because it is streamed during the meeting.
- Summary starts appearing within 5 s of opening the notes.
- Full summary and action items within 30 s at p50 and 60 s at p95.
- Measure p50 and p95, not the average.

**How we spend the budget:**
- Stream transcription during the meeting, so no transcription wait at the end.
- Use one merged call and stream the summary text. Put action items first in the structured output, so the list renders within a few seconds.
- Meetings end in bursts at :00 and :30. Pre-warm capacity and queue at those times; don't drop requests.
- Long meetings over 90 minutes: summarise in chunks during the meeting, so the final call works on chunk summaries rather than the full transcript.
- Measured today: unknown. Instrument the time from meeting end to notes ready, at p50 and p95, by meeting length.

## Failure plan
| Failure | Detection | What the user sees | Recovery |
|---|---|---|---|
| STT vendor outage or timeout | Vendor error rate > 5% over 5 min; no transcript chunks for 60 s in a live meeting | "Recording saved. Notes will be ready shortly." | Always keep the audio. Queue it and re-transcribe on a backup STT or when the vendor recovers. Notify when ready. |
| Model timeout or rate limit (end-of-hour bursts) | Request timer > 45 s; 429 responses | Progress indicator, then "Notes are taking longer than usual, we'll email you" | Up to 3 retries with exponential backoff and jitter (the call is idempotent), then fall back to a second provider or model, then queue and notify |
| Provider outage | Error rate > 5% over 2 min | Transcript available now; summary pending | Fall back to a backup model. If none, show the transcript and backfill summaries later |
| Malformed structured output | Schema validation on `{summary, action_items[]}` | Nothing | One retry with the validation error included; otherwise show the summary and hide the action items, flagged "couldn't extract action items" |
| Made-up action items or wrong owners | Every action item must quote a transcript span and timestamp. Drop items whose quote isn't found in the transcript. Weekly eval on a labelled set. | Each item links to the moment in the recording | Drop ungrounded items. Track the drop rate. Edits and deletions by users count as an error signal. |
| Wrong speaker labels | Owner accuracy eval; user corrections | Owner shown as "Unassigned" when the speaker label is low-confidence | Don't assign an owner below a diarization confidence threshold |
| Very long meeting exceeds context or cost | Transcript tokens > threshold | Notes as normal, perhaps slightly later | Summarise in chunks, then merge. Hard cap at 4 h of recording. |
| Empty or no-speech meeting | Transcript < 150 words | "No conversation detected" | Skip the model calls |
| Refusal (sensitive content in the meeting) | Refusal pattern or empty output | "Summary unavailable for this meeting. The transcript is available." | No retry on the same model; offer the transcript |
| Cost runaway (bot left in rooms, automated recording of every invite) | Seat hours > 3× its 30-day daily average; workspace over its pool | Admin notice when 80% and 100% of the pool are used | Recording cap and silence auto-stop; overage or upgrade prompt to the admin |

## Dashboard and alerts
**Track:**
- Cost per meeting-hour, split into STT and model
- Cost per successful meeting
- Cost per seat (median, p90, top 5%) and hours per seat
- Share of workspaces over their pool
- Gross margin by plan
- Time from meeting end to notes ready (p50/p95)
- STT and model error, retry and fallback rates
- Schema failure rate, the dropped ungrounded action-item rate and user edits to action items
- Weekly eval scores: summary quality, action-item recall and precision, owner accuracy, WER on a labelled audio set

**Alerts:**
- Blended AI cost per seat up 20% week over week
- Any workspace's AI cost above its revenue for the month
- STT minutes per seat jumps (a sign of runaway recording)
- Model or STT error rate > 5%
- p95 notes-ready time > 60 s
- Action-item or owner-accuracy eval below its threshold after any prompt, model or STT change
