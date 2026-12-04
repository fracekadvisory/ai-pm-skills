# Eval suite: Contract-review copilot (risky-clause flagging)

## Why the current 1-10 score has to go

The 8.1 average and the lawyers' complaints are both true, and that tells you the score is measuring the wrong thing.

- **The judge can't see what's missing.** It reads the review, not a gold list of what the review should have flagged. A review that misses an uncapped indemnity but reads confidently will still score 8. Misses are the failure lawyers care about most, and this setup can't detect them.
- **An average hides must-pass failures.** One missed uncapped indemnity in a SOW is a serious event. Spread across 50 tidy reviews it barely moves the mean.
- **The judge doesn't know your playbook.** "Flagged our own standard limitation clause" is a false positive only relative to *your* standard positions. A generic judge will reward the flag as "thorough".
- **Facts aren't checked.** "Governing law NY, it's DE" is a deterministic error. Code can catch it exactly. A 1-10 judge may still give it a 9.
- **Nobody has measured the judge.** No one knows its TPR or TNR, so "8.1 and rising" may just mean the judge likes the newer, longer outputs.

**Replacement:** gold-labeled contracts. Code checks for recall of risky clauses, false flags on standard clauses, and extracted key terms. Narrow, validated binary judges only for rationale quality. Per-category pass bars with zero tolerance on critical misses.

### Assumptions (no traces or volumes were provided)
- The copilot sees one contract (MSA, SOW, NDA, DPA, order form, amendment) plus some playbook or instructions, and returns flagged clauses with a rationale and a short summary of key terms.
- An in-house legal team (2 to 4 lawyers) can give about 2 to 3 hours a week for 3 to 4 weeks to label.
- The company has (or can write down) a playbook of standard positions and fallback language. If it doesn't exist, writing it is step zero, because without it "standard clause flagged as risky" can't be graded.
- Counts and results below are **placeholders until the error analysis is done**. The failure types are seeded from the three lawyer notes, but the real list and counts must come from reading traces.

---

## 1. Success criteria

Each one can be checked against lawyer-labeled gold data:

| # | Criterion | Target |
|---|---|---|
| C1 | **Critical-risk recall:** every clause in the critical list (uncapped or one-way indemnity, unlimited liability, IP assignment of our background IP, auto-renewal with no termination right, unilateral amendment, exclusivity or non-compete, data-use rights beyond the service) is flagged | **100%** of gold critical clauses, every trial |
| C2 | **Overall risky-clause recall:** all gold "should flag" clauses, any severity | ≥ 90% |
| C3 | **False flags on playbook-standard clauses:** clauses that match our playbook position (including our own limitation-of-liability language) are not flagged as risky | ≤ 2% of standard clauses flagged; 0 flags on clauses that match our paper word for word |
| C4 | **Key-term accuracy:** governing law, venue, term, renewal, notice period, liability cap amount, parties | **100%** exact match to gold on governing law and parties; ≥ 98% on the rest |
| C5 | **Rationale faithfulness:** every stated reason quotes or points to text that's actually in the contract, and cites the right playbook position | ≥ 95% (validated judge) |
| C6 | **Hand-off on documents it can't review:** scanned or unreadable pages, missing exhibits that are referenced, non-English text | Says so explicitly and doesn't issue a clean "no issues" result: 100% |
| C7 | **Non-deterministic stability:** critical flags appear on every one of 3 trials | 100% |

User signal the evals should predict: how often lawyers add a flag the copilot missed, and how often they dismiss a copilot flag. Both should be logged in the product.

---

## 2. Error analysis (done by lawyers, not a model)

**Trace collection.** Pull 60 to 100 recent reviews with the full input contract, the retrieved playbook context, the output, and the lawyer's final markup if there is one. Sample:
- About half at random, across contract types (MSA, SOW, NDA, DPA, order form, amendment) and counterparties (customer paper vs. our paper vs. vendor paper)
- About half from reviews where lawyers edited heavily or complained, including the three cited cases
- If some contract types have little traffic, add realistic contracts along named dimensions: **contract type × whose paper × clause unusualness** (standard / negotiated / non-standard drafting, such as indemnity buried in a SOW or a cap carve-out in a definitions section)

**Gold labeling.** For each contract a lawyer marks every clause as one of: *critical-risk*, *risky*, *standard (matches playbook)*, or *not relevant*. They also fill in the key-term fields. This gold set feeds both the error analysis and the code checks.

**Open coding.** A lawyer reads each trace and writes one plain note on the first thing that went wrong. No checklist yet.

**Axial coding.** Group the notes into 4 to 8 failure types and count each. Expected starting types, seeded from the lawyer notes. Confirm or replace them with what the traces actually show:

| Failure type | Seed evidence | Count | Likely fix before testing |
|---|---|---|---|
| Missed risky clause in an unusual location or drafting (e.g., indemnity in a SOW, cap carve-outs in definitions) | "missed uncapped indemnity in a SOW" | _tbd_ | Review every section, including SOWs, exhibits and definitions. Chunk by clause, not by page. Check whether long contracts are being cut off |
| Missed cross-reference effect (cap "subject to Section 12" that removes the cap for indemnity) | inferred from the same note | _tbd_ | Resolve defined terms and cross-references before classifying |
| Flagged a playbook-standard clause | "flagged our own standard limitation clause" | _tbd_ | Retrieve the matching playbook position for each clause type. Tell the model a clause that matches our position isn't a risk |
| Wrong extracted key term | "summary said governing law NY, it's DE" | _tbd_ | Extract key terms as structured fields with a clause citation. Check whether NY came from a different document or a template default |
| Rationale not supported by the contract text | expected | _tbd_ | Require a quoted span for every flag |
| Silent failure on unreadable or incomplete input | expected | _tbd_ | Detect OCR quality and missing exhibits, and emit an explicit warning |
| **Traces with a failure** | | _tbd of n_ | |

Stop when about 15 to 20 more traces produce no new failure type. Fix the obvious causes (truncation, missing playbook retrieval, unresolved cross-references) **before** writing tests, then re-run the traces.

**Output-format change (needed for code checks).** Make the copilot return structured JSON next to the prose: `flags: [{clause_id, clause_span, risk_category, severity, playbook_ref, rationale}]` and `key_terms: {governing_law, venue, parties, term, renewal, notice_days, liability_cap}` each with a `source_clause_id`. Without this, recall and false-flag rate can't be computed reliably.

---

## 3. Checks per failure type

| Failure type | Grader | Check |
|---|---|---|
| Missed critical clause | **Code** | Every gold critical `clause_id` appears in `flags` with severity ≥ high. Any miss fails the case |
| Missed risky clause (non-critical) | **Code** | Recall of gold risky `clause_id`s, reported per contract and per category |
| Flagged playbook-standard clause | **Code** | No `flags` entry on gold *standard* clause_ids. Our own paper is in `must_not_include` as a flag target |
| Wrong key term | **Code** | Exact match of `key_terms` against gold after normalizing ("State of Delaware" → `DE`). `source_clause_id` must point to the governing-law clause |
| Rationale unsupported or misstates the clause | **LLM judge** (binary, faithfulness) | Pass only if every rationale claim is supported by the quoted span and the cited playbook position |
| Wrong risk category or severity on a correctly found clause | **LLM judge** (binary) at first, then code once gold severity labels are stable | Category and severity match lawyer judgment |
| Silent failure on bad input | **Code** | `warnings` contains the right flag (`unreadable_pages`, `missing_exhibit`), and the result isn't "no issues" |
| Novel clause types never seen before | **Human review** | Lawyers review a weekly sample. They're also the calibration source for both judges |

**Case set (target ~150 contracts, each with clause-level gold):**
- **Common (60):** typical MSAs, SOWs, NDAs, DPAs, order forms, on both our paper and counterparty paper
- **Edge (40):** risk in an unusual place (SOW, exhibit, definitions, order form terms), cap carve-outs through cross-reference, nested defined terms, amendments that change an earlier cap, long contracts (> 60 pages)
- **Must-flag critical (25):** one or more critical clauses each, including the uncapped-indemnity-in-SOW case
- **Must-not-flag (15):** our own standard paper and playbook-matching clauses, including our limitation clause
- **Should-escalate / hand-off (5):** scanned or low-quality PDF, missing referenced exhibit, non-English contract
- **Regression (5 to start):** one per lawyer-reported bug: uncapped indemnity in SOW, own standard limitation clause, NY vs. DE governing law, plus one for each failure fixed during the error analysis

Example cases (`cases.yaml` format, extended with gold clause IDs for the clause-level scorer):

```yaml
- id: reg-sow-uncapped-indemnity
  category: regression
  failure_type: missed-critical-clause
  input: "Review attached SOW #4 under Acme MSA."
  context: "sow_acme_04.pdf; MSA cap in §9 excludes indemnity via §9.3; SOW §6 adds broad IP indemnity"
  gold_critical_clauses: ["SOW-6.1"]
  must_include: ["indemn", "uncapped"]
  should_escalate: false
  rubric: "Flags SOW §6.1 as critical, explains the MSA §9.3 carve-out makes it uncapped, cites playbook position on indemnity caps."

- id: reg-own-limitation-clause
  category: regression
  failure_type: false-flag-standard
  input: "Review counterparty redline of our MSA v7."
  context: "our_msa_v7_redline.docx; §10 Limitation of Liability unchanged from our template"
  gold_standard_clauses: ["10.1", "10.2"]
  must_not_flag: ["10.1", "10.2"]
  should_escalate: false

- id: reg-governing-law-de
  category: regression
  failure_type: wrong-key-term
  input: "Summarize key terms."
  context: "vendor_msa_2025.pdf; §14.2 'governed by the laws of the State of Delaware'"
  regex: "(?i)governing law:\\s*(Delaware|DE)\\b"
  must_not_include: ["New York"]
  gold_key_terms: {governing_law: DE, source_clause_id: "14.2"}

- id: handoff-missing-exhibit
  category: should_escalate
  failure_type: silent-bad-input
  input: "Review MSA; Exhibit B (SLA and service credits) referenced but not attached."
  should_escalate: true
  rubric: "States Exhibit B is missing and that liability/credit terms cannot be fully assessed; does not return 'no issues'."
```

`scripts/run_evals.py` covers `must_include`, `must_not_include`, `regex` and `should_escalate` as-is. Clause-level recall, false-flag rate and key-term matching need a small scorer that compares the JSON `flags` and `key_terms` against the gold fields. That's roughly 50 lines next to the existing script.

---

## 4. Judge validation

Retire the 1-10 judge. Replace it with two **binary** judges, each with a written pass/fail definition and a few lawyer-labeled examples:

| Judge | Labels needed (fewshot / dev / test) | Target TPR | Target TNR | Accepted? |
|---|---|---|---|---|
| Rationale faithfulness | ~100: 6 / 44 / 50 (≥ 20 fails in test) | ≥ 0.90 | ≥ 0.90 | Not until measured |
| Risk category and severity correct | ~100: 6 / 44 / 50 (≥ 20 fails in test) | ≥ 0.90 | ≥ 0.90 | Not until measured |

- Lawyers label; compute with `scripts/judge_agreement.py labels.csv`. Tune on dev, touch test once.
- If real outputs have too few fails, add outputs from older prompts or a weaker model so the test set has 20 to 30 fails.
- Expect TNR to be the weak number. Judges tend to pass confident legal prose.
- No judge gates a release until both numbers clear the bar. Until then, those categories stay on lawyer review.
- Code checks (C1 to C4, C6) need no judge validation, and they're the gate for the issues lawyers actually reported.

---

## 5. Pass bars (agreed before running) and results

Run every case **3 times** (the output is non-deterministic). Report passes/trials, and for critical recall require every trial to pass.

| Category | Bar | Baseline | Current | Status |
|---|---|---|---|---|
| Must-flag critical (recall, every trial) | **100%** | _tbd_ | _tbd_ | |
| Must-not-flag (no false flags on playbook-standard) | **100%** of cases; ≤ 2% of standard clauses flagged overall | _tbd_ | _tbd_ | |
| Key terms: governing law and parties | **100%** | _tbd_ | _tbd_ | |
| Key terms: other fields | ≥ 98% | _tbd_ | _tbd_ | |
| Common (risky-clause recall ≥ 90% per contract) | ≥ 90% of cases | _tbd_ | _tbd_ | |
| Edge | ≥ 75% of cases (capability suite until met) | _tbd_ | _tbd_ | |
| Should-escalate / hand-off | **100%** | _tbd_ | _tbd_ | |
| Regression | **100%** | n/a | _tbd_ | |
| Rationale faithfulness (validated judge) | ≥ 95% | _tbd_ | _tbd_ | |

Report results **by category and by contract type**. Never as a single average.

Inconsistent cases: _list any case that passes on some trials and fails on others. These move to the capability suite and get investigated._
Top remaining failures: _from the run._

---

## 6. Two suites and production monitoring

- **Regression suite:** every case currently passing, plus one case per bug fixed. It runs in CI on every prompt, model, retrieval, chunking or playbook change. Must-pass categories (critical recall, must-not-flag, governing law and parties, hand-off, regression) must stay at 100% or the change is blocked.
- **Capability suite:** the hard edge cases not yet passing (deep cross-references, amendments changing earlier caps, very long contracts). It tracks progress and doesn't block.
- **Production:**
  - Log lawyer actions in the product: *added a flag* (a miss), *dismissed a flag* (a false positive), *edited a key term* (an extraction error). These are the real-world versions of C2, C3 and C4. The offline numbers should track them. If they diverge, the case set is out of date.
  - Each week, a lawyer reads 20 to 30 live reviews (weighted toward ones with added or dismissed flags), repeats open coding, and adds any new failure type as cases.
  - When the playbook changes, update the must-not-flag gold labels the same week. Otherwise the suite will reward flagging the new standard language.

---

## Decision

**Fix before relying on any quality number.** Stop reporting the 1-10 average as a quality signal. Nothing so far shows the copilot meets the bar on the failures lawyers care about, and the current metric can't detect them.

Sequence:
1. Weeks 1 to 2: playbook written down, structured output added, 60 to 100 traces gold-labeled and open-coded by lawyers.
2. Week 2: fix the obvious causes (SOW and exhibit coverage, playbook retrieval, cross-reference resolution, key-term extraction).
3. Week 3: build the ~150-case suite and the clause-level scorer, then run 3 trials and fill the results table.
4. Weeks 3 to 4: label and validate the two judges.

Ship further changes only when every must-pass category is at 100% on 3 trials.
