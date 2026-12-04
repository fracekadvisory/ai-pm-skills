# Judge validation: insurance-claims summarizer release gate

## Short answers
1. **Can we use this judge as a release gate?** Not yet. It catches good summaries well (TPR 0.92), but it **lets 6 of the 14 bad summaries through (TNR 0.57)**, and 14 fails is too few to pin even that number down. A release gate's job is to stop bad output, and this judge misses about 4 in 10 bad summaries.
2. **What is our real pass rate likely to be?** After correcting for the judge's errors, about **71%, not 78%**. Given how few labels there are, the plausible range is wide, roughly **45% to 89%**. All we can say with confidence is that the true rate is probably below 78%, and the gap could be much bigger.
3. **What next?** Read the 8 disagreements, write a sharper definition of a failed summary (or split the judge into narrower ones), get the claims lead to label more summaries until there are at least 30 to 40 human fails, keep a held-out test split, and re-measure. Gate only when TPR and TNR are both ≥ 0.9 on held-out data. Until then, use code checks plus claims-lead review of a sample as the gate.

## The numbers

| | Judge PASS | Judge FAIL | Total |
|---|---|---|---|
| **Human PASS** | 24 (TP) | 2 (FN) | 26 |
| **Human FAIL** | 6 (FP) | 8 (TN) | 14 |
| **Total** | 30 | 10 | 40 |

Output of `scripts/judge_agreement.py` on these 40 labels:

| Metric | Value | 95% interval (Wilson) | What it means |
|---|---|---|---|
| TPR (judge passes ÷ human passes) | 24/26 = **0.92** | 0.76 – 0.98 | Rarely fails a good summary |
| TNR (judge fails ÷ human fails) | 8/14 = **0.57** | 0.33 – 0.79 | Lets **43%** of bad summaries through |
| Raw agreement | 32/40 = 0.80 | | Looks fine, but hides the weak TNR |
| Precision of a judge PASS | 24/30 = 0.80 | | 1 in 5 summaries the judge passes is bad |
| Pass rate on the labeled set: judge vs. human | 75% vs. 65% | | The judge already runs ~10 points high on data we can check |

The script also warns: **fewer than 20 human-labeled fails, so TNR is not reliable yet.**

### Why 80% agreement is misleading
6 of the 8 disagreements go the same way: the judge passes summaries the claims lead failed. That's the dangerous direction for a gate. Agreement is high mostly because most summaries are good. A judge that passed everything would still agree 65% of the time and would catch zero bad summaries.

## Correcting the 78% pass rate
```
true pass rate ≈ (observed + TNR − 1) / (TPR + TNR − 1)
              = (0.78 + 0.571 − 1) / (0.923 + 0.571 − 1)
              = 0.351 / 0.494
              ≈ 0.71
```

- **Point estimate: ~71%.** Roughly 140 of the 2,000 summaries the judge passed last week are likely ones the claims lead would fail, about 7 points of overcounting.
- **Uncertainty:** I resampled the 40 labels and the 2,000-summary pass rate (bootstrap, 20,000 draws). The 90% range for the true pass rate is about **46% to 89%**, and almost all of that width comes from having only 14 labeled fails.
- **Sensitivity to TNR**, the number we know least about:

| If true TNR is | Corrected pass rate |
|---|---|
| 0.40 | 56% |
| 0.50 | 66% |
| 0.57 (measured) | 71% |
| 0.70 | 77% |
| 0.80 | 80% |

- **Caveats on the correction.** It assumes the 40 labeled summaries look like last week's 2,000 (same claim types, same summarizer version). It also assumes the judge's error rates don't change with claim type. If the 40 were picked for convenience or were used to write or tune the judge prompt, the real TNR is probably lower and the true pass rate lower too. The correction is also only usable because TPR + TNR (1.49) is above 1. If TNR were much worse, the formula would stop working.

## Can it gate? The decision
**No, not as the sole gate.** The reasons:
- **TNR 0.57 against a bar of ≥ 0.9.** Claims summaries feed coverage and payout decisions, so a missed bad summary costs more than a falsely failed good one. A gate that passes 43% of bad outputs will approve regressions.
- **14 fails is too few.** The TNR interval runs from 0.33 to 0.79. Even if the judge improves, 14 fails can't show that it clears 0.9.
- **One judge for "good summary" is too broad.** A single pass/fail across everything that can go wrong with a summary usually hides which failure the judge misses. We don't know yet what the 6 false passes have in common.
- **It's unclear whether these 40 were held out.** If they were also used to write or tune the judge, they count as dev data, and the held-out TNR could be worse.

**Fine for now:** use the judge as a **triage and monitoring signal**. Track its pass rate week over week, route judge-FAILs to the claims lead first, and report the corrected rate (≈ 71%, wide range), not the raw 78%.

## What to do next

**1. Read the 8 disagreements (this week, ~1 hour with the claims lead).**
For each of the 6 false passes, write down what made the claims lead fail it. Typical candidates in claims summaries: wrong or missing amount (claimed, reserved, deductible), wrong date of loss, missing coverage exclusion or denial reason, wrong party or policy number, invented detail not in the file, missed fraud or litigation indicator. Group them. This is error analysis, and it tells you what the judge can't see.

**2. Move every factual failure type to code checks.**
Amounts, dates, policy and claim numbers, party names, and required sections (cause of loss, coverage decision, next action) can be checked exactly against the structured claim record. These checks need no validation against labels and can gate immediately. This also leaves the judge a smaller job.

**3. Rebuild the judge as one or more narrow binary judges.**
For example, (a) "every claim in the summary is supported by the claim file" (faithfulness) and (b) "includes all material coverage issues and exclusions" (completeness). Each gets a written fail definition built from the disagreements, plus few-shot examples taken from the false passes.

**4. Get enough labels, especially fails.**
- Target **100 to 150 labeled summaries per judge, with at least 30 to 40 human fails**. If current output has too few fails, add summaries from older prompt versions or a weaker model.
- Split them: about 6 few-shot, about 40 dev, the rest **held-out test, scored once**.
- If possible, have a second claims reviewer double-label about 20 summaries. If two humans only agree, say, 85% of the time, the judge can't be held to more than that and the fail definition needs tightening.

**5. Re-measure and set the gate rule.**
Run `scripts/judge_agreement.py labels.csv --observed <rate>` on the test split. Gate only when **TPR ≥ 0.9 and TNR ≥ 0.9** with ≥ 30 test fails. Then:
- Release gate = all code checks at 100% on must-pass cases, **and** the corrected judge pass rate is at or above the agreed bar (set it before looking at results), **and** no drop against the previous release on the same case set, with each case run 3 times.
- Report the corrected pass rate, not the raw one.

**6. Until a judge qualifies, gate this way.**
Code checks on facts + a 50-summary claims-lead review of each release candidate against the current version. Any must-pass failure (wrong amount, missed exclusion, invented fact) blocks the release.

**7. Keep it calibrated.**
Each month, the claims lead labels about 30 production summaries, oversampling judge passes, and you re-check TNR. Re-validate the judge whenever the summarizer's model or prompt changes, or the judge's own model or prompt changes, since either can shift its error rates.

## Summary table

| Judge | Labels (dev / test) | TPR | TNR | Accepted? |
|---|---|---|---|---|
| Current claims-summary judge | 0 / 40 (14 fails) | 0.92 | 0.57 | **No.** TNR below 0.9 and too few fails to measure reliably |
| Rebuilt judges (faithfulness, completeness) | ~40 / ~60+ each, ≥ 30 fails | TBD | TBD | Gate only if both ≥ 0.9 |

**Decision:** don't gate releases on this judge yet. Report the real pass rate as about 71% (plausibly 45 to 89%), not 78%. Fix the judge's fail definition using the 6 false passes, move factual checks to code, label more summaries (≥ 30 fails), and re-validate on held-out data.
