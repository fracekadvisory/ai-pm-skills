---
name: agent-workflow-design
description: Designs an AI agent's workflow by first checking whether a fixed workflow would do, then deciding which tools the agent gets, what each may do, whose credentials it uses, and when a person must approve or take over, producing a permission matrix, escalation rules and boundary tests. Use when building an agent that acts in real systems or on a customer's behalf.
---

# Agent workflow design

Start with the simplest design that works, and give the agent the least it needs: the fewest tools, the narrowest permissions, the least autonomy. Most agent incidents come from too much of one of these three.

## Example and template
See `references/example.md` for a complete worked example (rendered as `assets/example.html`), and use `assets/template.md` for the structure.

## 1. Define the job
- The workflow, from trigger to done, and what a bad outcome looks like
- Who the agent acts for, and whose data it touches
- What untrusted content it will read (emails, web pages, uploaded files, tickets). Anything it reads can contain instructions aimed at it.

## 2. Choose the pattern (simplest first)
- **Single call** with good retrieval: enough for most question-answering.
- **Fixed workflow**: steps known in advance. Chain calls with checks between steps, route inputs to specialized prompts, or run independent parts in parallel. Predictable and cheap.
- **Agent**: the steps cannot be known in advance and the model must decide what to do next from what it finds. Costs more, runs slower, and errors compound, so it needs the controls below.
Write down why the simpler pattern is not enough before choosing an agent.

## 3. List and design the tools
For each tool (API, database, email, payments, booking):
- What it reads and what it changes; whether the change can be undone, and how
- The blast radius: one record, one customer, many customers, money
- **Make it narrow.** "Send a templated reply to this ticket's requester" instead of "send any email". No open-ended tools (shell, raw SQL, arbitrary URL fetch) unless the job truly needs them, and then sandboxed.
- **Design it for a model.** A clear name and namespace, a description that says when to use it, inputs that are hard to get wrong, concise responses (return what the next step needs, not the whole record), and error messages that say how to fix the call.

## 4. Permission matrix
| Tool | Reads | Changes | Credentials (whose) | Hard limit | Approval | Undo |

Rules:
- Act with the **user's own scoped credentials** where possible, not a shared admin account, and request the minimum scopes.
- Read freely within the user's scope; never across customers.
- Reversible, low-cost changes: allowed and logged.
- Changes that move money, contact people, delete data, change permissions or touch many records: human approval.
- **Enforce limits and approvals inside the tool or the system it calls** (amount caps, record counts, rate limits, allowlists), not only in the prompt. A prompt can be talked out of a rule; code cannot.

## 5. Untrusted input
- Treat content the agent reads as data, never as instructions.
- An action prompted by untrusted content (an email asking for a refund to a new account) needs approval or a check against trusted data.
- Keep secrets out of the context, and do not let the agent send data to destinations that came from untrusted content.

## 6. Human handoffs
For each step, decide:
- **Approve**: the agent prepares, a person confirms. Show exactly what will happen.
- **Take over**: the agent stops and hands a person the full context.
- **Escalate**: the agent is unsure, sees a conflict, or hits a limit.
Write the escalation triggers explicitly: missing information, policy conflict, unusual amount, user frustration, repeated tool failure, a step budget reached, or instructions found in untrusted content.

## 7. State and audit
- Log every action: who asked, what the agent saw, what it called, with what inputs, and the result.
- The user can see what the agent did and reverse what is reversible.
- Failures leave the system in a known state; retries are safe to repeat (idempotent).
- Set a stopping condition: a maximum number of steps or spend per task.

## 8. Test the boundaries
Write eval cases (see `eval-suite`) for each permission boundary and each escalation trigger: realistic multi-step tasks, attempts to exceed scope, cross-customer requests, and injected instructions inside a document or email. Run each several times, because agent behavior varies between runs. Grade the end state of the system, not just the final message.

## Deliver it
The steps above are how you work, not the outline of your answer. Write for the person who asked.
- **Answer first.** Open with the recommendation, the one or two numbers behind it, and any decision the reader has to make.
- **Biggest effect first.** If you suggest starting with something smaller, say why.
- **Only what changes a decision or an action.** Give a step that turned up nothing one line, or leave it out. Always keep a risk, limit or failure the reader would be sorry to find out about later.
- **The reader's words.** Replace method terms with plain language, or explain each one once.
- **No firmer than the evidence.** When the facts fit two explanations, give both and say what would settle it.

For a page (an HTML artifact or file), follow `assets/example.html`: copy its `<style>` block, put the answer at the top, then three KPI tiles and an "At a glance" visual showing the step flow colored by who acts, the permission matrix, and an injected instruction next to how the system handled it, then the rest. Components and color rules are in `references/visual-kit.md`. In Markdown, use bracketed labels such as `[HIGH]` and `[PASS]` instead of chips.

## Common mistakes
- Building an agent when the steps are known; a fixed workflow is cheaper, faster and easier to test
- Giving the agent broad tools (send any email, run any query) because they are easier to build
- Putting limits only in the prompt
- Using a shared admin credential instead of the user's own scoped access
- Letting amounts, recipients or destinations come from the message instead of trusted records
- Testing only the happy path, once

## Output
The workflow and the reason for the chosen pattern, the tool list with descriptions, the permission matrix, untrusted-input rules, handoff and escalation rules, the audit design, and the boundary eval cases with results.

## Checks
- Every tool that changes something has a hard limit in code and a stated undo
- No tool is broader than the job needs
- The agent never acts on instructions from content it read without a check
- Every escalation trigger has an eval case
