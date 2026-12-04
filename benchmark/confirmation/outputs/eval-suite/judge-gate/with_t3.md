# Can this LLM judge gate releases of the claims summarizer?

## Short answer
- **Not yet, and not on its own.** The judge catches only 8 of the 14 summaries your claims lead failed (TNR 0.57). As a release gate it would wave through roughly 4 in 10 bad summaries. Its TPR is fine (24 of 26 good summaries passed, 0.92). The problem is that it is too lenient.
- **Real pass rate:** about **71%** once the judge's errors are corrected, against the 78% it reported. With only 40 labels the plausible range is wide, **about 45% to 80%**. Don't quote 78% to anyone.
- **Next:** read the 6 bad summaries it passed, move the checks that can be deterministic into code, narrow the judge, label more summaries (at least 30 fails, ideally 50), and measure again on a held-out set. Until then, gate releases on code checks plus human review.

## Assumptions
- The 40 labeled summaries were a random sample of the same traffic as last week's 2,000. If they were picked as hard or suspicious cases, the share of failures differs and the correction below changes.
- The claims lead labeled with one written definition of pass/fail. Each "fail" means a summary that should not go to an adjuster as written.
- All 40 are being treated as a test set. None of them were used as examples in the judge prompt.

## 1. Judge validation numbers

| | Judge PASS | Judge FAIL | Total |
|---|---|---|---|
| Human PASS | 24 | 2 | 26 |
| Human FAIL | 6 | 8 | 14 |
| Total | 30 | 10 | 40 |

| Metric | Value | 95% interval (Wilson) | Reading |
|---|---|---|---|
| TPR (good summaries the judge passes) | 24/26 = **0.92** | 0.76 to 0.98 | Acceptable |
| TNR (bad summaries the judge fails) | 8/14 = **0.57** | 0.33 to 0.79 | Too low for a gate |
| Raw agreement | 32/40 = 0.80 | | Misleading on its own |
| Share of judge passes that are actually bad | 6/30 = 20% | | 1 in 5 "passes" is a failure |

I computed these with `scripts/judge_agreement.py`. It also warns that there are fewer than 20 human-labeled fails, so the TNR estimate is not reliable yet.

**Why 80% agreement looks better than it is:** most outputs pass, so agreement is driven by the easy cases. A gate exists to stop bad releases, and the number that measures that is TNR. Your bar for a release gate should be TPR and TNR both at or above 0.9 on held-out labels. A claims summary that goes out with a wrong amount, a missed exclusion or the wrong date of loss costs much more than one blocked by mistake, so TNR matters more of the two.

## 2. What the real pass rate probably is
Correcting the judge's observed pass rate for its own error rates:

```
true pass ≈ (observed + TNR − 1) / (TPR + TNR − 1)
          = (0.78 + 0.571 − 1) / (0.923 + 0.571 − 1)
          = 0.351 / 0.494 ≈ 0.71
```

- **Point estimate: about 71%.** Of the 2,000 summaries, about 1,420 are good, not the 1,560 the judge passed.
- **Uncertainty:** TNR rests on 14 fails, so I re-ran the correction across the plausible TNR range (0.33 to 0.79). The result moves from about 45% to about 80%. If TPR also varies within its range, the estimate becomes unstable.
- **Cross-check:** the claims lead passed 26 of the 40 labeled summaries (65%, interval 50% to 78%). This independent read is consistent with a true rate below 78%.
- **What this means in practice:** if the labeled sample is representative, about 1 in 5 of last week's judge-passed summaries (on the order of 300) were ones the claims lead would have failed.

Treat 71% as a best estimate with a wide band. The honest statement is: "Probably about 70%, and we can't rule out much lower until we have more labeled fails."

## 3. What to do next

### Step 1: Read the disagreements (this week, claims lead plus PM)
- Read the **6 human-fail, judge-pass** summaries and write one note per summary on what was wrong. Do the same for the other 8 fails, so you know which failure types the judge does catch.
- Group the notes into failure types. Typical types for claims summaries are wrong amount, wrong date of loss, wrong claimant or policy number, missed coverage exclusion, invented fact not in the file, omitted key event, and wrong liability or fault statement. The real list should come from your notes, not from this one.
- Read the **2 human-pass, judge-fail** summaries to see what the judge is over-strict about.

### Step 2: Move deterministic checks out of the judge
Anything that can be checked against the claim file should be a code check, not a judge call:
- Claim number, policy number and claimant name match the source record.
- Amounts (reserve, paid, claimed) match the source within tolerance.
- Dates (loss, report, policy period) match the source.
- Required sections are present (format or schema check).
- Forbidden content is absent, for example a coverage determination when the summarizer is not supposed to make one.

These checks are exact and cheap, and they probably cover part of what the judge is currently missing.

### Step 3: Narrow the judge
Replace the single "is this summary good?" judge with one binary judge per subjective failure type. Likely candidates are **faithfulness** (every statement is supported by the claim file) and **completeness** (no material event, exclusion or injury is omitted). Give each judge a written pass/fail definition built from the notes in Step 1. Include the kinds of misses it currently lets through as labeled fail examples.

### Step 4: Label enough to measure properly
- Label 100 to 150 more summaries, including **at least 30 human fails, ideally 50**. Real traffic has about 30% fails, so this takes roughly 100 to 170 random summaries. To reach the fail count faster, add outputs from older prompt versions or weaker models.
- If possible, have a second adjuster double-label 30 of them. If two humans disagree often, the pass/fail definition needs work before any judge can match it.
- Split the labels into a few few-shot examples, a dev set for tuning the prompt, and a held-out test set that is scored once.
- Iterate on dev. When dev TPR and TNR are both at or above 0.9, score the test set once. With about 50 test fails, a measured TNR of 0.9 has a lower bound near 0.8, which is good enough to trust.

### Step 5: Gate releases in the meantime
Until a judge passes validation:
- **Gate:** code checks must pass at 100% on the regression set for must-pass fields (amounts, dates, identifiers).
- **Review:** the claims lead reviews a fixed sample of about 30 summaries per release candidate against the written definition.
- **Signal only:** keep running the current judge and report its number with the correction applied, but do not block or approve releases on it.

### Step 6: Once a judge is accepted
- Report the corrected pass rate alongside the raw pass rate every time.
- Run each case 3 or more times per release candidate, because the summarizer is non-deterministic.
- Re-check judge agreement each quarter, or whenever the judge model or prompt changes, on about 30 freshly labeled summaries.
- Each week, sample live summaries, repeat the error analysis, and add new failure types as cases. Compare the eval results with adjuster signals such as summaries they edit, reopen or reject.

## Decision
**Do not use the current judge as a release gate.** Use it as a monitoring signal and always report it with the correction. Gate releases on code checks plus claims-lead review until a narrowed judge reaches TPR and TNR of at least 0.9 on a held-out set with 30 or more labeled fails.
