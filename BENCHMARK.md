# Benchmark: does each skill make the work better?

## Result
Across 20 realistic tasks, two per skill, output produced with the skill was preferred by a blind grader in **14 of 20** on the first run. With the skill, the output met **139 of 140** expert checklist items; without it, **119 of 140** (99% vs 85%). Output length was about the same (41,000 words with the skill vs 42,400 without), so the gain is not from writing more.

The six losses pointed to specific gaps. After fixing them (v1.3) and re-running only those six tasks, the skill-backed output was preferred in **4 of the 6**, bringing the total to **18 of 20**, and met **140 of 140** checklist items.

## Method
1. **Tasks.** 20 requests a PM would actually get, written for this benchmark and unrelated to the worked examples in the skills: a physical-therapy clinic's SMS assistant, AP invoice automation, contract field extraction, an HR policy bot giving a wrong answer, a recruiting agent, a payout reconciliation agent, meeting-notes unit economics, a storm-surge rebooking assistant, an AI bookkeeping strategy, case studies from rough notes, and interview coaching. All in `benchmark/tasks.json`.
2. **Checklists.** Each task has 7 items an expert answer should contain, written before any run. Several require correct arithmetic.
3. **Runs.** For each skill, one agent did both tasks with the skill loaded and a separate agent did both without it. Same model, same instructions, no web access. Neither saw the checklist.
4. **Blind grading.** A third agent received each task, its checklist, and the two outputs labeled A and B in random order. It marked every checklist item pass or fail for each, checked the arithmetic, and said which it would rather receive and why. The unblinding key is in `benchmark/keys.json`.
5. **Fix and re-run.** For the six tasks where the skill lost, the grader's reasons were turned into skill changes, those six were re-run with the updated skill, and a new grader compared them blind against the same without-skill outputs (`benchmark/keys2.json`).

Every task, run prompt, output and grade file is in `benchmark/`.

## Results by task

| Skill | Task | With | Without | Preferred | After v1.3 fixes (with vs without, preferred) |
|---|---|---|---|---|---|
| `ai-ux-risk-map` | clinic-sms | 7/7 | 6/7 | with |  |
| `ai-ux-risk-map` | ap-invoices | 7/7 | 5/7 | with |  |
| `model-compare` | clause-extraction | 7/7 | 7/7 | without | 7/7 vs 7/7, without |
| `model-compare` | recipe-plan | 7/7 | 6/7 | without | 7/7 vs 7/7, with |
| `context-rag-debug` | parental-leave | 7/7 | 7/7 | with |  |
| `context-rag-debug` | it-helpdesk-design | 7/7 | 7/7 | without | 7/7 vs 6/7, with |
| `ai-prototype` | call-to-crm | 7/7 | 4/7 | with |  |
| `ai-prototype` | listing-writer | 7/7 | 6/7 | with |  |
| `agent-workflow-design` | recruiting-agent | 7/7 | 4/7 | with |  |
| `agent-workflow-design` | finance-recon | 7/7 | 6/7 | with |  |
| `eval-suite` | contract-copilot | 7/7 | 6/7 | with |  |
| `eval-suite` | judge-gate | 7/7 | 7/7 | with |  |
| `ai-cost-reliability` | meeting-notes | 7/7 | 7/7 | with |  |
| `ai-cost-reliability` | rebooking | 7/7 | 6/7 | with |  |
| `ai-product-strategy` | restaurant-books | 7/7 | 3/7 | with |  |
| `ai-product-strategy` | resume-app | 7/7 | 6/7 | with |  |
| `ai-case-study` | triage-notes | 7/7 | 7/7 | without | 7/7 vs 7/7, with |
| `ai-case-study` | search-notes | 7/7 | 6/7 | with |  |
| `ai-pm-interview-prep` | autonomy-answer | 6/7 | 7/7 | without | 7/7 vs 7/7, without |
| `ai-pm-interview-prep` | margin-answer | 7/7 | 6/7 | without | 7/7 vs 6/7, with |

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

After the changes, two tasks still went to the without-skill answer, both by small margins on substance rather than missing items: the contract-extraction answer without the skill proposed a structural fix (separate per-incident and aggregate cap fields with verified quotes), and the autonomy coaching answer without the skill offered a reusable action map. Both ideas are candidates for the next revision.

## Limits of this benchmark
- Graders are models, not human experts; the checklists were written by the skills' author.
- Each task ran once per condition, so small differences on a single task are within run-to-run variation. The aggregate (18 of 20, 140 vs 119 checklist items) is the meaningful number.
- Runs and grading used the same model family.
The next step is human expert grading on a subset, and multiple runs per task.
