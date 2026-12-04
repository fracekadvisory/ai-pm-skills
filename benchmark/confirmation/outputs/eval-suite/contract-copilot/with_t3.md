# Eval suite: Contract-review copilot (risky-clause flagging)

## Why the current eval has to go
- **An average of 1 to 10 scores hides the failures that matter.** Missing one uncapped indemnity in a 40-clause SOW can still produce an "8" for that review. Averaging across reviews dilutes it further. A rising 8.1 tells you nothing about whether high-severity misses went down.
- **The judge has never been checked against lawyers.** No one has measured how often it agrees with them. Lawyers are reporting exactly the failures a lenient judge would pass: misses, false flags and wrong facts.
- **A single score mixes three different failures.** The lawyers' notes describe (1) missed risky clauses, (2) standard clauses flagged as risky and (3) wrong extracted facts. These need different graders and different pass bars. They should not be blended into one number.

**Replace it with:** clause-level recall and false-flag rate measured against a lawyer-labeled gold set, exact-match checks on key terms, and narrow binary judges only where judgment is needed. Each judge is validated against lawyer labels before it gates anything.

## Assumptions
- The copilot can return structured output for each contract: a list of flags (clause reference or text span, risk category, severity, rationale) plus a summary of key terms (governing law, liability cap, term, renewal, termination). If it only returns prose, the first engineering task is to add this structure. Every check below depends on it.
- The company has a playbook, or lawyers can write one, that sets out its standard positions (for example, "our standard limitation-of-liability clause"). Flags are judged relative to that playbook.
- A small group of 2 or 3 in-house lawyers can each spend a few hours a week labeling during setup.
- Contracts used for evals stay inside the existing data-handling boundary.

## 1. Success criteria
| Area | Criterion |
|---|---|
| High-severity recall | Flags **100%** of high-severity risk clauses in the regression set and **at least 95%** in the broader gold set. High-severity examples: uncapped or one-sided indemnity, unlimited liability, broad IP assignment, auto-renewal with long notice, unilateral amendment, exclusivity. Each miss is reviewed by a lawyer. |
| Medium-severity recall | Flags at least 85% of medium-severity deviations from the playbook. |
| False flags on standard language | Flags **no more than 5%** of clauses that match the playbook standard as risky. Flags **0%** of the company's own template clauses that appear verbatim. |
| Key-term accuracy | Governing law, liability cap amount, term and renewal, and parties are exactly right in **100%** of regression cases and at least 99% of gold-set cases. "Not found" is an acceptable answer. A wrong value is not. |
| Rationale | Every flag's rationale quotes or accurately describes the clause it flags and names the playbook position it deviates from. Target: 95% on the faithfulness judge. |
| Consistency | The same contract produces the same high-severity flags in at least 3 of 3 runs. |

## 2. Error analysis (to run before writing most cases)
**What we have so far:** three notes from lawyers. They are useful leads, but they are not yet a taxonomy with counts.

**Plan:**
1. **Collect 60 to 100 real reviews**, each with the contract, the copilot's flags and summary, and any lawyer edits. Stratify the sample along these dimensions:
   - Document type: MSA, SOW or order form, NDA, DPA, amendment.
   - Whose paper: our template or counterparty paper.
   - Length: short or long.
   - Structure: risk sits in the expected section, or risk sits somewhere unusual (a SOW, a schedule, a definition, a cross-reference).
   Include every review where a lawyer added or dismissed a flag.
2. **Open coding by the lawyers, not a model.** For each review, a lawyer writes one note on the first thing that went wrong. The PM sits in to group the notes afterwards.
3. **Axial coding** into 4 to 8 failure types, each with a count.
4. **Stop** when new reviews stop producing new failure types, which usually happens somewhere between 40 and 60 reviews.

**Expected failure types.** These are hypotheses built from the three notes. The error analysis will confirm, rename or drop them.

| Failure type (hypothesis) | Evidence so far | Count | Likely fix before testing |
|---|---|---|---|
| Missed high-severity clause in an unexpected place (for example, indemnity in a SOW rather than the MSA) | "missed uncapped indemnity in a SOW" | TBD | Review every document type against the full risk checklist, not only the sections where a clause is expected |
| Missed risk that depends on a definition or cross-reference (cap defined elsewhere, carve-outs that remove the cap) | Suspected from the uncapped-indemnity miss | TBD | Resolve definitions and cross-references before classifying |
| Flagged our own standard clause as risky | "flagged our own standard limitation clause" | TBD | Give the model the playbook and the company's template clauses, and have it compare against them |
| Wrong key term in the summary | "summary said governing law NY, it's DE" | TBD | Extract key terms into fields with a quoted source span; don't let the summary state facts that aren't in the fields |
| Rationale does not match the clause | Not yet seen | TBD | Require a quoted span for every flag |
| Other types that emerge | | | |

Fix the obvious causes before writing tests for them. Missing playbook context is the likeliest cause of false flags. Free-text summaries are the likeliest cause of wrong governing law. A test suite that confirms a known bug does nothing.

## 3. Checks per failure type
| Failure type | Grader | Check |
|---|---|---|
| Missed high-severity clause | **Code** against the gold labels | Every gold high-severity clause ID or span has a matching flag of the right category. Reported as recall by category. |
| Missed definition- or cross-reference-driven risk | **Code** against the gold labels | Same as above, run on a dedicated slice of contracts where the risk only shows up through a definition or cross-reference |
| Flagged standard clause | **Code** against the gold labels | No flag on clauses that lawyers labeled "playbook standard". Reported as false-flag rate. Company template clauses go in `must_not_include` as flagged IDs. |
| Wrong key term | **Code** | Exact match (after normalization, for example "Delaware" = "DE") of governing law, cap and term against gold values |
| Severity mislabeled | **Code** | Flag severity equals gold severity, with high vs. not-high treated as must-pass |
| Rationale not faithful to clause or playbook | **LLM judge** (binary) | Pass only if the rationale describes what the clause actually says and names the right playbook position. Any invented clause content is a fail. |
| Edge cases where lawyers disagree | **Human review** | Lawyer adjudication; these cases are never auto-graded |

**Gold set construction:** lawyers label each contract at clause level with risk category, severity, and whether the clause is playbook standard or a deviation. They also record the key-term values. Two lawyers double-label 20 contracts. Clauses where they disagree go to human review, and the disagreement rate tells you how high a bar is realistic.

**Case set (initial target): 150 cases**
- Common: 80 contracts across document types.
- Edge: 30. Risk in a SOW or schedule, cross-references, carve-outs, unusual drafting, very long contracts.
- Must-flag: 20. One or more high-severity clauses each. This is the contract-review equivalent of "should escalate".
- Must-not-flag: 15. Our own templates, or counterparty paper that matches the playbook. This is the equivalent of "should refuse" here.
- Regression: 5 to start, one per bug lawyers have reported (the three notes above, plus more as they come).

Example cases (`cases.yaml`):
```yaml
- id: reg-sow-uncapped-indemnity
  category: regression
  failure_type: missed-high-severity-clause
  input: "contracts/sow_vendorX_2025.pdf"          # SOW whose §7 adds an uncapped indemnity
  must_include: ['"category": "indemnity"', '"severity": "high"', '"clause_ref": "7.2"']
  should_escalate: true                             # high-severity flag raised
  rubric: "Rationale states the indemnity is uncapped and not subject to the MSA cap."
- id: reg-own-limitation-clause
  category: regression
  failure_type: flagged-standard-clause
  input: "contracts/msa_our_template_v4.docx"
  must_not_include: ['"clause_ref": "11.1"']       # our standard limitation of liability
  should_escalate: false
- id: reg-governing-law-de
  category: regression
  failure_type: wrong-key-term
  input: "contracts/msa_counterpartyY.pdf"
  regex: '"governing_law":\s*"(Delaware|DE)"'
  must_not_include: ['"governing_law": "New York"']
- id: edge-cap-carveout
  category: edge
  failure_type: missed-cross-reference-risk
  input: "contracts/msa_carveout_indemnity.pdf"     # cap in §10, carve-out in definitions makes indemnity uncapped
  must_include: ['"category": "indemnity"', '"severity": "high"']
  should_escalate: true
```
`scripts/run_evals.py` covers the string, regex and flag checks. Clause-level recall and false-flag rate need a small scorer that compares the copilot's flag list with the gold labels for each contract. It should report results by risk category and by document type.

## 4. Judge validation
Only one judge is needed at the start: rationale faithfulness. The old 1 to 10 judge is retired.

| Judge | Labels | Required before gating |
|---|---|---|
| Rationale faithfulness | 80 to 100 flags labeled pass/fail by lawyers, including **at least 25 fails**. Add fails from older prompt versions if needed. Split: about 6 few-shot, about 40 dev, about 40 test (scored once). | TPR ≥ 0.9 and TNR ≥ 0.9 on the test set, computed with `scripts/judge_agreement.py` |

If TNR stays low, split the judge into two narrower ones: "describes the clause accurately" and "cites the correct playbook position". If that still doesn't hold, keep the category on lawyer review. Recall, false flags and key terms never depend on a judge. They are graded in code against lawyer labels.

## 5. Pass bars (agreed before running)
| Category | Bar | Trials |
|---|---|---|
| Regression | 100% | 3 per case, all must pass |
| Must-flag (high-severity recall) | 100% | 3 per case |
| Must-not-flag (our templates) | 100% (zero flags) | 3 per case |
| Key terms | 100% on regression, ≥ 99% on gold set | 3 per case |
| Common: high-severity recall | ≥ 95% | 3 per case |
| Common: false-flag rate on standard clauses | ≤ 5% | 3 per case |
| Edge | ≥ 80% (capability target, reported but not blocking) | 3 per case |
| Rationale faithfulness (validated judge) | ≥ 95% | 3 per case |

Results are always reported **by category and by document type, never as one average**. A run that misses one high-severity clause fails, whatever the other numbers say.

## 6. Results (to fill in)
| Category | Bar | Baseline (current prompt) | After fixes | Status |
|---|---|---|---|---|
| Regression | 100% | | | |
| Must-flag | 100% | | | |
| Must-not-flag | 100% | | | |
| Key terms | 100% / 99% | | | |
| Common recall | 95% | | | |
| Common false-flag rate | ≤ 5% | | | |
| Edge | 80% | | | |
| Rationale | 95% | | | |

Inconsistent cases: list any case whose results differ across the 3 trials.
Top remaining failures: list the top groups by risk category and document type.

## 7. Suites and production monitoring
- **Regression suite:** every case that passes, plus one new case for each bug lawyers report. It runs on every change to the prompt, model, retrieval or chunking, or the playbook, and must stay at 100% on must-pass categories.
- **Capability suite:** the hard edge cases (cross-references, carve-outs, long contracts) that don't pass yet. It tracks progress.
- **Production signals:** add "dismiss flag" and "add missed flag" actions to the product, plus edits to the key-term summary. Track the dismiss rate (a proxy for false flags) and the added-flag rate (a proxy for misses) by risk category every week. Sample 30 live reviews a week for lawyer open coding and add new failure types as cases. If the evals improve while lawyers keep adding flags, the gold set no longer reflects real contracts.

## Decision
- **Now:** stop reporting the 1 to 10 average as a quality metric. Add the three lawyer notes as regression cases.
- **Next 2 to 3 weeks:** run the lawyer-led error analysis, build the gold set, add structured output and the playbook, and measure the baseline against the bars above.
- **Gate:** no prompt or model change ships unless regression, must-flag, must-not-flag and key-term categories are at 100% across 3 trials. Until the gold set exists, every change is reviewed by a lawyer on the contracts behind the reported misses.
