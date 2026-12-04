# Interview Coaching: Agent Autonomy Question

**Role:** Principal PM, AI agents (fintech)
**Question:** "How would you decide what our expense-management agent can do without asking the user?"

## Score: 2 / 5 (below the bar for Principal)

| Dimension | Score | Why |
|---|---|---|
| Framing the decision | 1/5 | Treats autonomy as "what users want automated." The real question is where a wrong action is cheap and reversible and where it is not. |
| Risk and failure thinking | 1/5 | Almost none. One dollar threshold ("some amount") and nothing about wrong actions vs. missed actions, reversibility, fraud, policy or audit. |
| Domain fit (fintech) | 1/5 | No mention of company expense policy, approvals, reimbursements, card controls, audit trail, tax or compliance. |
| Measurement | 2/5 | NPS and adoption say whether people like it, not whether the agent is safe or correct. No error rates, override rates or financial loss. |
| Evidence from own work | 2/5 | "Increased engagement 20%" has no baseline, no link to this problem and no description of what they did. |
| Structure and seniority signal | 2/5 | A list of generic steps (research, competitors, ship). A Principal is expected to give a decision framework and say how it changes over time. |

## What worked

- Started from users rather than from the technology.
- Instinctively reached for a threshold, which is the right family of control. It just needs to be one of several, and justified.
- Tried to close with a real result from past work. The habit is good; the example needs to be relevant and specific.

## The biggest problem

The answer says "let it do most things automatically since users want less work." In expense management, the cost of a wrong action is not symmetric with the benefit of saved clicks. Paying the wrong vendor, approving an out-of-policy expense, or miscategorizing for tax can cost money, trigger audits and destroy trust in one incident. An interviewer at a fintech will hear this line as a red flag. The candidate needs to show they decide autonomy action by action, based on the cost of being wrong, not by user preference alone.

## The one improvement to make

**Replace "do most things automatically" with an action-by-action risk framework: list the agent's actions, score each on cost of error and reversibility, and set the autonomy level from that score, then expand autonomy only as measured accuracy earns it.**

If the candidate fixes only this, the answer moves from a 2 to a solid 3.5 to 4, because the rest (metrics, rollout, domain detail) hangs naturally off that framework.

## Model answer (about 2 minutes spoken)

> "I'd decide this action by action, not for the agent as a whole, because the cost of a mistake varies hugely across what an expense agent does.
>
> **First, list the actions.** Reading receipts, extracting amount and merchant, suggesting a category, filling an expense report, flagging policy violations, submitting a report, approving on behalf of a manager, and anything that moves money, like reimbursements or paying a card balance.
>
> **Second, score each on two axes: how much a wrong action costs, and whether it can be undone.** I'd also score missed actions separately, because failing to flag an out-of-policy expense is a different risk from wrongly flagging one. Drafting a category is cheap and reversible. Submitting a report is moderately costly because it starts an approval chain. Moving money or approving spend is expensive and often hard to reverse, and it carries fraud and audit exposure.
>
> **Third, map score to autonomy level.** Low cost and reversible: the agent acts and the user can see and undo it, for example extracting receipt data and categorizing. Medium: the agent prepares everything and the user confirms with one tap, for example submitting a report. High cost or irreversible: the agent never acts alone; it recommends and a person approves, for example payments, approvals, or anything outside company policy. A dollar threshold is one input here, but so are policy rules, new vendors, unusual patterns and who the user is. The company admin, not just the end user, should be able to set these limits, because in B2B expense tools the finance team owns the risk.
>
> **Fourth, earn autonomy with data.** Start conservative, log every action and every user correction, and only promote an action to a higher autonomy level when its measured error rate on real traffic is below a bar we agree with finance and compliance. Keep an audit trail for every autonomous action and a fast undo.
>
> **For measurement,** I'd track per-action accuracy, the rate users override or undo the agent, dollar value of errors, policy violations caught vs. missed, and time saved per report. Adoption and satisfaction matter, but they are lagging and can hide risk.
>
> At my last company I [specific example: what the AI feature did, what decision you made about limits or human review, and a number with its baseline, for example 'cut manual review time from X to Y minutes while keeping error rate under Z%']."

Note for the candidate: only use a past example you can back up with real numbers and a clear before/after. If the 20% engagement result is the best you have, say what the baseline was, what you changed and why it is relevant to deciding what an AI should do on its own. If it is not relevant, drop it rather than force it.

## Specific line-by-line fixes

| What they said | Problem | Say instead |
|---|---|---|
| "Start with user research to understand what users want automated." | Fine as one input, but makes user desire the deciding factor. | "Research tells me where the time goes; risk tells me where the agent may act alone." |
| "Look at what competitors do." | Low signal; competitors may be wrong or have different risk tolerance. | Drop it, or mention it briefly as a check on user expectations. |
| "Let it do most things automatically." | Red flag in fintech. | "Autonomy is set per action from cost of error and reversibility." |
| "Add a confirmation for anything over some amount." | Vague, single control. | "Thresholds set by the company admin, plus rules for out-of-policy spend, new vendors and unusual patterns." |
| "Measure with NPS and adoption." | Measures liking, not safety. | "Per-action error and override rates, dollars at risk, and time saved, with adoption as a secondary signal." |
| "Increased engagement 20%." | No baseline, no link. | A specific, relevant example with before/after numbers. |

## Likely follow-up questions to practice

1. "The agent miscategorized 3% of expenses last month. Is that good enough to let it submit reports automatically?" (Answer: depends on what the 3% costs and whether a reviewer catches them; compare to human error rate; look at error by category and amount.)
2. "A large customer's CFO wants zero autonomous actions. Another wants full automation. How does the product handle both?" (Admin-configurable autonomy policies with sensible defaults.)
3. "How would you test the boundaries before launch?" (Run on historical expenses, measure would-have-acted errors, red-team with out-of-policy and fraudulent cases, shadow mode before live.)
4. "What would make you roll autonomy back?" (Error rate or dollar loss crossing an agreed bar, a fraud incident, a spike in undo rates.)
