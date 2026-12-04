---
name: agent-workflow-design
description: Design an AI agent's workflow by deciding which tools it can use, what each tool may do, and when a human must approve or take over, producing a permission matrix and escalation rules. Use when building an agent that acts in real systems or on a customer's behalf.
---

# Agent workflow design

## 1. Define the job
- The workflow the agent completes, from trigger to done
- Who the agent acts for, and whose data it touches
- What "done" looks like, and what a bad outcome looks like

## 2. List the tools
For each tool (API, database, email, payments, booking):
- What it can read and what it can change
- Whether the change can be undone, and how
- The blast radius: one record, one customer, many customers, money

## 3. Permission matrix
| Tool | Read | Write | Limit | Approval needed | Undo |
Rules of thumb:
- Read freely within the user's scope; never across customers
- Writes that are reversible and low-cost: allowed, logged
- Writes that move money, contact customers, delete data or affect many records: human approval
- Put hard limits in code (amounts, counts, rate limits), not only in the prompt

## 4. Human handoffs
Decide, for each step:
- **Approve**: the agent prepares, a person confirms (show exactly what will happen)
- **Take over**: the agent stops and hands a person the full context
- **Escalate**: the agent is unsure, sees a conflict, or hits a limit
Write the escalation triggers explicitly: low confidence, missing information, policy conflict, unusual amount, user frustration, repeated failure.

## 5. State and audit
- Every action is logged with who asked, what the agent saw, what it did, and the result
- The user can see what the agent did and reverse what is reversible
- Failures leave the system in a known state; retries are safe to repeat

## 6. Test it
Add eval cases for each permission boundary and each escalation trigger, including attempts to make the agent exceed its scope.

## Output
The workflow, the permission matrix, the handoff and escalation rules, the audit design, and the eval cases that prove the boundaries hold.
