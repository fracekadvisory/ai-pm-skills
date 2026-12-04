# AI PM skills

How I run AI product work, packaged as ten skills an AI agent can follow, then measured. Each skill encodes a decision AI PMs often get wrong: where a person must stay in the loop, whether to trust an AI judge, what a feature really costs per successful task, what an agent may do on its own. I benchmarked them blind against the same model working without them: the skill-backed answer was preferred in 51 of 60 comparisons. The results, the method and the limits are in [BENCHMARK.md](BENCHMARK.md).

Skills for building AI products, written for Claude and other agents that read `SKILL.md` files. Each skill is a working method: it asks for the right inputs, walks the steps, and produces something you can use, with checks to run before calling it done. Four include scripts that do the arithmetic.

| Skill | Use it to | Script |
|---|---|---|
| `ai-ux-risk-map` | Map a workflow, score wrong-action and missed-action costs, set autonomy per step, design for calibrated trust | |
| `model-compare` | Compare models on your own tasks over several trials: instructions, quality, consistency, latency, cost | `compare.py` |
| `context-rag-debug` | Design context and retrieval, measure retrieval separately, and name the failure type before fixing | `retrieval_metrics.py` |
| `ai-prototype` | Scope and build a small, inspectable prototype with coding agents, with error analysis before the first user | |
| `agent-workflow-design` | Choose workflow vs agent, then set tools, credentials, permissions, approvals and injection defenses | |
| `eval-suite` | Error analysis first, checks per failure type, LLM judges validated against human labels, gates on every change | `run_evals.py`, `judge_agreement.py` |
| `ai-cost-reliability` | Cost per successful task and per customer, caching and batch levers, latency budgets, failure recovery | `cost_model.py` |
| `ai-product-strategy` | A one-page case that survives a better base model and an incumbent copying you | |
| `ai-case-study` | Package a project into a portfolio case study with evals and a before and after | |
| `ai-pm-interview-prep` | Practice AI PM interviews with follow-ups and scored feedback | |

## Worked examples
Every skill ships with `references/example.md`, a complete output for one running scenario: Reply Assist, an AI reply-drafting feature at a fictional helpdesk company. Read them in order and you see one feature go from risk map to strategy, prototype, evals, context fixes, agent design, model choice, unit economics and the final case study, with numbers that agree across all ten. Each skill also has `assets/template.md`, the shape its output should take.

| Step | Example |
|---|---|
| 1 | [Risk map](skills/ai-ux-risk-map/references/example.md) |
| 2 | [Strategy](skills/ai-product-strategy/references/example.md) |
| 3 | [Prototype](skills/ai-prototype/references/example.md) |
| 4 | [Eval suite](skills/eval-suite/references/example.md) |
| 5 | [Context and RAG debugging](skills/context-rag-debug/references/example.md) |
| 6 | [Agent workflow (refunds)](skills/agent-workflow-design/references/example.md) |
| 7 | [Model comparison](skills/model-compare/references/example.md) |
| 8 | [Cost and reliability](skills/ai-cost-reliability/references/example.md) |
| 9 | [Case study](skills/ai-case-study/references/example.md) |
| 10 | [Interview practice](skills/ai-pm-interview-prep/references/example.md) |

## Does it help? Benchmarked, blind
All 20 tasks run three times with and three times without the skill, each pair graded blind against a 7-point expert checklist. With the skill: 420 of 420 checklist items met (100%) vs 395 (94%) without. The skill-backed answer was preferred in 51 of 60 comparisons and won the majority of runs on all 20 tasks. Every task, output and grade is published. See [BENCHMARK.md](BENCHMARK.md).

## Visual output
Each skill can deliver its output as a finished visual report: headline numbers, an at-a-glance chart, then the full work. Open any `skills/<skill>/assets/example.html` to see one, or `docs/live-test/clinic-risk-map.html` for an unedited output from a fresh agent given only the risk-map skill and a new task. The shared components and color rules are in each skill's `references/visual-kit.md`; `tools/build_examples.py` rebuilds the example pages from the worked examples.

## How they were checked
See [ANALYSIS.md](ANALYSIS.md): each skill reviewed against published guidance from Anthropic, evaluation practitioners, OWASP and Google PAIR, with what changed and why. Scripts are tested on fixtures, and every skill's format is validated in CI.

```bash
pip install pyyaml
python tests/validate_skills.py
python tests/test_scripts.py
```

## Install

**Claude Code**
```bash
claude plugin marketplace add fracekadvisory/ai-pm-skills
claude plugin install ai-pm-skills@ai-pm-skills
```

**Claude apps**: upload the `.skill` file for a skill from the releases page in Settings, or copy a skill folder into your skills directory.

## How they fit together
A typical AI feature runs through them in order: risk map, strategy, prototype, context design, agent workflow, evals, model comparison, cost and reliability, then the case study.

## License
MIT. Written by Jay Fracek.
