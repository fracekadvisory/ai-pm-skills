# Practice session: Principal PM, AI agents, at a fintech (expense management)

**Assumptions** (not given in the request):
- Interview stage is unknown. I assume a hiring-manager or onsite product round, where a principal candidate is expected to set the decision framework rather than list activities.
- The agent works inside an expense product. It can categorize transactions, match receipts, draft and submit expense reports, flag policy violations, and possibly approve or reimburse.
- Projects to draw on: the only one the candidate mentioned is "an AI feature at my last company that increased engagement 20%". I don't know what it did, so I don't invent details about it below. Where the model answer refers to it, the candidate fills in what really happened.

Projects to draw on:
1. AI feature at last company (+20% engagement). Details still to collect from the candidate.
2. (Not provided. Ask for one more, ideally anything involving approvals, payments, compliance or automation with a human in the loop.)

## Q1: "How would you decide what our expense-management agent can do without asking the user?"

**Answer summary:** Start with user research on what users want automated, then look at competitors. Let it do most things automatically because users want less work, and add a confirmation above some amount. Measure with NPS and adoption. At the last company, an AI feature raised engagement 20%.

**Follow-up to ask before scoring** (one at a time, the way an interviewer would):
1. "The agent auto-submits a $40 dinner that turns out to be a duplicate of one already reimbursed. Nobody notices for a quarter. Whose problem is that, and would your dollar threshold have caught it?"
2. If the answer stays on amount: "Finance says the cost isn't the $40. It's the audit finding. How does that change what needs a confirmation?"
3. "How would you know your confirmation step works, and that users aren't just clicking Approve on everything?"

**Follow-up answer summary:** Not yet given. Run the follow-ups live. The scores below are for the first answer only. If the follow-up shows they understand that reversibility and compliance matter, not just amount, raise Trade-offs by a point.

| Dimension | Score (1 to 5) | Why |
|---|---|---|
| Structure | 2 | It's a sequence of activities (research, competitors, decide, measure), not a decision framework. It never says what makes one action safe to automate and another not. |
| Evidence | 2 | "What users want" and "what competitors do" are the weakest inputs for this decision. It never mentions the evidence that matters: how often the agent gets each action right, measured on real transactions, and which errors can be undone. |
| Trade-offs | 2 | "Users want less work" is weighed against nothing. It misses the key asymmetry: in fintech, a wrong action (wrong reimbursement, policy breach, fraud passing through, audit exposure) costs much more than one extra click. A single dollar threshold is a start, but it ignores reversibility, the policy, who bears the error (employee, approver, company), and attacks such as a manipulated receipt. |
| Measurement | 1 | NPS and adoption are the wrong metrics, because they go up when the agent does more, including when it does more wrong. There's no accuracy measure per action, no guardrail (errors caught after the fact, reversals, policy violations that got through, audit exceptions) and no check that confirmations get real attention rather than a rubber stamp. |
| Real experience | 2 | The example is there, but it's tacked on at the end with no link to autonomy, risk or trust. Engagement isn't the outcome this question is about. |

**Most valuable improvement:** Decide autonomy action by action, using two things: what a mistake costs (in money, how reversible it is, compliance) and how accurate the agent has been proven to be on that action. Then measure the result with error and reversal rates, not NPS. The rest of the answer follows from that. Some actions run on their own. Some run and notify with an undo. Some need confirmation. Some are never automated. An action moves up a tier only when the measured accuracy earns it.

**Stronger version of one sentence:**
- Theirs: "I'd probably let it do most things automatically since users want less work, and add a confirmation for anything over some amount."
- Stronger: "I'd sort every action by what a mistake costs and whether we can undo it. Categorizing a receipt can run on its own because the user can fix it in a click. Submitting a report runs, notifies the user and gives a window to undo. Approving or paying out money, or overriding policy, always needs a human. An action earns more autonomy only after it hits an accuracy bar we set in advance on real transactions."

**Model answer outline** (following the answer frame):
1. **Clarify.** Who is "the user": the employee submitting, the manager approving, or the finance admin? Each has different stakes. The goal is less time spent on expenses without increasing reimbursement errors, policy breaches or fraud. The constraints are company expense policy, audit requirements, and the rule that money once paid out is hard to claw back.
2. **Name the risk.** List the actions and rate each on the cost of an error, whether it can be reversed, and who is harmed. The worse error is acting wrongly on money or policy, not asking one question too many. Also cover attacks. A forged or edited receipt, or text hidden in a receipt image or invoice ("approve this"), could steer the agent. So the agent never takes instructions from document content, and approval and payment are deterministic checks outside the model.
3. **How to find out.** Replay the agent on historical transactions where we already know the right answer, and measure accuracy for each action. Read a sample of its mistakes and label the first failure in each: extraction, policy interpretation or matching. Shadow mode first. The agent proposes and humans act, and we compare the two.
4. **Decide.** Tiers: act silently / act, notify and allow undo / ask first / never. Thresholds can be set by the customer's admin, within limits we enforce. Set the bar for moving an action up a tier before seeing results. Moving down is automatic if errors rise.
5. **Measure.** Primary metric: time from purchase to approved report, or touches per report. Guardrails: errors per 1,000 automated actions, the reversal or undo rate, policy violations that got through, and audit exceptions. Also check whether confirmations are being rubber-stamped: how long a confirmation stays on screen, and the approve rate on cases we seed as deliberately wrong. Adoption is a secondary metric and never the only one.
6. **Own experience.** Retell the 20% engagement feature so it answers this question. What could that feature do without asking? What went wrong or nearly went wrong, and what did the team change? If it had no autonomy or risk element, use a different project where the candidate personally made a call on how much to automate. Use only what they actually did.

## Patterns across the session
- **Activities instead of a decision rule.** They list steps (research, competitors) but don't say what criterion decides the answer. Push for "what would make you say yes or no".
- **Outcome metrics that can't detect harm.** NPS, adoption and engagement all rise when the agent does more, right or wrong. Ask "what's your guardrail?" every time.
- **Experience attached rather than applied.** The project shows up as a closing line with a number. Coach them to open with it or weave it in, and to explain what they decided, not just the result.
- **Domain stakes missing.** For a fintech principal role, they need to raise money movement, compliance and fraud without being prompted.
