# Evaluation approach for the contract-review copilot

## The problem with the current eval

An LLM judge scoring each review from 1 to 10 measures how good the review *reads*. It does not measure whether the review is *right*. The lawyers' notes describe three different failures, and a holistic score is blind to all three:

| Lawyer note | Failure type | Why a 1–10 judge misses it |
|---|---|---|
| "missed uncapped indemnity in a SOW" | **Miss (false negative)** on a high-severity risk | The judge only sees what the copilot wrote. It can't penalize a clause that was never mentioned unless it reads the full contract and knows what should have been flagged. |
| "flagged our own standard limitation clause" | **False alarm (false positive)**, based on our company's position | The judge doesn't know our playbook or our standard templates, so a confident, well-written flag looks like good work. |
| "summary said governing law NY, it's DE" | **Factual extraction error** | A fluent, plausible summary scores well unless the judge checks every fact against the source. |

The 8.1-and-rising average is a warning sign, not reassurance. It probably means the copilot (or its prompts) is getting better at writing reviews the judge likes, while the errors lawyers care about remain. Averaging also hides severity: one missed uncapped indemnity outweighs dozens of nicely worded summaries.

**Recommendation:** Replace the single score with an evaluation built on ground truth. It should measure (1) recall of risky clauses, weighted by severity; (2) precision of flags against our own playbook; and (3) accuracy of extracted facts. Use deterministic scoring wherever possible. Keep LLM judges only for narrow, validated sub-tasks.

## Assumptions

- The copilot's job is to flag clauses that deviate from our company's risk position (our playbook and standard positions), not to flag "risk" in the abstract. Without this, "flagged our own standard clause" can't count as an error.
- In-house lawyers can spare a few hours a week for labeling and review.
- Contracts come in several types (MSA, SOW, NDA, DPA, order forms), and risky terms are often buried in subordinate documents like SOWs and amendments.
- The copilot's output can be parsed into structured findings (clause location, category, risk level, rationale) plus extracted key terms. If it can't yet, adding that structure is step one, because it makes the output checkable.

## 1. Define what "correct" means: the risk taxonomy and playbook

Work with the legal team to write down:

- **A clause taxonomy:** indemnity (including whether it is capped, and its scope, such as IP or third-party claims), limitation of liability, governing law and venue, auto-renewal, termination, assignment, confidentiality, data protection, IP ownership, payment terms, exclusivity, non-solicit, and so on.
- **Our position for each category:** acceptable / needs review / unacceptable, with example wording. Include our own standard templates, which should never be flagged.
- **Severity tiers:**
  - **Critical:** uncapped indemnity, unlimited liability, IP assignment of our assets, and similar terms. Missing one is a serious failure.
  - **Major:** off-playbook but negotiable terms.
  - **Minor:** stylistic or low-impact deviations.

This document is the spec for both the copilot and the evaluation. Much of the "flags standard clauses" problem is probably a spec gap: the copilot doesn't know what our standard is.

## 2. Build a gold-standard test set

**Composition (target about 150–250 contracts to start, grown over time):**
- Real historical contracts that lawyers have already reviewed, anonymized as needed. Their review notes and redlines are ready-made labels.
- **Stratify by contract type.** Deliberately include SOWs, amendments and order forms, where unusual terms hide.
- **Adversarial or "unusual" cases.** Unusual indemnity is the reported weak spot, so build a targeted set of about 50 or more. Include uncapped indemnity phrased indirectly, indemnity in a SOW that overrides the MSA, carve-outs that remove a cap ("notwithstanding Section X…"), mutual-looking clauses that are one-sided in effect, and cross-references to definitions elsewhere.
- **Negative controls:** contracts on our own paper, or with only standard clauses. The right output for these is few or no flags. This directly tests false alarms.
- **Every lawyer complaint becomes a test case.** The three notes above are the first three regression tests.

**Labels per contract (made by lawyers, ideally two per contract on a subset to measure agreement):**
- Every clause that should be flagged: location, category, severity, and our playbook position.
- Clauses that should **not** be flagged (especially standard ones).
- Key facts: governing law, venue, term, renewal, liability cap amount, payment terms, parties, effective date.

**Keep a held-out test split** that is never used for prompt tuning, so the team can't overfit to the eval.

## 3. Metrics

### A. Risk detection: recall, by severity (the primary metric)

- **Recall on critical risks:** the share of labeled critical clauses the copilot flagged. Report it with a confidence interval, and also as a count of misses ("3 critical misses out of 120").
- Recall on major and minor risks, reported separately.
- Recall by category and by document type (for example, indemnity recall in SOWs), so weak spots like unusual indemnity are visible instead of averaged away.

### B. Flag precision (alert quality)

- **False-positive rate:** the share of flags that lawyers rate "not an issue under our playbook."
- **False flags on standard clauses:** flags on our own standard templates. Target close to zero. This is the clearest signal of lost trust.
- Flags per contract on the negative-control set.

Lawyers abandon a tool that cries wolf, so precision matters. Recall on critical risks still takes priority. Make the trade-off explicit, for example: "critical recall ≥ 95% with precision ≥ 70%."

### C. Factual accuracy of summaries

- **Accuracy of each extracted field** (governing law, cap amount, term, and so on), checked with exact or normalized matching against the labels. This is deterministic and needs no judge.
- **Unsupported-claim rate:** statements in the summary not supported by the contract text. An LLM can check this claim by claim, with each claim matched to a cited span. Validate this check against human labels before trusting it.
- Treat a wrong governing law, wrong cap or wrong term as a **critical factual error** in its own right, not a deduction from a score.

### D. Rationale quality (secondary)

For correct flags, check whether the explanation is right and useful: the correct reason, a correct reference to the playbook, and a suggested fallback. A tightly scoped LLM judge can grade this against a rubric, but only after it has been calibrated against lawyer ratings (see section 5).

## 4. Scoring mechanics

1. Parse the copilot's output into structured findings and extracted facts.
2. **Match findings to gold labels** by clause location and category. Use span overlap. A lightweight LLM matcher can map paraphrased category names, and it should be spot-checked.
3. Count true positives, misses and false flags, by severity, category and document type. Score extracted facts by exact match.
4. Report a **scorecard, not a single number**:

| Metric | Target (initial; set with legal) |
|---|---|
| Critical-risk recall | ≥ 95%, and zero misses on the regression set |
| Indemnity recall (all doc types) | ≥ 90% |
| False flags on our standard clauses | ≤ 2% of standard clauses |
| Overall flag precision | ≥ 70% |
| Key-field accuracy (governing law, cap, term, renewal) | ≥ 98% |
| Unsupported-claim rate in summaries | ≤ 1% of claims |

## 5. Where LLM judges still fit, and how to trust them

Use LLM judges only for narrow questions with a reference to check against. Examples: "Does this rationale correctly explain why the clause conflicts with playbook rule X?" or "Is this summary sentence supported by the quoted span?" Never use a judge to answer "rate this review 1–10."

Before relying on any judge:
- Compare it with lawyer labels on about 100 or more items, and measure agreement (kappa, or precision and recall of the judge's FAIL verdicts).
- Give it the contract text, the gold labels and the playbook. Judging without a reference is how the current setup went wrong.
- Re-check it whenever the judge model or prompt changes, and spot-check a small sample every month.

## 6. Release gating and production monitoring

**Before a release (offline):**
- Run the full gold set and the regression set on every prompt, model or retrieval change.
- **Hard gates:** no regression in critical-risk recall, zero misses on the critical regression set, and no new false flags on standard clauses. Other metrics must stay within an agreed tolerance.

**In production (online):**
- Add **in-product feedback for each finding**: lawyers mark it "correct," "not an issue," or "missed something" (with the clause highlighted). This is the main source of new test cases.
- **Audit samples:** each week, a lawyer independently reviews a few contracts with the copilot's output hidden, then compares. This is the only reliable way to measure misses in production, because lawyers can't report misses they didn't notice.
- Track override rate, dismissal rate for each flag type, and time-to-review. A rising dismissal rate for one category is an early sign of a precision problem.
- Send every confirmed miss or false flag into the gold set (after labeling) within the week.

## 7. Rollout plan

| Phase | Timing | Work |
|---|---|---|
| 1 | Weeks 1–2 | Write the taxonomy, severity tiers and playbook with legal. Turn the three complaints and about 20 known-problem contracts into a regression set. Require structured copilot output. |
| 2 | Weeks 3–6 | Label about 150 contracts (include about 50 unusual-indemnity cases and about 30 negative controls). Double-label 30 to measure agreement between lawyers. Build the automated scorer. Establish a baseline scorecard. |
| 3 | Weeks 6–8 | Replace the 1–10 judge in CI with the scorecard and hard gates. Calibrate any remaining narrow judges. Launch in-product feedback for each finding. |
| 4 | Ongoing | Weekly audit samples, monthly scorecard review with legal, and continuous growth of the gold set from production errors. |

## What I expect the baseline to show

This is an inference from the notes, not a measured result. Critical recall on unusual indemnity and on SOW-embedded terms will probably be well below target. False flags on our own paper will probably be common, because the copilot likely lacks our playbook. The fixes will probably include (a) giving the copilot our playbook and templates as context, (b) reading MSAs, SOWs and amendments together as one document set, and (c) extracting facts in a structured step and checking them against the text. The new evaluation is what will show whether each fix actually worked, which the 8.1 average could not.
