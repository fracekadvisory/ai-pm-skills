# Practice session: Senior PM, AI, at a B2B writing-assistant company

**Assumptions** (the request gave only the question and one answer, so I am stating these rather than asking):
- Pricing is mostly per seat, so tripled usage did not triple revenue. I size the main case with revenue flat and show how the math changes if revenue grew.
- Gross margin's cost of goods is model inference plus other serving costs (hosting, retrieval, support). Non-AI costs stayed roughly flat.
- The candidate gave no projects to draw on. The model answer leaves a marked slot for their own experience instead of inventing one.
- This is a written coaching pass on one answer, so I list the follow-up an interviewer would ask and how to answer it, instead of waiting for the candidate's reply.

Projects to draw on:
1. None given. Before the next session, pick one project where you changed cost, pricing, a model, or measured quality before and after a change.

## Q1: "Usage of our AI feature tripled and gross margin fell from 70% to 52%. What do you do?"

**Answer summary:** Celebrate the usage, switch to a cheaper model, maybe raise prices, and look at the data.

**Follow-up an interviewer would ask:** "You switch to a model that's 80% cheaper. Two weeks later, the share of suggestions users accept drops from 40% to 31%. What now?"

**What a strong follow-up answer covers:** That is the guardrail firing. Roll back or route only the easy requests to the cheap model. Read a sample of rejected suggestions to find which request types got worse, and keep those on the larger model. A cheaper call that users throw away is not cheaper per useful output.

| Dimension | Score (1 to 5) | Why |
|---|---|---|
| Structure | 1 | Actions come before diagnosis. "Look at the data" comes last, after the decisions it should drive. |
| Evidence | 1 | No hypothesis about *why* margin fell: more calls, costlier calls, or a few heavy accounts. No numbers used, though the question supplies two. |
| Trade-offs | 1 | A cheaper model trades quality; a price increase trades churn. Neither trade-off is named. |
| Measurement | 1 | No target margin, no unit metric (cost per accepted suggestion), no quality guardrail. |
| Real experience | 1 | No example from their own work. |

**Most valuable improvement:** **Do the arithmetic first, then diagnose before acting.** The two numbers in the question tell you how big the AI cost is and how much it has to fall. Say that out loud, then split the cost by account, request type and wasted calls before choosing a lever, and protect quality with a guardrail.

**Stronger version of one sentence:**
- Theirs: "Then I'd switch to a cheaper model to cut costs, maybe raise prices."
- Stronger: "If revenue was flat, AI cost went from about 9% to 27% of revenue, so I need to cut cost per useful suggestion by roughly a third to get back to the low 60s. I'd get most of that by routing the simple requests to a smaller model, and I'd only ship that if acceptance rate holds within a point or two."

### The sizing math (do this out loud)

Take revenue as 100, flat (seat pricing).

| | Before | After |
|---|---|---|
| Revenue | 100 | 100 |
| Cost of goods | 30 (70% margin) | 48 (52% margin) |
| Cost added | | +18 |

Usage tripled, so if cost per call stayed the same, AI cost went from X to 3X. The 18 added equals 2X, so **X = 9**.

- AI inference was about **9% of revenue**, now about **27%**. Other serving costs are about 21, unchanged.
- **To get back to 70%:** AI cost must return to 9 at 3x the volume, so cost per call must fall by **two thirds**. That is hard to do with cost cuts alone.
- **To reach 62%:** cost of goods must be 38, so AI cost 17, so cost per call down about **37%**. That is doable.
- **Price alone can't fix it:** to get 70% with AI cost at 27, revenue must reach 48 / 0.30 = 160, which is a **60% revenue increase**. A list-price increase that size would cause churn. Usage-based pricing for heavy users is the realistic pricing lever.
- **Check the premise:** if revenue grew 20% (to 120), cost of goods is 0.48 × 120 = 57.6, which gives X ≈ 13.8. AI cost was a bigger share than in the flat case, and cost per call may also have risen. So the first question is: **did cost per call rise, or only volume?** If cost per call rose (longer prompts, more context, a new model, retries), that is a bug-like fix, not a pricing problem.

**Example lever math** (illustrative numbers to show the method; swap in real ones):
- Route 60% of requests (short rewrites, grammar, tone) to a small model at about 1/10 the cost: blended cost per call = 0.4 + 0.6 × 0.1 = **0.46**, a 54% cut. AI cost 27 → 12.4, margin about **66%**.
- Add prompt caching on the shared system prompt and trim retrieved context: say another 15% off → AI cost about 10.5, margin about **68%**.
- Usage-based pricing on the top accounts closes the rest without touching most customers.

### Vague parts and how to make them specific

| What they said | Why it's weak | Specific version |
|---|---|---|
| "First I'd celebrate, usage is great" | Usage that loses money per unit isn't yet good news. Interviewers read this as missing the problem. | "Tripled usage tells me people find it valuable. The job is to make each use profitable without losing that." |
| "Switch to a cheaper model" | Treats all requests as the same and ignores quality. | "Route by request type: small model for short edits, large model for long drafts, gated on the eval set and acceptance rate." |
| "Maybe raise prices" | Which customers, how much, what model? | "Usage-based tier or fair-use cap for the heaviest accounts, after checking how concentrated usage is." |
| "Look at the data" | Which data, for what decision? | "Cost per call over time (did it rise?), usage by account (is it concentrated?), calls per accepted suggestion (are we paying for regenerations?), and cost by request type." |

### Reusable framework: unit economics before levers

Use this for any "costs rose / margin fell / usage spiked" question.

1. **Size it** from the numbers given: what share of revenue is AI cost now, and what must it be to hit the target margin?
2. **Decompose** the change: volume × cost per call, and revenue per account. Which moved?
3. **Find the concentration and the waste**: which accounts, features, and request types drive the cost? How many calls produce nothing used (regenerations, retries, abandoned drafts)?
4. **Pick levers in order of least harm to users**:
   - Waste first (retries, oversized context, no caching)
   - Routing by request type (cheaper model where quality holds)
   - Product limits (fair-use caps, sensible defaults)
   - Pricing last and targeted (usage-based tier for heavy users)
5. **Measure with a unit metric and a guardrail**: cost per accepted suggestion and gross margin, guarded by acceptance rate, edit rate, and retention of heavy accounts.

### Model answer (about 2 minutes, to say out loud)

> "Tripled usage is a good signal, but first I'd size the problem, because the two numbers tell us a lot.
>
> If we price per seat and revenue is roughly flat, call it 100. Cost of goods went from 30 to 48. Usage tripled, so if AI cost was X, it's now 3X, and the 18 point increase is 2X. So AI was about 9% of revenue and is now about 27%. To get back to 70% we'd have to cut cost per call by two thirds. Getting to the low 60s needs about a third. And raising prices alone doesn't work. We'd need revenue up 60% to restore 70%.
>
> Before I pull a lever, I'd check three things. One: did cost per call rise, or only volume? If prompts got longer or we added more context, that's a fix, not a strategy question. Two: how concentrated is usage? If a tenth of accounts drive half the calls, this is a pricing and packaging problem for those accounts, not for everyone. Three: how many calls produce nothing? Regenerations and abandoned drafts are pure cost, so I'd track cost per *accepted* suggestion, not per call.
>
> Then the levers, least harmful first. Cut waste: cache the shared prompt, trim context, stop retry loops. Then route: short rewrites and grammar fixes probably don't need the large model. If 60% of requests can go to a model at a tenth of the cost, that alone cuts AI cost by about half and gets us to around 66%. I'd only ship that when the routed requests pass our eval set and acceptance rate holds within a couple of points in an A/B test. Finally, pricing: a usage-based tier or fair-use limit for the heaviest accounts, so the customers driving the cost also drive the revenue.
>
> I'd report gross margin and cost per accepted suggestion weekly, with acceptance rate and heavy-account retention as guardrails.
>
> [Your own example here: a time you changed a cost, a model or a price and measured what happened to quality or retention, with the before and after numbers.]"

*Coaching note on the last paragraph:* use only something you actually did. If you've never worked on AI cost, use any project where you cut cost or changed pricing and protected a quality metric while doing it. Keep it to two sentences with a real baseline.

### Likely next follow-ups, with answer sketches

1. **"Sales says usage-based pricing will kill deals. What do you say?"**
   Check concentration first. If heavy use is a small group, put the limit high enough that 90% of accounts never hit it, and price the overage into an enterprise tier sales can sell as "unlimited." Run it on new deals first and track win rate.
2. **"How do you know the cheaper model is good enough?"**
   Build the eval set from real requests by type, run both models several times on each, and set a pass bar per request type before seeing results. Then A/B on live traffic with acceptance rate and edit distance as the guardrail. Route by type, not all or nothing.
3. **"What margin should an AI feature have?"**
   It depends on the company's target. Many SaaS businesses aim for the 70s, and AI features often run lower early on. The PM's job is to know the target, know the cost per accepted output, and have a path where cost per call falls as models get cheaper while price holds. State the target before proposing levers.

## Patterns across the session
- Acts before diagnosing. Push toward "size it, decompose it, then choose."
- Doesn't use the numbers the question gives. Every cost or margin question should get arithmetic in the first 30 seconds.
- Names levers without their trade-off. Each lever should come with the guardrail that would catch it going wrong.
- "Look at the data" stands in for a plan. Replace it with the three specific cuts of data and the decision each one drives.
- No personal example. Prepare one cost, pricing or model-change story with a baseline before the next session.
