# Practice session: Senior PM, AI, at a B2B writing-assistant company

**Assumptions** (not given in the request):
- Interview stage is unknown. I assume a product or hiring-manager round testing cost and reliability judgment.
- The product is sold per seat or on a flat subscription, so revenue does not rise with AI usage. That's the usual reason tripled usage pushes margin down. If pricing were usage-based, the diagnosis would change, and a strong answer asks about it.
- The candidate described no projects. The model answer leaves a slot for their own experience instead of inventing one.

Projects to draw on:
1. (Not provided. Ask for one, ideally anything involving pricing, unit economics, infrastructure cost or model selection.)
2. (Not provided.)

## Q1: "Usage of our AI feature tripled and gross margin fell from 70% to 52%. What do you do?"

**Answer summary:** Celebrate the usage. Switch to a cheaper model, and maybe raise prices. Look at the data.

**Follow-up to ask before scoring** (one at a time):
1. "You switch to a cheaper model and acceptance of suggestions drops 15%. What now?"
2. "The data shows 5% of accounts generate 60% of the cost. Does that change your plan?"
3. "How would you know whether the tripled usage is valuable or just waste, like retries, regenerations, or a loop in an integration?"

**Follow-up answer summary:** Not yet given. Run these live. The scores are for the first answer only.

| Dimension | Score (1 to 5) | Why |
|---|---|---|
| Structure | 1 | The order is backwards. It acts first (switch models, raise prices) and looks at the data last. There's no clarification of pricing model, segment or which costs went up. |
| Evidence | 1 | "Look at the data" doesn't name any data. It's missing cost per request, per user and per account, tokens per request, the share of calls that are retries or regenerations, and which features or workflows drive the spend. |
| Trade-offs | 1 | It treats a cheaper model and a price rise as free options. Either can damage quality, retention or win rates, and the answer doesn't weigh either. "Celebrate" also skips the real question: is the extra usage creating value or just cost? |
| Measurement | 1 | No target margin, no quality guardrail for a model switch, no metric to show whether the fix worked. |
| Real experience | 1 | No example from their own work. |

**Most valuable improvement:** Diagnose before acting. Break the margin drop into its parts: cost per request, requests per user, and which users and workflows drive the cost. Then pick fixes for the biggest driver, each with a quality guardrail. "Switch to a cheaper model" only becomes a strong answer once you know which requests can take a smaller model without users noticing.

**Stronger version of one sentence:**
- Theirs: "I'd switch to a cheaper model to cut costs."
- Stronger: "Once I know where the cost comes from, I'd route the simple, high-volume requests, like short rewrites and grammar fixes, to a smaller model. Before I ship that, I'd check on a sample of real requests that output quality holds. Then I'd keep the large model where users can tell the difference, and watch suggestion acceptance and edit rates as the guardrail."

**Model answer outline** (following the answer frame):
1. **Clarify.** How are we paid: per seat, flat, or by usage? Is 70%→52% blended gross margin or the AI feature's own margin? Is the growth broad, or concentrated in some accounts or one new workflow? What margin does the business need, and in what timeframe? (52% may be acceptable temporarily if the usage is driving expansion and retention.)
2. **Name the risk.** There are two ways to get this wrong. Cutting cost too hard damages quality and churns the customers driving growth. Doing nothing lets a structural loss grow with every new seat. For B2B the quality hit is usually worse, because it costs renewals, so the answer should cut waste first and quality last.
3. **How to find out.** Break cost down: requests × tokens per request × price per token, by account, feature and request type. Look for waste first: retries, users regenerating many times, overly long prompts or context, documents re-processed with nothing cached, API or integration loops, abusive or free-tier usage. Check whether a prompt, context or model change shipped when cost per request jumped. Then check value: do heavy-use accounts retain and expand more than others?
4. **Decide, in order of least harm to quality.** (a) Remove waste: caching, trimming the prompt and context, capping output length, fixing retry loops, and limiting abusive use. (b) Route by task: send simple tasks to a small model and keep the large one where quality is measurably better, validated on real requests before rollout. (c) Packaging and pricing: fair-use limits, usage tiers, or an add-on for heavy AI use, aimed at the accounts that drive cost rather than a blanket price rise. (d) Negotiate volume or committed-use pricing with model providers. State the trade-off for each.
5. **Measure.** Target: gross margin back to a set number within a set number of quarters, plus cost per active user or per accepted suggestion. Guardrails: suggestion acceptance rate, edit distance, response latency, quality eval pass rate for each request type after any model change, and retention or expansion in the heavy-use accounts.
6. **Own experience.** Use a real moment when the candidate dealt with cost, pricing or a quality-versus-cost trade-off: what they measured, what they changed, and the result. If they don't have one, use the closest real decision where they balanced customer value against cost. Don't make one up.

## Patterns across the session
- **Acts before diagnosing.** Solutions come first and "look at the data" comes last. Coach them to open with the cost breakdown.
- **No numbers or named metrics.** Every answer should name the specific metric, the target and the guardrail.
- **Tone misjudged for the question.** "Celebrate" reads as glib when gross margin just fell 18 points. Acknowledge the good news in one clause, then move to the problem.
- **No personal evidence.** Collect two or three real projects before the next question, and ask for the story every time.
