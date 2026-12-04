# Worked example: one practice question, scored

**Setup.** Candidate: senior PM interviewing for a principal AI PM role at a helpdesk software company. Projects they gave: a support copilot pilot and a pricing change for an AI add-on.

**Question (evals).** "How do you know the feature is ready to ship? And how do you know your automated grader is right?"

**Candidate's first answer (summary).** "We'd build a test set of a few hundred tickets, run them through, and use an LLM to score each reply 1 to 10. If the average is above 8, we ship. We'd spot-check some scores."

**Follow-up asked.** "Your grader gives 8.4. Support leads say the drafts are often wrong about return windows. What happened?"

**Candidate's follow-up answer (summary).** "The grader might be too lenient. We'd look at the low scores."

## Scores

| Dimension | Score | Why |
|---|---|---|
| Structure | 3 | Clear sequence, but jumped to a test set without saying what "ready" means |
| Evidence | 2 | Test set not tied to real failures; no mention of reading outputs |
| Trade-offs | 2 | No bar per category; an average hides must-pass failures like missed escalations |
| Measurement | 2 | A 1 to 10 score with no validation; "look at the low scores" misses the lenient-pass problem |
| Real experience | 2 | Did not use the copilot pilot they listed |

**Single most valuable improvement.** Validate the grader before trusting it: label a sample yourself, then measure how often it fails outputs you failed. Lenient graders pass bad drafts; looking only at low scores never finds them.

**Stronger version of one sentence.**
- Theirs: "We'd use an LLM to score each reply 1 to 10."
- Stronger: "For each failure type we found reading real drafts, like wrong return windows, a pass/fail check; the judge for that check is measured against 50 replies I labeled, and I only trust it once it catches at least 9 in 10 of the bad ones."

**Model answer outline**
1. Define ready: bars per category, 100% on escalation and refusals, set before results.
2. Read 50 real drafts; group the failures; that list decides what to test.
3. Code checks where possible (order number, length, escalation flag); a pass/fail judge only for things like faithfulness.
4. Validate each judge on held-out labels: catch rate on bad replies and pass rate on good ones.
5. Run each case several times; ship when every must-pass category holds.
6. From the pilot: "On our copilot, the judge first passed blended policies. We tightened the definition, and its catch rate on bad drafts went from about 7 in 10 to 9 in 10."

## Patterns to track across the session
- Reaches for averages; push toward per-category bars
- Strong on process, light on own examples; prompt for the pilot story each time
