# Interview Coaching: AI Feature Margin Answer

**Role:** Senior PM, AI (B2B writing assistant)
**Question:** "Usage of our AI feature tripled and gross margin fell from 70% to 52%. What do you do?"

## Assumptions

- Pricing is mostly per seat, so revenue did not rise with usage. That is the usual reason margin falls when usage grows; it should be confirmed in the interview.
- 70% and 52% are the product's gross margin, and the drop comes mainly from model inference cost.
- Under those assumptions, with flat revenue: if non-AI cost of revenue is *c* and AI cost is *a*, then *c + a = 30%* of revenue and *c + 3a = 48%*. That gives AI cost going from **about 9% to about 27% of revenue**, with other costs about 21%. This is illustrative arithmetic, not a fact about the company, but it is the kind of quick sizing the interviewer wants to see.

## Score: 1.5 / 5

| Dimension | Score | Why |
|---|---|---|
| Diagnosis before action | 1 / 5 | "Look at the data" comes last and is vague. The fixes are chosen before the cause is known. |
| Quantitative reasoning | 1 / 5 | No sizing of the gap, no cost per request, no target margin. |
| AI cost levers | 2 / 5 | A cheaper model is a real lever, but it's presented as the only one and with no quality check. |
| Pricing / business judgment | 2 / 5 | "Maybe raise prices" names the right area with no plan for B2B contracts, packaging or timing. |
| Structure | 1 / 5 | Three disconnected reactions, not a plan. |
| Customer and quality awareness | 1 / 5 | No thought about whether a cheaper model or a price rise hurts the usage that's driving value. |

## What worked

- You saw both sides of the problem: cost (model choice) and revenue (pricing). Those are the right two halves.
- Recognizing that usage growth is good news is fair. It just shouldn't open the answer when margin fell 18 points.

## What hurt the answer

1. **Order of operations.** Acting first ("switch models, raise prices") and looking at data last tells the interviewer you guess before you diagnose.
2. **"Celebrate."** Usage tripling while revenue stays flat is a pricing and cost problem, not only a success. Leading with celebration reads as missing the point.
3. **Cheaper model with no quality gate.** If the strong model is the reason usage tripled, a blind downgrade can cut both quality and retention. A model change needs an eval on real tasks first.
4. **Pricing with no mechanism.** In B2B you can't just "raise prices": contracts renew annually, and customers react badly to surprises. You need packaging (usage tiers, AI add-on, credits, fair-use limits) and a rollout that respects renewal timing.
5. **No target or timeline.** Without a margin goal (for example, back to 65%+ within two quarters), there's no way to judge whether a plan is enough.
6. **No question about where usage comes from.** Growth is rarely even. A small set of heavy accounts or a feature that fires automatically often explains most of the cost.

## The one improvement to make first

**Lead with a diagnosis that breaks the margin drop into its parts (who and what is driving usage, and cost per request), size it, and only then choose fixes matched to each cause.** Everything else follows from this.

## Stronger answer (model, about 2 minutes spoken)

> "First I'd check one thing: is our pricing per seat? If revenue stayed flat while usage tripled, the arithmetic says AI cost went from roughly 9% of revenue to roughly 27%. So I'm looking to recover about 13 to 18 points, and I'd set a target like back to 65% within two quarters.
>
> **Diagnose before fixing.** I'd break the cost increase down by:
> - *Who:* usage by account and by user. Is it broad, or are the top 5% of accounts driving most of the spend?
> - *What:* which features and triggers. Is it user-initiated drafting, or something that runs automatically, like suggestions on every keystroke or regenerations?
> - *Cost per request:* has it gone up on its own, from longer prompts, bigger context, more retries, or a model change?
> - *Value:* is the extra usage tied to retention and expansion, or is it waste like repeated regenerations and abandoned outputs?
>
> **Then fix by cause.**
> - *Engineering efficiency, no visible change to users:* prompt caching, trimming context, cutting retries, batching non-urgent work.
> - *Model routing, gated by evals:* send simple tasks like rewording and grammar to a smaller model, and keep the strong model for hard drafting. I'd only ship a route if it passes an eval on real customer tasks with no meaningful quality drop.
> - *Product design:* stop or slow automatic triggers that users don't act on, and make costly features something users choose to start.
> - *Pricing and packaging:* move toward a base allowance plus usage tiers or an AI add-on, with fair-use limits for outliers. New customers get it now; existing customers move at renewal with notice, and I'd talk to the heaviest accounts directly.
>
> **Guardrails while doing this:** watch retention, output quality scores and support tickets so I don't save margin by losing the customers who drove the growth. And I'd put cost per active account on the weekly dashboard so this doesn't sneak up again.
>
> The headline for leadership: usage growth proves demand. Our pricing didn't scale with value, and our cost per request wasn't managed. We fix both, in that order of speed."

## Practice drill

Say the sizing aloud in under 30 seconds until it's automatic:

1. State your pricing assumption.
2. Turn the margin change into cost as a percentage of revenue (30% to 48%).
3. Work out the AI share if usage tripled (about 9% to 27%).
4. Name your target and the size of the gap.

## Likely follow-ups to prepare

1. "Your eval shows the smaller model is 4% worse on drafting quality. Do you ship it?"
2. "Our largest customer generates 20% of AI cost. How do you handle them?"
3. "Sales says usage pricing will kill deals. What do you say?"
4. "What would make you decide the margin hit is worth it?"
