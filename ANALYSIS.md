# Analysis: how these skills were checked and what changed

Version 1.0 of these skills was written from working practice and structured around eight AI product competencies (product sense and AI UX, model intuition, context and retrieval, prototyping, agent design, evals, cost and reliability, strategy), plus two career skills. Version 1.1 checks each skill against published guidance from model providers, evaluation practitioners and security standards, and fixes what fell short.

## Method
1. **Format check** against Anthropic's Agent Skills authoring guidance: name and description rules, descriptions that say what the skill does and when to use it in the third person, a SKILL.md under 500 lines, and detail moved into `references/` files loaded only when needed.
2. **Content check** of each skill against the strongest source for its subject (listed below). For each skill: what it already got right, what it missed, and what changed.
3. **Testing.** Every script runs on fixtures in `tests/` with known answers (`python tests/test_scripts.py`). `tests/validate_skills.py` checks every skill's frontmatter and that every file a skill points to exists. Both run in CI on each push.
4. **Trigger tests.** `evals/triggers.json` lists prompts that should and should not load each skill, for checking that descriptions route correctly.

A blind with-versus-without benchmark across 20 tasks is in [BENCHMARK.md](BENCHMARK.md).

## Sources
- Anthropic, *Skill authoring best practices* (Agent Skills docs)
- Anthropic, *Define success criteria and build evaluations* (Claude docs)
- Anthropic, *Demystifying evals for AI agents* (engineering blog)
- Anthropic, *Building effective agents* (engineering blog)
- Anthropic, *Writing effective tools for agents, with agents* (engineering blog)
- Anthropic, *Effective context engineering for AI agents* (engineering blog)
- Anthropic, *Prompt caching* and *Pricing* (Claude docs), for caching and batch economics
- Hamel Husain and Shreya Shankar, *LLM Evals FAQ* and related writing on error analysis and judge validation
- OWASP Top 10 for LLM Applications, *Excessive Agency*, and the prompt-injection entry
- Google PAIR, *People + AI Guidebook* (trust calibration, errors and graceful failure, explainability)
- RAG evaluation literature (RAGAS and survey papers) on context recall, context precision, faithfulness and answer correctness
- Research on LLM-as-judge agreement, including work showing judges identify valid outputs far more reliably than invalid ones
- Public analysis of AI product defensibility (workflow integration, data feedback loops, distribution)

## Findings by skill

### eval-suite (largest change)
- **Had right:** real cases over generic benchmarks, escalate and refuse categories, pass bars set before results, code checks first, regression on every change.
- **Missed:** error analysis. Practitioners consistently put most eval effort into reading traces, open coding the first failure in each, and grouping them into a failure taxonomy before writing tests. v1.0 started with test cases.
- **Missed:** judge validation. v1.0 said "spot-check model grades". The better practice is to measure the judge's true positive and true negative rates against held-out human labels. Published results show judges often pass bad outputs (low TNR), which inflates pass rates.
- **Missed:** multiple trials for non-deterministic output, separate regression and capability suites, and production sampling.
- **Changed:** rebuilt around success criteria → error analysis → checks per failure type → judge validation → pass bars → two suites plus production review. Binary pass/fail judges instead of scales. New `scripts/judge_agreement.py` (TPR, TNR, disagreements, and a corrected pass rate). `run_evals.py` now grades multiple trials per case. New `references/judge-validation.md`.

### context-rag-debug
- **Had right:** the core diagnostic, naming the failure type (coverage, retrieval, ranking, reasoning, escalation) before fixing, which matches how RAG evaluation separates retrieval from generation.
- **Missed:** that more context can make answers worse (attention is finite; long noisy context degrades results), the value of a minimal, non-overlapping toolset and a few canonical examples, and measuring retrieval separately with recall@k and MRR. Also missed the difference between faithfulness (supported by the sources) and correctness (actually right).
- **Changed:** added context overload as a failure type, context budgeting and compaction for long-running agents, a retrieval measurement step, and the faithfulness versus correctness split. New `scripts/retrieval_metrics.py`.

### agent-workflow-design
- **Had right:** permission matrix, reversibility and blast radius, approvals for money and customer contact, limits in code, audit logs, boundary tests.
- **Missed:** "simplest pattern first": most problems need a single call or a fixed workflow, and an agent should be justified. Missed OWASP's three causes of excessive agency (too much functionality, permission and autonomy) as an explicit design lens, avoiding open-ended tools, acting with the user's own scoped credentials, and prompt injection through content the agent reads. Missed tool design for models (clear names, concise responses, actionable errors).
- **Changed:** added the pattern choice, tool design rules, a credentials column in the matrix, an untrusted-input section, step and spend caps, multi-trial boundary tests and grading the system's end state.

### ai-ux-risk-map
- **Had right:** starting from the workflow, scoring mistake cost, autonomy levels tied to cost, recovery design, trust moments.
- **Missed:** the goal is calibrated trust, not maximum trust. Missed telling users what the system cannot do, the different costs of a wrong action versus a missed one, showing reasons only where stakes justify them, and over-reliance as a risk to measure.
- **Changed:** scores both error types and states which the product should prefer, adds a calibrated-trust step and an over-reliance signal, and a path for raising autonomy as evidence comes in.

### model-compare
- **Had right:** own tasks over leaderboards, fixed settings, instruction following scored separately from quality, cost per 1,000 calls, reading failures.
- **Missed:** running each prompt more than once (outputs vary), consistency as its own measure, validating any model grader, and the effect of caching and batch pricing, which can outweigh list-price gaps.
- **Changed:** trials per prompt, a consistency column, judge validation, caching and batch in the cost view, and a re-run trigger. `compare.py` now supports `--trials` and `--summarize` (pass rates, consistency, p50/p95 latency, cost).

### ai-cost-reliability
- **Had right:** cost per call, action and customer, the heavy-user check, latency budgets, a failure table.
- **Missed:** cost per successful task (failures and retries change the real unit cost), prompt caching and batch processing as the first levers, ordering levers by effort, agent step counts, and caps against runaway loops.
- **Changed:** added all of the above. New `scripts/cost_model.py` with a documented input format computes cost per action, per successful task, caching savings, monthly cost and margin by usage level, and break-even usage.

### ai-product-strategy
- **Had right:** why AI and why now, an advantage beyond the model, the check that the advantage survives a better model, labeled evidence.
- **Missed:** the distinction between data that is merely held and data that feeds back into better results, workflow position as the most durable advantage for many products, the incumbent-copy test, and margin as model prices fall.
- **Changed:** two explicit stress tests (better model, incumbent copy), a feedback mechanism and metric required for any data claim, pricing unit and margin trend, and dated kill criteria.

### ai-prototype
- **Had right:** one question, a small scope, agent-sized tasks with acceptance criteria, traces, feedback control, evals before the user test.
- **Missed:** simplest design first, error analysis on the prototype's own traces before writing evals, reading session traces after the user test, and handling personal data in logs.
- **Changed:** added these, plus a success threshold in the scope page.

### ai-case-study and ai-pm-interview-prep
- **Had right:** real numbers only, at least one failure, eval tables, answer frameworks tied to the candidate's own work.
- **Changed:** case studies now include how quality was measured (failure taxonomy, eval set, judge validation) and placeholders instead of estimates for missing numbers. Interview prep adds questions on judge validation, prompt injection, incumbent competition and leadership, interviewer-style follow-ups, and a session summary.

### All skills
- Descriptions rewritten in the third person, each stating what the skill does and when to use it.
- Every skill that produces a deliverable ends with checks to run before finishing.
- Long reference material moved to `references/` files.

## v1.2: worked examples, templates, common mistakes
A checklist says what to do; an example shows what good looks like, and agents follow examples closely. v1.2 adds:
- **A complete worked example per skill**, all on one fictional scenario so the outputs chain: the failure types found in the eval suite drive the context fixes, the context budget drives the cost model, the model comparison drives routing, and the case study cites numbers from all of them. The cost example's figures are checked against the script's output in CI.
- **An output template per skill** in `assets/template.md`.
- **Common mistakes** in every skill: the specific ways this work goes wrong.

## v1.3: fixes from the benchmark
The blind benchmark found six tasks where the skill-backed answer lost. Each loss became a specific change: sample-size checks and recomputing figures in `model-compare`, source precedence and audience filtering in `context-rag-debug`, finished drafts instead of templates in `ai-case-study`, and rehearsable model answers with sizing math in `ai-pm-interview-prep`. Details in BENCHMARK.md.

## v1.4: the last two fixes
`model-compare` now checks whether a failure comes from the task design before paying for a bigger model. `ai-pm-interview-prep` now gives a reusable framework for each question type and the likely follow-ups. Both lost tasks went to the skill on a blind re-run.

## v1.5: diagnosis first, and visual output
`ai-cost-reliability` now diagnoses incidents from data before prescribing, adds a degradation plan, and reconciles every figure; the task it had lost went to the skill in 3 of 3 blind re-runs. Every skill now has a "Visual output" section, a shared visual kit (`references/visual-kit.md`) and its worked example rendered as a visual report (`assets/example.html`), with a Markdown fallback.

## v1.7: reasoning models, and safer agents
Current models reason before answering, bill that reasoning as output, count it toward the output cap, and in several cases reject sampling settings. The skills and agents were reviewed against that and against the rules in `agent-workflow-design`.
- **`model-compare`:** `compare.py` used a 1,024-token cap, which reasoning could use up before any answer appeared. The cap is now 16,000 by default and adjustable; reasoning tokens and the stop reason are recorded; cut-off runs are flagged and kept out of the rates; and effort levels can be compared (`model@low`). The skill no longer asks for a matching temperature.
- **`ai-cost-reliability`:** reasoning tokens are part of the call map, the cost model, the latency budget and the alerts, and effort is a cost lever.
- **Agents:** all four treat what they read as data, not instructions. `competitor-researcher` has a search budget and stopping rules. Script paths are given in full. The matching skills carry the same rule for use without the packaged agents.
- **`context-rag-debug`:** clearer instructions for building the labeled question set.
- **Tests:** `compare.py` runs end to end against a stub API, the cost model is tested with reasoning tokens, `tests/validate_agents.py` checks the agents, and `evals/triggers.json` covers all 21 skills.

## v1.8: the answer first
A blind comparison on Claude Opus 5.6 (four tasks, three runs each) came out close: the skill-backed answer was preferred in 7 of 12. The reasoning was sound, but the losing answers followed the skill's order instead of the reader's needs, ran long, or claimed more than the numbers showed.
- **Every skill** now has a "Deliver it" section: answer first, biggest effect first, only what changes a decision, the reader's words, and no firmer than the evidence. Every example and template opens with a bottom line, and CI checks it.
- **`context-rag-debug`:** new failure types for sources that disagree, facts the AI forgot, and information it should not have shown, each with a plain name. A freshness measure covers what recall misses.
- **`ai-cost-reliability`:** levers are ranked by effect; costs that are not model calls are counted; capacity counts every call against a limit; one assumed volume is no longer enough to rule out a cause.
- **`model-compare`:** bars for both kinds of mistake. The example now applies the skill's own sample-size rule, and its run count is corrected (120 per call type, not 240).
- **`ai-pm-interview-prep`:** the example now gives a spoken two-minute answer, a reusable framework and likely follow-ups, as the skill asks.
- **Pages:** the answer sits at the top, phone layouts no longer cut off, and pages print cleanly.
- **Downloads:** `tools/package_skills.py` builds the `.skill` files in `downloads/`, and CI checks that they match the skills.

## Next steps
1. **Human grading.** Have experienced AI PMs grade a sample of the confirmation run blind.
2. **Real use.** Apply `eval-suite`, `context-rag-debug` and `ai-cost-reliability` to a live feature and record what the skill missed.
3. **Trigger tuning.** Three independent readers, given only the descriptions, routed all 105 prompts in `evals/triggers.json` correctly. Next, test with messier real requests in live sessions.
