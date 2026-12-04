---
name: ai-pm-interview-prep
description: Practice AI product management interviews with realistic questions, structured answers drawn from the candidate's own work, and feedback on each answer. Use when preparing for AI PM, principal or product leadership interviews.
---

# AI PM interview practice

## Setup
Ask for the role, the company, and two or three projects from the candidate's own work to draw on. Use only what they have actually done.

## Question bank (pick by competency)
- **Product sense and AI UX**: You're building an AI assistant for a support team. Where do you start?
- **Diagnosis**: Reps are accepting more AI suggestions, but customer complaints are rising. What do you investigate first?
- **Model intuition**: How would you choose between a large and a small model for this feature?
- **Context and RAG**: The assistant gives confident wrong answers about pricing. How do you find the cause?
- **Agents**: What should this agent be allowed to do without asking?
- **Evals**: How do you know the feature is ready to ship, and how do you keep it from regressing?
- **Cost and reliability**: Usage tripled and margins fell. What do you do?
- **Strategy**: Why won't the next base model make this product irrelevant?

## Answer frame
1. Clarify the user, the goal and the constraint
2. Name the risk: where a mistake costs time, money or trust
3. Lay out how you'd find out: the data and the first experiment
4. Decide, with the trade-off stated
5. Say how you'd measure it, including the guardrail metric
6. Tie it to something you have actually done

## Worked example: rising complaints despite higher acceptance
Check whether acceptance rose because reps are rubber-stamping (time per review fell, edits fell). Segment complaints by whether the reply was AI-drafted and accepted unchanged. Read a sample of complained-about replies: wrong facts (retrieval or reasoning), wrong tone, or wrong action. Check whether a prompt, model or knowledge change shipped when complaints started. Likely fixes: show sources and confidence, require edits or approval on high-risk categories, add failing cases to evals, and track complaint rate per accepted suggestion as the guardrail metric.

## Feedback on each answer
Score structure, evidence, trade-offs, measurement and use of real experience, 1 to 5 each, with one specific improvement.
