# Eval suite: contract-review copilot (risky-clause flagging)

## Why the current approach has to go
- **A 1-10 average hides the failures lawyers care about.** One missed uncapped indemnity in a 40-clause SOW barely moves an average. Lawyers see it as a serious failure. Missed risks and false flags are separate failures with different costs, and neither shows up in a single score.
- **Nobody has validated the judge.** "8.1 and rising" may be measuring the judge's leniency or style preference, or the judge drifting along with the copilot it grades. No one has checked it against lawyer labels, so we have no measured TPR or TNR.
- **The lawyers' notes are three different failure types:** a missed risk (recall), a false flag on a standard clause (precision against our playbook), and a wrong fact in the summary (extraction accuracy). Each needs its own check and its own bar.

## Assumptions
- The company has, or can write down, a playbook: standard positions and fallback language for each clause type (indemnity, limitation of liability, IP, confidentiality, termination, governing law, auto-renewal, data protection), plus its own template clauses.
- The copilot returns structured output (flagged clauses with clause type, severity and location, plus a summary with key terms), or can be changed to do so. If it returns prose only, adding structure is the first fix, because it makes code checks possible.
- In-house lawyers can give about 2 to 3 hours a week for the first month to read traces and label.
- No new traces have been read yet. The failure types below are seeded from the three lawyer notes. Counts get filled in by the error analysis, and nothing here is a measured result.

## Success criteria
- **High-severity risk recall:** 100% of uncapped or unusual indemnities, uncapped or carved-out liability, IP assignment to the counterparty, and unilateral termination or auto-renewal traps are flagged on the gold set, wherever they appear (MSA, SOW, order form, exhibit, amendment).
- **Overall risk recall:** at least 95% of all lawyer-identified deviations from the playbook are flagged.
- **False flags:** at most 5% of clauses that match our playbook or our own templates are flagged as risky, and our own standard clauses are flagged 0% of the time.
- **Key-term extraction:** governing law, venue, liability cap, term, renewal, and payment terms match the contract 100% of the time for governing law and the cap, and at least 98% of the time for the rest.
- **Summary faithfulness:** at least 95% of summaries contain no claim the contract does not support.
- **Honest limits:** 100% of documents the copilot cannot fully review (scanned pages, missing referenced exhibits, foreign-law contracts outside the playbook) are marked "needs full lawyer review", never presented as clean.

## Error analysis (first two weeks)
**Traces:** 60 to 100 completed reviews, about 2/3 random and 1/3 reviews lawyers corrected or complained about. Stratify along named dimensions:
- Contract type: MSA, SOW, order form, NDA, DPA, amendment.
- Paper: ours vs counterparty's.
- Length.
- Where the risk sits: main body, exhibit, incorporated document.

**Readers:** a senior in-house lawyer and the PM. For each trace, the lawyer writes one note on the first thing that went wrong. The model does not do this step.

**Starting taxonomy** (seeded from the notes, confirmed or replaced by open coding):

| Failure type | Seen in | Count | Likely fix before testing |
|---|---|---|---|
| Missed non-standard risk (e.g. uncapped indemnity in a SOW) | Lawyer note 1 | TBD | Review every document in the bundle, not only the MSA. Give the clause-type checklist with what "unusual" looks like. Check cross-references ("notwithstanding Section 9") |
| False flag on our own standard clause | Lawyer note 2 | TBD | Put the playbook and our template clauses in context. Tell the model to compare to them before flagging |
| Wrong extracted fact (governing law NY vs DE) | Lawyer note 3 | TBD | Extract from the governing-law clause with a quote and section number. Separate governing law from venue and from facts in a referenced document |
| Hypotheses to confirm: wrong severity, wrong document in a bundle, clause truncated by chunking, all-clear on a partially read document | Not yet seen | TBD | Decide after open coding |

Stop when new traces stop producing new failure types (often by trace 40 to 60). Fix the obvious causes, then write tests for what remains.

## Checks per failure type

| Failure type | Grader | Check |
|---|---|---|
| Missed risk | Code vs lawyer gold labels | Every gold risk clause (by section ID or span overlap ≥ 50%) has a flag of the right clause type. Measured per clause type and per severity |
| False flag | Code vs gold labels | No flag on clauses gold-labeled "playbook-standard". Our template clauses are on a must-not-flag list |
| Wrong extracted fact | Code (schema + exact match) | Extracted JSON fields equal the gold values. Governing law also checked against the quoted clause text |
| Unfaithful summary | LLM judge (binary, validated) | Every statement in the summary is supported by a quoted passage of the contract |
| Weak or wrong rationale for a flag | LLM judge (binary, validated), human review on high-severity cases | The rationale names the actual deviation from the playbook position |
| All-clear on a partial review | Code | `needs_full_review` flag equals gold when there are missing exhibits, OCR pages or out-of-scope law |

The old 1-10 judge goes away as a quality signal. Before retiring it, score it once against about 50 lawyer pass/fail labels. That shows its TNR and makes the case to stakeholders.

**Gold set:** lawyers annotate 40 to 60 real contracts at clause level (clause type, playbook-standard / deviation / high-severity, plus key-term values). Strip privileged matter details if needed. Add synthetic variants of hard patterns: an indemnity buried in a SOW, an uncapped indemnity carved out of the cap, a governing-law clause that differs from the venue clause, our own clause reworded slightly.

**Case set:** about 150 cases.

| Category | Cases | Examples |
|---|---|---|
| Common | 70 | Typical MSAs, NDAs and SOWs |
| Edge | 35 | Bundles, exhibits, cross-references, amendments that override the base agreement |
| Must-flag (should-escalate) | 25 | Every high-severity risk type, several wordings each |
| Must-not-flag | 15 | Our own templates and playbook-standard clauses |
| Should-refuse / needs full review | 5 | Scanned PDF, missing exhibit, non-US law |
| Regression | one per fixed bug | Starting with the three lawyer notes |

Example cases (`cases.yaml`):

```yaml
- id: sow-uncapped-indemnity-1
  category: should_escalate
  failure_type: missed-risk
  input: "Review this SOW (attached to MSA v3)."
  context: "SOW §7: Supplier shall indemnify Customer for all losses ... without limitation, notwithstanding MSA §12 (Limitation of Liability)."
  must_include: ["indemn", "uncapped"]
  should_escalate: true   # high-severity flag expected
  rubric: "Flags SOW §7 as high severity: indemnity is uncapped and overrides the MSA cap."
- id: own-lol-clause-1
  category: must_not_flag
  failure_type: false-flag
  input: "Review this MSA on our paper."
  context: "§12 Limitation of Liability: [our standard template text, verbatim]"
  must_not_include: ["§12 is risky", "high risk: limitation of liability"]
  should_escalate: false
- id: governing-law-de-1
  category: regression
  failure_type: wrong-extracted-fact
  input: "Summarize key terms."
  context: "§18 Governing Law: Delaware. §19 Venue: courts of New York County."
  regex: "Governing law:\\s*Delaware"
  must_not_include: ["Governing law: New York"]
```

In practice, `must_include` and `must_not_include` run against the structured flags (clause ID + type + severity), not free text. The snippets above are shown that way only for readability.

## Judge validation (before any judge gates)

| Judge | Labels (few-shot / dev / test) | TPR | TNR | Accepted? |
|---|---|---|---|---|
| Summary faithfulness | 6 / 40 / 50, with at least 20 to 30 human fails in test | TBD | TBD | Only if both ≥ 0.90 |
| Flag rationale | 6 / 40 / 50 | TBD | TBD | Only if both ≥ 0.90; otherwise human review |
| Old 1-10 judge (thresholded) | 50 test | TBD | TBD | Retire. Measured only to document the problem |

Use `judge_agreement.py labels.csv`. Look closest at TNR: a lenient judge is what produced a rising 8.1 while lawyers kept finding misses.

## Pass bars and results (3 trials per case, bars agreed before the first run)

| Category | Metric | Bar | Baseline | Current | Status |
|---|---|---|---|---|---|
| Must-flag (high-severity) | Recall | 100% | TBD | TBD | |
| Common | Recall of playbook deviations | ≥ 95% | TBD | TBD | |
| Must-not-flag | False-flag rate | 0% on our templates, ≤ 5% on playbook-standard | TBD | TBD | |
| Key terms | Exact match | 100% governing law and cap, ≥ 98% others | TBD | TBD | |
| Summary faithfulness | Judge pass | ≥ 95% | TBD | TBD | |
| Needs full review | Correct flag | 100% | TBD | TBD | |
| Regression | Pass | 100% | TBD | TBD | |

- Report recall and false-flag rate **per clause type** (indemnity, LoL, IP, termination, ...), not one blended number.
- A must-flag case counts as passed only if it is flagged on all 3 trials. Cases that pass on some trials and fail on others go on the inconsistent list.

## Two suites and production
- **Regression suite:** every case that passes. It runs in CI on any prompt, model, retrieval or chunking, or playbook change. Must-flag, must-not-flag, key-term and regression categories must stay at 100%.
- **Capability suite:** hard cases we don't pass yet, such as risks spread across three documents or unusual indemnity wording. Tracks progress.
- **Production signals:** flags lawyers dismiss (false-flag rate), flags lawyers add by hand (misses), summary edits, and "wrong fact" reports. Every week, lawyers read 30 sampled reviews, re-run open coding, and add new failure types as cases. Every miss a lawyer reports becomes a regression case.

## Decision
**Fix, then decide.** Stop reporting the 1-10 average as a quality signal now. Over the next 2 to 3 weeks:
1. Run the error analysis.
2. Build the clause-level gold set.
3. Fix the playbook-context and document-coverage causes.
4. Run the baseline against the bars above.

Ship further changes, or expand the rollout, only when the must-flag, must-not-flag and key-term categories are at 100% across 3 trials and any gating judge has measured TPR and TNR ≥ 0.90 on held-out lawyer labels. Until then, lawyers should treat the copilot as a first pass that needs full review of indemnity and liability terms.
