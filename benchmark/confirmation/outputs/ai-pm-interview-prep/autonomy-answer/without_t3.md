# Interview Coaching: Expense-Agent Autonomy Answer

**Role:** Principal PM, AI agents (fintech)
**Question:** "How would you decide what our expense-management agent can do without asking the user?"

## Assumptions

- "The agent" can take a range of actions in the expense flow, such as categorizing transactions, matching receipts, drafting and submitting reports, flagging policy violations, and possibly approving, reimbursing or changing card settings.
- "The user" means more than one party. The employee who spends, the manager who approves, and the finance or admin team who own policy and the books are different users with different risk.
- The interviewer is testing judgment about autonomy and risk in a regulated money product, not research process.

## Score: 2 / 5

| Dimension | Score | Why |
|---|---|---|
| Structure / framework | 1 / 5 | A sequence of activities (research, competitors, ship), with no way of actually deciding which actions are autonomous. |
| Risk judgment | 2 / 5 | A dollar threshold is the right instinct, but it is the only axis, and "most things automatically" is the wrong default for a fintech agent. |
| AI-specific depth | 1 / 5 | Nothing on model accuracy per action, confidence, evals, or how autonomy is earned or taken back. |
| Metrics | 1 / 5 | NPS and adoption cannot tell you whether the agent is making correct or safe decisions. |
| Evidence from own work | 2 / 5 | "Increased engagement 20%" has no baseline, no link to autonomy, and no account of what *you* decided. |
| Fintech context | 1 / 5 | No mention of policy compliance, audit trail, fraud, separation of duties, or the finance team as a stakeholder. |

## What worked

- The confirmation threshold shows you know some actions need a human. Keep that instinct and build on it.
- Starting from users is fine. It just can't be the whole method.

## What hurt the answer

1. **"Users want less work, so let it do most things."** That optimizes for the employee's convenience and ignores the cost of a wrong action. In expense management a wrong action can mean a policy breach, a wrong reimbursement, a fraud miss, or an audit finding. The interviewer hears "default to autonomy" from someone being hired to own agent risk.
2. **One threshold, one axis.** Amount matters, but so do reversibility (recategorizing is easy to undo, a reimbursement payout is not), who bears the error (employee, approver, company), and how confident the model is for *that* action type. A $40 approval of your own expense is worse than a $400 categorization.
3. **Competitors as an input.** What competitors automate tells you nothing about your error rates, your customers' risk tolerance or your liability.
4. **Wrong success metrics.** NPS and adoption can rise while the agent quietly approves out-of-policy spend. You need correctness and safety metrics, with satisfaction as a secondary check.
5. **The closing anecdote.** It's unrelated to the question, has no baseline ("20% of what, measured how, versus what?"), and takes the place of a story about a decision you made on automation risk.
6. **Missed actions.** The answer only considers the agent doing the wrong thing. It ignores the agent failing to act, for example not flagging a duplicate charge or a policy violation, which can be just as costly.

## The one improvement to make first

**Replace "automate most things, confirm above an amount" with a per-action decision rule: list the actions, score each on the cost of being wrong and how reversible it is, and only let the agent act alone where measured accuracy clears a bar you set for that risk level.** Everything else in the answer (metrics, rollout, story) hangs off this.

## Stronger answer (model, about 2 minutes spoken)

> "I wouldn't decide autonomy for 'the agent'. I'd decide it action by action, and treat autonomy as something each action earns with evidence.
>
> **First, list the actions and who they affect.** Categorizing a transaction, matching a receipt, drafting a report, submitting it, flagging a policy violation, approving, reimbursing, changing a card limit, disputing a charge. The employee, the approver and the finance team carry different risk for each.
>
> **Second, score each action on four things:** how much it costs if the agent is wrong; whether it can be undone, and by whom; the cost of the agent *not* acting, like a missed duplicate or fraud signal; and whether it touches a control the company is accountable for, like separation of duties or the audit trail.
>
> **Third, put each action in a tier.**
> - *Act silently, undoable:* categorization, receipt matching, filling in merchant details.
> - *Act and notify:* drafting the report, flagging likely policy issues.
> - *Propose and require confirmation:* submitting reports, anything that changes what gets paid.
> - *Never autonomous:* approving spend, moving money, changing card limits, and anything where the agent would effectively approve the employee's own expense. Those stay with a human because of separation of duties, whatever the model's accuracy.
>
> **Fourth, gate promotion between tiers on evidence.** Before launch, I'd run each action against labeled historical expenses and set a precision bar per tier. Something like 99%+ for silent actions, with the exact bar set by the cost of a miss. In production I'd watch override and undo rates by action and by customer. An action moves up a tier only when it holds the bar, and drops back automatically if it slips. Finance admins can tighten tiers for their company but not loosen the never-autonomous ones.
>
> **Fifth, build the safety net in from day one:** a full audit log of what the agent did and why, one-click undo, a per-customer kill switch, and low-confidence cases routed to a person instead of guessed.
>
> **Success metrics:** correct-action rate per action type, override and undo rate, out-of-policy spend that gets through, time to close the books, and audit exceptions. Time saved and satisfaction matter, but only if the correctness metrics hold.
>
> At [previous company], I did something similar when [one sentence: the automation decision you made, the risk you weighed, the metric with its baseline, and the result]."

## Fixing your own story

Swap the engagement number for a story about a decision on automation or risk. Use this shape:

- **Situation:** what the AI could do, and what could go wrong.
- **Decision:** what you chose to automate, what you kept behind a human, and why.
- **Evidence:** the metric you used to decide, *with its baseline* (for example, "override rate fell from X% to Y% over N weeks").
- **Result:** the business outcome, and anything you rolled back.

Use only numbers you can defend if the interviewer asks a follow-up. If you don't have a baseline, describe the decision and the method rather than quoting a percentage.

## Likely follow-ups to prepare

1. "A big customer wants the agent to auto-approve everything under $500. What do you say?"
2. "Your override rate for categorization is 8%. Is that good or bad?"
3. "How would you know if the agent is missing policy violations, not just making wrong ones?"
4. "Who in the customer's organization should control these settings?"
