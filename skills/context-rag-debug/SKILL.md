---
name: context-rag-debug
description: Designs the context an AI feature needs (instructions, retrieved knowledge, tools, examples, history) and diagnoses wrong answers by failure type, separating coverage, retrieval, ranking, context overload, reasoning and escalation failures, with retrieval measured separately from answer quality. Use when building prompts, retrieval (RAG) or agent context, or when an AI answer is wrong and the cause is unclear.
---

# Context and RAG: design and debugging

Context is a budget. Every token competes for the model's attention, and long, noisy context makes answers worse, not just slower. Aim for the smallest set of high-signal information that gets the task done.

## Example and template
See `references/example.md` for a complete worked example (rendered as `assets/example.html`), and use `assets/template.md` for the structure.

## Part 1: design the context
1. **List what the model must know** to do the task well: facts, policies, the user's data, examples of good output.
2. **Decide where each piece lives:**
   - *System prompt*: stable rules, role, output format, when to escalate. Write at the right altitude: concrete enough to guide, not a brittle list of if-then rules.
   - *Examples*: a few diverse, canonical examples of good output, not a long list of edge cases.
   - *Retrieved*: large or changing knowledge (documents, tickets, product data), fetched per request or by the agent when it needs it.
   - *Per request*: the user's own state and recent history.
   - *Tools*: as few as the task needs, each with one clear purpose. Overlapping tools confuse the model about which to use.
3. **Make retrieval findable.** Chunk by meaning (a section, a Q&A pair), keep titles and dates with each chunk, and store the metadata you will filter on (product, version, customer tier). Consider hybrid search (keyword plus embeddings) when users search by exact names or codes.
4. **Write the prompt to use evidence.** Answer only from the provided sources, cite them, and say "I don't know" or escalate when the sources do not cover the question.
5. **Decide precedence and audience.** When sources disagree, which wins (current policy over FAQ over old tickets)? Write it into the prompt and the retrieval ranking. Filter by who is asking: content meant for admins or one region must never reach other users, enforced in retrieval, not the prompt. If live state matters (an outage, an account status), fetch it first, because it can short-circuit the whole answer.
6. **Set a token budget** for each part. For long-running agents, plan how history is compacted or written to notes so old tool output does not crowd out the task.

## Part 2: measure retrieval and answers separately
Build a labeled set of questions with the source document(s) that contain each answer: 20 to 50 to start, growing toward 100 to 200 covering every major topic and user type, since 50 questions cannot show small regressions with the source document(s) that contain each answer. Then measure two layers:
- **Retrieval**: recall@k (was the needed source in the top k?), hit rate, and MRR (how high it ranked). Run `scripts/retrieval_metrics.py runs.jsonl --k 5`.
- **Answer**: *faithfulness* (every claim is supported by the retrieved context) and *correctness* (the answer is right). They differ: an answer can faithfully repeat a wrong or outdated document. Grade them as separate checks in `eval-suite`.

Low recall with high faithfulness means retrieval is the bottleneck. High recall with low faithfulness means the model is not using what it was given.

## Part 3: debug a wrong answer
Take one failing case and trace it:
1. **What should the answer have been, and which source contains it?** No source contains it: a *coverage gap*. Add or fix the content; do not tune the prompt.
2. **Was that source retrieved?** Check the retrieved chunks for this query.
   - Not retrieved: a *retrieval failure*. Look at query wording, chunking, embeddings, filters and k.
   - Retrieved but ranked low or cut by the budget: a *ranking failure*. Re-rank, or shrink other context.
3. **Retrieved, but buried?** If the right chunk sits among many irrelevant ones, or a long conversation precedes it, it is *context overload*. Retrieve fewer, better chunks; compact history.
4. **Retrieved, clear, and still answered wrong?** A *reasoning failure*: conflicting sources, unclear instructions, a missing example, or a task too hard for the model. Resolve the conflict, fix the instruction, add an example, or try a stronger model.
5. **Answered when it should have escalated?** An *escalation failure*: tighten the rule and add the case to the evals.

## Visual output
When you can produce a page (an HTML artifact or file), deliver the output as one self-contained page in the style of `assets/example.html`: copy its `<style>` block, lead with three KPI tiles and an "At a glance" visual showing the context budget bar with its legend, failure case cards with rank strips, and before / after retrieval KPIs, then the full content. See `references/visual-kit.md` for the components and color rules. When you can only write Markdown, keep the same structure and use bracketed text labels such as `[HIGH]` and `[PASS]` instead of chips.

## Common mistakes
- Fixing a wrong answer by editing the prompt before checking whether the right source was even retrieved
- Adding more documents or raising k by default; more context can make answers worse
- Leaving outdated versions of an article published, so retrieval finds both
- Grading only the final answer, so retrieval regressions go unseen until answers break
- Treating a faithful answer as a correct one

## Output
For each failing case: expected answer, source location, retrieved (yes / low / no), failure type (coverage, retrieval, ranking, overload, reasoning, escalation), fix, and the eval case added so it stays fixed. Plus the retrieval metrics before and after.

## Rule
Name the failure type before fixing anything. Never fix a retrieval problem by editing the prompt, or a reasoning problem by adding more documents.

## Script
`scripts/retrieval_metrics.py runs.jsonl --k 5` reads one JSON object per line, `{"id": "...", "gold": ["doc-a"], "retrieved": ["doc-c", "doc-a", ...]}`, and prints recall@k, hit rate and MRR overall and per `category` if present, plus the questions whose gold source was missed.
