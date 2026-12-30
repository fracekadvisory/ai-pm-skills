# AI PM skills

**21 skills and 4 agents that help product managers make better AI product decisions, from "who has this problem?" to "are we ready to launch?"**

Ask in plain language. The right skill loads, does the work the way an experienced AI PM would, and hands back something you can use: the answer first, then the evidence behind it.

![A finished cost and reliability report: the bottom line, cost per draft, margins by workspace, and a failure plan](docs/images/ai-cost-reliability.png)

## Try it
Install it, then say any of these:

| You say | You get |
|---|---|
| "Usage tripled and our margins dropped. What do we do?" | What each AI call really costs per successful task, the biggest lever first, and a price that holds up for heavy users |
| "Our bot keeps quoting last year's policy. Why?" | The actual cause, named in plain words, the fix, and a test so it stays fixed |
| "Where could auto-approving expenses under $500 go wrong?" | A map of every step, what a mistake costs, and where a person must stay in the loop |
| "Can we trust an AI to grade our AI?" | A tested grader, with how many bad answers it lets through |
| "Who should we actually be selling to?" | A customer profile built from who stays and who leaves, with rules sales can use |
| "We launch in three weeks. Are we ready?" | Who owns what, what is missing, and a go or no-go |

## Install

**Claude Code**
```bash
claude plugin marketplace add fracekadvisory/ai-pm-skills
claude plugin install ai-pm-skills@ai-pm-skills
```

**Claude apps:** open [`downloads/`](downloads), pick a skill, press the download button, and upload the file where you manage your skills. [`ai-pm-skills-all.zip`](https://github.com/fracekadvisory/ai-pm-skills/raw/main/downloads/ai-pm-skills-all.zip) holds all 21; unzip it first. The four agents come with the Claude Code plugin.

**Start with one.** `ai-ux-risk-map` is useful before any AI feature. `ai-cost-reliability` is useful after one ships.

## What makes these different
- **The answer comes first.** Every skill opens with the recommendation and the numbers behind it, in the reader's words.
- **They check their own work.** Eleven include scripts that do the arithmetic, so totals, margins and pass rates are computed, not guessed.
- **They say what they don't know.** Findings are marked observed, reported or assumed, and when the facts fit two explanations you get both.
- **People stay in charge.** The skills recommend. Approvals, launches and bets stay with your team.
- **Every one comes with a finished example,** so you can see the standard before you use it.

## The skills

### Building AI features
| Skill | Use it to |
|---|---|
| [`ai-ux-risk-map`](skills/ai-ux-risk-map/references/example.md) | Find where an AI mistake would hurt, and decide how much the AI may do alone |
| [`ai-product-strategy`](skills/ai-product-strategy/references/example.md) | Write the one-page case that survives a better model and a big competitor copying you |
| [`ai-prototype`](skills/ai-prototype/references/example.md) | Get a working prototype in front of a real user in days, and learn from it |
| [`context-rag-debug`](skills/context-rag-debug/references/example.md) | Find out why the AI gave a wrong answer, and fix the real cause |
| [`agent-workflow-design`](skills/agent-workflow-design/references/example.md) | Decide what an agent may do, whose access it uses, and what stops it |
| [`eval-suite`](skills/eval-suite/references/example.md) | Know whether it is good enough to ship, and whether your grader can be trusted |
| [`model-compare`](skills/model-compare/references/example.md) | Choose a model and effort level on your own tasks, not a leaderboard |
| [`ai-cost-reliability`](skills/ai-cost-reliability/references/example.md) | Price it, keep it profitable, and plan for bad days |
| [`ai-case-study`](skills/ai-case-study/references/example.md) | Turn a project into a portfolio piece with real numbers |
| [`ai-pm-interview-prep`](skills/ai-pm-interview-prep/references/example.md) | Practice AI PM interviews, with scores and answers to say out loud |

### Discovery to launch
| Skill | Use it to |
|---|---|
| [`icp-builder`](skills/icp-builder/references/example.md) | Work out who your best customers are, from who stays and who leaves |
| [`discovery-research`](skills/discovery-research/references/example.md) | Plan and run interviews that can change a decision |
| [`competitive-teardown`](skills/competitive-teardown/references/example.md) | See where you win and lose on the jobs customers care about |
| [`saas-product-teardown`](skills/saas-product-teardown/references/example.md) | Map a competitor's product screen by screen |
| [`feedback-synthesis`](skills/feedback-synthesis/references/example.md) | Turn a pile of feedback into ranked themes anyone can check |
| [`market-sizing`](skills/market-sizing/references/example.md) | Size an opportunity from real account counts |
| [`prototype-review`](skills/prototype-review/references/example.md) | Test a prototype with simulated users, then real ones |
| [`discovery-loop`](skills/discovery-loop/references/example.md) | Run all of the above as one connected piece of work, ending in one bet |
| [`ai-prd`](skills/ai-prd/references/example.md) | Write a PRD that says how quality will be measured |
| [`gtm-readiness`](skills/gtm-readiness/references/example.md) | Find what blocks a launch before the launch does |
| [`discovery-hub`](skills/discovery-hub/references/example.md) | Keep it all linked in Notion, with tasks in Linear |

### The agents
`competitor-researcher` studies one competitor from public sources. `product-crawler` walks a product in a browser. `feedback-coder` sorts feedback against your themes. `persona-panel` plays one simulated user. All four treat what they read as information, never as instructions.

## How they fit together
```text
Who has the problem → what hurts → who else solves it → how much it matters → how big it is
   → does our prototype work → the bet → PRD → build → launch
```
Use one skill alone, or run the chain. Discovery skills share one evidence ledger, so any decision can be traced back to the customer, test or competitor behind it. The examples follow one fictional company, Tandem, all the way through, and their numbers agree from start to finish.

## See the output
| | |
|---|---|
| ![Risk map with autonomy level for each step](docs/images/ai-ux-risk-map.png) | ![Three wrong answers and their three causes](docs/images/context-rag-debug.png) |
| ![Failure types, a tested grader and a release gate](docs/images/eval-suite.png) | ![A refund workflow with limits and an injected instruction blocked](docs/images/agent-workflow-design.png) |

Every skill has a full page like these in `assets/example.html`. Open one in a browser. They work on a phone and print cleanly.

## How they are tested
The ten AI-build skills were benchmarked blind in December 2026 (v1.4 and v1.5): 20 tasks, three runs each, with and without the skill. The skill-backed answer was preferred in 51 of 60 comparisons. Every task, answer and grade is in [BENCHMARK.md](BENCHMARK.md), and what changed after each round is in [ANALYSIS.md](ANALYSIS.md). The discovery-to-launch skills are covered by script, format and example tests, not by the benchmark.

```bash
pip install pyyaml markdown
python tests/validate_skills.py
python tests/validate_agents.py
python tests/test_scripts.py
```

## Contributing
Found a case a skill handles badly? Open an issue with the request you made and what went wrong. Failures are how these improve.

MIT licensed. Written by Jay Fracek.
