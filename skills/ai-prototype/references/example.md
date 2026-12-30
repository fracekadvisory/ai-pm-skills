# Worked example: Reply Assist prototype

**Bottom line.** Yes, agents will send AI drafts. 56% went out with light edits against a 50% bar, and handle time fell 28%. Run the 10-workspace pilot, but fix return windows first: they were the top complaint, and one newer agent sent two wrong ones within seconds.

**Scenario (fictional).** Tandem sells helpdesk software to small e-commerce support teams. Before committing a team to Reply Assist, the PM builds a prototype with coding agents in four days and runs it with Oakline Furniture for one week.

## Scope page
- **User:** Oakline support agents (12), order status and return tickets only
- **Question:** Will agents send AI drafts for these tickets with light edits?
- **Signals and threshold:** share of drafts sent with edits under 20% of words (yes if ≥ 50%); median handle time on these tickets (yes if down ≥ 20%); agents' "wrong" flags with reasons
- **End to end:** ticket opens → intent and order lookup → draft appears in a side panel with sources → agent copies, edits, sends → outcome logged
- **Left out:** refunds, other ticket types, writing into the reply box directly, any customer-facing output
- **Simplest design:** one draft call with retrieval and order data. A separate classifier only because escalation must be checked before drafting. No agent.

## Task plan for coding agents

| # | Task | Acceptance criteria |
|---|---|---|
| 1 | Index Oakline's help center and macros with title, category and date metadata | 10 known questions return the right article in the top 3 |
| 2 | Order lookup through the store's read-only API | Returns the order named in the ticket for 20 sample tickets; never another customer's order |
| 3 | Escalation classifier | Flags all 8 sample chargeback and legal tickets |
| 4 | Draft call with JSON output (draft, sources, escalate) and schema validation | Valid JSON on 50 sample tickets; invalid output retried once |
| 5 | Side panel in the ticket view with sources and a "wrong" button with reasons | Agent can copy the draft in one click |
| 6 | Trace log | Every draft stores ticket id, intent, order id, retrieved article ids, prompt version, model, output, latency, tokens, outcome |

Secrets in environment variables; customer names and emails hashed in logs.

## Decision log (excerpt)
- Side panel, not the reply box: avoids sending a draft by accident, and makes "copied then edited" measurable.
- No tone polishing call: tested on 20 tickets, no difference agents noticed, and it doubled latency.

## Error analysis before the user test
Ran 40 historical tickets through the prototype and read every trace. First failures: 6 blended policies, 4 wrong order (previous order picked), 3 too long, 2 stale articles. Fixed order lookup and length before the pilot; the rest became eval cases. 18 eval cases written; all must-pass cases passing before day one.

## One week with Oakline
- 612 drafts shown; 341 sent with edits under 20% of words (56%); 148 heavily edited; 123 discarded
- Median handle time on these tickets: 6.1 → 4.4 minutes (−28%)
- Most common "wrong" reasons: wrong return window (19), previous order (11), too formal (9)
- Watching agents: two senior agents ignored the panel for the first two days, then used it for order status only. One newer agent sent drafts unedited within seconds, including two with the wrong return window.

## Learning note
- **Answer:** yes for order status and returns, with the threshold met.
- **Changes:** split return policy by product category; order number from the ticket subject first; over-reliance monitoring per agent.
- **Next test:** 10 workspaces for 8 weeks; does edit size fall as each workspace's edits become examples?
