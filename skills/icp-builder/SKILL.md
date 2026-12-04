---
name: icp-builder
description: Builds an ideal customer profile from evidence rather than guesses, separating who buys from who uses, naming the buying triggers, jobs and disqualifiers, scoring each trait by how strong its evidence is, and turning the profile into targeting rules sales, marketing and research can apply. Use when defining or revisiting who a product is for, choosing a segment to enter, or recruiting for discovery.
---

# ICP builder

An ideal customer profile is a bet about who gets the most value fastest and pays for it. Written from intuition, it describes the customer you want. Written from evidence, it describes the customer who actually succeeds, and it changes what you build.

## Example and template
See `references/example.md` for a complete worked example (rendered as `assets/example.html`), and use `assets/template.md` for the structure. Evidence goes in the shared ledger described in `references/evidence-ledger.md`.

## Inputs
- Your best customers today: highest retention, fastest time to value, expansion. Pull the list from data, not memory.
- Your worst fits: churned, slow to activate, heavy support load, discounted to close.
- Won and lost deals with reasons, and where the buying conversation started.
- Any discovery interviews already in the ledger.
If you have fewer than about 20 customers, say so: the profile is a hypothesis to test in discovery, and every trait starts as `A`.

## Steps
1. **Split best from worst.** Compare the top and bottom 20% by retention and time to value. List the traits that differ: size, industry, stack, team shape, volume, geography, buying motion. Traits shared by both groups are not ICP traits.
2. **Separate the roles.** For each segment name the **buyer** (signs), the **champion** (pushes it internally), the **user** (lives in it daily) and the **blocker** (security, finance, IT). Their jobs and objections differ.
3. **Write the jobs.** For each role, the job in their words: "When ___, I want to ___, so I can ___." Attach evidence ids. A job with no `O` or `R` evidence is an assumption.
4. **Name the triggers.** What event makes them look for a solution now: a season, a hire, a policy change, a failed tool, a new regulation. Triggers decide timing and messaging; they are often more useful than firmographics.
5. **Write the disqualifiers.** Who looks like a fit but fails: the traits of your worst customers. A profile without disqualifiers will not stop a bad deal.
6. **Score every trait.** For each trait: strength of evidence (O, R, A), how many customers it rests on, and how much it predicts success. Mark the two or three that matter most.
7. **Size it honestly.** How many accounts match, from what source, and the reachable share. Label the estimate's strength.
8. **Turn it into rules.** Targeting rules others can apply without you: fields in the CRM, signals in product data, screener questions for research. Example: "10 to 40 support agents AND store integration connected AND more than 1,500 returns a month."
9. **Write persona seeds.** For each role in the main segment, a short seed for the simulated panel in `prototype-review`: the job, the trigger, the tools they use today, what they fear getting wrong, and the ledger ids behind each line. Seeds come only from the ledger; a trait with no evidence is left out, not imagined.
10. **Say what would change it.** The evidence that would split, shrink or replace the segment.

## Visual output
When you can produce a page (an HTML artifact or file), deliver the output as one self-contained page in the style of `assets/example.html`: copy its `<style>` block, lead with three KPI tiles and an "At a glance" visual showing ICP cards with the trait scores and disqualifiers, then the full content. See `references/visual-kit.md` for components and color rules. When you can only write Markdown, keep the same structure and use bracketed labels such as `[O]` and `[HIGH]`.

## Checks
- Every trait has an evidence strength and a count
- Buyer, champion, user and blocker are named separately
- At least two triggers and two disqualifiers
- Targeting rules use fields someone can actually query
- The size estimate states its source
- Every persona seed line cites a ledger id

## Common mistakes
- Describing the customer you wish you had instead of the one who succeeds
- Firmographics only, with no trigger or job, so the profile cannot tell you when to reach out or what to say
- One persona for buyer and user when they want different things
- No disqualifiers, so every lead looks like a fit
- Treating a few loud customers as the segment
