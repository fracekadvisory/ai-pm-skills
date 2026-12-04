---
name: eval-suite
description: Build and run evaluations from the tasks users actually bring, including edge cases and situations the product should escalate, with clear pass rules and a baseline to compare every change against. Use when shipping or changing an AI feature, prompt, model or retrieval setup.
---

# Eval suite

## 1. Collect real cases
Pull 30 to 100 examples from real usage, support tickets, logs or the prototype. Cover:
- **Common tasks** (most of the volume)
- **Edge cases** (ambiguous, long, messy, multi-part, other languages)
- **Should escalate** (out of scope, risky, missing information, policy questions)
- **Should refuse** (unsafe or not allowed)
- **Regressions** (every bug you fixed)

## 2. Write each case
Use `cases.example.yaml`. Each case has the input, any context, and the checks:
- `must_include` / `must_not_include`: text that must or must not appear
- `regex`: a pattern the output must match (for format)
- `should_escalate`: true when the right answer is to hand off
- `rubric`: plain-language criteria for a human or model grader

## 3. Decide the pass bar
Per category: for example 95% on common tasks, 100% on should-escalate and should-refuse. Agree the bar before you look at results.

## 4. Run and grade
Record outputs (from the product, or with `scripts/run_evals.py`), then grade. Deterministic checks first; rubric grading by a person or a model, with a person spot-checking model grades.

## 5. Read the failures
Group failures by type (retrieval, reasoning, format, escalation, tone) and fix the biggest group. Use `context-rag-debug` for wrong answers.

## 6. Keep it running
Re-run on every prompt, model or retrieval change. Never ship a change that lowers a must-pass category. Add every new production failure as a case.

## Output
The case file, pass bars, a results table by category, the top failure groups, and the decision: ship, fix, or roll back.

## Script
`scripts/run_evals.py cases.yaml outputs.json` grades recorded outputs against the deterministic checks and prints a pass rate by category. Outputs is a JSON object of case id to output text, with an optional `"escalated": true` per case.
