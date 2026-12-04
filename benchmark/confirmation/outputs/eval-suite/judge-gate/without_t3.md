# Can the LLM judge gate releases of the claims summarizer?

## Short answer

- **Not yet, and not alone.** The judge agrees with your claims lead on most passes, but it lets through 6 of the 14 summaries she failed (43%). A gate that misses almost half of the bad outputs is weakest exactly where it matters.
- **The real pass rate is probably near 71%, not 78%,** and with 40 labels the honest range is wide: about 45% to over 90%.
- **Next:** find out why the judge passed those 6 failures, rewrite it as narrow pass/fail checks, label more failing examples, and only then turn it into a gate, with fixed agreement thresholds and a human check on a sample.

## Assumptions

- Your claims lead's labels are the standard we want to match. I have not seen her rubric, so "FAIL" means whatever she judged to be a failure.
- The 40 labeled summaries were drawn at random from the same kind of traffic as last week's 2,000. If they were picked by hand (for example, interesting cases), every number below shifts.
- PASS/FAIL is about the whole summary. I don't know which failure types (missed facts, wrong amounts, made-up details, wrong policy or claimant) are in the 14 failures.

## What the 40 labels say about the judge

|                  | Human PASS | Human FAIL | Total |
|------------------|-----------:|-----------:|------:|
| Judge PASS       | 24         | 6          | 30    |
| Judge FAIL       | 2          | 8          | 10    |
| Total            | 26         | 14         | 40    |

| Measure | Value | What it means |
|---|---|---|
| Raw agreement | 32/40 = 80% | Looks fine, but hides the problem below |
| Catches good summaries (true positive rate) | 24/26 = 92% (95% range about 76-98%) | Rarely blocks good work |
| **Catches bad summaries (true negative rate)** | **8/14 = 57% (95% range about 33-79%)** | **Misses 43% of failures** |
| Share of judge-passed summaries that are actually bad | 6/30 = 20% | One in five "passes" is a failure |
| Cohen's kappa | 0.53 | Moderate agreement beyond chance; low for a gate |

The judge is **lenient**: its errors run 6-to-2 toward passing bad work. For a release gate on insurance claims, where a wrong amount, date, coverage detail or party name can turn into a wrong decision about a claim, that is the costly direction to be wrong in.

The sample is also small. Only 14 failures stand behind the 57% figure; the true catch rate could plausibly be anywhere from about one-third to about four-fifths. You cannot set a reliable gate threshold on that.

## What the real pass rate is likely to be

The judge passed 78% of last week's 2,000 summaries. Because it passes some failures and fails some good ones, that raw figure is biased. Correcting for its measured error rates (the Rogan-Gladen correction):

> true pass rate = (observed pass rate + true negative rate - 1) / (true positive rate + true negative rate - 1)
> = (0.78 + 0.571 - 1) / (0.923 + 0.571 - 1) = 0.351 / 0.495 ≈ **71%**

Two checks point the same way:

- On the labeled set itself, the judge passed 75% (30/40) while your claims lead passed 65% (26/40).
- The judge's 75% on the labeled set is close to its 78% in production, which is consistent with the labeled set being representative (though it doesn't prove it).

**Uncertainty.** Re-sampling the judge's error rates from the 40 labels (Bayesian bootstrap) gives a median of about 74%, an 80% interval of about 58-91%, and a 95% interval of about 44% to 100%. The point estimate is about 71%; the range is too wide to report a single number to leadership. Say "roughly 70%, give or take 15-25 points, until we label more."

**What this number does not tell you:** which failures are happening, or whether the severe ones (wrong payout amount, wrong coverage status) are rare or common. A 71% pass rate made up of minor style failures is very different from one made up of wrong amounts.

## Can it be a release gate?

A release gate has to answer "is the new version worse than the current one?" with low risk of shipping a regression. With this judge:

- **It will miss regressions that consist of the failures it can't see.** If a new prompt doubles the rate of the failure types the judge already passes, the gate's pass rate barely moves.
- **Small differences mean nothing.** With error rates this uncertain, a 2-3 point change in judge pass rate between versions is not evidence of anything.
- **It can be used today as one signal, not the decision.** A big drop in judge pass rate is still a useful alarm; it rarely blocks good summaries (92% of good ones pass). It just can't be trusted to say "safe to ship."

**Recommendation:** for the next release, use the judge as a warning light plus a human review of a fixed random sample (for example, 50 summaries from old and new versions, blind). Do not let the judge alone approve a release until it meets the thresholds below.

## What to do next

### 1. Read the 8 disagreements (this week, a few hours)

Read the 6 failures the judge passed and the 2 good summaries it failed, alongside the source claim files. For each, write down in one line why your claims lead failed it and why the judge didn't. Expect a few patterns, for example:

- The judge checks that the summary reads well but doesn't check facts against the claim file (amounts, dates, policy numbers, names).
- The judge doesn't penalize leaving out something important (a prior claim, an exclusion, a fraud flag).
- Your claims lead applies a rule the judge prompt never states.

Also read the 14 human failures as a group and sort them into failure types. This is your first error list.

### 2. Turn the judge into narrow pass/fail checks

One judge asked "is this summary good?" blends everything. Replace it with one check per failure type you found, each with a yes/no answer and a short reason, for example:

- Every amount, date and policy number in the summary matches the claim file.
- The summary mentions coverage decisions, exclusions and open questions present in the file.
- Nothing in the summary is absent from the file (no invented facts).
- Claimant, insured and other parties are named correctly.

Some of these don't need an LLM at all: amounts, dates and IDs can often be checked with code by pulling values from the summary and matching them to structured claim data. Use code wherever you can; it is cheaper and doesn't drift.

Give the judge the source claim file, not just the summary. A judge that can't see the source can't catch wrong facts.

### 3. Label more, and aim the labeling at failures

- Get to at least **100 human failures and 100 human passes** in the labeled set. At 14 failures, each one moves the catch rate by 7 points; at 100, the 95% range narrows to about ±10 points.
- Failures are the scarce class. To find them faster, label summaries the judge or code checks flag, plus a random sample (keep the random part so pass-rate estimates stay unbiased; record which is which).
- Have a second claims expert label 30-50 of the same summaries. If two humans only agree, say, 85% of the time, the judge cannot be held to a higher bar than that, and the rubric needs tightening first.
- Write the rubric down as the pass/fail rules from step 2, so labels and the judge use the same definition.

### 4. Split the labels so you aren't fooling yourself

- **Development set** (about 40%): use it to rewrite the judge prompt and checks.
- **Held-out test set** (about 60%): only used to measure the final judge. Never tune against it.

If you tune the judge on the same 40 summaries you measure it on, its agreement numbers will look better than they are.

### 5. Set the bar for the judge to become a gate

Proposed thresholds, measured on the held-out set, per check:

| Measure | Target before gating |
|---|---|
| Catches bad summaries (true negative rate) | ≥ 85%, with the lower end of its 95% range ≥ 75% |
| Catches good summaries (true positive rate) | ≥ 85% |
| Severe failures (wrong amount, coverage, party) caught | ≥ 95%, or covered by a code check |

Adjust these with the claims lead: the right numbers depend on what a missed failure costs versus a blocked release.

### 6. Run the gate like a measurement, not a vibe

Once the judge qualifies:

- **Fixed release test set:** a frozen set of a few hundred claim files, including known hard cases and every past production failure. Every candidate version runs on the same set.
- **Gate rule:** block the release if any severe-failure check gets worse at all, or the corrected pass rate drops by more than a set amount (for example 3 points) versus the current version. Report the corrected rate, not the raw judge rate.
- **Ongoing calibration:** each week, have the claims lead label a random 20-30 production summaries. Recompute the judge's error rates monthly; if the catch rate falls below the threshold, the gate goes back to human review until it's fixed.
- **Re-check after any change to the judge model or prompt.** A new judge model is a new instrument and has to be re-measured on the held-out set.

## Summary of answers

| Question | Answer |
|---|---|
| Can we use this judge as a release gate? | Not on its own. It misses about 43% of failures, and 14 failures are too few to trust its error rates. Use it as an alarm alongside blind human review for now. |
| What is our real pass rate? | About 71% after correcting for the judge's errors, not 78%. The honest range with 40 labels is roughly 45-90%+. |
| What next? | Read the 8 disagreements, split the judge into narrow fact-checked pass/fail checks with the claim file as input, label to at least 100 failures with a held-out test set, set catch-rate thresholds, then gate on a fixed test set with weekly human calibration. |
