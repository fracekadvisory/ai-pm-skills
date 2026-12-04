# Meeting-Notes AI: Unit Economics, Recommendation and Production Plan

## Bottom line

**No. At $12/seat the product is barely above break-even on a typical seat, loses money on heavy seats, and is probably negative across the whole customer base.**

- A typical seat (30 meetings) costs **$9.81/month** in AI and transcription costs. That is **82% of revenue**, before hosting, storage, payment fees and support.
- A top-10% seat (120 meetings) costs **$39.24/month**, a **loss of $27.24 per seat**.
- Transcription is **73% of the cost**. Model calls are 27%. Changing the prompts alone will not fix this.

**What to do, in order:**
1. Merge the summary and action-item calls into one call (saves 11% of cost per meeting; can ship within weeks if it passes the eval below).
2. Cut transcription cost per minute: remove silence before billing, then put a cheaper vendor or self-hosted speech-to-text up against the current one, judged on accuracy.
3. Change packaging: include a set number of minutes per seat, and move heavy users to a higher tier or overage pricing. Without this, heavy seats stay unprofitable whatever the cost work achieves.
4. Track cost per meeting and per seat from now on, and set the alerts listed below.

---

## 1. Assumptions

| # | Assumption | Why it matters |
|---|---|---|
| A1 | Transcription is billed per audio minute for the full 40 minutes, silence included | Silence trimming is only a lever if this is true |
| A2 | The 12,000 input tokens per call are mostly the same transcript sent twice | Merging or caching the calls depends on this |
| A3 | Heavy seats have the same 40-minute average meeting length | If their meetings are longer, they cost more than shown |
| A4 | Seat mix: 90% of seats average 30 meetings, 10% average 120 | Only used for the blended figure. The real distribution is not known and should be pulled from usage data |
| A5 | Notes are expected within a few minutes after the meeting ends, not in real time | Rules out 24-hour batch discounts for the default path |
| A6 | Other costs per seat (hosting, storage, payment processing at about 3%, support) are not given | The margins below are AI-cost-only, so true margins are lower |

## 2. Cost per meeting (current)

| Component | Calculation | Cost | Share |
|---|---|---|---|
| Transcription | 40 min x $0.006 | $0.2400 | 73.4% |
| Summary call, input | 12,000 x $3/M | $0.0360 | |
| Summary call, output | 800 x $15/M | $0.0120 | |
| **Summary call total** | | **$0.0480** | 14.7% |
| Action-item call, input | 12,000 x $3/M | $0.0360 | |
| Action-item call, output | 200 x $15/M | $0.0030 | |
| **Action-item call total** | | **$0.0390** | 11.9% |
| **Total per meeting** | | **$0.327** | 100% |

Input tokens make up $0.072 of the $0.087 model spend (83%). The same transcript is paid for twice.

**Cost per successful meeting.** Failed jobs that have to be re-run (transcription timeouts, model errors) add cost with no extra output. At an assumed 2-3% stage-retry rate, this adds about 1-2%, so it does not change the conclusion. Measure it, though: if a failed transcription is re-run from the start, each retry costs the full $0.24.

## 3. Cost and margin per seat

| Seat type | Meetings/mo | AI cost/mo | Revenue | Gross profit (AI only) | Margin |
|---|---|---|---|---|---|
| Typical | 30 | $9.81 | $12.00 | $2.19 | 18% |
| Top 10% | 120 | $39.24 | $12.00 | -$27.24 | -227% |
| Blended (A4) | 39 avg | $12.75 | $12.00 | -$0.75 | -6% |

**Break-even points at current cost:**
- Zero AI margin: **36.7 meetings/seat/month** (about 24 hours of meetings).
- 75% gross margin (a common SaaS target): AI cost must stay under $3.00, which allows **about 9 meetings/seat/month**. The product is far from SaaS-like margins at current costs.

Plan from **minutes**, not meetings. Cost rises in direct proportion to audio minutes and transcript length, so a customer with 2-hour meetings costs three times as much per meeting.

## 4. What each call buys

| Call | What the customer gets | Cost/meeting | Question to answer |
|---|---|---|---|
| Transcription | Searchable transcript; the input for everything else | $0.240 | Does a cheaper engine keep word error rate and speaker labels good enough that summary and action-item quality holds? |
| Summary | The main reason people open the notes | $0.048 | Already cheap per meeting. Keep it, but stop paying twice for the input |
| Action items | Highest-value output for follow-through; errors here (a missed owner or due date) do the most damage to trust | $0.039 | Can it be produced in the same call as the summary with no loss in recall? |

Do not cut quality on action items to save $0.039. It is the smallest cost line and arguably the most valuable output.

## 5. Levers, with modelled impact

| Lever | Change | New cost/meeting | Typical seat (30) | Heavy seat (120) | Confidence |
|---|---|---|---|---|---|
| Current | — | $0.327 | $9.81 (18% margin) | $39.24 | Computed |
| **L1. Merge into one call** (12k in, ~1,000 out as JSON with `summary` + `action_items`) | Removes 12k duplicate input tokens | $0.291 | $8.73 (27%) | $34.92 | Computed; quality must be checked with an eval |
| L1 alt: prompt caching of the shared transcript prefix | Keep two calls and cache the transcript | ~$0.30 (depends on provider cache pricing) | — | — | Less saving than merging; use only if merging hurts quality |
| **L2. Trim silence and dead air before transcription** (voice activity detection) | Assume 15% fewer billed minutes | $0.255 with L1 | $7.65 (36%) | $30.60 | Assumed 15%; measure it on real audio |
| **L3. Cheaper transcription**, assumed $0.003/min (another vendor or a negotiated volume rate) | Halves the biggest line | $0.171 with L1 | $5.13 (57%) | $20.52 | Price is an assumption; get quotes |
| **L4. Self-hosted open-source speech-to-text**, assumed ~$0.001/min all-in (GPU + ops, at good utilization) | Cuts transcription by about 6x | $0.091 with L1 | $2.73 (77%) | $10.92 (9%) | Assumed; depends on volume and having an engineer to run it |
| L5. Smaller or cheaper model for the merged call | Model is only 27% of cost now, and less after L1 | Saves at most ~$0.03-0.04 | Marginal | Marginal | Do only after L1-L4, and only if evals pass |

Ranking: **L1 now** (cheap and fast), **L2 + L3 next** (the biggest win with little build work), **L4** once volume justifies running GPUs. L5 is not worth the quality risk at this stage.

Batch APIs with ~50% discounts usually come with completion windows of up to 24 hours. That conflicts with A5, so use them only for re-processing jobs (re-summarizing old meetings, backfills), not for live notes.

## 6. Pricing and packaging

Cost work alone does not fix the heavy tail. Even in the best case (L4), a 120-meeting seat earns 9% margin at $12.

Recommended:
- **Base plan $12/seat: includes 1,200 transcribed minutes/month** (about 30 meetings of 40 minutes). This covers the typical seat.
- **Pro / heavy-user tier at about $25-30/seat** with 5,000 minutes, or **overage at $0.02-0.03/min** above the base amount. At L3 costs, a 120-meeting seat on a $29 plan costs $20.52, a 29% margin. At L4 costs, it is a 62% margin.
- Run a price test on new customers before moving existing ones. Give existing heavy seats notice and a migration period.
- Show minutes used in the product so limits do not come as a surprise.

Expected position after L1 + L3 + packaging: typical seat about 57% AI margin, heavy seats on Pro at about 29%, no seat type losing money. L4 raises this to about 75% or more.

## 7. Quality gates (before any cost change ships)

Build an eval set of **100-200 real meetings** (consented or internal) with human-labeled summaries and action items (owner, task, due date).

| Change | Pass criteria |
|---|---|
| L1 merged call | Action-item recall and precision within 2 points of the two-call baseline; owner and due-date accuracy not lower; summary rated no worse in blind side-by-side on at least 90% of meetings; valid JSON at least 99.5% |
| L2 silence trimming | No drop in transcript word error rate on the trimmed segments; no lost speech at cut boundaries |
| L3/L4 transcription vendor | Word error rate and speaker-labeling error within an agreed margin of the current vendor on our own audio (accents, cross-talk, poor mics), and downstream action-item recall within 2 points |

Rerun the eval set on every prompt, model or vendor change.

## 8. Latency budget (post-meeting notes)

Target: **notes delivered p95 under 5 minutes after the meeting ends** (proposed; confirm against what users expect).

| Stage | Budget (p95) |
|---|---|
| Audio upload and finalization | 30 s |
| Silence trimming | 10 s |
| Transcription (40-min meeting, batch) | 2.5 min |
| Merged model call (~1,000 output tokens) | 45 s |
| Post-processing, storage, notification | 15 s |
| Slack for one retry | ~1 min |

If streaming transcription is used during the meeting, transcription leaves the critical path and notes can land in about 1 minute.

## 9. Failure and recovery plan

| Failure | Detection | Recovery | User sees |
|---|---|---|---|
| Transcription vendor error or timeout | Job status and timeout | Retry with backoff (max 2); fail over to a secondary engine; keep audio for 72 hours so nothing is lost | "Notes are processing", then notes later; never silent loss |
| Transcription partly fails (chunk error) | Chunk-level status | Re-run only the failed chunk, not the full audio | Nothing |
| Model call error or rate limit | HTTP status | Retry with backoff and jitter; fall back to a secondary model or provider that passed the eval | Transcript shown first; summary follows |
| Invalid or truncated JSON from merged call | Schema validation | One repair retry; if it fails again, run separate summary and action-item calls | Nothing |
| Very long meeting (over 3 hours) | Token count before the call | Chunk the transcript and summarize each chunk, then combine; apply the minute allowance | Notes, possibly a little later |
| Hallucinated action items (owner or task not in the transcript) | Check that each item is grounded in the transcript; user edits and deletes as a signal | Show the source quote for each action item | Action items with source quotes; easy to edit |
| Duplicate processing (webhook replay) | Idempotency key per meeting and stage | Skip if already done | Nothing; no double cost |

## 10. Production alerts

| Metric | Alert threshold (starting point) |
|---|---|
| AI cost per meeting (7-day rolling) | Over $0.35 at current setup (or 15% above the expected value after each lever ships) |
| AI cost per seat per month, by account | Any account with AI cost over revenue; daily list of top 20 seats by cost |
| Seats at 80% and 100% of minute allowance | Feeds sales or upgrade prompts, not paging |
| Billed audio minutes per meeting | 25% above baseline (catches silence-trimming failures or bots leaving recordings running) |
| Input tokens per meeting | 25% above baseline (catches duplicated context or prompt bloat) |
| Stage failure rate (transcription, model) | Over 2% in 15 minutes: page |
| Notes delivery p95 | Over 5 minutes for 30 minutes: page |
| Retry rate per stage | Over 5%: warn (retries are hidden cost) |
| Action items edited or deleted by users | Weekly trend; a rise after a change triggers an eval review |

## 11. Next steps

1. **This week:** instrument cost per meeting, per seat and per account; pull the real meetings-per-seat and minutes-per-meeting distribution to replace A3/A4.
2. **Weeks 1-3:** build the eval set; test and ship L1 (merged call).
3. **Weeks 2-6:** measure silence share (L2); get transcription quotes and run accuracy bake-offs (L3); size a self-hosting option (L4).
4. **Weeks 4-8:** design and price-test the minute allowance and Pro tier on new signups.
5. Recheck the economics monthly against the alerts above.
