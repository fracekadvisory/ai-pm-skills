---
name: ai-product-strategy
description: Writes a one-page AI product strategy that explains why the product is worth building, why AI is the right tool, what advantage survives better base models and well-funded copycats, how it makes money after model costs, and what would make the team stop. Use when pitching, prioritizing or reviewing an AI product or feature.
---

# AI product strategy

A strategy is a set of choices backed by evidence, not a feature list. The hardest question for an AI product is what is still ours when the base model gets better and an incumbent copies the feature.

## Example and template
See `references/example.md` for a complete worked example (rendered as `assets/example.html`), and use `assets/template.md` for the structure.

## Inputs
- Who the user is and evidence about the problem (interviews, usage data, tickets, deals lost)
- The current workflow and what it costs the user
- The company's existing assets: data, workflow position, distribution, integrations, brand
If evidence is missing, mark each claim as observed, reported or assumed rather than filling the gap.

## The one page
1. **The user and the job.** Who has the problem, how often, and what it costs them today.
2. **Why AI, and why now.** What AI makes practical that was not before. If a rule, a form or a better search would do, say so and stop.
3. **What makes it ours.** Name the advantage and the mechanism that makes it grow:
   - **Workflow position**: the product is where the work starts, is reviewed and is approved, with integrations, permissions and audit trails that are costly to rebuild.
   - **Data that feeds back**: usage produces labeled outcomes (accepted, edited, escalated, resolved) that measurably improve retrieval, routing, prompts or models. Data that is only stored is not an advantage; say how it flows back and how you will show it improves results.
   - **Distribution**: existing customers, channels or a self-serve loop that reaches users faster than a competitor can.
   - **Domain assets**: tested components, rules, integrations, evaluations, or proprietary content.
   - **Trust**: compliance, an accuracy record, a brand buyers already rely on.
   If the honest answer is "a prompt on a public model," the strategy has to be workflow position or distribution, built fast.
4. **The two stress tests.**
   - *Better model*: if next year's base model does this task out of the box, what do users still need from us?
   - *Incumbent copy*: if the largest player in the space shipped this feature tomorrow, why would users stay?
5. **The product bet.** What you will build first, for whom, and what you will not build.
6. **The trade-offs worth paying for.** Quality vs cost vs speed vs autonomy: which you favor, and why (use `ai-cost-reliability` and `ai-ux-risk-map`).
7. **How it makes money.** The pricing unit (seat, usage, outcome), the margin after model costs at typical and heavy use, and how margin changes as model prices fall.
8. **How we will know.** The user outcome, the business metric, the eval bar, and the leading indicator for the advantage in step 3 (for example share of tasks improved by feedback data, or share of work started inside the product).
9. **Risks and kill criteria.** What would make you stop or change course, stated as observable results with a date.

## Checks
- The advantage survives both stress tests, or the plan says how to build one fast
- The data advantage, if claimed, has a stated feedback mechanism and a metric
- Costs are covered at heavy usage
- There is a human checkpoint wherever a mistake is costly
- Every claim about users is labeled observed, reported or assumed

## Deliver it
The steps above are how you work, not the outline of your answer. Write for the person who asked.
- **Answer first.** Open with the recommendation, the one or two numbers behind it, and any decision the reader has to make.
- **Biggest effect first.** If you suggest starting with something smaller, say why.
- **Only what changes a decision or an action.** Give a step that turned up nothing one line, or leave it out. Always keep a risk, limit or failure the reader would be sorry to find out about later.
- **The reader's words.** Replace method terms with plain language, or explain each one once.
- **No firmer than the evidence.** When the facts fit two explanations, give both and say what would settle it.

For a page (an HTML artifact or file), follow `assets/example.html`: copy its `<style>` block, put the answer at the top, then three KPI tiles and an "At a glance" visual showing a one-page document card with evidence labels, the advantage cards, the two stress tests and the kill criteria, then the rest. Components and color rules are in `references/visual-kit.md`. In Markdown, use bracketed labels such as `[HIGH]` and `[PASS]` instead of chips.

## Common mistakes
- Claiming a data moat for data that is stored but never improves the product
- Calling the model or the prompt the advantage
- Skipping the incumbent-copy test because the incumbent hasn't shipped it yet
- Pricing without modeling heavy-user cost
- Kill criteria with no date or no measurable threshold
