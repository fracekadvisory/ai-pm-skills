# PRD: {feature}

**Bottom line.** {the recommendation, and the one or two numbers behind it}

**Decisions needed:** {what the reader must decide, and by when; delete if none}

## 1. Problem and bet
(cite insight and decision ids)

## 2. Scope
In:
Out, and why:

## 3. Requirements
| # | Requirement | Decision |
|---|---|---|

## 4. AI behavior
| Step | Input and context | Output | Autonomy | When unsure or wrong |
|---|---|---|---|---|

## 5. Quality: the eval spec
Failure types:

| Category | Cases | Bar | Grader | Must pass |
|---|---|---|---|---|

Trials per case: … Judge validation: … Release gate: …

## 6. Cost and latency
- Budget per task and per customer:
- Latency target:
- On failure:

## 7. Metrics and kill criteria
| Metric | Baseline | Target |
|---|---|---|
Stop or rethink if:

## 8. Tasks
| # | Task | Depends on | Owner | Size | Eval gate |
|---|---|---|---|---|---|

## 9. Trace check
- Requirements → decisions:
- Tasks → requirements:
- Failure types → checks → tasks:
