# Can the LLM judge gate releases of the claims summarizer?

## Short answer

- **Not yet as the release gate.** On your 40 labeled summaries the judge catches only 8 of the 14 bad summaries. It lets through 43% of failures, and that is the error a release gate exists to prevent.
- **Your real pass rate is probably about 71%, not 78%,** and the 40 labels can't pin it down closely. A plausible range runs from the mid-40s to around 90%.
- **Next:** find out why the judge passed those 6 bad summaries, label more failing examples, rebuild the judge as narrow pass/fail checks with code checks for hard facts, and only use it as a gate once it meets agreed thresholds on a held-out labeled set.

## Assumptions

- The claims lead's PASS/FAIL is the standard we trust. It is one person's labels, which is a risk I return to below.
- The 40 summaries are broadly like production traffic. If they were chosen because they looked interesting or hard, the estimates below shift.
- A FAIL means the summary is not fit for an adjuster to rely on (wrong amounts, dates, coverage, parties or liability facts, or important items left out).
- The judge, its prompt and the model version were the same for the 40 labeled cases and the 2,000 unlabeled ones.

## 1. What the 40 labels say about the judge

|                  | Judge PASS | Judge FAIL | Total |
|------------------|-----------:|-----------:|------:|
| Human PASS       | 24         | 2          | 26    |
| Human FAIL       | 6          | 8          | 14    |
| Total            | 30         | 10         | 40    |

| Measure | Value | What it means |
|---|---|---|
| Raw agreement | 32/40 = **80%** | Looks fine, but hides the problem |
| True positive rate (judge passes a good summary) | 24/26 = **92%** (95% CI about 76–98%) | Rarely blocks good work |
| True negative rate (judge fails a bad summary) | 8/14 = **57%** (95% CI about 33–79%) | **Misses 43% of bad summaries** |
| Precision of a judge PASS | 24/30 = 80% | 1 in 5 summaries the judge passes is bad |
| Judge pass rate on the labeled set | 30/40 = 75% | vs. human pass rate 26/40 = 65%. The judge is lenient by about 10 points |

**Why this rules out a gate today:** a gate must catch regressions. Suppose a new prompt or model doubles the share of bad summaries. A judge that misses 43% of failures will report that change much more mildly than it is, and with only 14 failures behind the 57% figure, we don't even know the miss rate well. The real rate of catching failures could be as low as about a third.

## 2. What the real pass rate probably is

The 78% judge pass rate on 2,000 summaries mixes real passes with bad summaries the judge passed by mistake. Correcting for the judge's measured error rates (the Rogan-Gladen correction):

```
true pass rate = (observed pass rate + TNR - 1) / (TPR + TNR - 1)
               = (0.78 + 0.571 - 1) / (0.923 + 0.571 - 1)
               = 0.351 / 0.495
               ≈ 0.71
```

- **Point estimate: about 71%.** In other words, roughly 29% of last week's summaries (around 580 of 2,000) would fail the claims lead's standard, against the 22% the judge reports.
- **Uncertainty is wide.** Sampling error from the 2,000 is small (about ±2 points). Nearly all of the uncertainty comes from having only 14 labeled failures. I resampled the judge's error rates from the 40 labels: the middle 80% of results fall between about **58% and 92%**, and the 95% range runs from about **44% to 100%**. The correction is fragile because TPR + TNR − 1 is only about 0.49. When the judge only weakly separates good from bad, small errors in its measured rates move the corrected estimate a lot.
- **Cross-check:** on the labeled set alone, humans passed 65% while the judge passed 75%. That points the same way: the true rate is below what the judge reports.

**What to report today:** "Estimated pass rate is about 71% (likely range about 58–92%). The judge's 78% overstates quality." Don't report 78%.

## 3. What to do next

### Step 1: Study the 6 false passes and 2 false fails (this week)
- Have the claims lead write, for each of the 14 human FAILs, the specific reason it failed: wrong number, wrong date, missed exclusion or deductible, invented fact, wrong party, missing liability finding, and so on.
- Check which of those failure types the judge missed in the 6 false passes. My expectation, which needs checking: the misses are factual mismatches against the source claim file, which a single holistic "is this summary good?" judge tends to overlook.
- Look at the 2 false fails to see whether the judge's rubric is stricter than the business needs on some point.

### Step 2: Build a larger, failure-rich labeled set (2–3 weeks)
- Target about **150–200 labeled summaries with at least 50–60 failures**. Find failures by oversampling: summaries the judge failed, low-confidence cases, long or complex claims, multi-party claims, and claims with exclusions.
- Have a **second labeler** (another senior adjuster) label at least 50 overlapping summaries. Measure agreement between the two labelers (Cohen's kappa). If two experts disagree often, write down the rubric before tuning the judge any further.
- Split into a **development set** for improving the judge and a **held-out test set** that is used only to measure it.
- Keep a separate random sample of 100+ production summaries, labeled, for estimating the production pass rate without the bias from oversampling.

### Step 3: Replace the single holistic judge with targeted checks
- **Code checks for hard facts**: claim and policy numbers, dates of loss, amounts, deductibles and claimant names extracted from the summary and compared with the source record. These are cheap, exact and don't need a judge.
- **One binary LLM judge per failure type** that is left: for example "states a fact not in the source", "omits a coverage exclusion present in the source", "misstates liability or fault". Each judge sees the source documents, gives a short reason and returns PASS/FAIL.
- A summary passes only if it passes every check.

### Step 4: Validate the judges before they gate anything
- Measure each check's TPR and TNR on the held-out test set. Suggested bar for gating: **TNR ≥ 85–90% and TPR ≥ 85%**, with confidence intervals tight enough to mean something. That needs roughly 50+ failures for each failure type you care about.
- Fix the judge prompt and model version. Any change to either triggers re-validation on the test set.
- Recheck the judge against fresh human labels every month (around 30–50 summaries) to catch drift.

### Step 5: Define the gate itself
- Gate on a **fixed regression set** (the labeled cases plus known hard claims), comparing the candidate release with the current release on the same inputs. Block the release if the corrected pass rate drops by more than an agreed margin, or if any critical failure type (wrong amounts, invented facts) increases at all.
- Report corrected pass rates with ranges, not raw judge pass rates.

### In the meantime
- Until a judge passes Step 4, gate releases on **human review of a sample**: the claims lead reviews about 30–50 summaries from the candidate release next to the current one. Use the existing judge only as a triage signal (anything it fails gets human attention first), not as an approval.

## Decision summary

| Question | Answer |
|---|---|
| Use this judge as the release gate? | No. It misses about 43% of failures, measured on only 14 failure examples |
| Real pass rate? | About 71% (plausible range about 58–92%), not 78% |
| Most valuable next action | Diagnose the 6 false passes and label 50+ more failures |
| When can a judge gate releases? | When per-failure checks reach about 85–90% TNR and 85%+ TPR on a held-out labeled set |
