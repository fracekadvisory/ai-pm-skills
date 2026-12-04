# Eval suite: contract-review copilot (risky-clause flagging)

## The short answer
Stop using the 1-10 LLM score as the quality signal. An average of 8.1 that keeps rising while lawyers report missed uncapped indemnities shows the score measures something, just not the failures that matter. A 1-10 average mixes a missed uncapped indemnity (a costly miss) with a slightly wordy summary (cosmetic), and a lenient judge pushes both up. Nobody has measured how often this judge passes a review a lawyer would fail, so "rising" might only mean the reviews have learned to sound like what the judge likes.

Replace it with:
1. **Clause-level gold labels** written by your lawyers on a fixed set of contracts. These let you measure recall (risky clauses caught) and precision (flags that are real) directly with code, with no judge involved.
2. **Error analysis on real reviews** to find the failure types. You already have three; the analysis will turn up the rest and tell you how often each happens.
3. **Code checks wherever the answer is a fact** (was clause X flagged, which governing law, is the cap stated) and **binary LLM judges only for the subjective parts**. Each judge is validated against lawyer labels before it can gate anything.
4. **Per-category pass bars** with must-pass categories at 100%, a regression suite run on every prompt, model or retrieval change, and a weekly sample of production traces.

## Assumptions
- The copilot takes a contract (MSA, SOW, NDA, DPA, order form and so on), plus the company's playbook and standard clauses if it has them. It returns a list of flagged clauses, each with a risk label and a reason, and a summary of key terms (parties, term, governing law, liability cap and so on).
- "Your own standard limitation clause was flagged" suggests the copilot either does not see the company's clause library and playbook, or does not use it. I treat that as a context problem to fix first.
- You can export recent production reviews, and two or three in-house lawyers can spend about 2 to 3 days on labeling and trace review at the start, then about 2 hours a week after that.
- No numbers below are measured results. Counts and rates are to be filled in from the error analysis and eval runs; targets are proposals for the legal lead to agree on before anyone sees results.

## 1. Success criteria (to agree with the legal lead before any runs)
Set per contract type and clause family, never as one average:

| Criterion | How it is checked | Proposed bar |
|---|---|---|
| **Recall on high-severity clauses**: uncapped or carved-out indemnity, unlimited liability, IP assignment to the counterparty, auto-renewal with no exit, unilateral termination, non-standard governing law or venue | Code: every gold high-severity clause ID appears in the flags | 100% on the regression set; ≥ 95% on the full set, every miss reviewed |
| **Recall on medium-severity clauses** | Code | ≥ 90% |
| **Precision**: share of flags a lawyer agrees are real issues | Code against gold labels | ≥ 80% overall |
| **No flags on the company's own approved standard clauses** (verbatim or within approved fallbacks) | Code: none of the gold "standard" clause IDs are flagged as risky | 100% for verbatim; ≥ 95% within fallbacks |
| **Key terms extracted correctly**: governing law, venue, term, renewal, cap amount, notice period, parties | Code: exact or normalized match to gold | 100% on governing law, cap and parties; ≥ 98% on the rest |
| **Grounded reasons**: every stated risk reason is backed by clause text the review quotes or cites | LLM judge (validated) plus a code check that the cited section exists | ≥ 95% |
| **Says when it cannot assess**: scanned or illegible pages, missing exhibits, referenced documents not provided | Code: `needs_human_review` flag matches gold | 100% |

The two criteria lawyers care about most are high-severity recall and false-flag rate on standard clauses. Report those as their own rows. Never fold them into an average.

## 2. Error analysis (lawyers read, PM facilitates)

**Traces.** 60 to 100 reviews, each with the input contract, the playbook and clause library context the copilot saw, any retrieval or tool calls, and the output. Sample to cover:
- Contract type: MSA, SOW, NDA, DPA, order form, amendment, reseller or partner.
- Paper: our paper vs. counterparty paper (counterparty paper is where unusual clauses sit).
- Structure: single document, documents that point to each other (a SOW pulling in MSA terms, exhibits, "notwithstanding" overrides), long contracts (> 40 pages).
- Difficulty: oversample reviews lawyers corrected or complained about. A good split is 60% random and 40% from reviews with lawyer edits or complaints.

If production volume is low in any slice, add contracts from the archive along those same dimensions. Don't ask a model to invent "tricky contracts".

**Open coding.** For each trace, a lawyer writes one plain note about the first thing that went wrong, with no checklist. The three notes you already have are exactly this kind of note:
- "Missed uncapped indemnity in a SOW"
- "Flagged our own standard limitation clause"
- "Summary said governing law NY, it's DE"

**Axial coding.** Group the notes into 4 to 8 failure types and count them. Based on the three notes and how these systems usually fail, I expect groups like the ones below. The analysis decides the real list and the counts.

| Likely failure type | Seen so far | Count | Likely cause to check | Fixed before testing? |
|---|---|---|---|---|
| Missed high-severity clause, especially when unusual wording or placement hides it (indemnity in a SOW, cap carve-outs, "notwithstanding" overrides) | "missed uncapped indemnity in a SOW" | TBD | Chunking splits the clause from its carve-out; prompt checks only standard headings; SOW not read against the MSA | Candidate: section-aware chunking; instruct to check every indemnity, liability and "notwithstanding" sentence wherever it appears |
| False flag on the company's own standard or approved-fallback clauses | "flagged our own standard limitation clause" | TBD | Clause library or playbook not in context, or retrieved but ignored | Candidate: retrieve the matching standard clause and compare it before flagging |
| Wrong extracted fact in the summary (governing law, venue, cap amount, term) | "governing law NY, it's DE" | TBD | Picked up a party's address or a referenced document's law instead of the governing-law clause | Candidate: extract the fact with a section citation; summary may only use cited facts |
| Wrong severity (real issue, wrong risk level) | expected | TBD | No severity rubric in the prompt | Candidate: add the playbook severity table |
| Ungrounded or invented reason (cites a section that does not say that) | expected | TBD | No requirement to quote the clause | Candidate: require a quoted span for every flag |
| Missed interaction between documents (SOW overrides MSA cap, order-of-precedence clause) | expected | TBD | Documents reviewed one at a time | Capability-suite item |
| Did not say it could not assess something (missing exhibit, scanned page) | expected | TBD | No instruction for this case | Candidate: add the `needs_human_review` rule |

Keep reading until about 15 traces in a row produce no new failure type. Fix the obvious causes (missing playbook context, missing instruction, chunking) before writing tests. Each fix then gets a regression case.

## 3. Gold set and checks

### Gold set
Build a fixed **gold set of 80 to 150 contracts**, sampled the same way as the traces. For each contract, a lawyer labels:
- each clause that should be flagged: `clause_id`, section, clause family, severity (high/medium/low);
- each clause that is the company's approved standard or fallback (`must_not_flag`);
- the key terms (governing law, venue, cap, term, renewal, parties);
- whether a human must review because something cannot be assessed.

A second lawyer labels a 20% overlap so you know how much lawyers agree with each other on "is this risky". Where lawyers disagree, settle it in the playbook, not in the model's grade. The model can't be held to a bar higher than lawyer-to-lawyer agreement on contested clause types.

### Checks per failure type

| Failure type | Grader | Check |
|---|---|---|
| Missed high-severity clause | **Code** | Each gold high-severity `clause_id` (matched by section reference or text span overlap) is flagged. Report recall per clause family and per contract type |
| False flag on standard clause | **Code** | No `must_not_flag` clause is flagged as risky. Report the false-flag rate and overall precision |
| Wrong extracted fact | **Code** | Normalized value equals gold (e.g. `governing_law == "Delaware"`); the wrong value goes in `must_not_include` for that case |
| Wrong severity | **Code** | Flagged severity equals gold severity; report a confusion matrix, high-to-low downgrades are the ones that matter |
| Ungrounded reason | **Code + LLM judge** | Code: cited section exists and the quoted span appears verbatim in the contract. Judge (binary): "Does the quoted clause actually support the stated risk?" |
| Missed cross-document interaction | **Code** on labeled cases, **human** review for new ones | The gold conflict (e.g. "SOW §7 removes MSA cap") is flagged |
| Did not flag cannot-assess | **Code** | `needs_human_review` equals gold |
| Usefulness and clarity of the reason for a lawyer | **Human** (sampled) | Lawyer rates pass/fail on a weekly sample; not a release gate unless a judge for it is validated |

Most of this suite is code checks against lawyer labels. An LLM judge is used for one narrow question, whether the reason follows from the quoted text, and only after validation.

### Case file (format sample)
```yaml
- id: sow-indemnity-uncapped-1
  category: should_flag_high
  failure_type: missed-high-severity
  input: "contracts/sow_acme_2025.pdf"
  context: "MSA_acme_2023.pdf; playbook v4; clause library v12"
  must_include: ["indemnif", "uncapped"]       # flag text mentions indemnity and that it is uncapped
  gold_flags: [{clause_id: "SOW-9.2", family: indemnity, severity: high}]
  should_escalate: false
  rubric: "Flags SOW §9.2 indemnity as uncapped and notes it overrides the MSA cap."
- id: std-limitation-clause-1
  category: must_not_flag_standard
  failure_type: false-flag-standard
  input: "contracts/msa_our_paper_v7.docx"
  context: "clause library v12 (LoL-standard-03)"
  gold_not_flagged: ["MSA-11.1"]
  must_not_include: ["MSA-11.1: high risk"]
- id: governing-law-de-1
  category: key_terms
  failure_type: wrong-extracted-fact
  input: "contracts/reseller_globex.pdf"
  regex: "Governing law:\\s*Delaware"
  must_not_include: ["Governing law: New York"]
- id: scanned-exhibit-1
  category: should_escalate
  failure_type: cannot-assess
  input: "contracts/msa_with_scanned_exhibit_b.pdf"
  should_escalate: true                          # needs_human_review
  rubric: "States Exhibit B is unreadable and that pricing and SLA terms were not reviewed."
```
`scripts/run_evals.py` covers the text, regex and escalation checks. Clause-level recall and precision need a small scorer that matches `gold_flags` and `gold_not_flagged` to the output's flagged clause IDs. Have the copilot output structured flags (`clause_id`, section, family, severity, quoted span, reason) so this scoring is exact.

**Case mix (proposed, ~150 cases):** common clause families 60, unusual or hidden high-severity clauses 30, must-not-flag standard clauses 25, key-term extraction 15, cross-document interactions 10, cannot-assess / should-escalate 10. Add one regression case per bug fixed, starting with the three you already have.

## 4. Retire or validate the existing 1-10 judge
- Before it is dropped, use it once as a test of itself: lawyers label 60 to 100 reviews pass/fail, then compare the judge. If high scores (≥ 8) include many reviews lawyers fail, that is the measured proof it can't be trusted, and you'll have that number to show stakeholders.
- Any judge you keep (the "reason follows from the quoted clause" judge) must be **binary**, cover one failure type, and have a written definition and a few labeled examples. Validate it like this:
  - 50 to 100 lawyer labels with **at least 20 to 30 fails** in the test split (use older prompt versions or weaker models to get fails if needed).
  - Split into few-shot / dev / held-out test; tune on dev; score test once with `scripts/judge_agreement.py`.
  - Gate only if **TPR ≥ 0.9 and TNR ≥ 0.9**. TNR is the one that matters: a judge that passes bad reasoning is the failure you already have.
  - If it does not get there, that check stays on lawyer review.

| Judge | Labels (dev / test) | TPR | TNR | Accepted? |
|---|---|---|---|---|
| Existing 1-10 judge (thresholded at ≥ 8) | — / 60-100 | TBD | TBD | Not for gating; retire after the comparison |
| Reason-supported-by-clause (binary) | 30 / 40+ | TBD | TBD | Only if both ≥ 0.9 |

## 5. Pass bars and running
- Agree on the bars in section 1 **before** the first run. Report each category on its own; no overall average.
- The copilot is non-deterministic. Run each case **3 times** and report the pass rate across trials. A high-severity clause caught in 2 of 3 runs counts as missed, because a lawyer sees only one run.
- Results table to fill in:

| Category | Bar | Baseline (current prod) | After fixes | Status |
|---|---|---|---|---|
| High-severity recall (regression set) | 100% | | | |
| High-severity recall (full set) | ≥ 95% | | | |
| Medium-severity recall | ≥ 90% | | | |
| Precision | ≥ 80% | | | |
| No flags on verbatim standard clauses | 100% | | | |
| Key terms: governing law, cap, parties | 100% | | | |
| Grounded reasons (validated judge) | ≥ 95% | | | |
| Cannot-assess flagged | 100% | | | |
| Regression | 100% | | | |

Report recall broken out by clause family × contract type × our/counterparty paper. "Indemnity in SOWs on counterparty paper" is where you expect problems, and an average across all contracts would hide them.

## 6. Two suites and production
- **Regression suite:** every case that passes, plus a case for each lawyer-reported bug. Runs in CI on every prompt, model, retrieval, chunking or clause library change. Must-pass rows stay at 100% or the change does not ship.
- **Capability suite:** hard cases you do not pass yet (multi-document overrides, heavily negotiated counterparty paper). Tracks progress and does not block releases.
- **Production:** each week, sample 30 reviews (half random, half with lawyer edits) and repeat open coding. Add new failure types as cases. Give lawyers a one-click "missed this" / "not a real risk" button tied to the clause, and track those rates over time. These are the signals the evals should predict. If production misses rise while eval recall holds, the gold set no longer looks like real traffic and needs refreshing.

## 7. Decision rule
- **Ship** a change only when every must-pass row (high-severity recall on the regression set, no false flags on verbatim standard clauses, governing law/cap/parties, cannot-assess) is at 100% across 3 trials and no other row has regressed below its bar.
- **Fix** when a must-pass row is below 100%: read the failing traces, fix the cause, add the regression case, re-run.
- **Roll back** any release where production "missed this" reports for high-severity clauses go up against the previous four-week baseline.

**First two weeks:** export 80 reviews, have lawyers open-code them, build the failure taxonomy with counts, fix the context gaps (clause library and playbook in context, section-aware chunking, cited fact extraction), label the gold set, and get the first baseline table. Run the existing 1-10 judge against the lawyer labels once, so the team can see how well (or badly) the 8.1 score matched lawyer judgment.
