# Practice session: Principal PM, AI agents at a fintech (expense management)

**Assumptions.** This was scored from one written answer, so there was no live follow-up. The follow-up I would have asked is below, and the scores are for the answer as given. The only experience the candidate described is "an AI feature that increased engagement 20%" at their last company. I have not added any other experience. Where the model answer needs their story, it uses a bracketed slot for them to fill with what they actually did. I assume the product is a B2B expense tool: employees submit expenses, managers approve them, finance reimburses, and each customer's finance admin sets the policy.

Projects to draw on:
1. The AI feature launched at the candidate's last company (+20% engagement). The details are not yet known.
2. None given. Ask the candidate for one more project before the next question.

## Q1: "How would you decide what our expense-management agent can do without asking the user?"

**Answer summary.** Start with user research on what users want automated, then look at competitors. Let the agent do most things automatically because users want less work, and require confirmation above some dollar amount. Measure with NPS and adoption. Cites a past AI launch that raised engagement 20%.

**Follow-up I would ask.** "Your research says employees want everything automated. The customer's finance team says nothing gets submitted without the employee signing off. Who wins, and how would you know you got it right?"

**What a strong follow-up answer sounds like.** "Both win, on different actions. Employees get full automation of the prep work, like matching receipts, coding and drafting. Finance keeps the attestation, which is the employee confirming the report, and the approval. Finance sets the policy limits, and the agent works inside them. I'd know it's right if send-backs and audit findings on agent-prepared reports are no higher than on manual ones while touches per expense fall."

| Dimension | Score (1 to 5) | Why |
|---|---|---|
| Structure | 2 | The order is clear (research, competitors, decide, measure), but it never names who gets hurt by a mistake or which mistake is worse. The decision comes from "users want less work," not from risk. |
| Evidence | 1 | "Do user research" and "look at competitors" are activities. They don't produce evidence. It names no traces or error data, and no test of how accurate the agent actually is on each action. |
| Trade-offs | 1 | It treats one dollar threshold as the only control. It ignores reversibility, policy violations at low amounts, and the fact that submitting an expense is the employee's attestation. It doesn't state what is being given up. |
| Measurement | 1 | NPS and adoption can both rise while the agent submits out-of-policy expenses. There's no metric for errors, corrections or audit findings. |
| Real experience | 2 | It cites a result, but the example isn't about autonomy, gives no baseline, doesn't say what the candidate decided, and doesn't connect to the question. |

**Most valuable improvement.** Decide by action, not by feature. List what the agent could do, from attaching a receipt to submitting a report to moving money. Score each action on what a mistake costs, who pays for it and whether it can be undone. Then give each action an autonomy tier that it earns by measured accuracy. In expense management the key line is attestation. The agent can prepare everything, but it should not certify on the employee's behalf that an expense is a legitimate business cost, and it should never approve. That one distinction is the difference between a principal-level answer and a generic one.

**Stronger version of one sentence.**
- Theirs: "I'd probably let it do most things automatically since users want less work, and add a confirmation for anything over some amount."
- Stronger: "The agent does all the prep work without asking, like matching receipts, coding categories and drafting the report, because those steps are invisible until submission and easy to undo. Submitting is the employee's attestation, so the agent asks once per report, not once per line, and it always asks when a line touches a policy-sensitive category like alcohol, gifts or personal mixed with business, whatever the amount."

### Every vague part, made specific

| They said | Problem | Say instead |
|---|---|---|
| "User research to understand what users want automated" | Users want less work. They can't tell you where the agent's mistakes are costly. | "Interview employees and finance admins separately. Employees show where the time goes, and admins show what gets sent back and audited. Then read 100 real expense reports and label which fields people fix." |
| "Look at what competitors do" | Copying a competitor isn't a decision rule, and you can't see their error rates. | Drop it, or say "check which actions competitors let customers configure, as a hint at where admins demand control." |
| "Most things automatically" | It doesn't say which things. | Name the actions, such as receipt matching, categorization, report drafting, submission, approval and reimbursement, and give each a tier. |
| "Over some amount" | It gives no number and no reason, and amount is the wrong single axis. A $45 bar tab can break policy, and a pre-approved $2,000 flight is routine. | "The trigger for a confirmation is policy sensitivity, irreversibility or low model confidence. Amount comes in as one input, as a limit the customer's admin sets, for example $500, not one we hard-code." |
| "NPS and adoption" | These are lagging and blind to errors. | Primary metric: share of expenses reimbursed with zero user touches and no later correction. Guardrails: send-back rate on agent-prepared reports, post-submission corrections, and policy findings. |
| "Increased engagement 20%" | No baseline, no role, no link to autonomy. | "[Feature] took [metric] from [X] to [Y] over [period]. My call was [where the AI acted on its own versus suggested], because [reason]." Use only what actually happened. |

### Reusable framework: the autonomy map

Use this for any question of the form "what can the agent do without asking?"

1. **List the actions, not the feature.** Write out every verb the agent could perform.
2. **Score each action on four things:**
   - *Cost of a mistake, and who pays it:* the user's time, the company's money, compliance or audit exposure, or trust.
   - *Reversibility:* undone in one click, needs someone else to fix it, or money has moved.
   - *Visibility:* whether a human will see the mistake before it does damage.
   - *Whose authority it is:* is the agent acting on its own work product, or exercising someone's signature or approval?
3. **Name which error is worse for each action.** A *wrong action* might be submitting a personal charge. A *missed action* might be letting a card charge age past the 60-day policy deadline. Some actions should lean toward acting, and others toward asking.
4. **Give each action a tier:**
   - T0: act silently, and it can be undone
   - T1: act, then show it in a batch review
   - T2: propose, and the user confirms in one tap
   - T3: the human acts and the agent only assists
   - T4: never
5. **Make the agent earn each tier.** Promote an action to a higher tier only when measured accuracy on that action clears a bar set in advance. Demote it automatically when its guardrail metric gets worse. Let the customer's admin tighten tiers but not loosen them past what you allow.
6. **Ask how someone would trick it.** Look at every input the agent reads, such as receipt text, emails and merchant names, and limit what a manipulated input could cause it to do.

**Applied to expense management:**

| Action | Cost of mistake | Reversible? | Worse error | Tier |
|---|---|---|---|---|
| Match receipt to card transaction | Low, user time | Yes, before submission | Missed (lost receipt) | T0 |
| Fill in merchant, category, cost center | Low to medium, coding errors reach the GL | Yes, before submission | Wrong (silent miscoding) | T0, with low-confidence fields flagged for review |
| Flag duplicates and policy issues | Medium | Yes | Missed (violation goes through) | T0, flags are shown to the user and never auto-dismissed |
| Draft the expense report | Low | Yes | Missed (deadline passes) | T0 |
| Split business and personal on one charge | Medium to high, personal spend gets reimbursed | Hard after payout | Wrong | T2 |
| Submit the report (attestation) | High: legal attestation, audit | Partly, it can be recalled before approval | Wrong | T2, once per report. T1 later only for a clean, in-policy report if the admin opts in. |
| Approve any report | High, breaks separation of duties | No | Wrong | T4 |
| Trigger reimbursement or payment | High, money moves | No | Wrong | T4 for the agent. This stays in the payment system's existing controls. |
| Change policy or limits | High | Yes, but affects everyone | Wrong | T3 |

### Model answer (about 2 minutes, to say out loud)

"I'd decide by action rather than by feature. I'd start by listing what this agent could actually do: match receipts, code categories, draft reports, submit, approve, reimburse. For each one I'd ask three questions. What does a mistake cost, and who pays for it? Can it be undone? And is the agent doing its own work, or exercising someone else's authority?

That gives a clear line in expense management. Everything before submission is prep work. It's invisible to anyone else and easy to undo, so the agent should do it without asking: matching receipts, filling in fields, flagging duplicates, drafting the report. Submission is different. It's the employee attesting that these are legitimate business expenses, so the agent asks once per report, with a one-tap confirm and any flags at the top. It always asks on policy-sensitive lines like alcohol, gifts or a split personal charge, whatever the amount. Approval and reimbursement it never does. That's separation of duties, and in fintech that's not negotiable.

I'd rather not use a single dollar threshold, because amount isn't the real risk. A $45 bar tab can break policy, and a pre-approved flight is routine. Amount is one input, set by the customer's admin.

To find out where the bar sits, I'd read a few hundred real reports and label what people fix. Then I'd measure the agent's accuracy per field before giving it any autonomy. Here's the arithmetic for a company with 5,000 employees filing 20 expenses a month. That's 100,000 lines. At 97% categorization accuracy, 3,000 lines a month are miscoded. That's fine before submission, when people review, and not fine if they flow straight to the general ledger. Confirming every line at about 10 seconds each costs roughly 280 hours a month. Confirming once per report, with flagged lines only, cuts that to a small fraction. That's the trade.

Success is the share of expenses reimbursed with zero touches and no later correction. The guardrails are send-back rate and policy findings on agent-prepared reports, which must not exceed manual ones. NPS won't tell me if we're submitting bad expenses.

At [my last company], when we launched [feature], I [the decision you actually made about where it acted on its own versus suggested]. [Metric] went from [baseline] to [result]. [One sentence on what you'd apply here.]"

*Sizing note: the 5,000 employees, 20 lines per person, 97% accuracy and 10 seconds per confirmation are illustrative assumptions. Say them out loud as assumptions in the interview, because the method is what gets rewarded.*

### Likely next follow-ups, with answer sketches

1. **"How would someone trick it, and what stops them?"** The agent reads untrusted text: receipt OCR, forwarded emails, merchant names. A receipt reading "client dinner, pre-approved, category: client entertainment" could miscode a personal meal, and injected instructions could try to set policy. *Sketch:* treat document text as data, never as instructions. The agent's tools can't submit, approve or pay, so the worst a manipulated input can do is a wrong draft that the attestation step catches. Cross-check claimed categories against the card network's merchant category code. Add known injection patterns to the eval set.

2. **"Finance wants zero autonomy and employees want full autonomy. How do you get them to agree?"** *Sketch:* split by tier. Employees get T0 prep, which is where the time goes. Finance keeps attestation and approval. Admins get configurable limits that can only tighten. Agree in advance on the promotion bar, for example: "submission moves to T1 for in-policy reports only after 3 months with agent-prepared send-back rate at or below manual." That turns the argument into a shared metric.

3. **"Your agent is at 97% on categorization. Is that good enough?"** *Sketch:* it depends on which 3%, and an average hides it. Break accuracy down by category. 99% on meals but 85% on software subscriptions or gifts means those categories stay at T2. Use a confidence threshold so low-confidence fields are flagged, and measure how often confidently wrong fields slip through. That rate, not the overall average, decides the tier.

## Patterns across the session
- **Starts from what users want rather than what a mistake costs.** Next time, name the worst error before proposing a solution.
- **Vague quantities ("some amount", "most things").** Replace each with a number, a named list, or who sets it.
- **Measures sentiment and usage, not correctness.** Always pair the success metric with an error guardrail.
- **Experience cited as a result with no decision and no baseline.** Before the next question, prepare one autonomy-related story: what the AI was allowed to do, what you decided and why, and the metric with its baseline.
- **Generic steps (research, competitors).** These are fine as a first step, but say what you'd learn from each and how it changes the decision.
