# Evaluation approach for the contract-review copilot

## Bottom line

Stop using the 1-10 LLM score as the quality measure. It is an unvalidated, holistic number that rises while lawyers report the three errors that matter most: missed risks, false flags and wrong facts. The judge is grading how good the review reads, not whether it is right.

Replace it with a clause-level evaluation against a lawyer-labeled gold set. It should measure three things separately:

1. **Recall of risky clauses** (did we catch it?), broken out by risk category and severity, with hard gates on critical categories such as uncapped indemnity.
2. **False-flag rate** (did we flag something acceptable?), measured mainly on the company's own standard clauses and playbook-approved positions.
3. **Factual accuracy** of extracted fields and summary statements (governing law, caps, term, parties), checked by code wherever possible.

Use an LLM judge only for narrow pass/fail questions, and only after checking its labels against lawyer labels.

## Assumptions

- The copilot takes a contract (MSA, SOW, NDA, DPA, order form, amendment), splits it into clauses, flags risky ones with a category and an explanation, and writes a summary with key terms.
- The company has (or can write down) a playbook: its standard positions and fallback positions per clause type. Without one, "risky" has no fixed meaning, and false flags cannot be measured or fixed.
- 2-4 in-house lawyers can give roughly 15-25 hours to labeling at the start and about 2 hours a week after that.
- Missing a critical risk costs much more than a false flag. False flags still matter, because they erode trust and make lawyers ignore flags.

## Why the current metric fails

| Problem | Effect |
|---|---|
| A holistic 1-10 score with no rubric anchors | The judge rewards fluent, confident, well-structured reviews. A review that misses the uncapped indemnity can still score 8. |
| It only sees what the copilot wrote | The judge cannot detect a **miss** unless it independently reads the whole contract and knows the playbook. Misses are the most serious failure, and this setup is structurally blind to them. |
| It has no playbook context | It cannot tell that a flagged limitation clause is the company's own standard language. |
| It does not check facts against the source | "Governing law NY" reads plausibly whether the contract says NY or DE. |
| It has never been compared with lawyer judgments | Nobody knows how often the judge agrees with lawyers. The 8.1 average carries no information about correctness. |
| The average is rising | This more likely means prompts are being tuned toward what the judge likes than that quality is improving. A rising score next to steady lawyer complaints is a warning sign. |

## Step 1: Error analysis before metrics

Build the failure taxonomy from real traces, not from guesses.

- Pull 100-150 recent reviews, weighted toward ones with lawyer feedback, plus a random sample.
- A lawyer and the PM read each trace (contract, clause segmentation, flags, summary) and write down the first thing that went wrong. Then group those notes into categories.
- Expected categories, seeded by the three notes received:

| Failure type | Example from lawyers | Likely root cause to test |
|---|---|---|
| **Missed risk (false negative)** | "Missed uncapped indemnity in a SOW" | Indemnity in an unexpected document type or section; cap defined elsewhere or by cross-reference; segmentation splits or drops the clause; the model only knows common clause patterns. |
| **False flag (false positive)** | "Flagged our own standard limitation clause" | No playbook context; the model treats any limitation language as risky; it cannot tell our paper from theirs. |
| **Factual / extraction error** | "Summary said governing law NY, it's DE" | Hallucination; confusion with a referenced document or a venue/jurisdiction clause; a template prior. |
| Wrong severity or category | (expected) | The clause is flagged, but the risk is mislabeled or understated. |
| Wrong explanation | (expected) | The right clause is flagged for the wrong reason, or a fallback is suggested that conflicts with the playbook. |

Diagnose each miss by stage: was the clause **segmented** correctly, **retrieved or seen** by the model, **classified** correctly? Segmentation and retrieval failures need a different fix from reasoning failures, so log and score those stages separately.

## Step 2: Build the gold set

**Unit of labeling:** the clause, not the review.

For each contract, lawyers label every clause with:
- clause type (indemnity, LoL, IP, termination, governing law, auto-renewal, data protection, and so on)
- whether it deviates from the playbook (yes/no) and severity (critical / major / minor / none)
- a short reason
- the gold values of key fields (governing law, venue, liability cap amount and basis, indemnity cap or "uncapped", term, renewal, notice period, parties)

**Composition (start with about 60-80 contracts, about 2,000+ clauses):**

| Stratum | Why it is there |
|---|---|
| Common counterparty paper across MSA, SOW, NDA, DPA, order forms, amendments | Baseline coverage |
| **Risk in unusual places:** indemnities in SOWs or order forms, caps defined by cross-reference, carve-outs that remove the cap, definitions that change a clause's meaning | Targets the reported misses |
| **Unusual variants** of critical clauses (non-standard wording, a cap of "fees paid in the prior 1 month", a super-cap that carves out everything) | Recall on the long tail |
| **Hard negatives: our own standard clauses and playbook-approved fallbacks**, word-for-word and lightly edited | Targets false flags |
| Facts that conflict with priors (DE/UK/other governing law; a contract that references a different law in an exhibit) | Targets extraction hallucinations |
| Every production failure lawyers report, added within a week | The set grows from real misses |

**Label quality:** two lawyers independently label about 20% of the set. Measure their agreement per field and per category. Where lawyers disagree, settle it by writing a playbook rule, not by a vote. If lawyers cannot agree on whether something is risky, the copilot cannot be judged on it either.

**Split:** keep a development set for prompt iteration and a held-out test set used only for release decisions. This stops the team from tuning to the test, which is the same problem the current judge has.

## Step 3: Metrics and how each is scored

| Metric | Definition | How it is scored |
|---|---|---|
| **Critical-risk recall** | Share of gold critical deviations the copilot flagged with the correct category | Code: match flags to gold clauses by location or span overlap plus category |
| Recall by category and severity | Same, per category (indemnity, LoL, IP, ...) | Code |
| **False-flag rate on standard clauses** | Share of playbook-standard or approved clauses that were flagged as risky | Code |
| Flag precision | Share of flags that lawyers would keep | Code against gold; LLM judge only for flags on unlabeled spans |
| **Key-field accuracy** | Exact match of extracted governing law, caps, term and so on against gold | Code, after normalization (e.g., "State of Delaware" = DE) |
| **Summary faithfulness** | Share of factual statements in the summary supported by a cited span of the contract | Each statement must cite a span. Code checks the span exists; a validated LLM judge answers "does this span support this statement? yes/no" |
| Explanation correctness | For true-positive flags, is the stated reason correct and consistent with the playbook? | Validated LLM judge (binary), with lawyer spot checks |
| Segmentation recall | Share of gold clauses that appear as a unit in the pipeline | Code. Diagnostic, not a gate. |

Report each metric with its sample size and a confidence interval. Recall on a category with 12 positives is a rough signal, not a number to optimize to the decimal.

**Rules for any LLM judge used here:**
- One judge per failure type, giving a pass/fail answer, with the playbook and the source span in context. Never a 1-10 score.
- Before trusting a judge, compare it with lawyer labels on at least about 100 examples. Report how often it catches real failures and how often it passes acceptable items, separately. Do not accept accuracy alone.
- Re-check the judge against lawyer labels whenever the judge model or prompt changes.

## Step 4: Release gates

Set these with Legal. The numbers below are starting proposals.

| Gate | Proposed threshold |
|---|---|
| Critical-risk recall (held-out test) | ≥ 95%, and **no regression on any critical case that passed before** |
| Uncapped / unlimited indemnity and liability cases specifically | 100% of known cases caught. Each is a named regression test. |
| False-flag rate on our standard clauses | ≤ 5% |
| Key-field accuracy (governing law, caps, term, parties) | ≥ 99%, and every summary fact cites a span |
| Summary faithfulness | ≥ 98% of statements supported |
| Any metric drops by more than its CI on the test set | Block the release and investigate |

Sample size matters for the recall gate. To show that critical recall is at or above roughly 90% with confidence, each critical category needs at least about 30 positive examples (if all 30 are caught, the 95% lower bound is about 90%). Build the gold set until the critical categories reach that count.

## Step 5: Production feedback loop

- Add one-click lawyer feedback in the product: **dismiss flag (with reason: standard / acceptable / wrong)**, **"you missed something" (highlight the clause)**, **"fact is wrong" on any summary field.**
- Track weekly: dismiss rate per category (a proxy for false flags), missed-clause reports per 100 contracts, and fact corrections.
- Each week a lawyer audits a random sample (e.g., 10 contracts) end to end. This catches misses that nobody reports, since lawyers who trust the tool will not see what it skipped.
- Every confirmed failure becomes a gold-set case and, if it is critical, a named regression test.

## What happens to the 8.1 score

Retire it as a quality metric. If it is kept at all, keep it only as a loose readability signal. Do not report it to stakeholders: it currently signals improvement while the failures that matter continue.

## First 4 weeks

| Week | Work |
|---|---|
| 1 | Error analysis on 100-150 traces; draft the failure taxonomy; collect and write down the playbook |
| 2 | Label the first 30-40 contracts at clause level (double-labeling on a subset); build code-based matchers and field normalization |
| 3 | Run the baseline on the gold set; build and check the faithfulness and explanation judges against lawyer labels; ship in-product feedback buttons |
| 4 | Expand to 60-80 contracts focused on critical categories and hard negatives; agree gates with Legal; wire the gates into the release process |

Expected early findings to check: low recall on indemnity outside MSAs, a high false-flag rate on our own clauses (fixed by adding playbook context and our-paper detection), and governing-law errors (fixed by required span citations and code-based extraction checks).
