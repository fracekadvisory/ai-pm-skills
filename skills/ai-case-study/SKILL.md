---
name: ai-case-study
description: Packages an AI project into a portfolio case study with the problem, the demo, the failure taxonomy and eval results, the decisions and trade-offs, the guardrails, and a before-and-after showing what failed, what changed and how the improvement was measured, using only real numbers with their baselines. Use when preparing a portfolio entry, a write-up of how an AI feature was built and measured, or an interview story about AI product work.
---

# AI case study

The convincing part of an AI case study is not that it works; it is how you found out where it did not, and what you did about it.

## Example and template
See `references/example.md` for a complete worked example (rendered as `assets/example.html`), and use `assets/template.md` for the structure.

## Inputs
Ask for: the project, the person's role and team, the demo or screenshots, eval results, any production metrics, and one thing that went wrong. Use only what the person provides. Write a finished, usable draft from what they gave you. Where a number is missing, either write around it honestly ("first response time fell to 3.1 hours") or, only if the story needs it, leave one visible placeholder. Never estimate. More than three placeholders means the draft is a template, not a case study; ask for the missing facts instead.

## Structure
1. **At a glance**: role, team, the problem, what you did, the result, in six short lines.
2. **The problem**: who, what it cost them, and how you knew (evidence labeled observed, reported or assumed).
3. **What you built**: the workflow, the architecture in one diagram, why this design rather than a simpler one, and a link or short video of the demo.
4. **How you measured quality**: the success criteria, the failure types found in error analysis, the eval set (size and categories), and how any LLM judge was validated.
5. **Decisions and trade-offs**: two or three calls, each with the options, the choice, what it cost, and what would change your mind.
6. **Before and after**: one failure, its cause (retrieval, reasoning, escalation, cost, UX), what you changed, and the measured effect: eval scores by category, a user outcome, cost or latency. Show the numbers you have; do not round up.
7. **Guardrails**: autonomy levels, permissions, human checkpoints, escalation, and how failures recover.
8. **What's next**: the next test and why.

## Rules
- Real numbers only, each with its baseline, sample size and period. If a number is a company outcome, say what your part was.
- Show the eval table, not just a success claim.
- Include at least one failure. If the notes have none, ask for one rather than inventing it.
- State only what the notes establish: do not call two measurements comparable, or a result causal, unless the notes say so.
- Keep it scannable: the first screen should tell the story.
- No confidential customer data or internal figures without permission; generalize names where needed.

## Deliver it
The steps above are how you work, not the outline of your answer. Write for the person who asked.
- **Answer first.** Open with the recommendation, the one or two numbers behind it, and any decision the reader has to make.
- **Biggest effect first.** If you suggest starting with something smaller, say why.
- **Only what changes a decision or an action.** Give a step that turned up nothing one line, or leave it out. Always keep a risk, limit or failure the reader would be sorry to find out about later.
- **The reader's words.** Replace method terms with plain language, or explain each one once.
- **No firmer than the evidence.** When the facts fit two explanations, give both and say what would settle it.

For a page (an HTML artifact or file), follow `assets/example.html`: copy its `<style>` block, put the answer at the top, then three KPI tiles and an "At a glance" visual showing a case study card with at-a-glance fields and the before / after, plus the rules chips, then the rest. Components and color rules are in `references/visual-kit.md`. In Markdown, use bracketed labels such as `[HIGH]` and `[PASS]` instead of chips.

## Common mistakes
- A success claim with no eval table or baseline
- Company outcomes presented as personal ones
- No failure, which makes the rest less believable
- Rounding numbers up or filling gaps with estimates
- Leading with the architecture instead of the problem and result

## Output
A case study in Markdown (or the format of the user's portfolio site), with the eval table and the before-and-after filled in, and a list of any placeholders the person still needs to fill.
