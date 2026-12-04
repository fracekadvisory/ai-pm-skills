# Cost and reliability: AI meeting notes ($12/seat/month)

## Short answer

The typical seat makes money, but not much. The top 10% of seats lose a lot.

- **Cost per meeting: $0.327.** Transcription is $0.240 of that (73%). The two model calls together are $0.087.
- **Typical seat (30 meetings): costs $9.81 against $12 of revenue.** Gross margin is **18%**, before hosting, storage, support and payment fees. A SaaS product normally aims for 70–80%.
- **Heavy seat (120 meetings): costs $39.24 against $12.** That is a margin of **−227%**, or a loss of about $27 per heavy seat per month.
- **Break-even is about 36 meetings a month (24 hours).** Seats above that lose money.

**The problem is transcription, not the LLM.** Switching to a cheaper model leaves 73% of the cost untouched. Here is what to do, in order:
1. **Combine the summary and action-item calls into one call that reads the transcript once, and cache the fixed instructions.** This saves $0.044 per meeting. It is a small change.
2. **Get transcription to about $0.003/min.** Options are a volume contract, another vendor, a self-hosted model, or cutting silence before billing. This one change takes the typical margin from 29% to 59%.
3. **Price by meeting hours, not just seats.** Include 25 transcribed hours per seat, pooled across the workspace, and charge $1 per hour above that (or offer a higher tier). After this, every usage level is profitable.

## Assumptions (replace with numbers from traces)

| Assumption | Value used | Why it matters |
|---|---|---|
| Token counts | 12,000 in per call, as given | A 40-minute meeting is about 6,000 words, or about 8,000 tokens of transcript. That leaves roughly 4,000 tokens of instructions, examples and metadata. Measure this from traces. |
| Cost scales with **minutes**, not meetings | Linear | Both transcription and transcript tokens grow with meeting length. A seat with 30 two-hour meetings costs 3× a seat with 30 forty-minute ones. |
| Success rate | 95% | This is the share of notes accepted without regeneration or heavy edits. Take the real number from regenerate clicks and edit distance. |
| Retries | ~0 in the base case | Notes are generated after the meeting. Retries are rare and cheap compared with transcription. |
| Model price | $3/M in, $15/M out; cached reads $0.30/M | These are list-style placeholders. Check current prices and caching terms with the provider. |
| Heavy seats | 120 meetings × 40 min = 80 hours/month | Heavy users often have longer meetings too, so the real figure may be worse. |
| Other costs | Excluded | Audio storage, hosting, and payment fees (usually about 3% of revenue) lower every margin below. |

## Call map (one 40-minute meeting)

| Call | Model | Input tokens | Cached | Output tokens | Retries | User waits? |
|---|---|---|---|---|---|---|
| Transcription | STT vendor, $0.006/min | 40 min audio | n/a | ~8,000 tokens of transcript | rare | Not live. The user waits for notes after the meeting ends. |
| Summary | LLM ($3/$15) | 12,000 | none today | 800 | ~0 | Yes, after the meeting |
| Action items | LLM ($3/$15) | 12,000 (the **same transcript again**) | none today | 200 | ~0 | Yes, after the meeting |

**Waste in the current design:** the action-item call sends the same 12,000 tokens a second time. That costs $0.036 per meeting for input the model has already read.

## Baseline unit economics (`cost_model.py`)

```
call               $/action  share
summary             0.04800    55%   (of model cost)
action_items        0.03900    45%
transcription       0.24000          (other cost per action)

Cost per action            $0.32700
Cost per successful task   $0.34421   (success rate 95%)
typical      30 meetings/month  cost $  9.81   margin  18.3%
heavy       120 meetings/month  cost $ 39.24   margin -227.0%   <-- loses money
Break-even usage: 36 meetings per month at $12/month
```

This works out to $0.49 per meeting-hour and $0.0082 per meeting-minute. Of each meeting's $0.327, $0.24 is transcription, $0.072 is LLM input, and $0.015 is LLM output.

## Levers, in order

| # | Lever | Change | Cost per meeting | Typical / heavy margin at $12 flat | Effect on quality |
|---|---|---|---|---|---|
| 0 | Baseline | n/a | $0.327 | 18% / −227% | n/a |
| 1 | Cut what does not earn its place | Combine summary and action items into **one call** with structured output: `{summary, decisions, action_items[{owner, task, due}]}`. Input 12,000, output about 1,000. | $0.291 | n/a | Probably the same or better, because one pass over the transcript keeps the summary and actions consistent. **Test this on the eval set**: action-item recall/precision and owner accuracy must not drop. |
| 2 | Prompt caching | Put the fixed instructions, examples and schema first (about 25% of input) and the transcript last, then cache the prefix. | $0.283 (−$0.008) | 29% / −183% | No change. Also cuts time to first token. |
| 3 | Transcription cost | Move from $0.006/min to about $0.003/min through a volume contract, a vendor bake-off, a self-hosted open STT model, or **removing silence and dead air before billing** (measure how much there is). | $0.163 | **59% / −63%** | Accuracy needs testing: word error rate on your own audio, speaker attribution, and names and jargon. Summary quality depends on transcript quality, so run the notes evals too. |
| 4 | Route by difficulty | Try the combined call on a smaller model (about $1/$5). It would cost about $0.014 instead of $0.043. | about −$0.029 more | about 66% typical | Run this only if the smaller model passes the eval set (`model-compare` plus `eval-suite`). Action-item extraction usually holds up on small models, but long, multi-topic summaries may not. Do levers 1–3 first because they carry no quality risk. |
| 5 | Batch | Use the batch API (about 50% off) for backfills, re-summarising old meetings, and offline evals. | Small per meeting | n/a | Not suitable for the default path. Users expect notes within minutes, and batch results can take hours. |
| 6 | Trim context | For meetings over 90 minutes, compact the transcript (remove filler and crosstalk, merge speaker turns) before the LLM call. | Small at 40 minutes, larger for long meetings | n/a | Check grounding on the long-meeting slice of the eval set. |

Even with every lever applied, a heavy seat paying a flat $12 still loses money. That is why a product limit is required.

## Pricing and limits

**Recommendation: $12/seat/month includes 25 transcribed meeting-hours per seat, pooled across the workspace. Above that, charge $1.00 per hour.** Alternatively, offer a "Pro" seat, for example $45 with 80 hours included. At today's transcription price that tier earns only about 25% margin; it reaches about 57% once lever 3 lands. Meter in **hours**, because hours are what drive cost.

| Usage | Revenue | Cost after levers 1–2 ($0.006/min STT) | Margin | Cost after levers 1–3 ($0.003/min STT) | Margin |
|---|---|---|---|---|---|
| Typical: 30 meetings, 20 hours | $12.00 | $8.49 | 29% | $4.89 | 59% |
| Heavy: 120 meetings, 80 hours (55 hours of overage) | $67.00 | $33.95 | 49% | $19.55 | 71% |
| Team of 10, flat pricing, one heavy seat (for comparison) | $120.00 | $110.33 | 8% | $63.53 | 47% |

- **Pooling** across a workspace means most teams never see an overage. The light users' unused hours cover the occasional heavy seat, and only truly heavy workspaces pay more.
- **Overage price:** $1/hour sits well above the cost of about $0.25–0.42 per hour. It is also easy to explain, at roughly $0.67 per 40-minute meeting.
- **Guardrails, separate from billing:** set a hard per-seat ceiling of about 200 hours per month (bots joining every calendar event, 24/7 recordings) and send an alert above that. Don't auto-join meetings with no speech for 5 minutes, and stop recording after 10 minutes of silence.
- **Without the transcription saving (lever 3), the typical margin stays near 29%.** That is too thin to absorb hosting and support costs. In that case, raise the base price or lower the included hours to about 15.
- Check margins again whenever STT or model prices change. Both have been falling, and the included hours can grow as they do.

## Latency budget

The user waits only after the meeting ends, so the target is how fast the notes arrive, not real-time streaming.

| Step | Budget (p95) |
|---|---|
| Transcription finalised after meeting end (streaming STT during the meeting, or chunked upload) | ≤ 30 s |
| Combined notes call, with the summary streamed into the notes view | First text visible ≤ 3 s after transcript is ready; complete ≤ 20 s |
| **End to end: meeting end → full notes** | **p50 ≤ 30 s, p95 ≤ 60 s** |

- Transcribe in chunks **during** the meeting so that only the last chunk is left when the meeting ends. This removes the 40-minute audio job from the user's wait.
- One combined call removes a second sequential LLM round trip. The cached prefix lowers time to first token.
- Measure p50 and p95 split by meeting length. The 2-hour meetings make up the p95.

## Failure plan

| Failure | Detection | What the user sees | Recovery |
|---|---|---|---|
| STT vendor outage or timeout | Error rate > 5% over 5 min; job age > 5 min | "Notes are processing. We'll email you when they're ready." | Keep the audio and queue the job. Switch to the backup STT vendor and retry with backoff and jitter. Transcription is idempotent per audio chunk. |
| LLM timeout or rate limit | Request timer > 60 s; 429 errors | Transcript shown right away, with "Summary in progress" | Retry up to 2 times with exponential backoff and jitter, then fall back to the backup model or provider. After that, queue and notify. |
| Malformed output (bad JSON, missing fields) | Schema validation before saving | Nothing; it is retried silently | One repair retry. If that fails, show the summary text and hide the action-item section, marked "couldn't extract action items". |
| Ungrounded output (invented action item, wrong owner) | Sampled grounding check (does each action item quote a transcript span?), "this is wrong" clicks, edit rate | Each action item links to its transcript timestamp | Require a source span per action item and drop items that have none. Track this in evals. |
| Poor audio or wrong language | STT confidence below threshold; language detected ≠ expected | "Audio quality was low; notes may be incomplete." | Use a multilingual STT model. Lower the summary's confidence and don't produce owners or due dates. |
| Very long meeting (> 3 h) | Duration or token count before the call | Notes as normal, possibly a bit later | Summarise in chunks, then combine (map-reduce). Cap at N chunks. |
| Refusal (sensitive content) | Refusal pattern or empty output | "Summary unavailable for this meeting"; transcript still shown | Don't retry the same prompt more than once. Log it for review. |
| Cost runaway (bot joins everything, silent 8-hour recordings, retry loop) | Seat hours > 3× its 30-day average; workspace spend > plan + overage forecast; retries per meeting > 3 | Admin email at 80% and 100% of included hours | Hard cap at 3 LLM calls per meeting. Stop recording on silence. Pause auto-join above the seat ceiling until an admin confirms. |

## Dashboard and alerts

**Track per workspace and per seat:** cost per successful meeting; cost per meeting-hour; cost per seat (median and top 5% and 10%); minutes transcribed per seat; included-hours usage and overage revenue; gross margin by plan; cache hit rate; STT and LLM p50/p95 latency and meeting-end-to-notes latency; STT and LLM error, retry and fallback rates; schema failure rate; regeneration rate and edit rate (as a proxy for success rate); weekly evals for action-item precision/recall, owner accuracy and summary grounding.

**Alerts:**
- Cost per seat at the top 5% up more than 50% week over week, or any seat above 200 hours per month
- Gross margin on any plan below 50% for the trailing 30 days
- STT or LLM error rate above 5% for 5 minutes; notes p95 latency above 2 minutes
- Cache hit rate below 70% of baseline (a prompt change has broken the prefix)
- Any regression on the action-item eval, or a regeneration rate up more than 30%

## Decisions

1. Ship the combined call and prompt caching this sprint, gated on the eval set.
2. Run an STT bake-off and price negotiation, aiming for ≤ $0.003/min, and measure how much billed audio is silence.
3. Change pricing to 25 pooled hours per seat plus $1 per hour of overage (or a Pro tier), with a hard seat ceiling and silence auto-stop. Notify existing customers before overage billing starts.
4. Measure real tokens, minutes per seat, and success rate from traces, then rerun `cost_model.py` before pricing goes live.
