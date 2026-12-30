---
name: ai-ux-risk-map
description: Maps a user's real workflow, scores where an AI mistake would cost time, money or trust (separately for wrong actions and missed actions), sets how much autonomy the AI gets at each step, and designs how the product shows confidence, limits and recovery so users trust it the right amount. Use when scoping an AI feature, reviewing an AI UX, or deciding where a human must stay in the loop.
---

# AI UX risk map

Start from the user's workflow, not from the model. The goal is not maximum trust; it is calibrated trust: users rely on the AI where it is reliable and check it where it is not.

## Example and template
See `references/example.md` for a complete worked example (rendered as `assets/example.html`), and use `assets/template.md` for the structure.

## Inputs to gather
- Who the user is and the job they are trying to get done
- The workflow as it happens today, from trigger to finished outcome (ask for a real recent example)
- Where the proposed AI would act, and what data it would see
- Any regulated, financial, safety or reputational exposure

If the user gives only a feature idea, ask for one real example of the work before mapping. Do not invent the workflow.

## Steps
1. **Write the workflow as steps.** One line per step: actor, action, input, output. Mark the steps the AI would touch.
2. **Score both kinds of mistake for each AI step**, Low / Medium / High on time, money and trust:
   - *Wrong action* (false positive): the AI does or says something it should not have.
   - *Missed action* (false negative): the AI fails to catch, flag or do something it should have.
   These usually differ. A fraud flag that fires wrongly costs a little friction; one that misses costs money. Decide which error the product should prefer, and say so.
3. **Note how each mistake is noticed.** A silent, costly mistake is the worst case.
4. **Set an autonomy level per step:**
   - **Suggest**: AI drafts, the person decides
   - **Act with confirmation**: AI acts after an explicit yes
   - **Act and report**: AI acts, the person can undo
   - **Act silently**: only for low-cost, easily reversed steps
   Rule: any High cost, or any mistake that is hard to notice, is at most *Act with confirmation*. Autonomy can increase later, step by step, as eval and production data show the error rate is low.
5. **Design the recovery.** For each AI step: how the user sees what the AI did, how they undo it, and what the AI does when unsure (ask, escalate, or refuse).
6. **Design for calibrated trust.**
   - *Set expectations up front*: say what the AI does well and what it cannot do, in the product, at the point of use.
   - *Show the basis* where stakes are high: sources, the data used, or a short reason. Skip explanations where they add friction and no decision depends on them.
   - *Show uncertainty* only in a form that changes what the user does (for example "check these two fields"), not a raw confidence number.
   - *Make errors cheap*: easy correction, and the correction feeds back into the product.
7. **Name the trust moments.** The two or three places where the user decides whether to rely on the product. Say what the UX shows there (sources, a preview, a diff, a limit statement).
8. **Watch for over-reliance.** Pick the signal that would show users rubber-stamping (acceptance rising while edit time falls and downstream errors rise) and how it will be measured.

## Deliver it
The steps above are how you work, not the outline of your answer. Write for the person who asked.
- **Answer first.** Open with the recommendation, the one or two numbers behind it, and any decision the reader has to make.
- **Biggest effect first.** If you suggest starting with something smaller, say why.
- **Only what changes a decision or an action.** Give a step that turned up nothing one line, or leave it out. Always keep a risk, limit or failure the reader would be sorry to find out about later.
- **The reader's words.** Replace method terms with plain language, or explain each one once.
- **No firmer than the evidence.** When the facts fit two explanations, give both and say what would settle it.

For a page (an HTML artifact or file), follow `assets/example.html`: copy its `<style>` block, put the answer at the top, then three KPI tiles and an "At a glance" visual showing the risk map table with cost chips for wrong and missed actions and an autonomy pill per step, then the autonomy ladder, then the rest. Components and color rules are in `references/visual-kit.md`. In Markdown, use bracketed labels such as `[HIGH]` and `[PASS]` instead of chips.

## Common mistakes
- Mapping the feature instead of the user's workflow, so the risky steps around the AI (lookups, handoffs, sends) are missed
- Scoring only wrong actions; missed actions (an escalation not raised) are often the costlier error
- Treating a confirm button as a safeguard when errors look like correct text; people approve without reading
- Showing confidence percentages that do not change what the user does
- Setting autonomy once and never revisiting it as evidence comes in

## Output
A table: Step | Actor | AI role | Wrong-action cost | Missed-action cost | How noticed | Autonomy | Recovery. Then the trust moments with what each shows, the stated limits, the over-reliance signal, and open questions.

## Checks
- Every High-cost step has a human checkpoint or a cheap undo
- Every AI step has a visible "what happened" and a way back
- Both error types were scored, and the preferred error is stated
- The product tells users what it cannot do
- No autonomy level is set without a cost score behind it
