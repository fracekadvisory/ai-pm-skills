---
name: eval-suite
description: Builds evaluations for an AI feature starting from error analysis of real traces, turns the failure types it finds into pass/fail checks, validates any LLM judge against human labels, and gates every prompt, model or retrieval change on the results. Use when shipping or changing an AI feature, writing evals for the first time, or when an AI feature's quality is unclear.
---

# Eval suite

Evals come from looking at real outputs, not from a list of generic metrics. Spend most of the effort on reading traces and naming failures; the test harness is the easy part.

## Example and template
See `references/example.md` for a complete worked example (rendered as `assets/example.html`), and use `assets/template.md` for the structure.

## 1. Write the success criteria
Before any test, write what good means in terms someone could check: specific, measurable, and achievable for current models. "Answers billing questions well" is not a criterion. "Correct refund amount and policy citation on 95% of billing questions; escalates 100% of chargeback disputes" is.

## 2. Error analysis (do this yourself)
1. **Collect traces.** 30 to 100 real or realistic runs: input, retrieved context, tool calls, output. Sample across user types and tasks; if there is no traffic yet, generate inputs along named dimensions (persona × task × difficulty) rather than asking a model for "test cases".
2. **Open coding.** Read each trace and write one plain note on the first thing that went wrong. Do not use a predefined checklist yet. The person who knows the domain should do this, not a model.
3. **Axial coding.** Group the notes into 4 to 8 failure types (for example: wrong policy cited, missed escalation, invented order status, ignored formatting rule). Count each.
4. **Stop when new traces stop producing new failure types.** Then fix the obvious ones (a missing instruction, a bad prompt) before writing tests for them.

## 3. Turn failure types into checks
For each remaining failure type, pick the cheapest reliable grader:
- **Code checks** for anything deterministic: required text, forbidden text, format (regex or schema), escalation flag, tool called or not, numbers within tolerance. Fast and exact; use them first.
- **LLM judge** only for subjective failures (tone, faithfulness to sources, completeness). One judge per failure type, binary pass/fail with a written definition and a few labeled examples. Avoid 1 to 10 scores.
- **Human review** for the highest-stakes categories and for calibrating judges.

Write cases in `cases.example.yaml` format: `category`, `input`, `context`, `must_include`, `must_not_include`, `regex`, `should_escalate`, `rubric`. Cover common tasks, edge cases, should-escalate, should-refuse, and one regression case for every bug fixed.

## 4. Validate every LLM judge
A judge is a model with its own error rate. Before trusting it:
1. Hand-label 50 to 100 outputs pass/fail for that failure type.
2. Split them: a few as examples in the judge prompt, a dev set to tune the prompt on, a held-out test set touched once.
3. Measure on the test set: **TPR** (share of real passes the judge passes) and **TNR** (share of real fails the judge fails). Judges tend to pass too much, so TNR is usually the weak number.
4. Use `scripts/judge_agreement.py labels.csv` to compute both. Do not use the judge for a gate until both are acceptable for the risk (for example ≥ 0.9).
See `references/judge-validation.md` for the label file format and how to correct a measured pass rate for judge error.
5. When a judge's pass rate drives a decision, run the script with `--observed` and `--volume` and quote its corrected rate and counts (bad outputs the judge passes, good ones it fails). Do not work these out by hand: the conversion from rates to counts is where answers go wrong.

## 5. Set pass bars, then run
Agree bars per category before looking at results: for example 95% on common tasks, 100% on should-escalate and should-refuse. Run with `scripts/run_evals.py cases.yaml outputs.json`. For agents or any non-deterministic output, run each case 3 or more times and report the pass rate across trials, not a single run.

## 6. Keep two suites and watch production
- **Regression suite**: cases that already pass. Must stay at 100% on must-pass categories. Runs on every prompt, model, retrieval or tool change, ideally in CI.
- **Capability suite**: hard cases you do not pass yet. Shows progress.
- **Production**: sample live traces weekly, repeat the error analysis, and add new failure types as cases. Track the user signals the evals are meant to predict (escalations, edits, complaints) to check the evals still match reality.

## 7. Reconcile every number
Before finishing, check that the figures agree: the corrected pass rate, the counts per volume, the human pass rate on the labeled set and any range you give must be consistent with each other. If they don't reconcile, an assumption is wrong. Fix it or state the gap; don't present both.

## Deliver it
The steps above are how you work, not the outline of your answer. Write for the person who asked.
- **Answer first.** Open with the recommendation, the one or two numbers behind it, and any decision the reader has to make.
- **Biggest effect first.** If you suggest starting with something smaller, say why.
- **Only what changes a decision or an action.** Give a step that turned up nothing one line, or leave it out. Always keep a risk, limit or failure the reader would be sorry to find out about later.
- **The reader's words.** Replace method terms with plain language, or explain each one once.
- **No firmer than the evidence.** When the facts fit two explanations, give both and say what would settle it.

For a page (an HTML artifact or file), follow `assets/example.html`: copy its `<style>` block, put the answer at the top, then three KPI tiles and an "At a glance" visual showing failure types as a red bar list, the grader check table (TPR and TNR), and the release gate chart against pass bars, then the rest. Components and color rules are in `references/visual-kit.md`. In Markdown, use bracketed labels such as `[HIGH]` and `[PASS]` instead of chips.

## Common mistakes
- Writing test cases from imagination before reading real outputs
- Using a 1 to 10 score or an average across categories, which hides must-pass failures
- Trusting an LLM judge because its scores look reasonable; lenient judges pass bad outputs, and only a measured TNR shows it
- Letting a model do the error analysis; the person who knows the domain must read the traces
- Running each case once on a non-deterministic system
- Treating the suite as done; production keeps producing new failure types

## Output
Success criteria, the failure taxonomy with counts, the case file, judge validation numbers (TPR/TNR per judge), pass bars, a results table by category, the top failure groups, and the decision: ship, fix, or roll back.

## Checks
- Every check traces to a failure type someone saw in real traces
- No LLM judge gates a release without measured TPR and TNR on held-out labels
- Must-pass categories are at 100% before shipping
- Non-deterministic cases were run more than once
- Corrected rates and counts come from `judge_agreement.py`, and every number reconciles

## Scripts
- `scripts/run_evals.py cases.yaml outputs.json` grades recorded outputs against the code checks and prints a pass rate by category. Outputs maps case id to text, or to `{"output": ..., "escalated": bool}`, or to a list of these for multiple trials.
- `scripts/judge_agreement.py labels.csv [--observed RATE --volume N]` computes TPR, TNR and agreement between human and judge labels, the corrected pass rate, and how many bad outputs the judge lets through per N.
