# Interview Coaching: AI Usage vs. Gross Margin

**Role:** Senior PM, AI (B2B writing assistant)
**Question:** "Usage of our AI feature tripled and gross margin fell from 70% to 52%. What do you do?"

## Score: 1.5 / 5 (well below the bar)

| Dimension | Score | Why |
|---|---|---|
| Diagnosis before action | 1/5 | Jumps to fixes. "Look at the data" comes last and has no detail. |
| Quantitative reasoning | 1/5 | No attempt to break down the margin drop or what drives cost. |
| Levers and trade-offs | 2/5 | Names two real levers (cheaper model, pricing) but with no thought for quality, customer reaction or contracts. |
| Business judgment | 1/5 | "Celebrate" reads as missing that an 18-point margin drop is a serious business problem. |
| Structure and communication | 2/5 | Short and ordered, but the order is backwards. |

## What worked

- Recognized that usage growth can be good news. That instinct is worth keeping, because the right answer is not "cut usage."
- Identified the two biggest families of levers: cost per call and price.

## The biggest problem

The answer acts before it understands. Switching to a cheaper model without measuring quality can lose customers. Raising prices without knowing who is driving the cost can punish the wrong customers. And "celebrate" signals the candidate does not see that 18 points of gross margin is a board-level issue for a B2B software company.

## The one improvement to make

**Lead with a diagnosis that breaks the margin drop into its parts, then pick levers based on what the diagnosis shows.** One sentence that sets this up: "Before I change anything, I want to know whether the drop comes from more usage per customer, higher cost per use, or usage that is not paying for itself."

## A quick way to show quantitative reasoning

The candidate does not need exact numbers, but should show they can reason about them. Assumption: revenue stayed roughly flat because customers pay per seat, and only AI inference cost grew with usage.

- Before: cost of revenue = 30% of revenue. Call the AI part A and everything else (hosting, support) N, so N + A = 30.
- After: usage tripled, so AI cost became about 3A, and N + 3A = 48.
- Solve: A = 9, N = 21. AI cost went from about 9% of revenue to about 27%.

Saying this out loud shows the interviewer the problem is concentrated in one line item and gives a target: getting AI cost back to around 12% of revenue would restore roughly a 65% margin. If revenue also grew, the numbers shift, and the candidate should say so and ask.

## Model answer (about 2 minutes spoken)

> "Tripled usage is a good sign if it is valuable usage, but an 18-point margin drop is serious, so I'd treat this as a priority and work through it in three steps.
>
> **1. Diagnose where the cost comes from.** If revenue is mostly flat seat pricing, a rough split suggests AI cost went from about 9% of revenue to about 27%, so this is mostly inference cost. I'd then break it down: cost per request (did prompts get longer, more retries, a more expensive model?), requests per user, and how concentrated usage is. Usually a small share of accounts or a few features drive most of the cost. I'd also check whether heavy usage links to retention and expansion, because that tells me whether this usage is worth paying for.
>
> **2. Pull cost levers that don't hurt quality, and prove it with evals.** Route simple tasks like grammar fixes to a smaller model and keep the strong model for long-form drafting. Cache repeated context, trim what we send in prompts, cap output length where it doesn't help, and cut retries. Before any model change, I'd run it against our eval set and a small live test, measuring acceptance rate of suggestions and edits after generation, not just cost.
>
> **3. Align pricing with usage.** If cost is concentrated in heavy users, I'd add included usage per seat with a higher tier or credits for heavy use, rather than raising prices for everyone. For existing contracts I'd work with sales on renewal timing so we don't surprise customers.
>
> I'd agree a target with finance, for example back to 65% within two quarters, and track cost per successful task, margin by account and by feature, and quality metrics each week, so we can see that cost cuts are not costing us customers."

## Line-by-line fixes

| What they said | Problem | Say instead |
|---|---|---|
| "First I'd celebrate, usage is great." | Signals the margin problem isn't taken seriously. | "Usage growth is good if it's valuable, but an 18-point margin drop needs action now." |
| "Switch to a cheaper model." | Risks quality and churn; no evidence it is the right lever. | "Route by task, cache and trim context, and only change models after evals show quality holds." |
| "Maybe raise prices." | Blunt; may hit light users who aren't the problem. | "Price heavy usage through tiers or credits, timed with renewals." |
| "I'd also look at the data." | Should come first, and needs specifics. | "Break the drop into cost per request, requests per user, and concentration by account and feature." |

## Likely follow-up questions to practice

1. "Your top 5% of accounts drive 60% of AI cost. What do you do?" (Check whether they are profitable overall and whether they expand; fair-use limits or a usage tier; talk to them before changing anything.)
2. "The cheaper model scores 4% lower on your evals. Ship it?" (Depends on which tasks drop and whether users notice; route it only where the drop doesn't matter; test acceptance rate live.)
3. "Sales says raising prices will lose the next three enterprise deals. How do you respond?" (Grandfather or delay for new deals, focus on cost levers first, show unit economics per deal.)
4. "How would you have prevented this?" (Track cost per successful task and margin by feature from launch, with alerts and usage limits designed in.)
