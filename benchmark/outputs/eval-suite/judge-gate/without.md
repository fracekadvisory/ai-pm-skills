# Can the LLM judge gate releases of the claims summarizer?

## Short answer

- **Not yet, and not as the only gate.** On the 40 labeled summaries the judge agrees with the claims lead 80% of the time, but it lets through 6 of the 14 summaries she failed (43%). One in five summaries the judge passes is a real failure.
- **The real pass rate is probably about 67%, not 78%.** The plausible range is roughly 53–78%. Forty labels can't pin it down more tightly than that.
- **Next:** label a stratified sample from last week's 2,000 (about 200 summaries), fix the judge using the failures it missed, then re-measure it on held-out labels against a pre-set bar. Until then, use the judge for triage and keep a human sample check in the release process.

## Assumptions

- The 40 labeled summaries were drawn at random from the same kind of traffic as last week's 2,000. If they were hand-picked (for example, "interesting" cases), every estimate below is biased in an unknown direction.
- The claims lead's label is ground truth. With only one labeler, we don't know how often a second expert would disagree with her. That disagreement rate is the ceiling for any judge.
- "PASS" means the summary is fit to ship. There is no severity scale, so a missed coverage exclusion and a typo count the same.

## 1. How good is the judge?

Confusion matrix (n = 40):

| | Judge PASS | Judge FAIL | Total |
|---|---|---|---|
| Human PASS | 24 | 2 | 26 |
| Human FAIL | 6 | 8 | 14 |
| Total | 30 | 10 | 40 |

| Metric | Value | What it means for a gate |
|---|---|---|
| Raw agreement | 32/40 = 80% | Looks fine, but it is inflated because most items pass |
| Cohen's kappa | 0.53 | Moderate agreement. Not strong enough to replace a human |
| **Failure catch rate** (judge FAIL given human FAIL) | 8/14 = **57%** (95% interval about 32–79%) | **The number that matters for a gate.** The judge misses about 4 in 10 bad summaries |
| Good-summary pass rate (judge PASS given human PASS) | 24/26 = 92% | It rarely blocks good work |
| Precision of a judge PASS | 24/30 = 80% | 20% of what the judge passes is actually bad |
| Precision of a judge FAIL | 8/10 = 80% | Most of its flags are real |
| Pass rate on the sample | Judge 75% vs. human 65% | The judge runs about 10 points too lenient |

The errors are lopsided. The judge is lenient: it makes 6 false passes for every 2 false fails. For a release gate, leniency is the dangerous direction, because it lets regressions through. In insurance claims, a summary that drops an exclusion, misstates a reserve or amount, or gets a date of loss wrong can lead to a wrong coverage or payment decision.

The bigger problem is sample size. A 57% catch rate measured on only 14 failures has a 95% interval of about 32–79%. We can't yet say whether the judge is mediocre or fairly decent. Either way, it isn't good enough to be the only gate.

## 2. What is the real pass rate?

The 78% judge pass rate on 2,000 summaries has to be corrected for the judge's errors. Two standard corrections give similar answers:

1. **Predictive-value correction** (treat the judge's verdicts as strata):
   0.78 × P(human PASS | judge PASS) + 0.22 × P(human PASS | judge FAIL)
   = 0.78 × 0.80 + 0.22 × 0.20 = **≈ 67%**
   Bayesian 95% interval, propagating the uncertainty from the 40 labels: **about 53–78%**.
2. **Error-rate correction** (Rogan–Gladen, which assumes the judge's catch and miss rates stay stable across weeks):
   (0.78 − 0.43) / (0.92 − 0.43) = **≈ 71%**
   Its interval is very wide (roughly 44–100%), because the denominator depends on just 14 failures.

**Best estimate: a real pass rate in the high 60s, most likely about 65–70%.** It is very unlikely to be as high as 78%. The 2,000-item sample contributes almost no uncertainty (±2 points). Nearly all of the uncertainty comes from having only 40 labels.

Also note that the sample's own human pass rate (65%) is close to the corrected estimate. The quality problem is real, not an artifact of the judge.

## 3. Should it gate releases?

Gate it now: **no.** With a 57% catch rate, a release that adds a new failure mode could pass the gate almost half the time, and we would be confident in a number that is about 10 points too high.

Use it now as:
- **A triage signal.** Judge FAILs are right 80% of the time, so send them to human review first.
- **A trend line, corrected for bias.** Report a "judge pass rate" next to the corrected estimate, never on its own.
- **A blocker only in one direction.** A big drop in the judge pass rate is a reliable warning. A high judge pass rate is not proof of quality.

## 4. What to do next

**Step 1: Read the 8 disagreements (this week, about 1 hour).**
Read the 6 false passes and the 2 false fails with the claims lead. Sort the misses into types, for example: wrong amount or figure, missing exclusion or condition, hallucinated fact, wrong claimant or party, or a tone/format issue the lead cares about and the judge's rubric doesn't cover. The fix depends on which type dominates.

**Step 2: Write a better rubric and break the judge into checks (1–2 weeks).**
- Write the claims lead's pass/fail criteria down as explicit, checkable rules. One overall "is this good?" question invites leniency.
- Use one binary check per failure type, each with the source claim file in context. A summary passes only if every critical check passes.
- Handle facts with code where possible. Compare amounts, dates, policy numbers and party names against the source fields. These checks are cheap and close to perfectly accurate, and they are often exactly what an LLM judge glosses over.
- Ask for the evidence (a quote from the source) before the verdict, and require a FAIL when the evidence is missing.

**Step 3: Build a proper labeled set (2–3 weeks, run alongside Step 2).**
- **Draw a stratified sample from last week's 2,000:** about 100 that the judge passed and 100 that it failed. Weight each stratum by its share (78/22). This gives a direct, unbiased real pass rate with an interval of roughly ±5 points. It also gives about 3–4 times more human-FAIL examples than we have now, which is what we need to measure the catch rate.
- **Double-label 50 items** with a second claims expert. If two experts agree only 85% of the time, a judge at 80% is close to the ceiling, and the answer is to clarify the rubric rather than to keep tuning prompts.
- **Record severity** (critical / major / minor) and the failure type for each FAIL.
- **Split the data.** Tune the judge on one part (dev) and report only on the other (held-out test). Tuning a prompt against 40 items and reporting on the same 40 overfits.

**Step 4: Set the bar before measuring the improved judge.**
Suggested criteria for using it as an automatic gate:
- Catch rate on **critical** failures ≥ 90%, with the lower bound of the 95% interval ≥ 80%. That needs roughly 60 or more critical-fail examples.
- Overall catch rate ≥ 80%, and good-summary pass rate ≥ 85% (so it doesn't block every release).
- Kappa against the claims lead ≥ 0.7, or within about 5 points of human–human agreement.

**Step 5: Run the gate with ongoing calibration.**
- Gate releases on (a) zero failed deterministic critical checks on a fixed regression set, plus (b) a corrected pass rate that is not significantly below the current production baseline.
- Every week, have a human label 30–50 randomly sampled production summaries. Re-estimate the judge's error rates and alert if they drift. Judges drift when the summarizer, the model behind the judge, or the mix of claims changes.
- Re-validate the judge whenever its prompt or model changes. Treat it like a release of its own.

## Summary for the decision-maker

The judge is a useful but lenient screen. It misses about 4 in 10 bad summaries, and it overstates quality by about 10 points. The real pass rate is likely in the high 60s, not 78%. Don't make it the only release gate yet. A few weeks of focused labeling (about 250 items, partly double-labeled) plus a criterion-based rewrite of the judge should tell us whether it can earn that role, with numbers we can defend.
