---
name: ai-prototype
description: Scopes and builds a small, working AI prototype with coding agents that a real user can try and the team can inspect, starting with the simplest design that could work, logging every trace, and running error analysis and a first eval set before and after the first user test. Use when turning an AI idea into something testable in days.
---

# AI prototype with coding agents

A prototype is for learning. It should answer one question, be real enough for a user to try on their own work, and be easy to inspect when it fails.

## Example and template
See `references/example.md` for a complete worked example (rendered as `assets/example.html`), and use `assets/template.md` for the structure.

## 1. Scope (one page)
- One user, one specific problem, one workflow
- The question it must answer ("Will support agents send drafted replies for billing questions with light edits?")
- The 2 or 3 signals that answer it, and the threshold that would mean yes
- What it does end to end, in five steps or fewer, and what it deliberately leaves out
- **The simplest design that could work**: one model call with good context before a chain, and a chain before an agent. Note why anything more complex is needed.

## 2. Plan the build for agents
Break it into tasks a coding agent can do and verify alone, for example:
1. Data and retrieval setup, with a few known questions to check retrieval works
2. The model call: prompt, context, output schema, and schema validation
3. A minimal interface the user can actually use
4. Trace logging: input, retrieved sources, prompt version, model, tool calls, output, latency, tokens
5. An escalation path ("I'm not sure, sending to a person")
Give each task acceptance criteria and a test. Keep secrets out of prompts, code and logs; use test data or redact personal data.

## 3. Build
- Start from the model call and 10 to 20 example inputs, then the interface
- Review every agent change before merging; run the tests
- Keep a short decision log: what you chose, what you left out, why

## 4. Make it inspectable
- Every answer can be traced to its input, sources, prompt version and model
- A feedback control (thumbs up or down with a reason), stored with the trace
- Sources shown in the interface when the answer depends on them

## 5. Error analysis, then first evals
Run the prototype on 30 or more realistic inputs and read the traces yourself. Note the first failure in each, group the notes into failure types, and fix the obvious ones. Then turn the remaining failure types into 15 to 30 eval cases, including ones that should escalate (follow `eval-suite`). Run them before the first user sees it.

## 6. Put it in front of a user
Watch them use it on their own work. Note where they hesitate, edit, override or stop trusting it. Read the traces from the session afterwards; the failures users do not mention are in there. Add each new failure as an eval case.

## Visual output
When you can produce a page (an HTML artifact or file), deliver the output as one self-contained page in the style of `assets/example.html`: copy its `<style>` block, lead with three KPI tiles and an "At a glance" visual showing the question and its yes bar, the task board for coding agents, and the pilot result as a stacked bar with KPI tiles, then the full content. See `references/visual-kit.md` for the components and color rules. When you can only write Markdown, keep the same structure and use bracketed text labels such as `[HIGH]` and `[PASS]` instead of chips.

## Common mistakes
- Building an agent or a multi-step chain before trying one good call
- No question and no threshold, so the user test cannot answer anything
- No trace logging, so failures cannot be explained afterwards
- Writing evals before reading the prototype's own outputs
- Asking the user what they think instead of watching them use it on their own work

## Output
The scope page, the task plan with acceptance criteria, the running prototype, the trace log, the failure taxonomy, the eval results, and a learning note: the answer to the question, what changes, and what to test next.

## Checks
- The prototype answers the question in the scope page, with the signals measured
- Every output is traceable
- Evals exist and were run before the user test
- No real personal data or secrets in prompts, code or logs without a reason and protection
