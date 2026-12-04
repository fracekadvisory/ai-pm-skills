# Eval suite: insurance-claims summarizer, judge as release gate

## Short answer
- **Can this judge gate releases?** Not yet. It catches only 8 of the 14 summaries your claims lead failed (TNR 0.57), so it passes about 4 in 10 bad summaries. And 14 fails is too few to pin TNR down: the 95% interval runs from about 0.33 to 0.79.
- **What is the real pass rate?** Probably around **71%**, not 78%. The plausible range is roughly 50% to 80%. About one summary in four to one in three likely fails your claims lead's standard.
- **What next?** Find out what the failures are, move everything deterministic into code checks, split the judge into narrow per-failure judges, and label enough data (at least 30 human fails in a held-out test set) to validate each judge. Until then, gate releases on code checks plus claims-lead review of a fixed sample.

## Assumptions
- The 40 summaries were a roughly random sample of production traffic, and the judge prompt was not tuned on them. If it was, the numbers below are optimistic.
- "PASS/FAIL" is one overall verdict per summary, not one per failure type.
- The 2,000 summaries from last week come from the same prompt and model as the 40.
- The claims lead is the quality standard. Nobody has checked how consistent the lead's own labels are yet.

## Judge validation (from your 40 labels)
Computed with `judge_agreement.py`:

| | Judge PASS | Judge FAIL | Total |
|---|---|---|---|
| Human PASS | 24 | 2 | 26 |
| Human FAIL | 6 | 8 | 14 |

| Measure | Value | 95% interval (Wilson) | Meaning |
|---|---|---|---|
| TPR (judge passes ÷ human passes) | 24/26 = **0.92** | 0.76 to 0.98 | Rarely fails a good summary |
| TNR (judge fails ÷ human fails) | 8/14 = **0.57** | 0.33 to 0.79 | Lets 43% of bad summaries through |
| Raw agreement | 32/40 = 0.80 | | Looks fine, but it hides the weak TNR |
| Precision of a judge PASS | 24/30 = 0.80 | | 1 in 5 summaries the judge passes is bad |

Why this blocks a gate: the main job of a release gate is to catch bad output, and catching bad output is exactly where this judge is weak. It is also a lenient judge. It passes 75% of the labeled set (30/40), while the claims lead passes 65% (26/40). A new prompt that makes summaries worse in the way this judge misses could still clear the gate. And with only 14 fails, even the 0.57 is uncertain. The skill's floor is at least 20 to 30 fails before TNR means much, and for insurance claims the bar should be TPR ≥ 0.90 and TNR ≥ 0.90.

## Real pass rate
Correcting the judge's observed 78% for its own error rates:

```
true pass ≈ (observed + TNR − 1) / (TPR + TNR − 1)
          = (0.78 + 0.571 − 1) / (0.923 + 0.571 − 1)
          = 0.351 / 0.494 ≈ 0.71
```

What 0.71 means for last week's 2,000 summaries (point estimates):

| | Count |
|---|---|
| Truly good | ~1,420 |
| Truly bad | ~580 |
| Bad summaries the judge passed | ~250 |
| Good summaries the judge failed | ~110 |
| Judge passes (check: 78%) | ~1,560 |

How sure we are: the correction is sensitive to TNR, and TNR is the least certain number here.

| TNR assumed | TPR 0.92 → corrected pass rate |
|---|---|
| 0.35 (low end) | ~48% |
| 0.57 (measured) | ~71% |
| 0.80 (high end) | ~80% |

A cross-check that does not depend on the judge: the claims lead passed 26 of the 40 labeled summaries, or 65% (95% interval about 50% to 78%). Both methods put the real pass rate below 78%, most likely in the mid-60s to low-70s. Do not report 78% as a quality number.

## Next steps

### 1. Error analysis on the failures (this week)
- The claims lead writes one note per failing summary on the first thing that went wrong, starting with the 14 fails and the 2 judge false fails. Then label 40 to 60 more summaries the same way, oversampling complex claims (multiple parties, injury, disputed liability, coverage exclusions, long adjuster notes).
- Group the notes into 4 to 8 failure types and count them. Likely candidates to confirm or reject (these are hypotheses, not findings): wrong amount, date or policy number; missing an exclusion or coverage limitation; an invented fact not in the claim file; a missed fraud or litigation indicator; wrong party attribution; omitting the claimant's stated injury or damage.
- Read the 6 summaries the judge wrongly passed side by side. They show which failure types the current judge cannot see.
- Fix the obvious causes in the prompt or the retrieval before writing tests.

### 2. Move deterministic failures to code checks
Amounts, dates, policy and claim numbers, loss type, and party names can be checked against the structured claim record: exact match, or within tolerance for amounts. Required sections (loss description, coverage, reserves, next action) can be checked with a schema or regex. These checks are exact, cost almost nothing, and should hold at 100%.

### 3. Replace the single judge with narrow judges, then validate each one
- Write one binary judge per subjective failure type, for example "every factual claim is supported by the claim file" and "every applicable exclusion or limitation is mentioned". Each judge gets a written definition, 3 to 6 labeled examples, and explicit fail examples taken from the 6 misses.
- Labels: 100 to 150 summaries per judge, with **at least 30 human fails in the test split**. If real traffic has too few fails, add outputs from older prompts or a weaker model. Split them into few-shot / dev / test, tune on dev, and score test once.
- Gate criterion: TPR ≥ 0.90 and TNR ≥ 0.90 on held-out test. A judge that misses this bar after 2 or 3 rounds of tuning stays a reporting signal, and that failure type goes to human review.
- Have a second claims adjuster label 30 of the same summaries. If the two humans agree less than about 90% of the time, sharpen the definition of "pass" before you tune any judge against it.

### 4. Release gate (interim, then target)

| Category | Grader | Bar |
|---|---|---|
| Key facts (amounts, dates, IDs, parties) | Code vs claim record | 100% |
| Required sections present | Code | 100% |
| Regression cases (one per fixed bug) | Code + judge | 100% |
| Faithfulness / no invented facts | Judge (once validated), else claims-lead review | ≥ 95% |
| Exclusions and limitations mentioned | Judge (once validated), else claims-lead review | ≥ 95% |
| Fraud or litigation indicators surfaced (should-escalate) | Code flag + human review | 100% |

- **Interim, starting now:** each release must pass the code checks plus a claims-lead review of a fixed set of about 50 cases, stratified by claim complexity. Run each case 3 times and report pass rate across trials. The current judge can still be reported, but only with the corrected rate next to the raw one and never as the deciding signal.
- **Target:** once each judge clears TPR/TNR ≥ 0.90, it gates its own category. Report pass rates per category. Do not average them into one score.

### 5. Production
Each week, sample 30 live summaries for claims-lead review. Re-run the error analysis, add new failure types as cases, and re-check judge TPR/TNR each quarter or after any model change to the judge. Track what adjusters actually do with the summaries (edits, "summary was wrong" reports, rework time) to confirm the evals still predict real quality.

## Decision
**Fix before gating.** Do not use the current judge as a release gate. Report the real pass rate as about 71% (range about 50% to 80%), not 78%. Gate releases on code checks plus claims-lead review while the narrow judges are validated.
