# Interview Coaching: "What can our expense-management agent do without asking the user?"

**Role:** Principal PM, AI Agents (fintech)
**Question type:** Product judgment / AI agent design (autonomy, risk, trust)

---

## 1. Score

**Overall: 2 / 5 (Mid-level answer to a Principal-level question. Likely "no hire" at Principal; borderline at Senior.)**

| Dimension | Score (1-5) | Why |
|---|---|---|
| Framing the problem | 1 | Never defines what "without asking" means or what's at stake (money movement, policy compliance, audit, fraud). Treats it as a convenience question rather than a risk-allocation question. |
| Decision framework | 2 | The only rule offered is "a dollar threshold." Amount is one input; reversibility, confidence, policy clarity, and who bears the cost of an error are missing. |
| AI/agent-specific depth | 1 | No mention of model confidence, error modes (hallucinated merchant, wrong category, duplicate detection), evals, or graduated autonomy. Could be an answer about any rules engine. |
| Fintech/domain awareness | 1 | No mention of finance/admin as a second user, company expense policy, audit trails, tax/VAT, SOX-style controls, or fraud. In expense management the employee is not the only customer. |
| Metrics | 2 | NPS and adoption are lagging and don't measure whether autonomy is *safe*. No error rate, reversal rate, or override rate. No guardrail metrics. |
| Evidence / credibility | 2 | "Increased engagement 20%" is unrelated to the question, lacks context (baseline, timeframe, what drove it), and engagement is a weak outcome for a fintech agent. |
| Structure & communication | 3 | Clear and concise, with a logical sequence. But it's a process list (research, competitors, decide, measure) rather than a point of view. |

**The core problem in one sentence:** The answer optimizes for "less work for users" when the real question is "which mistakes are we willing to let the agent make on the user's behalf, and how do we know?"

---

## 2. What worked

- **Concise and ordered.** Easy to follow; didn't ramble.
- **Instinct for a threshold is correct.** Gating by amount is a real lever in production expense tools; it just shouldn't be the only one.
- **Grounding in users.** Starting from what users want automated is reasonable; it just needs to be balanced against what's *safe* to automate.
- **Tried to close with evidence.** Instinct to cite a past result is good; the execution wasn't.

## 3. What hurt the answer (in order of severity)

1. **"Users want less work, so let it do most things automatically."** At a fintech, this is a red flag for an interviewer. It signals you'd ship autonomy ahead of trust. One bad auto-action (wrong reimbursement, policy violation submitted on someone's behalf, duplicate payment) can cost more trust than a hundred saved clicks earn. The principal-level framing is: *autonomy is earned per action, per user, per confidence level.*
2. **No definition of the action space.** "Do things" covers very different risk profiles: categorizing a receipt vs. submitting a report vs. approving a report vs. moving money. A strong answer lists the actions and sorts them.
3. **Only one stakeholder.** Expense management has at least three: the employee (wants speed), the approver/manager (wants control), and finance/compliance (wants policy adherence and a clean audit trail). The company admin is often the buyer. Autonomy limits should be partially configurable by them.
4. **Wrong success metrics.** NPS and adoption don't tell you if the agent is making good decisions. You need precision on auto-actions, undo/reversal rate, user override rate, policy-violation rate, and time saved, with guardrails.
5. **"Look at competitors"** adds little. Competitors' autonomy levels reflect their risk appetite and customer base, not ours. Fine as an input; weak as a step.
6. **The closing anecdote is off-topic.** It's not about autonomy, trust, or risk, and "engagement" is a vanity metric in this context. It distracts from the answer rather than proving you've done this before.
7. **No AI-specific mechanics.** A Principal PM for agents should mention confidence thresholds, evals, shadow mode, staged rollout, and human-in-the-loop design patterns without being prompted.

---

## 4. What a strong answer looks like

### The structure (use this as your spine)

1. **Reframe:** "This is a decision about which errors we let the agent make, on whose behalf, and how we recover. I'd decide it per action, not globally."
2. **Map the action space.**
3. **Score each action on a small set of risk dimensions.**
4. **Assign an autonomy level per action** (and let it move).
5. **Earn autonomy with evidence:** evals, shadow mode, staged rollout.
6. **Measure:** quality, safety, and value, with guardrails.
7. **Close with a concrete example** and, if you have one, a relevant past experience.

### Step 2: Map the actions

| Action | Example |
|---|---|
| Extract | Read receipt: merchant, amount, date, currency, tax |
| Classify | Assign category, GL code, project, cost center |
| Match | Link card transaction to receipt; detect duplicates |
| Draft | Write justification/memo, build the expense report |
| Flag | Highlight out-of-policy items |
| Submit | Submit report on employee's behalf |
| Approve | Auto-approve low-risk items (acting for the manager) |
| Move money | Trigger reimbursement, pay a vendor |
| Communicate | Email the employee/manager, chase missing receipts |

### Step 3: Score each action

Use four or five dimensions. Interviewers remember a crisp framework:

- **Reversibility:** Can it be undone cheaply? (Re-categorizing: yes. A reimbursement payout: hard.)
- **Blast radius / financial exposure:** Dollar amount, and whether the error compounds (wrong GL code across thousands of transactions distorts the books).
- **Model confidence & measured accuracy:** For this action type, on this data, what's our precision at a given confidence threshold?
- **Policy clarity:** Is there a deterministic rule to check against (per-diem limits), or is it judgment ("is this client dinner reasonable")?
- **Whose authority is it?** Acting as the employee is different from acting as the approver. Self-approval is a control violation regardless of accuracy.
- **Regulatory/audit exposure:** Does the action need a human attestation for audit (e.g., the employee certifying the expense is legitimate)?

### Step 4: Autonomy levels

| Level | Behavior | Example actions (starting point) |
|---|---|---|
| L0: Never | Agent cannot do it | Approving its own submissions; changing policy; moving money outside approved flows |
| L1: Suggest | Agent proposes; user acts | Justification text for out-of-policy items; borderline categorizations |
| L2: Act with confirmation | Agent prepares; one-tap confirm | Submitting a report; high-value or out-of-policy items; first-time merchants |
| L3: Act and notify (undo window) | Agent does it; user can revert | Categorization above confidence threshold; receipt matching; reminders |
| L4: Act silently | Agent does it; visible in log | Data extraction from clear receipts; currency conversion; dedupe of exact matches |

Key principles to say out loud:
- **Autonomy is a dial per action, not a switch for the product.** And it can differ by customer (admin-configurable ceilings), by user (users can opt into more autonomy), and by context (amount, merchant history, policy match).
- **Thresholds combine signals,** e.g., auto-submit only if: amount < admin-set limit AND within policy AND model confidence > X AND merchant seen before. Amount alone is too blunt: a $40 duplicate charge repeated 500 times is worse than one correct $2,000 flight.
- **Hard lines are set by controls, not by accuracy.** Segregation of duties means the agent acting for the employee must never also approve. That's an L0 no matter how good the model is.
- **Every autonomous action is logged, attributable, and reversible where possible.** Audit trail is a product feature in fintech, not an afterthought.

### Step 5: Earn autonomy with evidence

- **Offline evals:** Build a labeled set per action type; set precision targets (e.g., auto-categorize only where precision ≥ 98% at the chosen threshold; the target depends on the cost of an error).
- **Shadow mode:** Agent decides silently; compare with what humans actually did. This gives real-world precision before any user sees it.
- **Staged rollout:** Start at L2 (confirm) for an action; promote to L3 when the confirm rate is very high and overrides are rare; demote automatically if error rates spike.
- **Design partners:** Roll out with a few customers' finance teams who agree to review outputs.

### Step 6: Metrics

- **Value:** Time to submit/close a report, % of line items needing no human touch, days-to-reimburse.
- **Quality:** Precision on autonomous actions, override/edit rate, undo rate.
- **Safety guardrails:** Policy violations that got through, duplicate payments, finance-team corrections at month-end close, escalations/support tickets about the agent.
- **Trust:** Rate at which users *raise* their own autonomy setting (a strong revealed-preference signal), and retention of admins who enabled auto-actions.
- NPS can be a secondary indicator, but it shouldn't be the primary one.

### Sample answer (about 2 minutes spoken)

> "I'd treat this as a decision about which mistakes we're willing to let the agent make for the user, so I'd decide it action by action rather than picking one global level.
>
> First, I'd list what the agent can do: extract receipt data, categorize, match transactions, draft reports, submit, and anything touching approvals or money movement. Then I'd score each on a few dimensions: how reversible it is, the financial exposure, how accurate the model actually is on that task, whether there's a clear policy rule to check against, and whose authority the action uses: the employee's, the approver's, or finance's.
>
> That gives me an autonomy level per action. Extraction and high-confidence categorization can run automatically with an undo. Submitting a report starts with a one-tap confirm. Anything out of policy is flagged, never auto-submitted. And some things are off-limits regardless of accuracy: the agent acting for an employee should never approve that employee's expenses, because that breaks segregation of duties. Finance admins should be able to set the ceiling for their company.
>
> Autonomy should be earned. I'd run new actions in shadow mode, measure precision against what humans did, and promote an action from 'confirm' to 'auto' only when it clears a precision bar tied to the cost of an error, with automatic rollback if quality drops.
>
> I'd measure success on three levels: value (time to close a report, % of items with no human touch), quality (override and undo rates), and safety (policy violations and payment errors caught by finance). A great leading signal is users choosing to turn autonomy *up*.
>
> [Then a 20-second relevant example from your experience: a time you shipped automation with a confidence threshold, a staged rollout, or a human-in-the-loop design, with the metric that showed it was safe.]"

---

## 5. Coaching notes for next time

- **Lead with a point of view, not a process.** "First user research, then competitors" sounds like any PM answering any question. Principal-level answers open with a thesis ("autonomy is per action, earned by evidence, bounded by controls").
- **Name the stakeholders in a regulated domain.** In fintech, always ask: who is accountable if this goes wrong? (Finance, auditors, the approver.)
- **Talk about failure modes explicitly.** Interviewers at AI-agent teams want to hear what goes wrong and how you contain it: wrong extraction, duplicate submission, prompt injection via a receipt or email, policy misread.
- **Match the metric to the risk.** For autonomy questions, always include an error/override metric and a guardrail. Leave NPS for satisfaction questions.
- **Make the story relevant or skip it.** A story should prove you've made a similar trade-off. Structure it: context, the risk decision you made, how you gated it, the result (with a baseline). If the only story you have is "engagement +20%," leave it out.
- **Use a table or tiers in your head.** Saying "I'd sort actions into four levels, from suggest-only to fully automatic" signals structured thinking and gives the interviewer an easy follow-up hook.

### Likely follow-ups to prepare

1. "Users tell you the confirmations are annoying. What do you do?" (Answer: look at which actions have high confirm-without-edit rates; those are candidates for promotion. Don't remove confirmations across the board.)
2. "How would you set the dollar threshold?" (Answer: let admins set it within a range; default it from historical data on where policy violations and errors occur; combine it with confidence and policy checks.)
3. "The agent auto-categorized 10,000 transactions wrong last month. What now?" (Answer: incident response: halt that action to L2, scope impact, bulk-correct with finance, root-cause [data drift, new merchant types], add to eval set, define re-promotion criteria.)
4. "How do you handle prompt injection, e.g., a malicious invoice that instructs the agent?" (Answer: treat document content as data, never instructions; restrict tool permissions per action; require confirmation for anything triggered by external content.)

### Assumptions made in this coaching

- The agent operates within a corporate expense product with both employee and admin/finance users (typical B2B expense management).
- "Without asking the user" includes actions on behalf of employees and potentially approvers.
- Precision targets cited are illustrative; the right bar depends on measured error costs at this company.
