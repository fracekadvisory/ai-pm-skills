# Live build round: case, then prototype

For interviews that pair a product case with building a clickable prototype of your answer using AI. The reported pattern (December 2026): 30 minutes of product case, then 30 minutes to build with AI, ending with a 5-minute demo. You cannot paste a prompt you prepared or dictate; you can paste notes you typed during the interview. Formats change, so confirm the rules with the recruiter.

The idea: **your notes are your prompt.** Everything the AI needs to build your product, rather than invent one, has to be typed on screen by minute 30.

## Time plan
| Minutes | Do |
|---|---|
| 0–2 | Type the six headings while you clarify the question |
| 2–30 | Run the case out loud; fill the headings as decisions are made, not at the end |
| 30–33 | Type the journey and two edge cases; assemble the prompt |
| 33–55 | Build; fix with one-line prompts; stop adding at 52 |
| 55–60 | Demo |

## The notes scaffold (memorize; types in under a minute)
```text
Q:
MISSION:
AUD: a / b / c -> PICK:
PROBLEM:
SOLUTION:
REJECTED:
```
- **Q**: the question in the interviewer's words.
- **MISSION**: one line on why the product exists.
- **AUD**: every audience you considered, then the one you picked and why in five words.
- **PROBLEM**: the picked audience's problem, with when it happens.
- **SOLUTION**: the core idea and the two or three features that deliver it.
- **REJECTED**: every option you turned down. Without this line the AI adds them back.

Type in fragments, not sentences. The AI does not need grammar; it needs every decision.

## The build prompt, in five parts
```text
ROLE: You are a senior product designer and front-end engineer building a clickable prototype for a product review.

CONTEXT: <paste your notes>

JOURNEY: 1. ... 2. ... 3. ... 4. ...

EDGE: 1) ... 2) ...

TASK: Build a single-page clickable prototype of the journey above with realistic sample data. Use only what is in the context. Do not add anything listed under REJECTED. Make each journey step a screen I can click through, and show both edge cases.
```
Role and task are fixed lines: learn them by heart and type them in under 40 seconds each. Journey and edge cases are written at minute 30, from the case you just ran: four or five steps for the picked audience, and the two situations most likely to break the solution.

## One-line fix prompts for the build
- "Keep everything. Change only <X>."
- "Remove <Y>. We rejected it."
- "Step 3 should show <Z> before <W>."
- "Use realistic data for a <picked audience>: names, amounts, dates."
- "Show the edge case where <E> on step <n>."
Never ask the AI to "improve" or "make it better"; it will redesign the product.

## The demo (five minutes, four beats)
1. **The problem** (30 seconds): who has it, when, and what it costs them.
2. **Who it's for** (15 seconds): the audience you picked and the one you turned down.
3. **The journey** (3 minutes): click through it as that user, narrating what they are trying to do, including one edge case.
4. **What I cut** (30 seconds): the rejected options and why, and what you would test first.
Start with the problem, not the screens. If the prototype is incomplete, say what the missing step would do and keep going.

## Practice cases
| # | Case | Mission |
|---|---|---|
| 1 | Help people who just moved to a new city find community | Nobody should feel alone in a new place |
| 2 | Reduce no-shows for local fitness classes | Keep small studios full |
| 3 | Help a household plan shared meals for the week | Make the daily "what's for dinner" easy |
| 4 | Help short-video creators earn from their work | Let creators make a living from what they make |
| 5 | Help a group of friends plan a trip together | Turn the group chat into a plan |
| 6 | Help field service business owners get paid faster | Small operators should not wait weeks for their money |
| 7 | Help support teams handle refund requests | Resolve refunds fast without losing money |
| 8 | Help account managers prepare for renewals | No renewal should be a surprise |
| 9 | Help warehouse leads staff a peak day | The right people on the floor at the right hour |
| 10 | Help product teams turn customer calls into decisions | Every decision traces back to a customer |

## Scoring (1 to 5 each)
- **Notes by minute 30**: all six headings filled; the picked audience and the rejected options are on screen
- **Choice**: one audience and one problem, chosen with a reason
- **Prompt**: the context carries the decisions; journey and edge cases are specific
- **Prototype**: shows the picked journey with realistic data; no features the AI invented or you rejected
- **Demo**: problem first, one edge case shown, under five minutes
Then the single most valuable fix, and a stronger version of one sentence from the demo.
