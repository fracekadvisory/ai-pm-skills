# Practice session: Senior PM, AI, at a B2B writing-assistant company

**Assumptions.** This is a written review, so there was no live follow-up. I've written the follow-up an interviewer would ask and scored the answer as given. The candidate described no past projects, so the model answer leaves a bracketed slot for their own story rather than inventing one. I've assumed seat-based pricing, so revenue didn't grow with usage. That's the common case for B2B writing tools. The cost split in the math (AI inference versus other COGS) is illustrative, chosen so the stated figures reconcile. It isn't company data.

Projects to draw on:
1. Not provided. Before the next round, the candidate should bring one story about cost, pricing or usage growth.
2. Not provided.

## Q1: "Usage of our AI feature tripled and gross margin fell from 70% to 52%. What do you do?"

**Answer summary:** Celebrate the usage. Switch to a cheaper model to cut costs, possibly raise prices, and "look at the data".

**Follow-up an interviewer would ask:** "You move everything to a model that costs a tenth as much. Two weeks later, enterprise customers say suggestions got worse and one top-20 account is threatening not to renew. What now, and how would you have known in advance?"
*(This follow-up wasn't answered because the review was written. Rehearse an answer to it. The model answer below covers it.)*

**A second likely follow-up:** "Where exactly is the cost coming from? Walk me through the numbers."

| Dimension | Score (1 to 5) | Why |
|---|---|---|
| Structure | 1 | Jumps to solutions before diagnosing. "Look at the data" comes last, when it should come first. |
| Evidence | 1 | No hypothesis about why costs rose, and no breakdown by account, workflow, tokens per call or model. |
| Trade-offs | 2 | Names two real levers (model cost and price) but not their risks: quality loss from the model switch, churn from a price rise. Doesn't ask whether 52% might be acceptable for a while. |
| Measurement | 1 | No target margin, no cost per unit, and no quality guardrail for the model switch. |
| Real experience | 1 | None used. |

**Most valuable improvement:** Do the arithmetic first, then diagnose before prescribing. Turn 70%→52% into dollars and cost per use, find out which users and calls drive the cost, and only then pick levers, each with a quality guardrail. "Switch to a cheaper model" is a reasonable lever. Saying it before you know where the cost comes from is what loses the interviewer.

**Stronger version of one sentence:**
- Theirs: "Then I'd switch to a cheaper model to cut costs."
- Stronger: "I'd route the simpler calls, like grammar fixes and short rewrites, to a model costing about a tenth as much, but only for task types where it matches the current model on our eval set within 2 points of acceptance rate. I'd keep the large model for long-form generation."

### Vague parts and how to make them specific
| They said | Problem | Make it specific |
|---|---|---|
| "First I'd celebrate, usage is great" | Assumes the usage is valuable. Tripling can come from auto-triggered calls, retries or a few heavy accounts. | "First I'd check whether the extra usage is people choosing to use it. Calls per active user versus active users, and the share of calls triggered automatically versus by a user." |
| "switch to a cheaper model" | One blunt lever with no quality check. | Route by task type, cache shared prompt prefixes, cap output length, and trim retrieved context. Each one comes with an eval comparison before rollout. |
| "maybe raise prices" | An across-the-board increase punishes light users to pay for heavy ones. | Usage tiers or credits above a fair-use limit, aimed at the accounts actually driving cost. |
| "look at the data" | Which data? | Cost per account, cost per workflow, tokens per call over time, and the model mix. Rank accounts by margin. |
| No target | You can't tell when you're done. | "Get back to at least 65% within two quarters without dropping suggestion acceptance by more than 2 points." |

### Model answer (about 2 minutes, to say out loud)

"First, the size of the problem. Take $100 of revenue. At 70% margin, cost of goods was $30. At 52% it's $48, so $18 more cost on the same revenue. If we're seat-priced, tripled usage didn't bring more revenue. Say $20 of that cost is fixed hosting and support. Then AI cost went from about $10 to $28, roughly 2.8 times, which tracks usage tripling. So cost per call is flat, and the problem is volume against flat pricing, not a vendor price change.

Next, I'd check that the usage is real value. I'd split growth into more active users versus more calls per user, and user-initiated calls versus automatic ones. If a recent release made suggestions fire on every paragraph, that could be half the growth, and turning it off costs nothing. I'd also rank accounts by margin. In seat-priced AI products, a small group of heavy accounts often drives a large share of cost, and I'd check whether that's true here.

Then I'd set a target: back to 65% within two quarters. That means cost of $35, so AI cost has to fall from $28 to about $15, roughly 46% lower per call.

Levers, in order of risk. Caching and trimming context: shared system prompts and retrieved style guides get cached, and output length gets capped. Then routing by task. If 60% of calls are simple edits and move to a model at a tenth of the cost, AI cost goes from $28 to about $13: 40% of calls still cost $11.20, and 60% now cost $1.70. That alone hits the target. Pricing comes last: a fair-use limit with credits above it, aimed at the heavy accounts, not a blanket increase.

On the trade-off: routing risks quality, and enterprise renewals hinge on it. So every routing change goes through our eval set first, then a 10% rollout. The guardrail is suggestion acceptance rate by task type. If it drops more than 2 points, that task type rolls back.

To measure it: gross margin and AI cost per active user weekly, with acceptance rate and net revenue retention for the heavy-usage accounts as guardrails.

[One sentence from your own work about a time you traded cost against quality or repriced a feature, and what the numbers did.]"

## Patterns across the session
- **Prescribes before diagnosing.** Both levers came before any look at where the cost came from. Make your first sentence the math, and your second the diagnosis.
- **Skips the arithmetic.** A margin question with two numbers in it is an invitation to calculate. Convert percentages to dollars per $100 of revenue and to cost per call. Interviewers reward this heavily.
- **Treats "usage" as good by definition.** Always ask whether the growth is chosen by users or generated by the system.
- **Levers without guardrails.** Every cost cut on an AI feature needs a quality metric that triggers rollback.
- **No personal evidence.** Prepare one story about a cost, pricing or growth decision before the next round.
