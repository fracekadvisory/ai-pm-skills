---
name: context-rag-debug
description: Designs the context an AI feature needs (instructions, retrieved knowledge, tools, examples, history) and diagnoses wrong answers by failure type, separating missing sources, outdated or conflicting sources, retrieval, ranking, context overload, lost context, reasoning, escalation and access failures, with retrieval measured separately from answer quality. Use when building prompts, retrieval (RAG) or agent context, or when an AI answer is wrong and the cause is unclear.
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
Build a set of questions, each labeled with the source document(s) that contain its answer. Start with 20 to 50 and grow toward 100 to 200 covering every major topic and user type, since 50 questions cannot show small regressions. Then measure two layers:
- **Retrieval**: recall@k (was the needed source in the top k?), hit rate, and MRR (how high it ranked). Run `scripts/retrieval_metrics.py runs.jsonl --k 5`.
- **Answer**: *faithfulness* (every claim is supported by the retrieved context) and *correctness* (the answer is right). They differ: an answer can faithfully repeat a wrong or outdated document. Grade them as separate checks in `eval-suite`.

- **Freshness**: the share of retrieved passages that are out of date or contradicted by a newer source. Recall@k scores a perfect result when the right policy arrives next to its expired version, so it cannot see this failure.

Low recall with high faithfulness means retrieval is the bottleneck. High recall with low faithfulness means the model is not using what it was given.

## Part 3: debug a wrong answer
Take one failing case and trace it. A case can have a main cause and a contributing one; name both. In what you hand over, use the plain name in quotes.
1. **What should the answer have been, and which source contains it?** No source contains it: a *coverage gap* ("we never wrote it down"). Add or fix the content; do not tune the prompt.
2. **Was that source retrieved?** Check the retrieved chunks for this query.
   - Not retrieved: a *retrieval failure* ("the right page wasn't found"). Look at query wording, chunking, embeddings, filters and k.
   - Retrieved but ranked low or cut by the budget: a *ranking failure* ("found, but too far down"). Re-rank, or shrink other context.
3. **Retrieved next to a source that disagrees?** An old version, a duplicate or a similar rule for a different case is a *source conflict* ("two documents disagree"). It is not a coverage gap, because the right content exists and was found. Fix the content first: retire or correct the wrong source, and filter out expired ones before ranking. Then show the model each passage's title, date and status, and give it a precedence rule. Confirm the cause by running the question again without the wrong source. Before turning on a status filter, list the documents with no status, or good ones will vanish.
4. **Retrieved, but buried?** If the right chunk sits among many irrelevant ones, or a long conversation precedes it, it is *context overload* ("too much to read"). Retrieve fewer, better chunks; compact history.
5. **Missing something the user already said?** *Lost context* ("it forgot"): the fact was trimmed from a long thread or never passed on. Keep facts that change the answer, such as location or plan, in a fixed slot filled on every turn, not in the chat history.
6. **Retrieved, clear, and still answered wrong?** A *reasoning failure* ("right page, wrong conclusion"): unclear instructions, a missing example, or a task too hard for the model. Fix the instruction, add an example, or try a stronger model.
7. **Answered when it should have escalated?** An *escalation failure* ("it should have asked a person"): tighten the rule and add the case to the evals.
8. **Showed something this user should not see?** An *access failure* ("it shouldn't have had that"). Treat it as a possible incident: find out what was shown and to whom. Fix it with permissions in retrieval; a prompt instruction is not a control.

Run the full test set once before changing anything, so there is a baseline. Then change one thing at a time.

## Deliver it
The steps above are how you work, not the outline of your answer. Write for the person who asked.
- **Answer first.** Open with the recommendation, the one or two numbers behind it, and any decision the reader has to make.
- **Biggest effect first.** If you suggest starting with something smaller, say why.
- **Only what changes a decision or an action.** Give a step that turned up nothing one line, or leave it out. Always keep a risk, limit or failure the reader would be sorry to find out about later.
- **The reader's words.** Replace method terms with plain language, or explain each one once.
- **No firmer than the evidence.** When the facts fit two explanations, give both and say what would settle it.

For a page (an HTML artifact or file), follow `assets/example.html`: copy its `<style>` block, put the answer at the top, then three KPI tiles and an "At a glance" visual showing the context budget bar with its legend, failure case cards with rank strips, and before / after retrieval KPIs, then the rest. Components and color rules are in `references/visual-kit.md`. In Markdown, use bracketed labels such as `[HIGH]` and `[PASS]` instead of chips.

## Common mistakes
- Fixing a wrong answer by editing the prompt before checking whether the right source was even retrieved
- Adding more documents or raising k by default; more context can make answers worse
- Leaving outdated versions of an article published, so retrieval finds both
- Grading only the final answer, so retrieval regressions go unseen until answers break
- Treating a faithful answer as a correct one
- Calling an outdated document a coverage gap; adding content does not help while the old version is still live

## Output
For each failing case: expected answer, source location, retrieved (yes / low / no), failure type (coverage, source conflict, retrieval, ranking, overload, lost context, reasoning, escalation, access), fix, and the eval case added so it stays fixed. Plus the retrieval metrics before and after.

## Rule
Name the failure type before fixing anything. Never fix a retrieval problem by editing the prompt, or a reasoning problem by adding more documents.

## Script
`scripts/retrieval_metrics.py runs.jsonl --k 5` reads one JSON object per line, `{"id": "...", "gold": ["doc-a"], "retrieved": ["doc-c", "doc-a", ...]}`, and prints recall@k, hit rate and MRR overall and per `category` if present, plus the questions whose gold source was missed.
