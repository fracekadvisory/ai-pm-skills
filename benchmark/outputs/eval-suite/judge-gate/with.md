# Judge validation: insurance-claims summarizer release gate

## Short answers

1. **Can we use this judge as a release gate?** **No, not yet.** It catches only 57% of bad summaries (TNR 0.57). That's 8 of the 14 the claims lead failed. About 4 in 10 bad summaries would pass the gate. The 40 labels also weren't split into dev and test, and 14 fails is too few to measure TNR reliably.
2. **What is our real pass rate likely to be?** **About 71%, not 78%.** That's the best estimate after correcting for the judge's errors. The uncertainty is wide, roughly **40% to 89%**. The judge is very likely overstating quality because it is lenient. Last week's 2,000 summaries probably contained around **250 bad summaries that the judge passed**.
3. **What next?** Find out what the judge misses (the 6 false passes). Move the deterministic failures to code checks. Split the judge into narrow binary judges. Label 100 to 150 more summaries with at least 30 fails and a proper dev/test split. Re-measure. Keep human review on the release decision until TPR and TNR are both at least 0.90 on held-out labels.

---

## 1. The numbers

| | Judge PASS | Judge FAIL | Total |
|---|---|---|---|
| **Human PASS** | 24 | 2 | 26 |
| **Human FAIL** | 6 | 8 | 14 |
| **Total** | 30 | 10 | 40 |

| Metric | Value | 95% interval (Wilson) | What it means |
|---|---|---|---|
| **TPR** (judge passes / human passes) | 24/26 = **0.92** | 0.76 to 0.98 | Rarely fails a good summary |
| **TNR** (judge fails / human fails) | 8/14 = **0.57** | 0.33 to 0.79 | Lets 43% of bad summaries through |
| Raw agreement | 32/40 = 0.80 | | Looks acceptable, but it hides the TNR problem |
| Bad summaries among those the judge passed | 6/30 = 20% | | 1 in 5 "passes" was a fail to the claims lead |

Computed with `scripts/judge_agreement.py`. It also warns that with fewer than 20 human-labeled fails, TNR isn't reliable yet.

**Why this fails a release gate:**
- The gate's job is to stop bad releases. The judge only catches a bad summary slightly better than a coin flip.
- A gate should need TPR and TNR both at about 0.90 or higher on a held-out test set. Claims summaries feed coverage, reserve and payment decisions, so this is a high-stakes use.
- **The TNR estimate itself is shaky.** It rests on 14 fails, so the true value could be anywhere from about 0.33 to 0.79. Even the optimistic end is below the bar.
- **There is no held-out test.** All 40 labels are being used to measure the judge, apparently with no dev/test split. If anyone tunes the judge prompt on these 40, the numbers will look better than reality.

---

## 2. Correcting last week's 78%

The judge's raw pass rate is biased by its own errors. It passes many bad summaries and fails a few good ones. Correction:

```
true pass rate ≈ (observed + TNR − 1) / (TPR + TNR − 1)
              = (0.78 + 0.571 − 1) / (0.923 + 0.571 − 1)
              = 0.351 / 0.494
              ≈ 0.71
```

**Best estimate: about 71% truly pass, so about 29% (about 580 of 2,000) truly fail.**

Implied breakdown of last week, using the point estimates:

| | Count (approx.) |
|---|---|
| Truly good summaries | ~1,420 |
| Truly bad summaries | ~580 |
| Bad summaries the judge **passed** | **~250** |
| Good summaries the judge failed | ~110 |
| Judge-passed total (78%) | ~1,560, of which ~16% are actually bad |

**Uncertainty is large.** The correction divides by TPR + TNR − 1 = 0.49, which is small, so errors in TPR and TNR get amplified.

| TPR, TNR assumption | Corrected pass rate |
|---|---|
| 0.92, 0.57 (measured) | 0.71 |
| 0.97, 0.80 (optimistic end of both intervals) | 0.75 |
| 0.85, 0.80 | 0.89 |
| 0.85, 0.35 | 0.65 |
| 0.97, 0.35 (high TPR, low TNR) | 0.41 |

So the honest statement is: **the real pass rate is probably in the low 70s and could plausibly be anywhere from about 40% to about 89%.** It is more likely below 78% than above it.

**Cross-check (assumption-dependent):** among the 40 labeled summaries, the claims lead passed 26 (65%, 95% interval about 50% to 78%). If those 40 were a random sample of production summaries from a similar period, that's a second, independent estimate, and it points the same way: below 78%. If they were picked (for example, hard cases or complaints), ignore it. We don't know how they were selected, so record that with the labels going forward.

**Assumptions:**
- The 40 labeled summaries resemble last week's 2,000 (same prompt and model version, similar claim mix).
- The claims lead's labels are the ground truth for "pass". If a second reviewer would disagree often, measure that too (have a second person label 20 to 30 of them).

---

## 3. What to do next

### A. Find out what the judge misses (this week)
1. With the claims lead, read the **6 false passes** and the **2 false fails**, and write one note per summary on what was wrong.
2. Expect a few distinct failure types to emerge. For claims summaries these are likely things like: wrong or missing amounts, dates, or policy/claim numbers; omitted key facts (injury, liability admission, prior claims, fraud indicators); facts not in the claim file (hallucination); wrong party attribution. **Confirm from the traces. Don't assume.**
3. In parallel, read 30 to 50 production summaries the judge passed to see what other bad outputs look like. This also adds fails to the label pool.

### B. Take the deterministic failures away from the judge
Anything checkable against structured claim data should be a **code check**, not a judge decision. Examples: claim number, policy number, date of loss, claimed and reserved amounts within tolerance, claimant name, required sections present, and no amounts that don't appear in the source. Code checks are exact and need no TPR/TNR validation. They will likely remove a good share of the judge's false passes.

### C. Replace the single judge with narrow binary judges
One judge per subjective failure type. For example:
- **Faithfulness:** every claim in the summary is supported by the claim file.
- **Completeness:** the required key facts for this claim type are present.

Each judge needs a written pass/fail definition and 3 to 6 labeled examples, including ones that look like the false passes. Use no scores; pass/fail only.

### D. Label properly and re-measure
- Label **100 to 150** summaries per judge, with **at least 20 to 30 human fails in the test split**. If production has too few fails, add summaries from older prompts or a weaker model.
- Split into **few-shot / dev / test**, tune on dev only, and score test **once**.
- Bar for gating: **TPR ≥ 0.90 and TNR ≥ 0.90** on test. If a judge can't reach that after tightening its definition and examples, that failure type stays on human review.

### E. What gates releases in the meantime
- **Code checks** gate at 100% on must-pass fields (amounts, dates, identifiers).
- **Claims-lead review** of a fixed sample per release (e.g., 30 to 50 summaries, including the known-hard cases) for the subjective categories.
- The current judge can be used as **triage only**: surface its fails for human review and spot-check its passes. Its pass rate isn't a release metric. If it's reported anywhere, report the corrected estimate with its range.
- Run each eval case **3 or more times** per release, since the summarizer is non-deterministic.

### F. Ongoing
- Each week, sample live summaries, have the claims lead label 20 to 30, and keep re-checking judge TPR/TNR. Judges drift when the summarizer's prompt or model changes.
- Track the downstream signals the eval is supposed to predict: adjuster edits to summaries, reopened claims, and complaints about summary errors.

---

## Decision

**Don't gate releases on this judge yet.** Measured TNR is 0.57 on only 14 fails, with no held-out split. The real pass rate is probably about 71% (plausibly 40% to 89%), not 78%. Diagnose the 6 false passes, move factual checks into code, build narrow judges, and validate them on 100 to 150 properly split labels. Until both TPR and TNR reach 0.90 on held-out data, release decisions rest on code checks plus claims-lead review.
