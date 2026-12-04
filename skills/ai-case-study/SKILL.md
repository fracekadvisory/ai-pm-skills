---
name: ai-case-study
description: Package an AI project into a portfolio case study with the problem, the demo, eval results, the decisions and trade-offs, and a before-and-after showing what failed, what changed and how the improvement was measured. Use when preparing a portfolio entry, a launch write-up or an interview story.
---

# AI case study

## Structure
1. **At a glance**: role, team, the problem, what you did, the result, in six short lines.
2. **The problem**: who, what it cost them, and how you knew (evidence, labeled as observed, reported or assumed).
3. **What you built**: the workflow, the architecture in one diagram, and a link or short video of the demo.
4. **Decisions and trade-offs**: two or three calls, each with the options, the choice, what it cost, and what would change your mind.
5. **Before and after**: one thing that failed, what you changed, and how you measured the improvement (eval scores by category, user outcome, cost or latency). Show the numbers you have; do not round up.
6. **Guardrails**: permissions, human checkpoints, escalation, and how failures recover.
7. **What's next**: the next test and why.

## Rules
- Real numbers only, with their baseline and period. If a number is a company outcome, say what your part was.
- Show the eval table, not just a success claim.
- Include at least one failure. It is the most convincing part.
- Keep it scannable: the first screen should tell the story.

## Output
A case study in Markdown (or the format of the user's portfolio site), with the eval table and the before-and-after section filled in.
