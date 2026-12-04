# Interview Coaching: AI Margin Question

**Role:** Senior PM, AI (B2B writing-assistant company)
**Question:** "Usage of our AI feature tripled and gross margin fell from 70% to 52%. What do you do?"
**Candidate's answer:** "First I'd celebrate, usage is great. Then I'd switch to a cheaper model to cut costs, maybe raise prices. I'd also look at the data."

**Assumptions (not in the brief):** The company sells mostly per-seat subscriptions, so revenue does not rise automatically with AI usage. The AI feature runs on a third-party model API billed per token. "Gross margin" is company or product gross margin, with inference as a main variable cost.

---

## Score: 1.5 / 5 (would not pass at Senior level)

| Dimension | Score | Why |
|---|---|---|
| Diagnosis before action | 1 / 5 | "Look at the data" comes last and is not specified. The two actions (cheaper model, higher prices) are chosen before knowing what drove the cost. |
| Understanding of AI unit economics | 1 / 5 | No mention of cost per task, cost per customer, how usage is distributed, or the gap between seat pricing and per-token cost. |
| Quality awareness | 1 / 5 | Switching to a cheaper model without evaluating it risks the quality that drove the usage in the first place. |
| Commercial judgment | 2 / 5 | Raising prices is a real lever, but a blanket increase for every customer, offered without data, can hurt retention among customers who are profitable. |
| Framing | 2 / 5 | "Celebrate" treats usage as the goal. Usage is good only if it brings retention, expansion or willingness to pay. Otherwise it is a growing cost. |
| Structure and depth | 1 / 5 | Three sentences, no sequence, no metrics, no trade-offs. |

**What worked:** Both levers named (model cost and pricing) are real levers, and seeing the usage growth as a positive signal is fair if it is then tested.

---

## The one improvement that matters most

**Diagnose before you act: break the margin drop into cost per task and the number of tasks, find out which customers and features drive it, and only then choose levers, with any model change gated on an evaluation.**

A Senior PM is expected to show that they understand why a 3x rise in usage can produce an 18-point margin drop, and that the right fix depends on where the cost sits.

---

## How to restructure the answer

### 1. Reframe in one sentence
"Tripled usage is a good signal of demand, but under flat seat pricing every extra task costs us money without bringing in revenue, so I'd treat this as a pricing and unit-economics problem, not just a cost problem."

### 2. Show you understand the arithmetic
An illustrative example (assumed numbers, not given in the question): revenue of 100 with 30 of cost of goods gives 70% margin. If 9 of that 30 is inference and revenue stays flat because pricing is per seat, tripling usage takes inference to 27 and total cost to 48, which gives 52%. So the drop is consistent with inference cost scaling with usage while revenue did not. Stating this shows the interviewer you can connect usage, cost and margin quickly. Then say what you'd check: did revenue grow at all, did cost per task change, or did only the volume change?

### 3. Diagnose (first 1 to 2 weeks)
- **Cost per successful task** by feature (drafting, rewriting, summarizing) and by model. Has it changed, or only the volume?
- **Where cost goes in each call:** input tokens (long documents, bloated system prompts, full history resent each time), output tokens (overly long drafts), retries, and wasted calls such as regenerations the user discards.
- **How usage is distributed:** often a small share of accounts or users drive most of the cost. Are they paying customers, free trials, or misuse (scripts, API-style use through the UI)?
- **Value of the usage:** do heavy users retain, expand or convert better? Which features are connected to renewal?
- **Margin by account:** which customers are now unprofitable, and on which plan?

### 4. Pick levers based on what the diagnosis finds
**Lower cost per task without losing quality**
- Route by task: send simple rewrites and grammar fixes to a smaller model, keep the strong model for long-form drafting. Run an evaluation on real tasks first and ship only if quality holds within an agreed tolerance.
- Prompt caching for repeated system prompts and documents; trim context; cap output length where users do not need long output.
- Cut waste: fewer automatic or speculative calls (for example, suggestions generated on every keystroke), deduplicate retries, debounce.
- Negotiate volume pricing or committed-use discounts with the model provider now that volume has tripled.

**Match revenue to cost**
- Packaging: include a generous allowance per seat, then usage tiers or credits for heavy use, or a premium AI add-on.
- Fair-use limits for extreme outliers, with a path to upgrade rather than a hard block.
- Target the price change at segments where margin is negative and value is proven, not a blanket increase.

**Protect what is working**
- Do not degrade the experience for the users who drive retention. Any cost change ships behind an evaluation gate and an A/B test that watches quality, task completion, and retention.

### 5. Set targets and guardrails
- **Target:** for example, return to at least 65% gross margin within two quarters (state it as your proposal and confirm it with finance; the right target depends on company goals).
- **Primary metrics:** cost per successful task, gross margin by plan and by account, revenue per active AI user.
- **Guardrails:** task success or acceptance rate, quality eval scores, latency, churn and downgrades among heavy users, support tickets.

### 6. Communicate
Tell leadership and finance what you found, which levers you will pull in what order, the expected margin effect of each, and what you will watch to make sure quality and retention do not fall.

---

## Model answer (about 2 minutes)

> "Tripled usage tells me there's demand, but if we price per seat, every extra task is pure cost, which is how you get from 70% to 52%. So before choosing a fix, I'd find out where the cost is coming from.
>
> First, I'd look at cost per successful task by feature and model, to see whether the cost per task rose or just the volume. I'd look at where tokens go: long context, long outputs, retries, regenerations users throw away. And I'd look at how usage is distributed, because usually a small group of accounts drives most of the cost. I'd want to know if those accounts retain and expand, or if they're on low-priced plans or misusing the product.
>
> Then two sets of levers. On cost: route simple tasks to a smaller model, but only after an evaluation on real tasks shows quality holds; add prompt caching, trim context, cap unnecessary output, cut speculative calls, and renegotiate with the provider at the new volume. On revenue: keep a generous allowance in the seat price and add usage tiers or an AI add-on for heavy users, aimed at the segments where margin is negative.
>
> I'd propose a target like getting back to 65% or more in two quarters, agreed with finance, tracking cost per successful task and margin by plan, with guardrails on quality scores, task success, and churn among heavy users. Every cost change would ship behind an eval gate and an A/B test so we don't save money by losing the users who made usage triple."

---

## Likely follow-up questions to prepare
1. "The cheaper model scores 5% lower on your evals. Do you ship it?" (Depends on which tasks lose quality and whether users notice; route only the tasks where it holds; test the effect on acceptance and retention.)
2. "Sales says usage pricing will hurt deals. How do you handle it?" (Generous included allowance, predictable tiers, data on how few accounts would be affected.)
3. "Ten accounts drive 40% of the inference cost. What do you do?" (Check whether they are profitable and strategic; talk to them; custom plan or committed-use pricing; look for waste in their usage patterns.)
4. "How would you calculate cost per successful task?" (Total inference cost for a feature divided by tasks the user accepted or kept, including retries and discarded generations.)
5. "Should we have seen this coming?" (Yes: cost per task and margin by plan should have been tracked before launch, with alerts on cost per customer.)
