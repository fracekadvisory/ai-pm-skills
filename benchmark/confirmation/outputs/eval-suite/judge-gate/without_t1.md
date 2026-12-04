# Can this LLM judge gate releases of the claims summarizer?

## Short answers

- **Release gate: not yet.** The judge passes 6 of the 14 summaries the claims lead failed (43%). As a gate, it lets through nearly half of bad summaries. With only 14 failing examples, its ability to catch failures is also very poorly measured.
- **Real pass rate: about 71% (point estimate), not 78%.** The uncertainty is wide: a plausible range is roughly 44% to 99%. The 78% overstates quality, but this data cannot say by how much with any precision.
- **Next:** run error analysis on the 6 false passes, split the judge into narrow pass/fail checks per failure type, check names, numbers and dates with code, and label about 250-300 more summaries (aiming for about 100 failures) before re-measuring. Until then, use the judge as a triage signal and keep human review on releases.

## Assumptions

- The 40 labeled summaries are a random sample of the same traffic as last week's 2,000. If they were hand-picked, all the estimates below are biased in an unknown direction.
- The claims lead's labels are the ground truth. There is only one labeler, so how much labelers disagree is unknown.
- "PASS" means the summary is acceptable for its downstream use (adjuster decision, customer communication). A bad pass, such as a wrong amount, a missing exclusion or a wrong date, costs much more than a false fail.
- Last week's traffic looks like the labeled sample, and the summarizer did not change between the two.

## What the 40 labels show

|  | Judge PASS | Judge FAIL | Total |
|---|---|---|---|
| **Human PASS** | 24 | 2 | 26 |
| **Human FAIL** | 6 | 8 | 14 |
| **Total** | 30 | 10 | 40 |

| Measure | Value | 95% interval (Wilson) | Meaning |
|---|---|---|---|
| Agrees when human says PASS (TPR) | 24/26 = **92%** | 76%-98% | Rarely fails good summaries |
| Catches human FAILs (TNR) | 8/14 = **57%** | 33%-79% | **Misses 43% of bad summaries** |
| Precision of judge PASS | 24/30 = 80% | 63%-91% | 1 in 5 judge-passed summaries were bad |
| Raw agreement | 32/40 = 80% | | Looks good, but hides the weak spot |
| Cohen's kappa | 0.53 | | Moderate; not gate-grade |
| Human pass rate on labeled set | 26/40 = 65% | 50%-78% | |
| Judge pass rate on labeled set | 30/40 = 75% | | The judge is already about 10 points too generous on the labeled data |

For a release gate, the number that matters most is TNR (how often the judge catches failures). At 57%, with an interval running from 33% to 79%, it is both low and badly measured. The headline 80% agreement hides this, because most examples are passes.

## Estimating the real pass rate

Correct the observed 78% for the judge's known errors (the Rogan-Gladen correction):

> true pass rate = (observed + TNR − 1) / (TPR + TNR − 1)
> = (0.78 + 0.571 − 1) / (0.923 + 0.571 − 1) = 0.351 / 0.495 ≈ **71%**

**Uncertainty.** Simulating from the uncertainty in TPR, TNR and the 2,000-sample rate gives a median of about 74% and a 95% range of about **44% to 99%**. Nearly all of that width comes from having only 14 human FAILs. The 2,000 unlabeled summaries contribute almost nothing to it (±2 points). The denominator (TPR + TNR − 1 ≈ 0.49) is small, which magnifies any error in TNR.

**What this means in practice.** If the true rate is about 71%:
- about 29% of production summaries are bad, roughly 580 of the 2,000
- the judge passes about 43% of those, roughly 250 bad summaries a week that the judge labels PASS
- about 16% of judge-passed summaries are actually bad

Two cross-checks agree in direction. The human pass rate on the labeled set was 65%, and the judge over-passed by 10 points on that same set. Both say 78% is optimistic. The best single estimate is in the high 60s to low 70s. The data cannot rule out a figure in the 50s.

## Why it is not ready as a gate

1. **It misses too many failures.** A gate that passes 43% of bad outputs gives little protection, and in claims a bad pass can mean a wrong payout, a missed exclusion or a compliance problem.
2. **The measurement is too small to trust.** With 14 negatives, one label flipping moves TNR by 7 points. Any threshold set on this data is a guess.
3. **The failure modes are unknown.** We do not know *which* failures the 6 false passes were. If they are all one type (e.g., wrong dollar amounts), that is fixable. If they are spread across types, the judge needs to be redesigned.
4. **It cannot detect a regression.** A gate exists to catch a new release getting worse. With a TNR this low and this uncertain, a real drop in quality could show up as a change of only a few points in the judge's pass rate, which is within noise.

## What to do next

### 1. Error analysis on the disagreements (this week)
- Read the 6 false passes and 2 false fails with the claims lead. For each, write down the specific failure: wrong amount, wrong date of loss, missing exclusion or denial reason, wrong policy or claimant, invented fact, omitted key event, wrong tone or wording for the recipient, and so on.
- Read the 8 caught failures too, to see what the judge already detects.
- Expected outcome: a short list of failure types, and a view of which ones the judge cannot see.

### 2. Replace one holistic judge with narrow checks
- **Deterministic checks first:** claim number, policy number, amounts, dates and party names compared against the claim's structured data. These are cheap, exact, and usually the costliest errors.
- **One binary LLM judge per remaining failure type** (e.g., "Is every coverage exclusion in the source mentioned? yes/no", "Does the summary state anything not in the source? yes/no"). Each judge gets the source claim file and a few labeled examples.
- A summary passes only if every check passes.

### 3. Build a proper labeled set
- Label about 250-300 more summaries, drawn at random from production, to reach roughly **100 human FAILs**. If failures are about 30% of traffic, about 300 labels gets there. To get there faster, oversample summaries that the judge or the code checks flag, then reweight when estimating rates.
- Have a second labeler (an adjuster or QA) double-label about 50 of them to measure how often humans agree. The judge cannot be held to a standard the humans do not meet.
- Split into **dev** (to iterate on judge prompts) and **held-out test** (to measure the final judge). Report TPR and TNR on the test set only.
- At about 100 failures, the TNR interval narrows to roughly ±6-10 points (depending on the TNR value), which is precise enough to set a gate.

### 4. Gate criteria to adopt once the judge is re-measured
Starting proposals, to agree with the claims lead and compliance:
- Each check catches **≥ 90% of real failures** (TNR), with the lower bound of its interval at or above about 80%, and has a false-fail rate ≤ 10%.
- Report the **corrected** pass rate with its interval, not the raw judge rate.
- Release blocks if the corrected pass rate falls below an agreed floor, or drops by more than the noise level compared with the current production version on the same test set.
- Zero tolerance on deterministic field errors (amounts, dates, IDs) in the regression set.

### 5. Until then
- Use the judge only as **triage**: route judge-FAIL summaries to human review, and keep a human sign-off on releases.
- Add a weekly random audit (e.g., 30 summaries labeled by the claims lead) to track the real pass rate and catch drift.
- Re-check the judge against labels whenever the judge model, the judge prompt or the summarizer changes significantly.

## Summary

The judge is useful for spotting some failures, but it is far too lenient and too poorly measured to block or approve releases. The real pass rate is probably around 70%, not 78%, with wide uncertainty. Spend the next 2-3 weeks on error analysis, narrow checks and about 100 labeled failures. Then the gate can be set on numbers the team can defend.
