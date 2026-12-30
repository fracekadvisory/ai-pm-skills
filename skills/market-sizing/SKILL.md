---
name: market-sizing
description: Sizes a product opportunity bottom-up from the ICP's targeting rules, real account counts and price, as ranges with the evidence strength of every input, compares segments and levers such as retention, and turns the result into where to play and the horizon for each opportunity. Use when deciding which market or segment to pursue, setting now, next and not-now horizons, or checking whether a bet is big enough before a PRD.
---

# Market sizing

Top-down market numbers ("a $4B returns software market") do not change decisions. Counting the accounts you can reach, what share might buy and what each is worth does. Every input carries its evidence strength, so the weak ones are visible and get tested.

## Example and template
See `references/example.md` for a complete worked example (rendered as `assets/example.html`) and use `assets/template.md`. Run the numbers with `scripts/sizing.py sizing.json`; `sizing.example.json` is the example's input. Results go to the shared ledger (`references/evidence-ledger.md`) as findings and set the `horizon` of `J-` lines.

## Steps
1. **Segments from the ICP.** Use the targeting rules from `icp-builder` to count accounts: your base first (observed), then accounts outside it (usually assumed). Two to five segments.
2. **Value per account.** Price times twelve, plus any core revenue a new account brings. Use the price being tested, not a hoped-for one.
3. **Adoption as a range.** The share that buys in year one, low and high, from pilot data, comparable launches or attach rates. Without data, the range is wide and labeled `A`.
4. **Levers that are not new revenue.** Retention, expansion or cost to serve, each with the account count and value per point.
5. **Run it.** `scripts/sizing.py` prints each segment's range, the total, the largest upside and every assumed input.
6. **Read it.** Where the money is, how much rests on assumptions, and what a small test would narrow the widest range.
7. **Set horizons.** Now, next, later or not now for each opportunity, with the reason. Feed them back to the ledger and the strategy.

## Deliver it
The steps above are how you work, not the outline of your answer. Write for the person who asked.
- **Answer first.** Open with the recommendation, the one or two numbers behind it, and any decision the reader has to make.
- **Biggest effect first.** If you suggest starting with something smaller, say why.
- **Only what changes a decision or an action.** Give a step that turned up nothing one line, or leave it out. Always keep a risk, limit or failure the reader would be sorry to find out about later.
- **The reader's words.** Replace method terms with plain language, or explain each one once.
- **No firmer than the evidence.** When the facts fit two explanations, give both and say what would settle it.

For a page (an HTML artifact or file), follow `assets/example.html`: copy its `<style>` block, put the answer at the top, then three KPI tiles and an "At a glance" visual showing segment range bars with evidence labels and the retention lever, then the rest. Components and color rules are in `references/visual-kit.md`. In Markdown, use bracketed labels such as `[HIGH]` and `[PASS]` instead of chips.

## Checks
- Counts come from targeting rules someone can query, not from a market report
- Every input is labeled O, R or A
- Ranges, not points, wherever adoption is unproven
- The cheapest test for the largest assumed input is named

## Common mistakes
- Top-down TAM as the headline
- One adoption number, presented as a forecast
- Counting accounts the product cannot reach yet
- Ignoring retention when the feature mostly protects existing revenue
