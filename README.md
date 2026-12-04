# AI PM skills

Skills for building AI products, written for Claude and other agents that read `SKILL.md` files. Each skill is a working method, not a lecture: it asks for the right inputs, walks the steps and produces something you can use.

| Skill | Use it to |
|---|---|
| `ai-ux-risk-map` | Map a workflow, find where AI mistakes cost time, money or trust, and set autonomy per step |
| `model-compare` | Compare models on your own tasks: instructions, quality, tokens, latency, cost |
| `context-rag-debug` | Design context and retrieval, and tell retrieval failures from reasoning failures |
| `ai-prototype` | Scope and build a small, inspectable prototype with coding agents |
| `agent-workflow-design` | Decide an agent's tools, permissions, approvals and handoffs |
| `eval-suite` | Build evals from real tasks, edge cases and escalations, and gate every change |
| `ai-cost-reliability` | Unit economics, latency budgets and failure recovery for model calls |
| `ai-product-strategy` | A one-page case for why the product is worth building and hard to copy |
| `ai-case-study` | Package a project into a portfolio case study with a before and after |
| `ai-pm-interview-prep` | Practice AI PM interviews with feedback |

## Install

**Claude Code**
```bash
claude plugin marketplace add fracekadvisory/ai-pm-skills
claude plugin install ai-pm-skills@ai-pm-skills
```

**Claude apps**: upload the `.skill` file for each skill from Settings, or copy a skill folder into your skills directory.

## How they fit together
A typical AI feature runs through them in order: risk map, strategy, prototype, context design, agent workflow, evals, model comparison, cost and reliability, then the case study.

## License
MIT. Written by Jay Fracek.
