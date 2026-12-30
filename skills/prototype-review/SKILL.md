---
name: prototype-review
description: Examines a working or clickable prototype against the ideal customer's top jobs and the problems discovery found, first with a simulated panel of personas built from the ICP and discovery evidence, then with real users, measuring completion, steps and errors, calibrating the simulation against the real sessions, comparing against the competitor teardown, and stating which discovered problems the prototype solves. Use when a prototype is about to go in front of customers, after a round of user tests, or when deciding whether a prototype is ready to build for real.
---

# Prototype review

A prototype is a question in a form people can touch. The review asks whether it answers the questions discovery raised: does it do the ICP's top jobs better than today's workaround and the competitors, and where does it fail?

## Example and template
See `references/example.md` for a complete worked example (rendered as `assets/example.html`) and use `assets/template.md`. How to build and run the simulated panel is in `references/persona-panel.md`; calibrate it with `scripts/sim_calibration.py`. Findings go to the shared ledger (`references/evidence-ledger.md`) with `stage: prototype`.

## Steps
1. **Load the bar.** The ICP's top jobs, the discovery findings the prototype claims to address, and the competitor's step counts for the same jobs (from `saas-product-teardown`). Write the tasks: one per job, phrased as the customer's goal, not as instructions.
2. **Walk it yourself.** Run every task in a browser as the ICP user. Record completion, steps, clicks, time, errors and where you hesitated. Check empty states, bad input and the back button.
3. **Run the simulated panel.** Build three to five personas from the ICP roles and the discovery findings, each citing the ledger ids it rests on (see `references/persona-panel.md`). Drop any persona the ICP disqualifies. Each persona runs every task in character, through the prototype itself where an agent can, and reports blockers, confusion and what it expected. Log the panel's findings with a `simulation` source and strength `A`.
4. **Fix and re-run.** Fix what the panel found that you agree with, then run the panel again on the new version. The panel is cheap; use it to remove the obvious problems before real people see them.
5. **Run it with people.** With five or more ICP users: give each task, do not help, and record the same measures plus what they expected to happen. Real sessions are the evidence; the panel is not.
6. **Calibrate the panel.** List the panel's issues and the real sessions' issues for the same version, match them, and run `scripts/sim_calibration.py issues.csv`. Report how many real issues the panel caught, by severity and kind, and its false alarms. Feed what it missed back into the personas as findings, so the next run is better, and log the correction.
7. **Score findings.** Each real finding gets a severity: 3 blocks the task or causes a wrong result, 2 slows or confuses, 1 cosmetic. Tie each to the job and to the ledger.
8. **Compare.** For each job: prototype versus today's workaround versus the strongest competitor, on steps, time and completion.
9. **Check the promise.** For each discovery finding the prototype set out to solve: solved, partly solved, not solved or made worse, with the evidence.
10. **Decide.** Ready to build (write it up with `ai-prd`), iterate (list the fixes), or rethink (the job is not being served). Name the next test.

## Deliver it
The steps above are how you work, not the outline of your answer. Write for the person who asked.
- **Answer first.** Open with the recommendation, the one or two numbers behind it, and any decision the reader has to make.
- **Biggest effect first.** If you suggest starting with something smaller, say why.
- **Only what changes a decision or an action.** Give a step that turned up nothing one line, or leave it out. Always keep a risk, limit or failure the reader would be sorry to find out about later.
- **The reader's words.** Replace method terms with plain language, or explain each one once.
- **No firmer than the evidence.** When the facts fit two explanations, give both and say what would settle it.

For a page (an HTML artifact or file), follow `assets/example.html`: copy its `<style>` block, put the answer at the top, then three KPI tiles and an "At a glance" visual showing task results with pass, partial and fail chips and the step comparison against the competitor, then the rest. Components and color rules are in `references/visual-kit.md`. In Markdown, use bracketed labels such as `[HIGH]` and `[PASS]` instead of chips.

## Checks
- Tasks are phrased as customer goals, one per ICP job
- Every persona cites the ledger ids it rests on, and none falls outside the ICP
- Simulated, agent-walk and human findings are reported separately; simulated ones are labeled assumed
- The panel's catch rate and false alarms on real sessions are reported
- Every finding has a severity and a job
- The comparison includes today's workaround, not only competitors
- Each discovery problem is marked solved, partial, not solved or worse

## Common mistakes
- Treating simulated feedback as customer evidence, or skipping real sessions because the panel passed
- Personas invented from intuition instead of built from the ledger
- Testing the features you built instead of the jobs customers have
- Helping participants, then counting the task as completed
- Reporting only what people said they liked
- Judging a prototype on polish instead of whether the job got done
- No decision at the end
