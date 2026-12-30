---
name: discovery-loop
description: Runs the full discovery chain as one connected loop, from ideal customer profile to discovery research, competitive and hands-on product teardowns, feedback synthesis and prototype review, coordinating parallel agents and keeping one evidence ledger that traces sources to findings, insights, tensions, decisions and metrics, then produces an opportunity map and a decision record showing which problems are proven, who has them, where competitors fall short, what the prototype solved and what to bet on next. Use when exploring a new product or market end to end, or when the team needs one connected view instead of separate research documents.
---

# Discovery loop

Separate research documents drift apart: the ICP says one thing, the competitive deck another, and the prototype is judged on neither. The loop connects them through one evidence ledger, a chain from sources to findings, insights, tensions, decisions and metrics, so every recommendation can be traced to the customer, the competitor or the test behind it, and every source forward to what it changed.

## Example and template
See `references/example.md` for a complete worked example (rendered as `assets/example.html`) and use `assets/template.md` for the opportunity map and decision record. The ledger format is in `references/evidence-ledger.md`, and `evidence.example.jsonl` is the full ledger behind the example. Validate a ledger with `scripts/evidence.py evidence.jsonl`, and trace one decision with `--trace D-02`.

## The loop
| Stage | Skill | Feeds the next stage with |
|---|---|---|
| 1. Who | `icp-builder` | Segments, roles, jobs, triggers, screener |
| 2. What hurts | `discovery-research` | Observed and reported problems per job |
| 3. Who else | `competitive-teardown` | Jobs-by-competitor matrix, switching costs |
| 4. How they do it | `saas-product-teardown` | Flow step counts, plan gates, gaps |
| 5. How much it matters | `feedback-synthesis` | Ranked themes linked to jobs |
| 6. Does ours work | `prototype-review` | Solved, partial and unsolved problems |
| 7. What next | this skill | The opportunity map, the decision record and the next bet |
| 8. Build it | `ai-prd` | Requirements, eval spec and tasks traced to the decisions |

Stages 3, 4 and 5 can run in parallel once stage 1 exists. Loop back to stage 1 when the evidence splits or moves a segment.

## Before the first stage
Write the questions the work must answer as `Q-` lines, from the brief and the decision at stake. Coverage is checked against them at the end, so a question nobody answered cannot slip through.

## Coordinating agents
- Give each agent one stage and the same frame: the decision, the ICP segments and job ids, and the ledger rules. Agents append to the ledger; only the coordinator renumbers or merges.
- Run one research agent per competitor and one browser agent per product walk. Merge their findings into the ledger with sources and dates.
- After each stage, run `scripts/evidence.py` and fix errors before moving on: unknown ids, duplicate sources, thin insights, decisions with no evidence or no rejected option.
- Log each prompt that shaped the work as a `P-` line, with what a person checked and anything the agent got wrong. Agent mistakes caught by the walk or by a person are evidence about your process; keep them.
- Simulated feedback (a persona panel) is logged with strength `A` and can never carry a decision on its own.
- Keep people in the decisions: the coordinator recommends; the team chooses the bet.

## The opportunity map
For each ICP job, one row:
- **Problem** and how strongly it is proven (count of `O`, `R` and `A` entries)
- **Who** has it (segment, role) and the trigger
- **Today's answer** (workaround) and **the best competitor**, with their step counts
- **Our prototype**: solved, partial or not yet
- **Size of the prize**: frequency and severity from synthesis
- **The bet**: build, test further or drop, with the next test and the signal that would change the call

## The decision record
For each decision: the call, what it rejected and why, the tension it settles, the trade-off accepted, the evidence by strength (from `scripts/evidence.py`), the assumptions it still depends on, the metric that shows whether it worked, and what would change your mind.

Close with the one bet you would make now, the evidence it rests on, and the riskiest assumption left. Then hand the decisions to `ai-prd`.

## Deliver it
The steps above are how you work, not the outline of your answer. Write for the person who asked.
- **Answer first.** Open with the recommendation, the one or two numbers behind it, and any decision the reader has to make.
- **Biggest effect first.** If you suggest starting with something smaller, say why.
- **Only what changes a decision or an action.** Give a step that turned up nothing one line, or leave it out. Always keep a risk, limit or failure the reader would be sorry to find out about later.
- **The reader's words.** Replace method terms with plain language, or explain each one once.
- **No firmer than the evidence.** When the facts fit two explanations, give both and say what would settle it.

For a page (an HTML artifact or file), follow `assets/example.html`: copy its `<style>` block, put the answer at the top, then three KPI tiles and an "At a glance" visual showing the loop with ledger counts per stage and the opportunity map rows with evidence-strength bars, then the rest. Components and color rules are in `references/visual-kit.md`. In Markdown, use bracketed labels such as `[HIGH]` and `[PASS]` instead of chips.

## Checks
- `scripts/evidence.py` passes with no errors, and every `Q-` line is answered
- Every row of the opportunity map cites ledger ids
- Every decision names what it rejected, its trade-off and what would change your mind
- Each job shows how much of its support is observed versus assumed
- Competitor and prototype step counts are for the same job
- The recommended bet names its riskiest remaining assumption and next test

## Common mistakes
- Running the stages as separate projects with separate conclusions
- Letting agents rewrite the ledger instead of appending to it
- Recommending from assumed evidence without saying so
- Skipping the loop back when the ICP turns out to be wrong
- An opportunity map with no single recommended bet
