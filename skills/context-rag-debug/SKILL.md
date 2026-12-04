---
name: context-rag-debug
description: Design the context an AI feature needs and diagnose wrong answers as either a retrieval problem (the wrong evidence was fetched) or a reasoning problem (the right evidence was mishandled). Use when building prompts, retrieval (RAG) or agent context, or when an AI answer is wrong and the cause is unclear.
---

# Context and RAG: design and debugging

## Part 1: design the context
1. **List what the model must know** to do the task well: facts, policies, the user's data, examples of good output.
2. **Decide where each piece lives:**
   - *System prompt*: stable rules, role, output format, when to escalate
   - *Retrieved*: large or changing knowledge (documents, tickets, product data)
   - *Per request*: the user's own state and recent history
3. **Make retrieval findable.** Chunk by meaning (a section, a Q&A pair), keep titles and dates with each chunk, and store the metadata you will filter on (product, version, customer tier).
4. **Write the prompt to use evidence.** Tell the model to answer only from the provided sources, to cite them, and to say it does not know or escalate when the sources do not cover the question.
5. **Set a token budget** for each part so the context does not crowd out the answer.

## Part 2: debug a wrong answer
Take one failing case and trace it:
1. **What should the answer have been, and which source contains it?** If no source contains it, it is a *coverage gap*: add the content, do not tune the prompt.
2. **Was that source retrieved?** Check the retrieved chunks for this query.
   - Not retrieved: a *retrieval failure*. Look at the query wording, chunking, embeddings, filters and the number of results.
   - Retrieved but ranked low or cut off: a *ranking or budget failure*. Re-rank, raise k, or shrink other context.
3. **Was it retrieved and still answered wrong?** A *reasoning failure*: conflicting sources, unclear instructions, a missing example, or a task too hard for the model. Fix instructions, add an example, resolve the conflict, or try a stronger model.
4. **Did it answer when it should have escalated?** An *escalation failure*: tighten the rule and add the case to the evals.

## Output
For each failing case: expected answer, source location, retrieved (yes / low / no), failure type (coverage, retrieval, ranking, reasoning, escalation), fix, and the eval case added so it stays fixed.

## Rule
Never fix a retrieval problem by editing the prompt, or a reasoning problem by adding more documents. Name the failure type first.
