# Evaluation approach for the contract-review copilot

## The problem with what we have

The 1-10 LLM score is rising while lawyers report the failures that matter most. That is a sign the score is measuring something other than what lawyers care about. Likely reasons:

- **It rewards how a review reads, not whether it's right.** A fluent, well-organized review of a contract with a missed uncapped indemnity can easily score 8.
- **The grader doesn't know the right answer.** Unless it is given the contract and a lawyer's list of the risky clauses, it cannot tell a miss from a correct "no issue."
- **An average hides rare, severe misses.** One missed uncapped indemnity in 50 reviews barely moves a mean, but it's the kind of miss that can cost the company real money.
- **A 1-10 score isn't actionable.** "7.6" doesn't say what broke or what to fix.
- **Rising scores may reflect the system learning what the grader likes** (longer, more hedged, more confident text) rather than better reviews.

The three lawyer notes are three different failure types, and each needs its own measurement:

| Lawyer note | Failure type | Direction |
|---|---|---|
| "missed uncapped indemnity in a SOW" | Missed risky clause, possibly because it sat in an unexpected document type (SOW rather than MSA) | Miss (false negative) |
| "flagged our own standard limitation clause" | Flagged a clause the company has already approved | False alarm (false positive) |
| "summary said governing law NY, it's DE" | Wrong fact pulled from the contract | Factual error |

## Assumptions

- Lawyers mainly use the copilot to decide where to spend their review time, so a missed risky clause is worse than a false alarm. False alarms still matter: too many and lawyers stop trusting the flags.
- The company has, or can write down, a playbook: its standard positions and approved fallback clauses (for example, its own limitation-of-liability language).
- The copilot's output can be broken into separate items: a list of flagged clauses with a risk type and reason, plus a summary with key terms (parties, governing law, term, caps, renewal, etc.). If it currently returns one block of text, structuring it is the first engineering step, because it makes everything below possible.
- A few in-house lawyers can give several hours each to labeling over the first month.

## The approach in one picture

1. **Error analysis first:** read real reviews with lawyers and build a list of failure types from what actually goes wrong.
2. **A lawyer-labeled test set:** contracts with the correct answers written down (which clauses are risky, which are standard, what the key terms are).
3. **Separate measurements per failure type:** misses, false alarms and factual errors, each with its own pass/fail check and target.
4. **Code checks wherever possible, LLM judges only where needed, and every LLM judge measured against lawyer labels before it's trusted.**
5. **Gate every change** (prompt, model, retrieval, playbook) on the test set, and keep feeding production misses back in.

## Step 1: Error analysis (weeks 1-2)

- Pull 50-100 recent real reviews, spread across contract types (MSA, SOW, NDA, DPA, order forms, amendments), counterparties and lengths. Over-sample the contracts lawyers complained about.
- Sit with 2-3 lawyers and go through each one: what did the copilot get wrong, what did it miss, what did it flag that it shouldn't have? Write one line per problem in plain words.
- Group the lines into failure types and count them. A likely starting list (to be confirmed by the reading, not assumed):

| Failure type | Example |
|---|---|
| Missed risky clause | Uncapped indemnity, especially outside the main agreement (SOW, exhibit, amendment) |
| Missed unusual wording | Indemnity phrased unusually ("hold harmless," "defend," or carve-outs from the cap buried in another section) |
| Missed interaction between clauses | Cap in the MSA, but SOW says "notwithstanding the MSA, liability under this SOW is unlimited" |
| False alarm on approved language | Flags the company's own standard limitation clause |
| False alarm on market-standard terms | Flags ordinary mutual confidentiality as high risk |
| Wrong key term | Governing law NY instead of DE; wrong party, date, cap amount, renewal term |
| Wrong risk level or reason | Flags the right clause but for the wrong reason, or rates it low when it's critical |
| Fact in summary not in the contract | Invented term or obligation |

- For each failure type, note how costly it is. A missed uncapped indemnity and a wrong governing law are not the same severity as an awkward summary sentence.

This list decides what we measure. It's also worth re-running every quarter, because new failure types appear as usage grows.

## Step 2: Build a lawyer-labeled test set

**Size and mix.** Start with about 100-150 contracts, growing to 300+. Include:

- A realistic mix of contract types, with deliberate coverage of SOWs, exhibits, amendments and order forms, not just MSAs.
- Every contract from a lawyer complaint (including the three above).
- **Hard cases on purpose:** unusual indemnity wording, cap carve-outs in other sections, SOW terms that override the MSA, multi-document packages.
- **Clean cases on purpose:** contracts on the company's own paper, and counterparty contracts that match the playbook, where the correct answer is "nothing high-risk." These catch false alarms.
- Some synthetic variants: take a real contract and insert or alter one clause (for example, remove the cap from an indemnity, or move it into the SOW). These give exact answers for rare but critical cases. Keep them labeled as variants and report them separately from real contracts.

**What lawyers label for each contract:**

- Every clause that should be flagged, with risk type (indemnity, limitation of liability, IP, termination, auto-renewal, data protection, etc.) and severity (critical / high / medium).
- Clauses that should *not* be flagged even though they look like they might (approved standard language, market-standard terms).
- Key terms: parties, governing law, venue, term, renewal, liability cap amount and exceptions, payment terms.

**Label quality.**

- Write a short labeling guide based on the company playbook so lawyers flag the same things for the same reasons.
- Have two lawyers independently label 20-30 contracts. Where they disagree, resolve it and update the guide. Their agreement rate is the ceiling: we can't expect the copilot to beat what two lawyers agree on.
- Split the set: a development part for improving the copilot, and a held-out part that's only used to measure releases.

## Step 3: Measure each failure type separately

Replace the single 1-10 score with a scorecard. Each row is pass/fail per contract or per clause, so it's clear what broke.

### Misses (most important)

- **Recall on risky clauses:** of the clauses lawyers marked as risky, what share did the copilot flag? Report overall, **by severity**, **by clause type** and **by document type** (so "misses indemnity in SOWs" shows up on its own row instead of being averaged away).
- **Critical-clause recall:** recall on critical items only (uncapped indemnity, unlimited liability, IP assignment, etc.). This is a separate number with a much higher target.
- **Contract-level miss rate:** share of contracts where at least one critical clause was missed. This is closest to how lawyers experience the problem.

### False alarms

- **Precision on flags:** of what the copilot flagged, what share did lawyers agree should be flagged?
- **Approved-language false alarm rate:** share of reviews that flag any clause from the company's own playbook or standard templates. Target close to zero; this is the one that most damages trust.
- **Flags per contract** versus what lawyers flag, so we notice if the copilot starts flagging everything to improve recall.

### Factual accuracy

- **Key-term accuracy:** for each key term (governing law, parties, cap, term, renewal), share of reviews that got it exactly right. Report per term.
- **Unsupported statements:** share of summaries that contain a claim not found in the contract.

### Reasoning quality (secondary)

- For correctly flagged clauses: is the stated reason right, and does the risk level match the lawyer's? This matters, but only after the above are in good shape.

### Example targets (to set with the legal team)

| Measure | Example target |
|---|---|
| Critical-clause recall | ≥ 98%, no critical miss on known hard cases |
| Overall risky-clause recall | ≥ 90% |
| Flag precision | ≥ 75% |
| False alarms on approved language | ≤ 2% of reviews |
| Governing law / parties / cap accuracy | ≥ 99% each |
| Unsupported statements in summary | ≤ 1% of summaries |

The numbers are placeholders. The point is that each measure has its own bar, and critical misses and key-term errors have much stricter ones than general quality.

## Step 4: How to score: code first, then measured LLM judges

**Use code (exact matching) where there's a right answer:**

- **Key terms:** compare the extracted governing law, parties, cap amounts and dates to the lawyer labels. "NY vs DE" is a string comparison; it doesn't need a judge.
- **Clause recall and precision:** match the copilot's flagged clauses to the lawyer-labeled clauses by location in the document (section number or text span) and risk type. Count hits, misses and extra flags.
- **Approved-language false alarms:** check whether any flagged text matches the company's playbook clauses (exact or close text match).

**Use an LLM judge only where code can't decide**, and make each judge answer one narrow yes/no question, with the contract text and the lawyer label as input. For example:

- "Does the flag's stated reason match the lawyer's reason for this clause? Yes/No, with one sentence."
- "Is every statement in this summary supported by the contract text? List any that aren't."
- "Does this flagged span refer to the same clause as the lawyer's label?" (when location matching is ambiguous)

**Check every LLM judge against lawyers before trusting it.** For each judge, have lawyers label 100+ examples, then measure how often the judge agrees, separately for "lawyer says yes" and "lawyer says no." A judge that is usually right but misses half the real problems is not usable. Keep a held-out set of these labels for re-checking whenever the judge prompt or model changes.

**Retire the 1-10 score as a release metric.** It can stay as a rough readability signal, but it should not appear on the release scorecard.

## Step 5: Use it for releases and keep it current

**Release gate.** Every change to the prompt, model, retrieval, clause library or playbook runs against the held-out test set. Block the release if:

- Any critical clause in the hard-case set is newly missed.
- Critical-clause recall or key-term accuracy drops at all.
- Approved-language false alarms rise above target.
- Overall recall or precision drops by more than an agreed margin.

Report the scorecard side by side for old and new versions, by clause type and document type, so trade-offs (higher recall, more false alarms) are visible.

**Production feedback loop.**

- Add simple feedback in the product: lawyers can mark a flag "not an issue," and add "missed this" on a clause. Each of these is a candidate test case.
- Every confirmed miss or wrong fact gets added to the test set with its correct label. The lawyer's three examples are the first three.
- Each week, have a lawyer review a small random sample of production reviews (for example, 20) blind, to catch failures nobody reported. Track the scorecard on this sample over time.
- Re-run the error analysis quarterly; add new failure types and checks as they appear.

**Watch for gaming.** If recall goes up and precision drops, the copilot may just be flagging more. If key-term accuracy is high on the test set but production complaints continue, the test set no longer looks like real traffic; refresh it.

## What the three lawyer notes become

| Note | Test case added | Check | Likely fix to try |
|---|---|---|---|
| Missed uncapped indemnity in a SOW | The SOW (and its MSA), labeled critical; plus variants with uncapped indemnity in exhibits and amendments | Critical-clause recall by document type | Review the full document package together; check for clauses that override the MSA; add unusual indemnity wording examples |
| Flagged our own standard limitation clause | The contract, with the limitation clause labeled "approved, do not flag" | Approved-language false alarm rate | Give the copilot the company playbook and approved clauses; tell it to compare against them before flagging |
| Governing law NY, it's DE | The contract with governing law labeled DE | Key-term exact match | Require each key term to cite the section it came from; check the cited text contains the value |

## First 30 days

| Week | Work | Output |
|---|---|---|
| 1 | Structure copilot output into flags and key terms; pull 50-100 reviews; error analysis sessions with lawyers | Failure-type list with counts and severity |
| 2 | Labeling guide from playbook; two-lawyer agreement check; start labeling | Guide; agreement rate |
| 3 | Label 100+ contracts incl. hard and clean cases; build code checks for key terms, recall, precision, approved-language false alarms | First scorecard for the current copilot |
| 4 | Build and validate the 1-2 LLM judges that are needed; set targets with legal; wire into release process | Release gate live; weekly production sample started |

The first scorecard will very likely look worse than 8.1 out of 10. That is the point: it will show where the copilot is actually failing lawyers, and give the team specific things to fix.
