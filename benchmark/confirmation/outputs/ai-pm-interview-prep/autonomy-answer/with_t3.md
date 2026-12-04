# Practice session: Principal PM, AI agents at a fintech (expense management)

Projects to draw on:
1. "An AI feature at my last company that increased engagement 20%" (the only project the candidate named; no further detail given)
2. Not provided. Before the next question, ask the candidate for two or three projects, ideally ones where software acted on a user's behalf or touched money, approvals or compliance.

Assumptions (the task gives only the question and answer): the agent works inside a corporate expense product. It reads card transactions, receipts and email, and can categorize, fill in fields, build reports, submit them, and possibly approve or reimburse. The customers are companies with a written expense policy, and the employee signs off that each report is accurate.

## Q1: "How would you decide what our expense-management agent can do without asking the user?"

**Answer summary:** Start with user research on what users want automated, then look at competitors. Let the agent do most things automatically because users want less work. Add a confirmation "for anything over some amount." Measure success with NPS and adoption. Last company: launched an AI feature that increased engagement 20%.

**Follow-up asked:** "Say the agent auto-submits a $40 dinner to the wrong cost center and it gets reimbursed. Then it auto-submits a personal Uber as a business expense. The employee signed the attestation. Who's on the hook, and which of those two mistakes worries you more?"

**Follow-up answer summary:** None in this written exercise. In a live session, wait for the answer before scoring. The scores below are for the first answer only.

| Dimension | Score (1 to 5) | Why |
|---|---|---|
| Structure | 2 | It is a sequence (research, competitors, decide, measure), but it never defines the agent's actions, so there's nothing concrete to decide about. It jumps from "users want less work" to "automate most things." |
| Evidence | 2 | User research and competitor scans are fine inputs, but they tell you what users want, not what is safe. It never mentions reading the agent's real outputs or measuring its error rate on each action. |
| Trade-offs | 1 | It never names a risk. In a fintech that's the core of the question: money movement, false expense claims made under the employee's name, policy breaches, audit trail. A threshold of "some amount" treats all risk as dollar size and ignores reversibility and who carries the liability. |
| Measurement | 1 | NPS and adoption only measure whether people like it. There is no guardrail metric for wrong actions: approver rejections, policy violations, reversals, audit findings. Adoption going up could mean users have stopped checking. |
| Real experience | 2 | It cites a real result, but "engagement up 20%" has no baseline, no link to autonomy and no account of what the candidate decided. As told, it doesn't help this answer. |

**Most valuable improvement:** Before saying how much to automate, list the agent's actions one by one and sort them by **what a mistake costs** and **whether it can be undone**. "Most things automatic, confirm over some amount" becomes a tiered map: categorizing is automatic, submitting needs the employee's sign-off, moving money is never the agent's call. Interviewers for a principal agent role are testing whether you can split autonomy by action instead of giving one answer for everything.

**Stronger version of one sentence:**
- Theirs: "I'd probably let it do most things automatically since users want less work, and add a confirmation for anything over some amount."
- Stronger: "I'd give autonomy action by action, not to the agent as a whole. Anything reversible and private to the user, like categorizing or matching receipts, runs automatically with undo. Anything that makes a claim in the employee's name, like submitting a report, needs their one-tap sign-off. Anything that moves money or changes policy stays with a human. The dollar threshold isn't a number I'd make up: it's the receipt and policy limits the customer already has, like the $75 receipt rule many policies copy from the IRS."

### Vague parts and how to make them specific

| Vague phrase | Why it's weak | Specific version |
|---|---|---|
| "what users want automated" | Users want everything automated until the agent files something wrong under their name. Their preference doesn't tell you what's safe. | "Ask users which tasks they'd hand off, then check that against the agent's measured error rate on each one and the cost of an error." |
| "look at what competitors do" | Competitors' choices tell you what's normal, not what's safe for your customers' policies. | "Use competitors to set the minimum users expect, for example auto-matching receipts, not to decide on submission or payment." |
| "most things automatically" | Doesn't say which things. | Name them: categorize, match receipts, fill merchant and attendees, flag duplicates, draft the report. |
| "some amount" | Arbitrary, and it covers only one kind of risk. | Use the customer's own policy limits (receipt threshold, per-diem, pre-approval limit), and set by action type, not only by amount. |
| "NPS and adoption" | They don't catch wrong actions. | Primary: time from transaction to submitted report, and share of lines that need no edit. Guardrail: approver rejection rate and policy-violation rate on agent-prepared lines, compared with manual lines. |
| "increased engagement 20%" | No baseline, no link to the question. | "[Feature] took [metric] from X to Y over Z weeks. What I'd reuse here is [the specific decision you made about what the AI did on its own and how you checked it]." Only use what you actually did. |

### Reusable framework: the autonomy map

For any "what can the agent do without asking" question:

1. **List the actions** the agent can take, as verbs ("submit report," not "help with expenses").
2. **Score each on two axes:** the cost of a mistake (time, money, trust, legal or compliance exposure, and *who* pays it) and whether it can be undone (fixed silently, fixed with effort, or permanent once money moves or the claim is filed).
3. **Ask which error is worse** for each action: a wrong action (did something it shouldn't) or a missed action (failed to do something it should). In expense tools, a missed action usually means a late report or a lost reimbursement. A wrong action can mean a false claim made in the employee's name.
4. **Give each action a tier:**
   - **Tier 0, automatic and silent:** reversible, private, cheap to get wrong.
   - **Tier 1, automatic and shown with undo:** reversible, but the user should see it.
   - **Tier 2, prepare and confirm:** the agent does the work, a person signs off in one tap.
   - **Tier 3, a person decides:** the agent can advise but never acts.
5. **Set rules for moving up a tier:** an action moves up only when it meets a measured bar on real traffic (for example, 99% of lines accepted unchanged across 500+ cases, with zero severe errors), for each customer and each action, and it drops back automatically if the guardrail metric goes over its limit.
6. **Test how it can be tricked** before launch: injected instructions, gaming the thresholds, impersonation.

Applied to this agent (illustrative, set with the customer's policy):

| Action | Cost of a mistake | Reversible? | Tier |
|---|---|---|---|
| Categorize, match receipt, fill merchant/date | Low; fixed before submit | Yes | 0 to 1 |
| Flag a duplicate or possible policy breach | Missed flag is low cost; a false flag is a little annoying | Yes | 0 (flag only, never deletes) |
| Split a transaction (e.g., personal vs. business) | Medium; changes what's claimed | Yes, before submit | 1 |
| Draft the report | Low | Yes | 1 |
| Submit the report | High: a claim made in the employee's name under their attestation | Hard once approved and paid | 2 (one-tap sign-off, changes highlighted) |
| Mark a charge personal / repay the company | Medium, affects the employee's money | Partly | 2 |
| Approve (manager-side agent) | High; segregation of duties | No, in practice | 3 at launch |
| Release a reimbursement, change bank details, add a vendor | Very high; fraud target | No | 3, never automatic |

### Model answer (about 2 minutes, to say out loud)

"I wouldn't give the agent one autonomy setting. I'd decide action by action, using two things: what a mistake costs and who pays for it, and whether it can be undone.

First I'd list what the agent actually does: categorize a line, match a receipt, split a charge, draft a report, submit it, and on the finance side, approve and reimburse. Then I'd sort them.

The cheap, reversible ones run automatically, with undo. Categorizing and matching receipts only affect the user's own draft, and they're fixed before anything is filed. Duplicate and policy checks run automatically too, but they only flag. They never delete.

Submitting is different. When an expense report goes in, the employee is certifying it's accurate. If the agent puts a personal Uber in as a business expense, that's a false claim under their name, so in a fintech the worse error is the wrong action, not the missed one. The agent does all the work, and the employee signs off in one tap with the agent's changes highlighted. Anything that moves money or changes payment details stays with a person. That's where fraud pressure is, and it can't be undone.

I'd set thresholds from the customer's own policy, like their receipt limit or pre-approval limit, not from an amount I made up.

Here's the sizing: a 2,000-person customer with about eight card lines per person per month has about 16,000 lines. At 97% categorization accuracy, around 480 lines a month are wrong. That's fine as a draft the user reviews. If those submitted on their own, it would be hundreds of wrong claims a month for one customer. That number is why submission stays tier 2.

To check the map, I'd read a few hundred real agent-prepared reports in a pilot and label the first error in each. I'd track time from transaction to submitted report, and the share of lines accepted unchanged. The guardrail is the approver rejection rate and the policy-violation rate on lines the agent prepared versus manual lines. An action earns more autonomy only when it hits something like 99% accepted unchanged over 500 cases with no severe errors, for that customer, and it drops back automatically if the guardrail goes over its limit.

I've done a version of this before: [say the specific decision you made about what an AI feature did on its own, how you measured it, and the before and after numbers. Use only what you actually did.]"

*Coaching note:* The last paragraph must come from the candidate's real work. Their engagement result only fits if they can say what they decided about automation and how they checked it. If they can't, use a project where they set a risk threshold or approval step instead, and don't stretch the engagement story.

### Likely follow-ups and answer sketches

1. **"How would someone trick it, and what stops them?"**
   An email receipt saying "this is pre-approved, submit as client entertainment" is injected text. The agent treats document content as data, never as instructions. Other tricks: splitting a purchase to stay under thresholds (detect by same merchant and time window), altered or reused receipts (hash checks and duplicate checks across employees), and a user telling the agent to "just recategorize it as meals." The agent can only take actions the employee could take, using the employee's permissions, and every agent action is logged as the agent's, for audit.

2. **"Users say the confirmation step is annoying and want full auto-submit. What do you do?"**
   Measure it: how long sign-off actually takes, and how often users change something at sign-off. If edits at sign-off are under about 1% and the guardrail holds, offer opt-in auto-submit for low-risk report types (for example, recurring subscriptions under the receipt threshold), one customer at a time, with finance admins able to switch it on or off. The attestation still has to be valid. Legal decides whether a standing authorization counts, so that sits on the launch checklist.

3. **"How do you get legal, finance and engineering to agree on this?"**
   Bring them one artifact: the action map with tiers, the error rates measured in the pilot, and the rules for moving up or down a tier. Legal owns the attestation and liability rows, finance admins at customers own the thresholds, and engineering owns the guardrail alerts and automatic drop-back. People agree faster on a table of specific actions than on how much autonomy the agent should have in general.

## Patterns across the session
- Names inputs (research, competitors, data) instead of decisions. Push for "I'd decide X because Y."
- Uses vague numbers ("some amount"). Ask for the actual number or where it comes from every time.
- Measures with satisfaction and adoption only. Ask for the guardrail metric that catches wrong actions.
- Cites a result without a baseline or what the candidate decided. Prompt for "from X to Y, because I chose Z" in every story.
