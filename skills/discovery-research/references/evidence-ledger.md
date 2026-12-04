# The evidence ledger

One file, `evidence.jsonl`, shared by every discovery skill. It is a chain: **sources → findings → insights → opportunities → decisions → metrics**, with tensions, assumptions, the questions the work must answer, and a log of the AI prompts used. Every decision can be traced back to the source that supports it, and every source forward to what it changed.

One JSON object per line. The id prefix says which layer the line belongs to. Validate with `python skills/discovery-loop/scripts/evidence.py evidence.jsonl`.

## Layers
| Prefix | Layer | Required fields | Optional |
|---|---|---|---|
| `Q-` | Question the work must answer (from the brief or the decision) | `question` | `answered_by` (ids) |
| `J-` | Opportunity: a customer job worth serving, with its horizon | `label`, `job`, `horizon` | `bet` (the decision that acts on it) |
| `S-` | Source: an interview, recording, ticket set, review set, product walk, listing, dataset, simulation or brief | `kind`, `title`, `date` | `locator`, `notes` |
| `F-` | Finding: one claim from one or more sources | `claim`, `sources`, `strength`, `stage` | `segment`, `job`, `count`, `notes` |
| `A-` | Assumption: something a decision needs that is not yet proven | `statement`, `risk`, `test`, `status` | `findings` |
| `I-` | Insight: what two or more findings mean together | `statement`, `findings` | `against` |
| `T-` | Tension: two pulls a decision has to settle | `pulls`, `resolved_by` | `reopen_if` |
| `D-` | Decision: the call, and what it rejected | `call`, `rejected`, `why`, `tradeoff`, `change_mind` | `insights`, `findings`, `tensions`, `assumptions`, `metrics` |
| `M-` | Metric that shows whether a decision worked | `name`, `target`, `decision` | `baseline` |
| `P-` | AI prompt log: what an agent was asked, and what a person corrected | `purpose`, `prompt`, `review` | `outputs`, `corrections` |

Field values:
- `kind`: `interview`, `recording`, `tickets`, `reviews`, `sales`, `survey`, `analytics`, `walk` (hands-on product teardown), `listing` (public page, pricing, docs), `simulation`, `brief`
- `strength`: `O` observed (we saw it in behavior or data), `R` reported (someone told us), `A` assumed (our inference, or a simulation)
- `stage`: `icp`, `discovery`, `competitive`, `teardown`, `feedback`, `prototype`
- `horizon`: `now`, `next`, `later`, `not now`. A finding's `job` is the `label` of a `J-` line, such as `J1`
- `risk`: `H`, `M`, `L`. `status`: `open`, `validated`, `invalidated`

## Rules
1. **One claim per finding.** "Agents spend 55% of return handle time checking eligibility" is one finding; adding "and they want a portal" makes two.
2. **Strength rates the evidence, not your confidence.** Eight interviews saying the same thing is still `R`. Only behavior and data are `O`.
3. **Counts, not adjectives.** "7 of 10 S1 leads", not "most leads".
4. **Keep the evidence against you.** Contradicting findings stay in the ledger and go in an insight's `against` list.
5. **An insight needs two or more findings, from at least two sources.** One finding is a finding.
6. **Simulated feedback is always `A`.** It can point to where to look; it never counts toward an insight's two findings, and a decision cannot rest on simulation alone.
7. **Every decision names what it rejected and what would change your mind.** A decision with no rejected option was not a decision.
8. **Every decision traces to evidence.** At least one insight or finding, and anything it still depends on as an assumption.
9. **One source, one id.** The same interview or page logged twice splits its weight and breaks the trace; merge duplicates.
10. **Agents append; the coordinator merges.** Agents never renumber, rewrite or delete lines another agent wrote.
11. **Log the prompts that mattered,** with what a person reviewed and corrected. Where an agent was wrong, the correction belongs in the ledger, not in a chat.

## Example lines
```json
{"id":"Q-01","question":"Should Tandem build returns help for S1 teams, and which part?","answered_by":["D-01","D-02"]}
{"id":"J-01","label":"J1","job":"Decide whether a return is eligible","horizon":"now","bet":"D-02"}
{"id":"S-03","kind":"recording","title":"Six screen recordings of return tickets, Oakline","date":"2026-11-12"}
{"id":"F-04","claim":"Checking eligibility takes 55% of return handle time","sources":["S-03"],"strength":"O","stage":"discovery","segment":"S1","job":"J1","count":"6 of 6 recordings"}
{"id":"I-01","statement":"The slow part of a return is the eligibility check, not the reply","findings":["F-04","F-05","F-11"],"against":["F-07"]}
{"id":"D-01","call":"Build an eligibility check inside the ticket","rejected":"A returns portal","why":"I-01; Loopback and Shopfront already own the portal","tradeoff":"We depend on their data","change_mind":"Pilot agents still open the returns app on more than 30% of tickets","insights":["I-01"],"assumptions":["A-02"],"metrics":["M-01"]}
```

## What the checker reports
- **Errors** (fix before moving on): unknown ids, missing required fields, invalid strength, duplicate sources, insights with fewer than two findings or one source, decisions with no evidence, no rejected option or no change-mind line, decisions resting only on simulation, metrics pointing at unknown decisions.
- **Warnings**: findings nothing uses, open high-risk assumptions behind a decision, decisions resting mostly on `A`, questions with no answer.
- **Opportunities**: each job's horizon, its evidence by strength and the decision that acts on it.
- **Coverage**: every question and whether it is answered, and the observed, reported and assumed share behind each decision.

## Where the ledger lives
The JSONL file is the working copy agents write to. People read, comment and decide in the hub, a linked workspace in Notion (or the team's tool) built by `discovery-hub`: one database per layer, related in both directions, with tasks in Linear or a Notion tasks database. `discovery-hub` syncs the two and re-runs the checker after every sync.
