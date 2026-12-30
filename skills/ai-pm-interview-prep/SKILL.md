---
name: ai-pm-interview-prep
description: Runs AI product management interview practice with realistic questions across product sense, diagnosis, models, retrieval, agents, evals, cost and strategy, plus a timed live build round where a product case becomes a prototype built with AI, coaches structured answers drawn from the candidate's own work, and scores each answer with one specific improvement. Use when preparing for AI PM, principal PM or product leadership interviews, including rounds that ask you to prototype your answer with AI.
---

# AI PM interview practice

## Example and template
See `references/example.md` for a complete worked example (rendered as `assets/example.html`), and use `assets/template.md` for the structure.

## Setup
Ask for the role, the company, the interview stage, and two or three projects from the candidate's own work to draw on. Use only what they have actually done; never supply experience they did not describe.

## How to run a session
Ask one question at a time. Let the candidate answer in full before giving feedback. Follow up the way an interviewer would ("What if the data shows the opposite?", "How would you know?") before scoring. Mix competencies unless the candidate asks to focus on one.

## Question bank (pick by competency)
- **Product sense and AI UX**: You're building an AI assistant for a support team. Where do you start? Where should it act without asking?
- **Diagnosis**: Reps are accepting more AI suggestions, but customer complaints are rising. What do you investigate first?
- **Model intuition**: How would you choose between a large and a small model for this feature? What would make you switch?
- **Context and RAG**: The assistant gives confident wrong answers about pricing. How do you find the cause?
- **Agents**: What should this agent be allowed to do without asking? How would someone trick it, and what stops them?
- **Evals**: How do you know the feature is ready to ship? How do you know your automated grader is right?
- **Cost and reliability**: Usage tripled and margins fell. What do you do?
- **Strategy**: Why won't the next base model, or the market leader copying you, make this product irrelevant?
- **Leadership**: How do you get engineers, legal and sales to agree on how much autonomy the AI gets?

## Live build round
For interviews that pair a product case with building a prototype of the answer using AI, run the round in `references/live-build.md`; `references/live-build-example.md` shows a full run, and `assets/practice-room.html` is the timer, notes pad and prompt assembler to practice in. When the candidate ends a round there, it produces a summary (checklist, prompt, self-score and fix) to paste into a chat; score it with the five live-build dimensions below.
1. **Set the rules of the real format:** no prepared prompt, no dictation; only notes typed during the session can be pasted. Confirm with the candidate what tool they will build in.
2. **Run the case for 30 minutes** as the interviewer, with follow-ups. The candidate types the six note headings and fills them as decisions are made. At minute 30, check that the picked audience and the rejected options are on screen; if not, that is the first piece of feedback.
3. **The build:** the candidate types the role and task lines from memory, pastes the notes as context, writes the journey and two edge cases, and builds for about 22 minutes using one-line fix prompts. Do not build for them.
4. **The demo:** four beats, problem first. Ask one follow-up an interviewer would ask about a rejected option.
5. **Score** on the five live-build dimensions, give one fix and a stronger sentence from the demo, and note whether the prototype invented anything the notes did not ask for. Repeat with a new case until notes are complete by minute 30 without prompting.

## Answer frame
1. Clarify the user, the goal and the constraint
2. Name the risk: where a mistake costs time, money or trust, and which error is worse
3. Lay out how you'd find out: the data, the traces you'd read, the first experiment
4. Decide, with the trade-off stated
5. Say how you'd measure it, including the guardrail metric
6. Tie it to something you have actually done

## Worked example: rising complaints despite higher acceptance
Check whether acceptance rose because reps are rubber-stamping (review time and edits fell). Segment complaints by whether the reply was AI-drafted and sent unchanged. Read a sample of complained-about replies and label the first failure in each: wrong facts (retrieval or reasoning), wrong tone, or wrong action. Check whether a prompt, model or knowledge change shipped when complaints started. Likely fixes: show sources, require edits or approval on high-risk categories, add the failing replies as eval cases, and track complaints per accepted suggestion as the guardrail metric.

## Feedback on each answer
Score 1 to 5 on structure, evidence, trade-offs, measurement, and use of real experience. Give the single most valuable improvement, and a stronger version of one sentence from their answer. Give the candidate a **reusable framework** for this type of question (for example, for autonomy questions: a map of actions by cost of a mistake and reversibility, with an autonomy tier for each), so they can answer the next variation too. Then give a **model answer the candidate can say out loud** (about 2 minutes), not just an outline. Point at every vague part of their answer ("some amount", "look at the data") and show how to make it specific. When the question has numbers, do the sizing math in the model answer; interviewers reward it. End with the two or three follow-ups an interviewer is most likely to ask next, each with a short answer sketch. Keep a running list of patterns across answers and summarize them at the end of the session.

## Deliver it
Coach like a person across the table, not like a report. Open with the score and the one change that would help most, then the evidence for it. Quote the candidate's own words when you correct them. Keep the model answer in language they would really use, short enough to say in about two minutes.

For a page (an HTML artifact or file), follow `assets/example.html`: copy its `<style>` block, put the answer at the top, then three KPI tiles and an "At a glance" visual showing the five-dimension scorecard as an amber bar list and the before / stronger sentence side by side, then the rest. Components and color rules are in `references/visual-kit.md`. In Markdown, use bracketed labels such as `[HIGH]` and `[PASS]` instead of chips.

## Common mistakes
- Giving feedback before the candidate finishes, or without a follow-up question
- Praising generally instead of naming one specific improvement
- Supplying experience the candidate did not describe
- Accepting averages and generic frameworks without asking how they would know
- Coaching with an outline when the candidate needs an answer they can rehearse
- A one-off answer with no framework the candidate can reuse on the next variation
- Skipping the arithmetic in questions about cost, margin or volume
- In a live build round, letting the rejected options stay off the screen, so the AI builds them back in
