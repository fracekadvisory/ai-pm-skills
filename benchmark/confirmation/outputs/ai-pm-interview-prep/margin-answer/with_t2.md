# Practice session: Senior PM, AI, at a B2B writing-assistant company

Projects to draw on:
1. None given. In a live session I would ask for two projects first, ideally one with a cost, pricing or usage-limit decision. The model answer below leaves a marked slot for the candidate's own example and does not invent one.
2. None given.

Assumptions: the product is sold per seat on annual contracts, so revenue does not rise automatically with usage; model inference is the part of cost of goods sold (COGS) that scales with usage; other COGS (hosting, support, third-party tools) stayed roughly flat. Figures beyond the two in the question are labeled examples for the candidate to state as assumptions out loud.

## Q1: "Usage of our AI feature tripled and gross margin fell from 70% to 52%. What do you do?"

**Answer summary:** Celebrate the usage, switch to a cheaper model, maybe raise prices, look at the data.

**Follow-up I would ask before scoring:** "You switch to the cheaper model. Cost per request drops 60%, but the share of suggestions users accept falls from 40% to 31%. Do you keep it?"
A strong follow-up answer works out cost per *accepted* suggestion (which may barely improve, because users regenerate more), checks which task types got worse, and routes only the tasks where the small model holds quality. Given the first answer, the likely response is to keep the cheaper model because cost fell, which would trade margin for a quality drop the customers will see at renewal. The scores below are for the first answer.

| Dimension | Score (1 to 5) | Why |
|---|---|---|
| Structure | 1 | Three actions in no order of reasoning; the diagnosis ("look at the data") comes last, after the fixes. |
| Evidence | 1 | Doesn't ask why usage tripled (more users? more requests per user? retries? a loop?) or where the cost went. "Look at the data" names no data. |
| Trade-offs | 1 | A cheaper model risks quality; a price rise risks churn and renewals. Neither cost is mentioned. |
| Measurement | 1 | No target margin, no metric to track the fix, no guardrail on quality or retention. |
| Real experience | 1 | No example from their own work. |

**Most valuable improvement:** Do the arithmetic before choosing a fix. The two numbers in the question tell you how much AI cost grew and how much you need to cut, and that sizing decides which levers are enough. Interviewers put numbers in a question to see if you'll use them.

**Stronger version of one sentence:**
- Theirs: "Then I'd switch to a cheaper model to cut costs, maybe raise prices."
- Stronger: "If pricing is per seat, a drop from 70% to 52% means AI cost went from about 9% of revenue to 27%; to get back to 65% I need it at 14%, roughly half, so I'd route simple requests to a smaller model only where our evals show quality holds, cache the repeated context, and put fair-use limits on the heaviest accounts, and I'd watch the accepted-suggestion rate so we don't buy margin with quality."

### Vague parts and how to make them specific

| What they said | Why it is vague | Specific version |
|---|---|---|
| "First I'd celebrate, usage is great" | Usage is only great if it's valuable usage. Retries and loops also triple usage. | "First I'd check whether it's good usage: requests per active user, accepted suggestions per request, and whether retries or one feature drove the jump." |
| "switch to a cheaper model" | All requests? Which model? Judged how? | "Route the request types where a small model passes our eval set, e.g. grammar fixes and short rewrites, and keep the large model for long drafting." |
| "maybe raise prices" | By how much, for whom, and what about churn? | "Add a usage tier or credit pack for heavy accounts; a flat price rise alone needs about 37% to restore 65%, which renewals won't take." |
| "look at the data" | Which data, to answer what? | "Cost per account, per feature and per request type for the last 90 days, and the share of cost from the top 10% of accounts." |

### Reusable framework: the margin waterfall

For any "usage up, margin down" or "AI costs too much" question:

1. **Size the gap.** Translate margin into cost as a share of revenue, before and after. Work out the target and the cut needed.
2. **Decompose the cost.** AI cost = active users × requests per user × tokens per request × price per token. Find which factor moved.
3. **Check the usage is valuable.** Cost per *successful* task (accepted suggestion, kept draft), not per request. Rule out retries, loops and bugs.
4. **Find the concentration.** Which accounts, features and request types drive the cost.
5. **Pull levers in order of least customer pain:** waste (bugs, retries, oversized context) → caching → routing to smaller models where evals pass → limits on outliers → packaging and pricing.
6. **Measure with a guardrail.** Margin target plus a quality guardrail (accept rate, task success) and a retention guardrail.

### Model answer (about 2 minutes, to say out loud)

"First I'd size it, because the two numbers tell us a lot. Assume pricing is per seat, so revenue didn't move with usage. On 100 dollars of revenue, cost went from 30 to 48. If the AI cost tripled and everything else stayed flat, then AI cost x satisfies 30 plus 2x equals 48, so x is 9. AI was about 9% of revenue and is now 27%. If we want back to, say, 65% margin, total cost has to be 35, which leaves 14 for AI. So I need to cut AI cost per unit of usage roughly in half, from 27 to 14.

Second, I'd find out what tripled. AI cost is users times requests per user times tokens per request times price per token. If it's more active users, that's good news and a pricing question. If it's requests per user, I'd check whether it's real work or retries, users regenerating because the first draft is bad, or a feature that fires automatically on every keystroke. I'd look at cost per accepted suggestion, not per request, and at concentration: in many products a small share of accounts drives most of the cost.

Then the levers, cheapest for customers first. Fix waste: retries, loops, sending the whole document when only a paragraph is needed. Cache the repeated context, the system prompt and style guides, which could take maybe 20% off. Route simpler requests, like grammar fixes and short rewrites, to a smaller model, but only request types where the small model passes our eval set; if that cuts another 30%, we're at 27 times 0.8 times 0.7, about 15. Trimming context gets us under 14.

Pricing comes last and targeted. A flat price rise alone would need about 37% to get back to 65%, since 48 divided by 137 is 35%, and renewals won't take that. A usage tier or fair-use limit for the heaviest accounts is fairer and protects the margin as usage keeps growing.

I'd track gross margin weekly against the 65% target, with two guardrails: the accepted-suggestion rate, so cheaper doesn't mean worse, and logo retention at renewal.

[Here: one sentence on a time you made a cost, pricing or quality trade-off in your own work, with the before and after numbers.]"

(The 65% target, 20% caching saving, 30% routing saving and concentration pattern are examples to state as assumptions. The 9% to 27% split follows from the question's numbers under the per-seat assumption; if revenue also grew, say so and redo the split.)

### Follow-ups an interviewer is likely to ask next

1. **"What if revenue grew too, say 20% from new seats?"**
   Redo the math: revenue 120, cost at 52% margin is 57.6. If other cost scaled with seats (21 × 1.2 = 25.2), AI cost is now about 32, or 27% of revenue, so the cut needed is similar. The method matters more than the exact split: always turn margin into cost per revenue dollar and find what grew.

2. **"How do you decide which requests go to the smaller model?"**
   Group requests by type, build an eval set per type from real traces with pass/fail checks for the failures users care about (wrong facts, lost formatting, wrong tone), run both models several times, and route a type to the small model only if it meets the same bar. Keep an automatic fallback to the large model on low confidence or a user regeneration, and watch accept rate per type after the switch.

3. **"Sales says usage limits will hurt renewals. What do you say?"**
   Show the concentration data: if the top 10% of accounts drive half the AI cost, limits touch few customers, and those customers can buy a higher tier. Offer sales a packaging story (included usage plus a paid tier) rather than a cap, and agree a renewal-retention guardrail up front so the change is rolled back if it moves.

## Patterns across the session
- Jumps to fixes before diagnosis; ask "what changed, and how would you know?" first.
- Leaves the question's numbers unused; always do the sizing math out loud.
- Names levers without their cost (quality for a cheaper model, churn for a price rise); state the trade-off with each.
- "Look at the data" stands in for naming the data; say which table, which cut, and what result would change the decision.
- No personal example; prepare one cost or pricing story with before-and-after numbers.
