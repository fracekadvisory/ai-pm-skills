---
name: gtm-readiness
description: Runs the go-to-market readiness review for a launch, naming a point person for product, sales, customer success, support, marketing and legal, drafting the launch kit from the discovery hub (positioning, objection handling, help article, macros, training, FAQ, AI disclosure), asking the questions each function will be asked, scoring readiness and listing what blocks go/no-go. Use when preparing a feature or product launch, a pilot-to-general-availability move, or a go/no-go meeting.
---

# Go-to-market readiness

A launch is ready when every team that will face a customer can answer for it. This skill runs that check: who owns each function, what each needs, what is drafted, what is missing, and what blocks the date.

## Example and template
See `references/example.md` for a complete worked example (rendered as `assets/example.html`) and use `assets/template.md` for the run-through and launch kit. Track items in `readiness.json` (see `readiness.example.json`) and score them with `scripts/readiness.py`. Sources come from the hub (`references/evidence-ledger.md`).

## Steps
1. **Name the point people.** One person per function: product, sales, customer success, support, marketing, legal and ops. A function without one is a blocker.
2. **List what each function needs,** marking the items the launch cannot happen without as blockers. Start from the template's checklist; drop what does not apply.
3. **Draft from what exists.** Positioning and pitch from the ICP and competitive work; objection handling from the teardowns; the help article and macros from the PRD's AI behavior section; training from the prototype review; the FAQ from the ledger's decisions and their rejected options; the AI disclosure from the agent design. Cite the source of each draft. Never invent proof such as customer quotes or numbers; mark them missing.
4. **Ask the hard questions.** For each function, the five questions customers and colleagues will ask (see the template), answered from the hub. An unanswerable question becomes a missing item.
5. **Score it.** Run `scripts/readiness.py readiness.json`: readiness by function, open blockers, and a GO or NOT READY verdict.
6. **Run go/no-go.** Walk the blockers with each point person: fix, cut scope or move the date. Record the call and who made it.
7. **After launch.** Check the launch metrics at one and four weeks against the PRD, and feed what customers asked back into the hub.

## Deliver it
The steps above are how you work, not the outline of your answer. Write for the person who asked.
- **Answer first.** Open with the recommendation, the one or two numbers behind it, and any decision the reader has to make.
- **Biggest effect first.** If you suggest starting with something smaller, say why.
- **Only what changes a decision or an action.** Give a step that turned up nothing one line, or leave it out. Always keep a risk, limit or failure the reader would be sorry to find out about later.
- **The reader's words.** Replace method terms with plain language, or explain each one once.
- **No firmer than the evidence.** When the facts fit two explanations, give both and say what would settle it.

For a page (an HTML artifact or file), follow `assets/example.html`: copy its `<style>` block, put the answer at the top, then three KPI tiles and an "At a glance" visual showing readiness by function with point people and the open blockers, then the rest. Components and color rules are in `references/visual-kit.md`. In Markdown, use bracketed labels such as `[HIGH]` and `[PASS]` instead of chips.

## Checks
- Every function has a named point person
- Every draft cites where it came from
- Known limits are written for sales and support in plain words
- No item is marked done without the artifact linked
- The verdict follows the blockers, not the date

## Common mistakes
- Launch readiness meaning "engineering is done"
- Sales learning the limits from customers
- Support with no path for a wrong AI answer
- Marketing claims the evals do not support
- Moving the date without cutting a blocker or scope
