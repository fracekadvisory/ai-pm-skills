---
name: discovery-hub
description: Builds and keeps in sync a linked discovery hub in Notion, with databases for sources, evidence, insights, opportunities, decisions, assumptions, metrics and the prompt log related in both directions, a "where it stands" funnel page, PRDs linked to their decisions, and build tasks in Linear or a Notion tasks database, so every skill in the discovery loop writes to one place people can read, comment on and trace. Use when setting up a product team's discovery workspace, moving an evidence ledger into Notion or Linear, or connecting skills and agents to shared context.
---

# Discovery hub

Agents work fastest from a file; people decide in a workspace. The hub is the workspace: every layer of the evidence ledger as a Notion database, linked so you can click from a PRD to the decision, the insight, the evidence and the source, and back. Skills and agents read their context from it and write their output to it.

## Example and template
See `references/example.md` for a complete worked example (rendered as `assets/example.html`) and `assets/template.md` for the hub's pages and database fields. The ledger format is in `references/evidence-ledger.md`. Generate the build plan with `scripts/hub_plan.py evidence.jsonl --tasks tasks.json --out hub.json`.

## Before you build
- **Tools.** Needs a Notion connector, and a Linear connector for tasks if the team uses Linear. If one is missing, say which and offer the connection; do not rebuild the hub somewhere else.
- **Where.** Ask which Notion page the hub goes under. Create it private; the user shares it.
- **Existing hub.** If one exists, read it first and add to it; never duplicate databases.

## Build
1. **Plan.** Run `scripts/hub_plan.py` on the ledger. It prints the funnel and writes one database per layer with its properties and two-way relations, every row with its relations, and the tasks.
2. **Create the databases** in this order, so relations can point to existing databases: Sources, Evidence, Insights, Opportunities, Assumptions, Tensions, Decisions, Metrics, Prompt log, then Tasks (Notion) or a Linear project.
3. **Add the rows,** then the relations by ledger id. Keep the ledger id as a property on every row; it is how sync matches rows.
4. **Overview page.** "Where it stands": the funnel counts from the script, the open high-risk assumptions, the current bet, and links to each database's main view. Views: evidence by strength, opportunities by horizon, decisions with their metrics.
5. **PRDs and launch.** Each PRD from `ai-prd` is a page linked to its decisions. Tasks go to Linear as issues (acceptance criteria and the eval gate in the description, `eval-gate` label) or to the Notion Tasks database. The `gtm-readiness` checklist is a database with one row per item.
6. **Check it.** Open a PRD, follow it to a decision, an insight, a piece of evidence and its source. Every link should resolve.

## How the skills connect
| Skill | Reads from the hub | Writes to the hub |
|---|---|---|
| `icp-builder` | Evidence, Sources | Evidence (icp), persona seeds on the overview |
| `discovery-research` | Opportunities, Assumptions | Sources (interviews), Evidence |
| `competitive-teardown`, `saas-product-teardown` | Opportunities | Sources (walks, listings), Evidence |
| `feedback-synthesis` | Sources | Evidence (themes) |
| `market-sizing` | Opportunities | Evidence (sizing), Opportunity horizons |
| `prototype-review` | Evidence, persona seeds | Evidence (simulated and real), Assumptions |
| `discovery-loop` | All | Insights, Tensions, Decisions, Metrics, Prompt log |
| `ai-prd` | Decisions and their evidence | PRD page, Tasks |
| `gtm-readiness` | Decisions, PRD, Evidence | Readiness checklist, launch kit pages |

## Sync
- Agents append to the JSONL; people edit in Notion. Before each stage, pull changed rows from Notion into the ledger by id; after each stage, push new rows.
- Run `discovery-loop/scripts/evidence.py` after every sync and post the errors and warnings on the overview page.
- A conflict (the same row changed in both) is resolved by a person; never overwrite a human edit silently.

## Deliver it
The steps above are how you work, not the outline of your answer. Write for the person who asked.
- **Answer first.** Open with the recommendation, the one or two numbers behind it, and any decision the reader has to make.
- **Biggest effect first.** If you suggest starting with something smaller, say why.
- **Only what changes a decision or an action.** Give a step that turned up nothing one line, or leave it out. Always keep a risk, limit or failure the reader would be sorry to find out about later.
- **The reader's words.** Replace method terms with plain language, or explain each one once.
- **No firmer than the evidence.** When the facts fit two explanations, give both and say what would settle it.

For a page (an HTML artifact or file), follow `assets/example.html`: copy its `<style>` block, put the answer at the top, then three KPI tiles and an "At a glance" visual showing the hub's linked databases with row counts and which skill writes to each, then the rest. Components and color rules are in `references/visual-kit.md`. In Markdown, use bracketed labels such as `[HIGH]` and `[PASS]` instead of chips.

## Checks
- Every row carries its ledger id; every relation resolves
- The overview's counts match the script's output
- No sensitive customer data in rows; interviews are summarized, with recordings linked
- Tasks carry their eval gate

## Common mistakes
- Building pages instead of databases, so nothing can be filtered or traced
- One-way relations, so evidence cannot show what it changed
- Letting the hub and the ledger drift apart
- Copying full transcripts into rows
