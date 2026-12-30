---
name: ai-prd
description: Writes a PRD for an AI feature that a team or a coding agent can build and test, with every requirement traced to a decision and its evidence, the AI's behavior and autonomy specified step by step, quality written as an eval spec with failure types and pass bars, a cost and latency budget, and a task breakdown in which every task has acceptance criteria and the eval cases that must pass. Use when turning a discovery decision or prototype into a buildable spec for an AI feature, or when an AI PRD says "should be accurate" instead of how accuracy is measured.
---

# AI PRD

A PRD for an AI feature fails in a particular way: it describes what the AI should do and leaves out how anyone will know it does. This PRD treats quality, autonomy and cost as requirements, and ends in tasks that each carry their own test.

## Example and template
See `references/example.md` for a complete worked example (rendered as `assets/example.html`) and use `assets/template.md`. Requirements cite the shared ledger (`references/evidence-ledger.md`); run `discovery-loop` first if no ledger exists.

## Inputs
- The decisions to build (ledger `D-` lines) and the evidence behind them
- The risk map for the workflow (from `ai-ux-risk-map`), if one exists
- Prototype findings and failure types (from `prototype-review` and `eval-suite`)
- Cost and latency limits (from `ai-cost-reliability`) and the price
If an input is missing, write the section as an assumption, add it to the ledger as an `A-` line with a test, and keep going.

## Steps
1. **Problem and bet.** Two short paragraphs: the job, who has it, what it costs today, and the bet. Cite insight and decision ids. No evidence that is not in the ledger.
2. **Scope.** In scope, and out of scope with the reason. Rejected options from the decisions go here, so nobody rebuilds them.
3. **Requirements.** Numbered `R-01`, each one testable and each citing the decision it serves. User-facing behavior first, then data, permissions and integrations.
4. **AI behavior.** For each AI step: inputs and context, output (with a schema where code reads it), what it may do on its own, when it must ask or hand off, and what the user sees when it is unsure or wrong. Take autonomy from the risk map.
5. **Quality as an eval spec.** The failure types (from error analysis or the prototype), the case categories with a pass bar each, the must-pass cases that block release, how each check is graded (code, judge, person), how any LLM judge will be validated against human labels, and the trial count. This section replaces "accurate", "helpful" and "high quality".
6. **Cost and latency.** Budget per task and per customer per month, the latency target, and what happens when a call fails or times out.
7. **Metrics and kill criteria.** The ledger metrics with baselines and targets, the pilot window, and the result that stops the work.
8. **Tasks.** Break the build into tasks of one to three days. Each has an id, what it builds, what it depends on, who does it (engineer, coding agent, designer, PM), acceptance criteria, the eval cases that must pass before it counts as done, and the requirements it covers. Order them so the eval harness and the riskiest integration come first.
9. **Trace check.** Every requirement maps to a decision and at least one task; every task maps to a requirement; every failure type has a check and a task that fixes it.

## Deliver it
The steps above are how you work, not the outline of your answer. Write for the person who asked.
- **Answer first.** Open with the recommendation, the one or two numbers behind it, and any decision the reader has to make.
- **Biggest effect first.** If you suggest starting with something smaller, say why.
- **Only what changes a decision or an action.** Give a step that turned up nothing one line, or leave it out. Always keep a risk, limit or failure the reader would be sorry to find out about later.
- **The reader's words.** Replace method terms with plain language, or explain each one once.
- **No firmer than the evidence.** When the facts fit two explanations, give both and say what would settle it.

For a page (an HTML artifact or file), follow `assets/example.html`: copy its `<style>` block, put the answer at the top, then three KPI tiles and an "At a glance" visual showing the requirement-to-task trace with eval gates, then the rest. Components and color rules are in `references/visual-kit.md`. In Markdown, use bracketed labels such as `[HIGH]` and `[PASS]` instead of chips.

## Checks
- No requirement says "accurate", "fast" or "high quality" without a number and a measurement
- Every requirement cites a decision; every decision in scope has a requirement
- Every failure type has a pass bar, a grader and a task
- Must-pass cases and the release gate are explicit
- Autonomy is stated for each AI step, with the handoff
- Every task has acceptance criteria and eval cases, and the eval harness is an early task
- Cost per task is within the budget at the stated price

## Common mistakes
- A feature list with an "AI" column instead of a behavior spec
- Quality left to "we'll test it" with no bars or cases
- Tasks that end at "implemented" rather than "passes cases X to Y"
- Building the model call first and the eval harness last
- Restating every discovery finding instead of citing the ledger
