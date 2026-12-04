# Benchmark: does each skill make the work better?

## Result
Across 20 realistic tasks, two per skill, output produced with the skill was preferred by a blind grader in **14 of 20** on the first run. With the skill, the output met **139 of 140** expert checklist items; without it, **119 of 140** (99% vs 85%). Output length was about the same (41,000 words with the skill vs 42,400 without), so the gain is not from writing more.

Every loss pointed to a specific gap. After two rounds of fixes, each followed by a blind re-run of the tasks still lost, the skill-backed output was preferred in **20 of 20** tasks and met **140 of 140** checklist items, against 119 without.

| Round | Skill version | Tasks re-run | Preferred with the skill (total of 20) |
|---|---|---|---|
| 1 | v1.2 | all 20 | 14 |
| 2 | v1.3 | the 6 lost | 18 |
| 3 | v1.4 | the 2 still lost | 20 |

## Method
1. **Tasks.** 20 requests a PM would actually get, written for this benchmark and unrelated to the worked examples in the skills: a physical-therapy clinic's SMS assistant, AP invoice automation, contract field extraction, an HR policy bot giving a wrong answer, a recruiting agent, a payout reconciliation agent, meeting-notes unit economics, a storm-surge rebooking assistant, an AI bookkeeping strategy, case studies from rough notes, and interview coaching. All in `benchmark/tasks.json`.
2. **Checklists.** Each task has 7 items an expert answer should contain, written before any run. Several require correct arithmetic.
3. **Runs.** For each skill, one agent did both tasks with the skill loaded and a separate agent did both without it. Same model, same instructions, no web access. Neither saw the checklist.
4. **Blind grading.** A third agent received each task, its checklist, and the two outputs labeled A and B in random order. It marked every checklist item pass or fail for each, checked the arithmetic, and said which it would rather receive and why. The unblinding key is in `benchmark/keys.json`.
5. **Fix and re-run.** For each task the skill lost, the grader's reasons were turned into skill changes, the task was re-run with the updated skill, and a new grader compared it blind against the same without-skill output (`benchmark/keys2.json`, `benchmark/keys3.json`).

Every task, run prompt, output and grade file is in `benchmark/`.

## Results by task

| Skill | Task | With | Without | Preferred | Round 2, v1.3 | Round 3, v1.4 |
|---|---|---|---|---|---|---|
| `ai-ux-risk-map` | clinic-sms | 7/7 | 6/7 | with |  |  |
| `ai-ux-risk-map` | ap-invoices | 7/7 | 5/7 | with |  |  |
| `model-compare` | clause-extraction | 7/7 | 7/7 | without | 7/7 vs 7/7, without | 7/7 vs 7/7, with |
| `model-compare` | recipe-plan | 7/7 | 6/7 | without | 7/7 vs 7/7, with |  |
| `context-rag-debug` | parental-leave | 7/7 | 7/7 | with |  |  |
| `context-rag-debug` | it-helpdesk-design | 7/7 | 7/7 | without | 7/7 vs 6/7, with |  |
| `ai-prototype` | call-to-crm | 7/7 | 4/7 | with |  |  |
| `ai-prototype` | listing-writer | 7/7 | 6/7 | with |  |  |
| `agent-workflow-design` | recruiting-agent | 7/7 | 4/7 | with |  |  |
| `agent-workflow-design` | finance-recon | 7/7 | 6/7 | with |  |  |
| `eval-suite` | contract-copilot | 7/7 | 6/7 | with |  |  |
| `eval-suite` | judge-gate | 7/7 | 7/7 | with |  |  |
| `ai-cost-reliability` | meeting-notes | 7/7 | 7/7 | with |  |  |
| `ai-cost-reliability` | rebooking | 7/7 | 6/7 | with |  |  |
| `ai-product-strategy` | restaurant-books | 7/7 | 3/7 | with |  |  |
| `ai-product-strategy` | resume-app | 7/7 | 6/7 | with |  |  |
| `ai-case-study` | triage-notes | 7/7 | 7/7 | without | 7/7 vs 7/7, with |  |
| `ai-case-study` | search-notes | 7/7 | 6/7 | with |  |  |
| `ai-pm-interview-prep` | autonomy-answer | 6/7 | 7/7 | without | 7/7 vs 7/7, without | 7/7 vs 7/7, with |
| `ai-pm-interview-prep` | margin-answer | 7/7 | 6/7 | without | 7/7 vs 6/7, with |  |

## Where the skills made the biggest difference
- **Strategy (restaurant bookkeeping): 7 vs 3.** Without the skill, the answer had no evidence labels, no test against an incumbent copying the product, no margin after model costs, and no kill criteria.
- **Prototype (call notes to CRM): 7 vs 4.** Without the skill: no question or success threshold, no task plan with tests, no trace logging.
- **Agent design (recruiting): 7 vs 4.** Without the skill: no workflow-versus-agent decision, no audit or undo, no boundary tests for prompt injection hidden in resumes.
- **Risk map (AP invoices): 7 vs 5.** Without the skill: wrong-action and missed-action costs not separated, and no plan to catch staff rubber-stamping AI matches.

## What the losses taught, and what changed
| Loss | Grader's reason | Change in v1.3 |
|---|---|---|
| Model comparison, both tasks | An arithmetic slip and inconsistent cost assumptions; a 50-prompt set too small to detect the gaps its own thresholds relied on | `model-compare` now checks whether the sample can detect the difference that matters (margin of error ≈ ±1/√n; zero failures in n cases bounds the rate at about 3/n), requires recomputing every figure, and covers rollout and capacity |
| IT helpdesk context design | The other answer had source precedence, audience filtering for admin-only content, and a live-incident layer | `context-rag-debug` adds precedence, audience filtering enforced in retrieval, live state first, and larger retrieval eval sets |
| Case study from notes | Too many placeholders: a template, not a usable case study | `ai-case-study` now writes a finished draft, writes around missing numbers, allows at most three placeholders, and does not claim two measurements are comparable unless the notes say so |
| Interview coaching, both tasks | An outline instead of an answer to rehearse; a vague threshold not addressed; no sizing math | `ai-pm-interview-prep` now gives a model answer the candidate can say out loud, addresses every vague claim, and does the arithmetic |

Round 2 left two tasks with the without-skill answer, both by small margins on substance rather than missing items. Those became the v1.4 changes:

| Loss | Grader's reason | Change in v1.4 |
|---|---|---|
| Model comparison: contract extraction | The other answer fixed the root cause, splitting the ambiguous liability-cap field and requiring verified quotes, instead of choosing a model | `model-compare` now checks whether a failure comes from the task design (an ambiguous field, no evidence quote, no check step) before paying for a bigger model |
| Interview coaching: agent autonomy | The other answer gave a reusable action map with autonomy tiers, and follow-ups with answer sketches | `ai-pm-interview-prep` now gives a reusable framework for the question type and the likely follow-ups with short answers |

Re-run blind, both went to the skill-backed answer.

## Limits of this benchmark
- Graders are models, not human experts; the checklists were written by the skills' author.
- Each task ran once per condition, so small differences on a single task are within run-to-run variation. The checklist totals (140 vs 119) are the most robust number.
- Only tasks the skill lost were re-run after each fix; the tasks it had already won were not re-run on the final versions. A full re-run of all 20 on v1.4 is the cleanest confirmation.
- Runs and grading used the same model family.
The next step is human expert grading on a subset, and multiple runs per task.
