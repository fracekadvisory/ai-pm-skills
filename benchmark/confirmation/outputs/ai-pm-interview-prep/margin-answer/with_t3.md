# Practice session: Senior PM, AI at a B2B writing-assistant company

Projects to draw on:
1. Not provided. The candidate named no project and the answer cites no experience.
2. Not provided. Before the next question, ask for two or three projects, ideally one involving pricing, packaging, cost or vendor choices, and one AI or ML feature they shipped.

Assumptions (the task gives only the question and answer): the company sells B2B writing-assistant seats on annual contracts, mostly a flat fee per seat with the AI feature included. Gross margin counts model inference (third-party API), hosting and support in cost of revenue. Revenue grew much less than usage. The figures in the sizing below are illustrative, and the candidate should say so out loud.

## Q1: "Usage of our AI feature tripled and gross margin fell from 70% to 52%. What do you do?"

**Answer summary:** Celebrate the usage. Switch to a cheaper model to cut costs, and maybe raise prices. Also look at the data.

**Follow-up asked:** "You switch to the cheaper model and margin goes back to 64%. Two months later, three of your largest accounts say draft quality has slipped, and one won't renew. What happened, and what would you have done differently?"

**Follow-up answer summary:** None in this written exercise. In a live session, wait for the answer before scoring. The scores below are for the first answer only.

| Dimension | Score (1 to 5) | Why |
|---|---|---|
| Structure | 1 | The order is backwards: fixes come first and "look at the data" comes last. There's no diagnosis step, so the fixes are guesses. |
| Evidence | 1 | It never asks *why* usage tripled (more users, more tasks per user, or more model calls per task) or who drives the cost. "Look at the data" doesn't say which data. |
| Trade-offs | 1 | A cheaper model and a price increase both carry big risks: worse quality, which hurts retention, and a pricing backlash on annual B2B contracts. Neither risk is named. Raising prices for everyone also penalizes light users, who are probably still profitable. |
| Measurement | 1 | No target margin, no cost per task, no quality guardrail. There's no way to tell if the fix worked or what it broke. |
| Real experience | 1 | None used. |

**Most valuable improvement:** Diagnose before you prescribe, and do the math out loud. Find out where the cost went: cost per *successful* task, broken down by feature, customer and user. Then pick fixes that each target one cause and come with a quality guardrail. "Switch to a cheaper model" is one of several levers, not the answer. An interviewer asking a margin question with numbers is checking whether you will work with them.

**Stronger version of one sentence:**
- Theirs: "Then I'd switch to a cheaper model to cut costs, maybe raise prices."
- Stronger: "Before changing the model, I'd find out whether costs tripled because people are getting three times the value, or because each task now takes more calls, like regenerations, longer context or retries. Then I'd send the easy task types to a smaller model only where it passes the same quality evals, and change pricing only for the small group of heavy accounts using far more than their seats pay for."

### Vague parts and how to make them specific

| Vague phrase | Why it's weak | Specific version |
|---|---|---|
| "First I'd celebrate" | Tripled usage on flat revenue may not be good news, and it could be waste. Leading with it suggests you don't see the problem. | "Usage tripling is a good sign only if it comes from retained, paying accounts doing real work. First I'd check that." |
| "switch to a cheaper model" | Applies one choice to every task, with no quality check. | "Route by task type: a smaller model for short rewrites and grammar fixes where it passes the evals, and keep the larger model for long drafts and tone-sensitive tasks." |
| "maybe raise prices" | It's unclear who pays, when, or why. On annual B2B contracts it can only happen at renewal. | "Add a fair-use allowance for each seat and a usage-based add-on for heavy users, applied at renewal, after checking which accounts are below a margin floor." |
| "look at the data" | Which data, and what decision does it feed? | "Cost per accepted output, broken down by feature, model, customer and user. Calls per task. Regeneration rate. Average tokens in and out per call, before vs. after the jump." |

### Reusable framework: margin = price × volume against cost per successful task

For any "usage up, margin down" or "AI costs too high" question:

1. **Do the math to size the problem.** Work out how much the AI cost line grew and what share of revenue it now takes.
2. **Break the volume down:** more users × more tasks per user × more calls per task × more tokens per call. Only the first two are clearly value. The last two are often waste: retries, regenerations, agent loops, prompts that grew too long.
3. **Find who drives it.** Look at the spread by customer and user. Is cost concentrated in a few accounts, a single feature or a free tier?
4. **Pull levers in this order, cheapest and safest first:**
   - Remove waste (cache repeated prompts, trim context, cap output length, fix retry bugs, reduce regenerations by improving the first draft).
   - Route by task to the cheapest model that passes the evals for that task.
   - Change packaging and pricing (fair-use limits, usage tiers, add-ons) aimed at the unprofitable segment.
5. **Guard quality on every lever:** eval pass rate per task type, acceptance or edit rate, and retention of heavy accounts. Any lever that pushes these past their limit gets rolled back.
6. **Set a target and a date** (for example, back to 65% or higher within two quarters) and track margin for each customer group.

### Sizing math (show this in the answer)

Illustrative: monthly revenue $1.0M, roughly flat because pricing is per seat.

- Before: 70% margin → cost of revenue = $300k.
- After: 52% margin → cost of revenue = $480k, an increase of $180k.
- If inference cost grows in line with usage and other costs held flat: inference was *a*, now it's 3*a*, so 2*a* = $180k → **inference went from about $90k (9% of revenue) to about $270k (27% of revenue).**
- If revenue also grew 20%, the same calculation gives inference rising from about $138k to about $414k, roughly 35% of revenue. The problem gets worse, not better, because revenue is growing much more slowly than usage.

What a fix is worth (illustrative):
- Send 60% of calls to a model that costs one tenth as much, only on task types where it passes the evals: $270k × (0.4 + 0.6 × 0.1) = **about $124k**. Cost of revenue = $210k + $124k = $334k → **about 67% margin.**
- If 20% of calls are regenerations and a better first draft halves them, that removes another ~10% of inference cost (about $12k on the routed number), which brings margin to about 68%.
- Pricing changes for the heaviest accounts cover the rest and protect against the next jump in usage.

### Model answer (about 2 minutes, to say out loud)

"Before I'd celebrate, I'd check whether this growth is good. Let me size it first. Say revenue is about $1M a month and roughly flat, since we price per seat. A 70% margin means $300k in cost of revenue. At 52% it's $480k, so costs went up $180k. If that's all inference, scaling with usage, inference went from about $90k to $270k a month, from 9% of revenue to 27%. Usage is growing much faster than revenue.

Next I'd find out where the tripling came from. I'd break it into users, tasks per user, calls per task and tokens per call. More users and more tasks is value. More calls per task, from regenerations, retries or longer context because someone stuffed the whole document into every prompt, is waste. I'd look at cost per *accepted* draft by feature and by customer, and see whether a few heavy accounts or one new feature like long-document rewrite drives most of it.

Then I'd fix it in order of risk. First, waste: cache the system prompt and style guide, trim context, fix retry loops, and treat a high regeneration rate as a quality bug. Second, routing: short rewrites and grammar fixes go to a smaller model, but only for task types where it passes the same evals as the large one. If 60% of calls can move to a model that costs a tenth as much, inference drops from about $270k to about $124k, and margin is back near 67%. Third, pricing: a fair-use allowance per seat and a usage add-on for heavy accounts, applied at renewal. Raising prices for everyone would penalize light users, who are still profitable.

The trade-off is quality against cost. I'd guard it with eval pass rate per task type, draft acceptance rate and renewal rates for the top accounts. Anything that moves those past an agreed limit gets rolled back. The goal is 65% or higher within two quarters, tracked by customer group.

[Close with one sentence from your real work: a time you diagnosed a cost, pricing or vendor problem, and the before and after numbers. Use only what you actually did.]"

### Likely follow-ups and answer sketches

1. **"The smaller model scores 3 points lower on your eval. Do you ship it?"**
   It depends on where the 3 points are. Break it down by task type and failure type. If the loss is in long-form drafts and tone, keep those on the large model and route only the task types with no drop. An average hides must-pass failures, like factual errors in customer-facing copy. Check the judge against human labels before trusting a 3-point gap either way.

2. **"Sales says any usage limit will kill deals. How do you handle it?"**
   Show the spread: if, say, 5% of accounts use more inference than their seat revenue covers, the limit affects them alone, and 95% never notice. Set the allowance above typical heavy use, sell the overage as an add-on rather than a block, and give sales a renewal playbook with each account's actual usage.

3. **"Finance wants margin back at 65% next quarter, not in two. What's the plan?"**
   Waste removal and caching don't touch the product and can ship in weeks. Routing needs evals per task type first, so it's a 4 to 6 week effort with staged rollout. Pricing only lands at renewals, so it will barely move margin next quarter. Say plainly what's reachable: likely low 60s next quarter from waste and partial routing, and 65% or higher the quarter after. Don't promise a number the levers can't reach in that time.

## Patterns across the session
- Jumps to fixes before diagnosis. Push for "first I'd find out X, because it decides between fix A and fix B."
- Skips the arithmetic when the question has numbers. Ask for the sizing every time numbers are given.
- Names levers without the risk each carries. Ask "what does that break, and how would you know?"
- "Look at the data" stands in for a method. Ask which cut of the data, and what decision it feeds.
- Uses no real experience. Prompt for one concrete project in each answer.
