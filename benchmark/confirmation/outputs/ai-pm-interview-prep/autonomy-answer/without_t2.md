# Interview Coaching: Agent Autonomy Question

**Role:** Principal PM, AI agents (fintech)
**Question:** "How would you decide what our expense-management agent can do without asking the user?"

**Assumptions (not in the brief):** The agent works on corporate expense management. It can take actions such as categorizing transactions, matching receipts, filling in expense reports, flagging policy violations, submitting reports for approval and possibly starting reimbursements or card actions. Users are employees, approvers and finance admins. A principal-level interviewer wants to hear a decision framework, not a list of activities.

---

## Score: 2 / 5 (would not pass at Principal level)

| Dimension | Score | Why |
|---|---|---|
| Structure / framework | 1 / 5 | The answer is a sequence of activities (research, competitors, ship). It never gives a rule for deciding which actions are autonomous. |
| Risk reasoning | 1 / 5 | "Most things automatically since users want less work" puts convenience ahead of risk. In fintech, a wrong action can mean misspent money, a compliance breach or an audit finding. Reversibility, fraud, policy and regulation never come up. |
| Specificity to the domain | 2 / 5 | A dollar threshold is one sensible control, but "some amount" is vague, and amount is only one dimension. Who the money goes to, whether the action can be undone and whether policy is ambiguous matter as much. |
| Metrics | 1 / 5 | NPS and adoption cannot tell you whether autonomy is safe or correct. There are no error, override or reversal metrics and no guardrail metrics. |
| Evidence from own work | 1 / 5 | "Increased engagement 20%" is unrelated to the question, has no baseline or context, and engagement is not the goal for an agent that should save time. It reads as a stock line. |
| Principal-level judgment | 2 / 5 | No staged rollout, no way to expand autonomy over time, no owner for the policy, no thought about who carries liability. |

**What worked:** Starting from what users want automated is reasonable, and a confirmation threshold shows some instinct for keeping a person in the loop.

---

## The one improvement that matters most

**Replace "let it do most things automatically" with an explicit rule for granting autonomy per action, based on the cost of a mistake and whether it can be undone, and say how the agent earns more autonomy with evidence.**

Everything else in the answer (metrics, rollout, the story from your own work) should hang off that rule. Without it the interviewer has nothing to probe, and the answer sounds as if you would ship risk you have not measured.

---

## How to restructure the answer

### 1. Break the agent's job into individual actions
List what the agent can actually do, because autonomy is set per action, not for the whole agent:
- Read-only or internal: categorize a transaction, match a receipt, draft a memo, detect a duplicate.
- Changes to a draft the user still controls: fill in an expense report, suggest a GL code.
- Actions that affect other people or money: submit for approval, approve, reimburse, dispute a charge, lock a card, change a vendor's payment details.

### 2. Score each action on a few risk dimensions
- **Reversibility:** Can it be undone cleanly, and how fast? Recategorizing can be undone. A reimbursement that has been paid out is hard to recover.
- **Blast radius and amount:** How much money, and does the action affect only this user or also the approver, finance, a vendor or an auditor?
- **Money movement and external effects:** Anything that moves funds, changes bank details or contacts a third party sits in a higher tier by default. Bank detail changes are a classic fraud vector.
- **Policy and compliance exposure:** Does it touch tax treatment, per diem rules, audit trail or regulated reporting? Is the policy clear, or does it need interpretation?
- **Model confidence and measured accuracy:** How accurate is the agent on this action type, measured against labeled data, not assumed?
- **Cost of a miss vs. cost of a wrong action:** A missed duplicate costs money later. A wrongly rejected expense costs employee trust. These are different failures and need different thresholds.

### 3. Map the scores to autonomy levels
| Level | Example actions | Control |
|---|---|---|
| Act silently, logged | Categorize, attach a receipt, flag a likely duplicate | Full audit log, easy undo |
| Act and notify | Fill in a report, apply a policy-compliant GL code | Shown in a digest, one-click reversal within a window |
| Propose, user confirms | Submit a report, split a charge, anything above the amount threshold or with low confidence | One-tap approval with the agent's reasoning and evidence |
| Never autonomous | Changing payout or bank details, approving your own expenses, overriding policy, disputing charges | Always a person; often a second person (separation of duties) |

The dollar threshold becomes one input. It is set per company and per category, and it can be configured by finance admins, who own the policy.

### 4. Expand autonomy only with evidence
- Start conservative: most actions at "propose".
- Track for each action type: acceptance rate without edits, edit rate, override and reversal rate, and errors found later (for example in audit or month-end close).
- Promote an action type one level when it meets a threshold you set in advance. For example: at least 98% accepted unchanged over at least N actions, with no serious errors, held for several weeks. Demote it automatically if the error rate rises.
- Let customers set their own ceiling. A risk-averse finance team can keep everything at "propose".

### 5. Measure the right outcomes
- **Value:** time from purchase to an approved report, manual steps per report, finance team hours at close.
- **Quality and safety (guardrails):** error rate by action type, reversal rate, policy violations that got through, fraud or duplicate payments, audit findings.
- **Trust:** override rate, the share of users who turn autonomy down, support tickets about agent actions.
- NPS and adoption can be reported, but they are lagging and cannot tell you whether a given autonomy level is safe.

### 6. Bring in your own experience, relevant to the question
Choose a story where you decided how much a system could do on its own, or where automation failed and you added a check. Give the baseline, the change, and how you measured it. If you have no agent story, use any story about a high-stakes automation decision (approvals, payments, compliance workflows) and say plainly how it maps.

---

## Model answer (about 2 minutes)

> "I'd set autonomy per action, not for the agent as a whole. First I'd list everything the agent can do, from categorizing a transaction to starting a reimbursement, and score each one on four things: can it be undone, how much money and how many people it affects, whether it touches policy or compliance, and how accurate we've measured the agent to be on that action.
>
> That gives four tiers. Low-risk, reversible work like categorizing and matching receipts happens silently with an audit log. Draft-level work like filling in a report happens with a notification and a one-click undo. Anything that moves money, goes above a finance-configured threshold, or where the agent's confidence is low becomes a proposal the user confirms. Some things are never autonomous: changing payout details, approving your own expenses, overriding policy.
>
> We'd start conservative and promote action types one tier at a time when they meet thresholds we agree in advance: acceptance without edits, reversal rate, errors caught at close. If quality drops we demote them automatically. Finance admins can set a lower ceiling for their company.
>
> Success is time saved per report and finance hours at close, with guardrails on error rate, reversals, policy leakage and duplicate payments. I'd watch the override rate as the trust signal. In my last role, [specific example of setting an automation boundary, with baseline and result]."

---

## Likely follow-up questions to prepare
1. "The agent is 97% accurate at categorization. Is that good enough to act silently?" (Depends on the cost of the remaining 3%, whether errors are caught downstream, and how easy they are to undo.)
2. "A large customer wants full autonomy on everything. What do you do?" (Configurable ceiling, but some actions stay blocked for separation of duties and fraud reasons; who carries liability.)
3. "How do you build the labeled data to measure accuracy before launch?" (Historical reports with finance corrections, shadow mode where the agent proposes but does not act, human review of a sample.)
4. "What happens when the agent's action is wrong and money has already moved?" (Recovery path, audit trail, who is notified, how the incident feeds back into tier demotion.)
5. "How would you handle prompt injection, such as a receipt or email instructing the agent to change payment details?" (Treat document content as data; sensitive actions are never autonomous regardless of input.)
