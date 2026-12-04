# Meeting Notes: Unit Economics and Recommendation

## Short answer

**For a typical seat, it makes a profit, but only barely. For heavy seats, it loses money. Across the whole customer base it is probably around break-even or slightly negative.** Transcription is about 73% of the cost of each meeting, so that is where most of the savings are. Even with every cost cut, a flat $12 seat can't cover a 120-meeting user. We need both cheaper processing and usage-aware pricing.

## Assumptions

- The prices given are the full variable cost per meeting. Hosting, storage, search/embeddings, retries, re-generations, support and payment processing are **not** included, so real cost of goods sold (COGS) will be higher than shown here.
- "Typical" means 30 meetings a month. For the blended view I assume 90% of seats are typical and 10% are heavy (120 meetings). The real distribution is unknown and should be pulled from billing and usage data before making decisions.
- A seat attending a meeting means we process that meeting once per seat. This may not hold. See "De-duplicate" below.

## Cost per meeting (today)

| Component | Calculation | Cost |
|---|---|---|
| Transcription | 40 min × $0.006 | $0.2400 |
| Summary call | 12,000 × $3/M + 800 × $15/M | $0.0480 |
| Action-item call | 12,000 × $3/M + 200 × $15/M | $0.0390 |
| **Total** | | **$0.3270** |

Where the money goes: transcription is 73%, LLM input tokens are 22% (the same transcript is sent twice), and LLM output tokens are 5%.

## Cost per seat

| Seat type | Meetings/mo | Variable cost | Revenue | Gross profit | Gross margin |
|---|---|---|---|---|---|
| Typical | 30 | $9.81 | $12.00 | $2.19 | 18% |
| Heavy (top 10%) | 120 | $39.24 | $12.00 | **–$27.24** | –227% |
| Blended (90/10 assumption) | 39 avg | $12.75 | $12.00 | **–$0.75** | –6% |

- **Break-even** is 36.7 meetings per seat per month at today's cost per meeting.
- Payment processing of about 3% takes off another ~$0.36 per seat, so a typical seat is closer to a 15% margin.
- SaaS gross margins are normally 70–80%. At 18%, even the healthy part of the base can't pay for sales, support or R&D.
- On these assumptions, **the top 10% costs about $2.72 per seat across the whole base**, which is more than the profit from the other 90% (about $1.97 per seat across the base).

## What to do

### 1. Cut the cost per meeting (engineering, 0–6 weeks)

| Lever | Change | Cost/meeting after | Notes |
|---|---|---|---|
| **Merge summary + action items into one call** | One call: 12,000 in, ~1,000 out = $0.051 (was $0.087) | $0.291 | Saves $0.036 per meeting with no quality risk beyond a prompt change. Do this first. If they must stay as two calls, use prompt caching on the transcript instead. |
| **Lower the transcription rate** | Run a vendor bake-off and negotiate volume pricing; assume $0.004/min is achievable (to be checked against real quotes) | $0.211 | Biggest single lever. Self-hosted open-source ASR is an option at scale, but it adds ops cost. |
| **Trim what we transcribe** | Voice-activity detection to drop silence and dead air before/after the meeting; end the recording when everyone but the bot has left | Assume 10–15% fewer billed minutes | Measure the actual silence share in our recordings first. |
| **Smaller model for notes** | A smaller model at about $1/M in, $5/M out costs ~$0.017 per meeting | $0.177 (with the two rows above) | Only ship this if it passes an eval: action-item recall/precision against a labeled set, plus how often users edit summaries. |
| **Shorten the input** | 40 minutes of speech is usually ~6–8K words. Check what else is inflating the input to 12K tokens (timestamps, repeated speaker labels, a long system prompt) | Small, about $0.005–0.01 | Easy win once it's measured. |

Cost per seat at each step:

| Scenario | Cost/meeting | Typical seat (30) | Margin | Heavy seat (120) |
|---|---|---|---|---|
| Today | $0.327 | $9.81 | 18% | $39.24 |
| Merge calls | $0.291 | $8.73 | 27% | $34.92 |
| + Transcription at $0.004/min | $0.211 | $6.33 | 47% | $25.32 |
| + Smaller model (eval-gated) | $0.177 | $5.31 | 56% | $21.24 |
| + Transcription at $0.0025/min | $0.117 | $3.51 | 71% | **$14.04** |

**Even the most optimistic case still loses money on a 120-meeting seat.** That makes pricing a required change, not an optional one.

### 2. Stop processing meetings no one needs (product, 0–4 weeks)

These may account for a large share of heavy usage. Check the data before assuming they do.

- **De-duplicate within an account.** If three seats from the same company are in one call, transcribe and summarize it once and share the notes. Internal meetings could be heavily duplicated.
- **Tighten auto-join rules.** Join only meetings the user accepted. Skip meetings where the user never shows up, meetings shorter than a few minutes, and solo "meetings." Leave the bot when it is the only participant.
- **Investigate the top 10%.** Is 120 meetings a month (about 6 a day) real usage from recruiters, salespeople or CSMs? Or is it calendar auto-join on every invite? The answer changes which pricing fix is right.

### 3. Change pricing (business, start now and roll out over 1–2 billing cycles)

- **Put a usage allowance into the $12 seat.** For example, 40 meetings or about 25 transcription hours a month, which covers the typical user (30 meetings, 20 hours) with room to spare. Measuring in hours is fairer than counting meetings because cost scales with minutes.
- **Add a heavy-use tier** for people whose job is meetings. Suggested starting point: about $30–40 per seat for about 150 meetings or 100 hours. At the optimized cost ($0.117–0.177 per meeting), 120 meetings costs $14–21, so $35 gives a 40–60% margin. Test the price before settling on it.
- **Overage or top-up packs** for the occasional busy month, so users don't need to upgrade.
- **Existing customers:** apply the new terms to new signups right away. Grandfather current customers for one renewal cycle and give clear notice. Contact the heaviest accounts directly with an upgrade offer instead of switching them silently.
- **Prefer annual billing** to cut payment fees and reduce churn.

### 4. Instrument it (start immediately)

- Real COGS per seat and per account each month (all costs, including retries and infrastructure), plus the distribution of usage, not just the average.
- Cost per meeting by component, and the duplicate-meeting rate.
- Quality guardrails for any change to models or transcription: word error rate on a sample, action-item precision/recall, how often users edit or regenerate notes, and thumbs-down rate.
- Alerts when a single account's cost exceeds its revenue.

## Targets

| Metric | Today (est.) | 90-day target |
|---|---|---|
| Cost per meeting | $0.327 | ≤ $0.18 |
| Gross margin, typical seat | 18% | ≥ 55% |
| Gross margin, blended | about –6% | ≥ 60% (pricing plus cost work) |
| Seats with cost > revenue | ~10% | < 2% |

## Sequencing

1. **Week 1:** Merge the LLM calls. Pull the real usage distribution and the duplicate-meeting rate. Set up per-seat COGS reporting.
2. **Weeks 1–4:** Fix auto-join rules, add de-duplication, add silence trimming. Start negotiations and a bake-off with transcription vendors.
3. **Weeks 2–6:** Run the smaller-model eval. Switch transcription vendor if quality holds.
4. **Weeks 2–8:** Launch allowance-based pricing and the heavy-use tier for new customers. Announce changes for existing customers at their next renewal.
