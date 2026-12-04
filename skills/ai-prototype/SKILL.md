---
name: ai-prototype
description: Scope and build a small, working AI prototype with coding agents that a real user can try and that the team can inspect, with logging and a first set of evals. Use when turning an AI idea into something testable in days.
---

# AI prototype with coding agents

A prototype is for learning. It should be small, real enough for a user to try, and easy to inspect when it fails.

## 1. Scope (one page)
- One user, one specific problem, one workflow
- What the prototype does end to end, in five steps or fewer
- What it deliberately leaves out
- The question it must answer ("Will support agents accept drafted replies for billing questions?")
- How you will know: the 2 or 3 signals you will watch

## 2. Plan the build for agents
Break it into independent tasks an agent can do and verify alone, for example:
1. Data and retrieval setup
2. The model call with prompt, context and output schema
3. A minimal interface the user can actually use
4. Logging of every input, retrieved source, output, latency and cost
5. An escalation path ("I'm not sure, sending to a person")
Give each task acceptance criteria and a test. Keep secrets out of prompts and code.

## 3. Build
- Start from the model call and the eval cases, then the interface
- Review every agent change before merging; run the tests
- Keep a decision log of anything you chose not to do

## 4. Make it inspectable
- Log traces so any answer can be explained: input, sources, prompt version, model, output
- Add a feedback control (thumbs up or down with a reason)
- Show sources in the interface when the answer depends on them

## 5. First evals
Create 15 to 30 cases from real examples, including edge cases and ones that should escalate (use the `eval-suite` skill). Run them before the first user sees it.

## 6. Put it in front of a user
Watch them use it on their own work. Note where they hesitate, override or stop trusting it. Fix the failures that matter most, and record one trade-off you made.

## Output
The scope page, the task plan with acceptance criteria, the running prototype, the trace log, the eval results, and a short learning note: what we learned, what changes, what we will test next.
