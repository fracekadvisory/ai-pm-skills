# Evaluation design for the contract-review copilot

## The problem with the current metric

The 1–10 LLM score (average 8.1, rising) is measuring something, but it isn't what the lawyers care about:

- **It rewards how the review reads, not whether it is right.** A fluent, well-structured review that misses an uncapped indemnity can still score 8 or more. The judge would need to know the indemnity was there to penalize the miss, and nothing tells it.
- **An average hides the expensive failures.** One missed uncapped indemnity can cost more than a hundred correct reviews save. A 1–10 average treats it as a small dip.
- **"Rising" is probably the judge rewarding style.** If prompt changes made reviews longer and more confident, a holistic judge tends to score them higher even when accuracy is flat. Nobody has checked the score against lawyer judgments, so we can't tell whether it tracks quality at all.
- **It mixes up different failure types.** The lawyer notes describe three distinct failures, and each needs its own measurement:

| Lawyer note | Failure type | Cost |
|---|---|---|
| "missed uncapped indemnity in a SOW" | **Missed risk (false negative)** | Highest: exposure the company didn't know it signed |
| "flagged our own standard limitation clause" | **False alarm (false positive)** | Wasted lawyer time; erodes trust until lawyers ignore flags |
| "summary said governing law NY, it's DE" | **Factual extraction error** | Wrong facts in the summary; lawyers stop trusting the whole review |

## Assumptions

- The copilot's output for each contract is a list of flagged clauses (with risk type and a reason) plus a summary of key terms (parties, governing law, term, liability cap, and so on).
- The company has playbooks or standard positions (its own templates and fallback positions) that define what counts as "standard" versus "risky". If those aren't written down, writing them down is step zero.
- In-house lawyers can give a few hours a week to labeling.
- Contracts include MSAs, SOWs, NDAs and order forms, and paper from both sides (ours and the counterparty's).

## The evaluation approach

### 1. Build a lawyer-labeled gold set (the foundation)

- **Size:** start with about 100–150 contracts and grow toward 300. Clause-level labels give thousands of individual decisions even from a modest number of contracts.
- **What gets labeled, per contract:**
  - Every clause in the risk categories we care about, each marked *risky / acceptable under the playbook / not present*, with the risk type (uncapped indemnity, unlimited liability, auto-renewal, IP assignment, and so on).
  - The key-term facts: governing law, venue, parties, term, renewal, liability cap amount, payment terms.
- **Deliberate oversampling of hard cases:**
  - Indemnities hidden in non-standard places: SOWs, exhibits, order forms, amendments, and clauses that override the MSA.
  - Unusual wording: indemnity without the word "indemnify", caps with carve-outs that swallow the cap, cross-references to other documents.
  - **Our own standard templates** and approved fallback clauses. These are must-not-flag cases.
  - Conflicting terms (for example, the MSA says NY and the SOW says DE) and contracts where governing law appears only in a signature block or exhibit.
- **Seed it from the lawyer complaints.** Every reported miss or false flag becomes a labeled test case, so the set grows from real failures.
- **Two lawyers label an overlapping 20–30%.** Measure how often they agree. Where they disagree, the playbook is ambiguous, and the playbook should be fixed before the model is blamed.
- **Split** into a development set (for iterating on prompts) and a locked test set (for release decisions only).

### 2. Replace the 1–10 score with metrics for each failure type

| Metric | Definition | How measured | Suggested target (to agree with Legal) |
|---|---|---|---|
| **Critical-risk recall** | Share of lawyer-labeled high-severity risks that the copilot flags (uncapped indemnity, unlimited liability, IP assignment, and so on) | Code comparison to gold labels | ≥ 95% overall; **no misses on uncapped indemnity** in the test set |
| **Recall by risk type and document type** | Same as above, broken out, e.g. indemnity in SOWs | Code | Reported separately; no category below 85% |
| **False-flag rate on standard clauses** | Share of our own template or playbook-approved clauses that get flagged | Code | ≤ 5% |
| **Flag precision** | Share of all flags lawyers agree are real issues | Code | ≥ 80% |
| **Key-term extraction accuracy** | Exact match per field (governing law, parties, cap, term…) | Code, with normalization (e.g. "State of Delaware" = "DE") | ≥ 98% on governing law and parties; 100% on the fixed test cases |
| **Rationale correctness** | Whether the explanation for a flag is right (correct clause, correct reason) | Binary LLM judge, validated against lawyers (see 3) | ≥ 90% judge–lawyer agreement before use |

Weight by severity. A missed critical risk should count far more than a false flag. Report the critical-miss count as its own number, never folded into an average.

### 3. Use code where possible and narrow, validated judges where needed

- **Code checks (most of the suite):** matching flags to gold clause labels (by clause location and risk type) and extracted fields to gold values. These are exact, cheap and leave no room for judge bias. The "NY vs. DE" failure is a code check, not a judgment call.
- **LLM judges only for what code can't check,** and each one a binary question:
  - "Does this flag's explanation correctly describe why the clause is risky under the playbook?"
  - "Does the flagged text actually match the risk type claimed?"
  - Give the judge the clause text and the relevant playbook rule as reference. Never ask "how good is this review, 1–10?"
- **Validate every judge against lawyer labels** before trusting it. Measure how often it correctly passes good outputs and correctly fails bad ones, separately, on held-out examples. A judge that misses bad outputs can't gate anything.
- **Retire the 1–10 score as a quality metric.** If you keep it at all, keep it only as a readability signal, and check whether it correlates with the new accuracy metrics. I'd expect the correlation to be weak, which would itself be worth showing the team.

### 4. Error analysis before tuning anything

- Take 50–100 recent reviews that lawyers corrected, along with the complaint log, and sort each error into the failure types above, plus sub-causes:
  - **Missed risk:** the clause sits in a SOW or exhibit that wasn't processed or was cut off, unusual wording, a cross-reference that wasn't followed, a carve-out that wasn't recognized.
  - **False flag:** the model doesn't know our playbook or templates, so it treats any limitation clause as risky in general.
  - **Extraction error:** the first-mentioned or most common jurisdiction was taken instead of the operative clause, or the MSA was confused with the SOW.
- These causes point to different fixes: document handling and chunking, playbook context or retrieval of our templates, and extraction logic. Count them to decide which to fix first.

### 5. Release gating and production monitoring

- **Before release:** run the locked test set. Block the release on any new critical miss, a drop in critical-risk recall, a rise in false flags on standard clauses beyond an agreed margin, or any governing-law or party extraction regression. Compare against the current production version on the same contracts.
- **In production:**
  - Make it a single click for lawyers to mark "missed risk", "wrong flag" or "wrong fact", and send those cases into the gold set every week.
  - Track the override rate (flags dismissed by lawyers) by clause type as an early warning of false-flag drift.
  - Have a lawyer audit 20–30 random reviews each month against the gold criteria, so the metrics don't depend only on cases people complain about. Complaints over-represent memorable misses.
- **Report to stakeholders:** a scorecard with critical-risk recall, critical-miss count, false-flag rate on standard clauses and key-term accuracy, each with its trend. No single blended number.

## Rollout plan

| Phase | Timing | Output |
|---|---|---|
| 0 | Week 1 | Playbook and "standard clause" definitions written down; failure-type definitions agreed with Legal |
| 1 | Weeks 1–2 | Error analysis of complaints and corrected reviews; complaints converted into test cases |
| 2 | Weeks 2–5 | Gold set of 100–150 contracts with double-labeled overlap; dev and test split |
| 3 | Weeks 3–5 | Code-based metrics live; binary rationale judge built and validated |
| 4 | Week 6 | Baseline scorecard for the current copilot; targets agreed; release gate turned on |
| 5 | Ongoing | Feedback loop from lawyer corrections; monthly audit; quarterly gold-set refresh |

## What success looks like

The team stops reporting "8.1 and rising" and instead reports, for example: "Critical-risk recall 93% (target 95%); 2 uncapped-indemnity misses in the test set, both in SOWs; false flags on our templates 11%; governing-law accuracy 97%." That tells everyone what to fix next and whether lawyers can rely on the tool.
