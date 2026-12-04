# Cost and reliability: AI meeting notes ($12/seat/month)

## Short answer
**It isn't profitable as priced.** A typical seat (30 meetings) leaves an 18% gross margin. A top-10% seat (120 meetings) costs $39.24 against $12 of revenue. If the other 90% of seats average 30 meetings, the average seat holds 39 meetings and **the product as a whole loses about 6% on cost of goods alone**. That is before hosting, storage, support or payment fees.

**Transcription is the main cost, not the LLM.** It is $0.24 of the $0.327 per meeting (73%). Cutting the model calls helps, but only cheaper transcription and a usage allowance fix the margin.

**What to do, in order:**
1. Merge the summary and action-item calls into one call. This saves $0.035 per meeting and loses no quality if evals confirm it.
2. Cut the transcription cost per minute: renegotiate or switch providers, strip silence, and don't transcribe meetings nobody asked notes for.
3. Change pricing to a pooled minute allowance per workspace, with overage or a higher tier for heavy teams.
4. Put the failure plan and alerts below in place.

## Assumptions (stated, not measured)
- The "typical" 30 meetings is the average of the other 90% of seats. The 39-meeting blended average follows from that.
- Token counts are from the brief (12,000 in; 800 and 200 out) and were not measured from traces. A 40-minute transcript is about 6,000 words, or about 8,000 tokens, so 12,000 includes roughly 4,000 tokens of prompt and instructions. Measure this. Longer and multi-speaker meetings will run higher.
- The success rate (share of notes used without a person redoing them) and the retry rate are unknown. The baseline uses 100% and 0%. A sensitivity run uses 92% success and 3% retries.
- Prices are the ones given. Cache-read price is assumed at 10% of input ($0.30/M) and cache-write premium at 25%. The $0.003/min transcription figure is a target to test in procurement, not a quoted price. Check all current prices with the providers.

## Call map (one 40-minute meeting)
| Call | Model | Input tokens | Cached | Output tokens | Retries | User waits? |
|---|---|---|---|---|---|---|
| Transcription | ASR vendor | 40 min audio | n/a | transcript (~8k tokens) | unknown | Partly. It can stream during the meeting. |
| Summary | LLM ($3/$15 per M) | 12,000 | 0% | 800 | unknown (0% in baseline) | Yes, after the meeting ends |
| Action items | LLM ($3/$15 per M) | 12,000 (same transcript) | 0% | 200 | unknown (0% in baseline) | Yes, after the meeting ends |

The two LLM calls send the same 12,000-token transcript twice. That duplication is the first thing to cut.

Success rate: unknown. Measure it as the share of notes not edited heavily or regenerated, plus thumbs-down or regenerate events.

## Baseline unit economics (from `cost_model.py`)
| Item | Per meeting |
|---|---|
| Transcription (40 min × $0.006) | $0.240 (73%) |
| Summary call (12,000 × $3/M + 800 × $15/M) | $0.048 |
| Action-item call (12,000 × $3/M + 200 × $15/M) | $0.039 |
| **Cost per meeting** | **$0.327** |

| Seat | Meetings/month | COGS | Revenue | Gross margin |
|---|---|---|---|---|
| Typical | 30 | $9.81 | $12 | 18.3% |
| Blended average (90% at 30, 10% at 120) | 39 | $12.75 | $12 | **−6.3%** |
| Heavy (top 10%) | 120 | $39.24 | $12 | **−227%** |

Break-even is 36 meetings per seat per month. The sensitivity run with 92% success and 3% retries gives $0.358 per successful meeting and moves typical margin to 17.6%. Quality failures matter less here than the transcription price and heavy users.

## Levers, in order
| Lever | Change | Effect on cost per meeting | Effect on quality |
|---|---|---|---|
| 1. Cut what doesn't earn its place | Merge summary and action items into one call with JSON output `{summary, action_items[]}` (12,000 in, ~1,000 out, 2% retry for schema failures) | $0.327 → **$0.292** (−$0.035; model cost −40%) | Has to be proven. Run the eval suite on action-item recall/precision and summary faithfulness, old vs. merged, on about 100 real transcripts. Ship only if action-item recall doesn't drop. |
| 2. Prompt caching (fallback if the merge hurts quality) | Keep two calls with the transcript first and instructions last; the second call reads the cached transcript | $0.327 → $0.305 (−$0.022 after the cache-write premium) | None. Same prompts. |
| 3. Batch | Not for the default path, because users expect notes within minutes. Use it for reprocessing, backfills and offline evals (about 50% off). | Small on the live path | n/a |
| 4. Route by difficulty | Try a smaller model for action items if the merge fails evals. The merged call stays on the current model. | Up to about −$0.03 on the action-item call | Needs `model-compare` plus evals |
| 5. Trim context / input | Transcription is billed per audio minute. Strip silence and hold music before transcription, skip meetings under 3 minutes or with no speech, and transcribe only meetings where notes are enabled. Also cut the ~4,000-token prompt overhead. | Each 10% of minutes removed saves $0.024 per meeting | Check that trimming doesn't cut speech: word-error rate on a sample |
| 6. Transcription price | Renegotiate on volume, compare vendors, or self-host an open ASR model on GPUs at our volume. Target ≤ $0.003/min. | $0.24 → $0.12 per meeting | Gate on word-error rate and speaker labels for our audio (accents, crosstalk, phone dial-in) |

**Merge plus $0.003/min transcription: $0.172 per meeting.**

| Seat | Meetings | COGS | Margin at $12 flat |
|---|---|---|---|
| Typical | 30 | $5.16 | 57% |
| Blended | 39 | $6.71 | 44% |
| Heavy | 120 | $20.64 | **−72%** |

Even after every cost lever, a heavy seat still loses money at a flat $12, and 44–57% is a weak SaaS gross margin. Product limits are needed as well.

## Pricing and limits (recommendation)
**Pool an allowance per workspace instead of limiting each seat.** Each paid seat adds 1,600 transcription minutes (about 40 meetings) to a shared workspace pool. Above the pool, choose one:
- Overage at about $0.0075/min (about $0.30 per 40-minute meeting), or
- Upsell to a "Pro" seat at around $20 with 4,000 minutes.

Cost per meeting is $0.172 after the levers.

| Workspace (10 seats) | Meetings used | Pool | Revenue | COGS | Margin |
|---|---|---|---|---|---|
| Mixed (9 typical + 1 heavy) | 390 | 400 | $120 | $67 | 44% |
| All heavy (e.g. a sales team) | 1,200 | 400 | $120 + 800 × $0.30 = $360 | $206 | 43% |
| All typical | 300 | 400 | $120 | $52 | 57% |

Pooling absorbs a heavy seat inside an ordinary team without charging anyone extra. Overage only applies to teams that are heavy across the board. **Do this only after the levers.** At today's $0.327 per meeting, a mixed team costs $127.50 against $120 of revenue even inside the pool.

Other limits:
- Hard cap of 4 hours of audio per meeting.
- Bots auto-join only meetings with the user as organizer or attendee who opted in. This prevents a calendar sync from recording every meeting.
- Duplicate detection: one transcription when several seats attend the same meeting. Large teams likely have many shared meetings, and this could be a big saving, so measure the duplicate share.

If pricing can't change, consider raising the price to about $15. At $0.172 per meeting, a typical seat then gives 66% margin and break-even rises to 87 meetings.

## Latency budget
Notes aren't on a live critical path, but users judge the product by how fast notes arrive.
- Targets: notes p50 under 60 s and p95 under 3 min after the meeting ends.
- Stream transcription during the meeting, so only the tail is left at the end.
- Merged LLM call: about 12k input and 1k output, roughly 15–25 s on most providers. Stream the summary into the page.
- Measure p50 and p95 from meeting end to notes visible, split into transcription tail, LLM and post-processing. Current values are unknown; instrument this first.

## Failure plan
| Failure | Detection | What the user sees | Recovery |
|---|---|---|---|
| Transcription vendor down or slow | Error rate > 5% over 5 min; job age > 10 min | "Your notes are processing, we'll email you when ready" | Keep the audio (it's the source of truth). Queue and retry with backoff. Fail over to a secondary ASR vendor. Notify on completion. |
| LLM timeout (> 60 s) | Request timer | Transcript available now, "Summary coming" | Retry once with backoff and jitter (idempotent, safe). Then fall back to the backup model or provider. Then queue. |
| Rate limit (429) | Provider response codes | Same as above | Queue with a concurrency limit. Spread post-meeting spikes (top-of-hour meeting ends). Batch reprocessing at low priority. |
| Malformed JSON (merged call) | Schema validation | Nothing | One retry with a repair prompt. Then run the separate action-item call. Retries are capped at 2. |
| Refusal or empty output (sensitive topics) | Empty or refusal-pattern detector | "We couldn't summarise this meeting", with the transcript shown | Log it and don't retry in a loop. Review a sample. |
| Ungrounded summary or invented action items | Sampled LLM-judge faithfulness check against the transcript (judge validated on human labels); user edit and regenerate rate | Users see bad notes until caught | Eval gate on prompt and model changes. Per-item "quote from transcript" link so users can verify. |
| Poor audio (low ASR confidence) | ASR confidence < threshold | "Audio quality was low; notes may be incomplete" | Don't present confident action items. Mark them for review. |
| Very long meeting (context overflow) | Token count before the call | Nothing | Chunk and summarise, then merge (map-reduce). Cap at 4 hours of audio. |
| Cost runaway (bot joins everything, re-runs) | Workspace minutes > 3× its 30-day daily average; regenerations per meeting > 3 | Nothing; heavy-usage notice at 80% of the pool | Alert. Cap regenerations at 3 per meeting. Pool limits enforce the rest. |

## Dashboard and alerts
Track per feature:
- Cost per meeting and cost per successful meeting (notes not regenerated or heavily edited)
- Transcription $/min
- Cost per seat and per workspace (median and top 5%)
- Pool use distribution
- Minutes per meeting
- Duplicate-meeting rate
- Cache hit rate, if using two cached calls
- Meeting end → notes-visible p50 and p95
- ASR and LLM error, retry and fallback rates
- Schema failure rate
- Weekly eval scores: action-item recall and precision, summary faithfulness

**Alerts:**
- Cost per workspace up 50% week over week
- Blended COGS per seat above $6 (half of price)
- Transcription $/min above contract rate
- Error rate above 5% for 5 min
- Queue age above 10 min
- Notes p95 above 5 min
- Cache hit rate below 70% of baseline (if caching)
- Any must-pass eval below threshold after a prompt or model change

## Next steps
1. Instrument real tokens, minutes, retries and edit/regenerate rates from traces for 2 weeks. Replace the assumptions above.
2. Eval the merged call against the two-call baseline and ship it if quality holds.
3. Run ASR procurement and benchmarks, plus silence-trimming and duplicate-meeting analysis.
4. Launch pooled allowances for new workspaces. Migrate existing ones with notice, and check heavy-workspace churn risk with sales.
