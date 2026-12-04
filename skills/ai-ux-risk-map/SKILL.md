---
name: ai-ux-risk-map
description: Map a user's real workflow and find where an AI mistake would cost them time, money or trust, then set how much autonomy the AI gets at each step. Use when scoping an AI feature, reviewing an AI UX, or deciding where a human must stay in the loop.
---

# AI UX risk map

Start from the user's workflow, not from the model. The output is a step-by-step map that says, for every step, what the AI does, what a mistake costs, and how much autonomy the AI is allowed.

## Inputs to gather
- Who the user is and the job they are trying to get done
- The workflow as it happens today, from trigger to finished outcome (ask for a real recent example)
- Where the proposed AI would act, and what data it would see
- Any regulated, financial, safety or reputational exposure

If the user gives only a feature idea, ask for one real example of the work before mapping. Do not invent the workflow.

## Steps
1. **Write the workflow as steps.** One line per step: actor, action, input, output. Mark the steps the AI would touch.
2. **Score each AI step on three costs of a mistake**, using Low / Medium / High:
   - *Time*: how long to notice and fix it
   - *Money*: direct cost or lost revenue
   - *Trust*: damage to the user's confidence, their customer's, or the brand
   Note how a mistake would be *noticed*. A silent, costly mistake is the worst case.
3. **Set an autonomy level per step:**
   - **Suggest**: AI drafts, the person decides
   - **Act with confirmation**: AI acts after an explicit yes
   - **Act and report**: AI acts, the person can undo
   - **Act silently**: only for low-cost, easily reversed steps
   Rule of thumb: any High cost, or any mistake that is hard to notice, is at most *Act with confirmation*.
4. **Design the recovery.** For each AI step: how the user sees what the AI did, how they undo it, and what the AI does when unsure (ask, escalate, or refuse).
5. **Name the trust moments.** The two or three places where the user decides whether to rely on the product. Say what the UX shows there (sources, confidence, a preview, a diff).

## Output
A table: Step | Actor | AI role | Time / Money / Trust cost | How a mistake is noticed | Autonomy level | Recovery. Then a short list of the trust moments and the open questions.

## Checks before finishing
- Every High-cost step has a human checkpoint or a cheap undo
- Every AI step has a visible "what happened" and a way back
- No autonomy level is set without a cost score behind it
