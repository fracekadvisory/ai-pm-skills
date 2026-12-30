---
name: discovery-research
description: Plans and runs customer discovery that produces evidence rather than opinions, with a research question tied to a decision, recruiting screeners from the ICP, interview guides about past behavior, a session log in the shared evidence ledger, and a readout that separates observed, reported and assumed findings. Use when exploring a problem space, validating an opportunity before building, or preparing interviews.
---

# Discovery research

Discovery exists to change a decision. If no answer would change what the team does next, do not run the study. Ask about what people did, not what they would do: past behavior is evidence, predictions are politeness.

## Example and template
See `references/example.md` for a complete worked example (rendered as `assets/example.html`), use `assets/template.md` for the plan and readout, and log every finding in the shared ledger described in `references/evidence-ledger.md`. For writing the interview guide see `references/interview-guide.md`.

## Steps
1. **Tie it to a decision.** Write the decision ("build returns automation for S1 or not"), the research question, and what result would push each way. Name the riskiest assumption first.
2. **Pick the method.** Interviews for why and how; observation or session recordings for what people actually do; analytics for how many; a fake door or concierge test for whether they will act. Combine at least two where the stakes are high.
3. **Recruit against the ICP.** Write screener questions from the ICP's targeting rules (use `icp-builder`). Recruit some poor fits on purpose to learn the boundary. Aim for 8 to 12 interviews per segment; stop early when new sessions stop adding themes.
4. **Write the guide.** Open with their last real occurrence ("Tell me about the last time…"), walk the steps, the tools, the workarounds, the cost and who else was involved. No pitching until the end, and never "would you use…".
5. **Run and log the same day.** One ledger line per claim, with the interview id, the strength and the job it touches. Keep exact quotes for the claims you will lean on. Note what surprised you separately: surprises are the point.
6. **Synthesize.** Cluster by job and segment with `feedback-synthesis`. Count how many sessions support each finding. Look for contradictions on purpose.
7. **Update the persona seeds.** Add what the sessions taught you to the ICP's persona seeds, with ledger ids, so the simulated panel in `prototype-review` reflects real behavior, including the surprises.
8. **Read out against the decision.** For the decision in step 1: what the evidence says, how strong it is, what is still assumed, and the recommended next step. Include the finding that most surprised the team.

## Deliver it
The steps above are how you work, not the outline of your answer. Write for the person who asked.
- **Answer first.** Open with the recommendation, the one or two numbers behind it, and any decision the reader has to make.
- **Biggest effect first.** If you suggest starting with something smaller, say why.
- **Only what changes a decision or an action.** Give a step that turned up nothing one line, or leave it out. Always keep a risk, limit or failure the reader would be sorry to find out about later.
- **The reader's words.** Replace method terms with plain language, or explain each one once.
- **No firmer than the evidence.** When the facts fit two explanations, give both and say what would settle it.

For a page (an HTML artifact or file), follow `assets/example.html`: copy its `<style>` block, put the answer at the top, then three KPI tiles and an "At a glance" visual showing the decision, the findings with evidence strength and session counts, and the recommendation, then the rest. Components and color rules are in `references/visual-kit.md`. In Markdown, use bracketed labels such as `[HIGH]` and `[PASS]` instead of chips.

## Checks
- The study names the decision it informs
- Questions ask about past behavior, not future intent
- Every finding has a session count and an evidence strength
- At least one finding challenges the team's current belief, or the readout says none did
- Poor-fit participants were included, or the readout says why not

## Common mistakes
- "Would you use this?" and "How much would you pay?" as evidence
- Interviewing only happy customers or only the people sales introduced
- Writing up themes days later from memory
- Counting enthusiasm instead of behavior
- A readout with no recommendation
