# Worked example: one practice question, scored

**Bottom line.** 11 out of 25. The structure is clear, but you never check the grader, so its 8.4 proves nothing. Fix that first: label a sample yourself, then measure how many bad replies the grader lets through.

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

**Reusable framework: "How do you know it's ready?"**
| Ask | Good sign | Warning sign |
|---|---|---|
| What does ready mean? | A bar per category, set before the results | One average |
| Where did the tests come from? | Failures seen in real outputs | Imagined cases |
| Who checks the checker? | Measured against a person's labels | "We spot-checked it" |
| What still worries you? | A named weak spot and a way to watch it | "Nothing major" |

It works for any launch question, not only graders.

**Model answer, about two minutes out loud**

"I'd start with what ready means, and I'd write it down before I saw any results. For a support copilot I'd want 90 percent on everyday tickets, but 100 percent on the ones that hurt us, like a customer threatening a chargeback. An average would hide those.

Then I'd read about 50 real drafts myself and note the first thing wrong with each. That list tells me what to test. Some checks are just code: did it use the right order number, is it too long, did it escalate. I'd only use an AI grader where it takes judgment, like whether every policy claim is backed by the policy.

And I wouldn't trust that grader until I'd tested it. I learned this on our copilot pilot. Our first grader passed drafts that blended two return policies. It caught about 7 in 10 of the bad ones, so of every 100 bad drafts, 30 would have gone through with a green tick. We tightened the definition, added two examples, and measured it again on drafts it had never seen. It got to about 9 in 10.

So my answer is: we ship when every must-pass category holds across several runs, and the grader has earned the right to say so. Then I'd keep reading a sample every week, because customers will find failures we didn't."

**Likely follow-ups**
- *"What if you can't get to 100 percent on escalations?"* Then the AI doesn't handle them. Route anything that looks like one to a person, and accept some false alarms.
- *"50 drafts isn't many. Is that enough?"* Enough to find the common failures, not to prove a rare one is gone. Zero failures in 50 still allows a true rate of about 6 percent, so must-pass categories get more cases.
- *"Who labels the drafts?"* The person who would be blamed for a bad one, usually a support lead. I'd label some too, and compare.

## Patterns to track across the session
- Reaches for averages; push toward per-category bars
- Strong on process, light on own examples; prompt for the pilot story each time
