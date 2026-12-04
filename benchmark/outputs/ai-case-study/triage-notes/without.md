# Case Study: AI Ticket Triage at Brightwave

**Role:** Product Manager (team of 1 PM, 2 engineers)
**Company:** Brightwave, B2B SaaS
**Problem space:** Support operations, routing incoming tickets to the right queue

---

## TL;DR

Tier-1 agents were routing support tickets by hand across 9 queues, and about 1 in 5 went to the wrong place. I led a small team that built an LLM-based classifier with rule-based handling for VIP customers. We measured it against a labeled evaluation set before launch and checked it with a production sample after launch. Misroutes fell from about 22% to about 7%. The launch also exposed a failure mode (tickets about both billing and login) that we fixed by moving from single-label to multi-label classification with priority rules.

---

## The problem

- Incoming tickets had to be sorted into **9 queues**. Tier-1 agents did this by hand.
- A QA sample of **300 tickets** showed about **22% were misrouted**.
- A misrouted ticket goes to the wrong team, waits, gets re-routed, and waits again. That adds delay for the customer and repeat handling for agents. Tier-1 time spent sorting tickets is also time not spent solving them.

**Why AI fit this problem:** Tickets are free text. Customers describe the same issue in many different ways, and keyword rules break easily on that kind of input. An LLM handles messy language well. Some decisions, though, have to be deterministic and auditable, such as how VIP accounts are handled. We built a hybrid so each kind of decision went to the tool best suited to it.

---

## What we built

1. **LLM classifier** that reads the ticket and assigns it to one of the 9 queues.
2. **Rules layer for VIP accounts.** Their handling is set by explicit business rules, not model judgment. This keeps the behavior that matters most to the business predictable and easy to explain.
3. **Multi-label classification with priority rules** (added after launch, see below). A ticket can be tagged with more than one issue type, and a priority order picks the queue that gets it first.

### Key product decisions

| Decision | Why |
|---|---|
| Hybrid (LLM + rules) instead of LLM-only | VIP handling had to be guaranteed, not probabilistic. Rules are cheap to change and easy to audit. |
| Build an eval set before launch | Without a labeled baseline we would have had no way to compare the model to manual routing, or one prompt or model version to the next. |
| Check production with a fresh sample, not just test-set accuracy | Test-set accuracy says how the model does on tickets we labeled. A production sample says what customers actually experience. |

---

## How we measured it

**Offline evaluation**
- Built a set of **400 labeled tickets**.
- **94% accuracy** on the test portion.

**Production measurement**
- One month after launch, a sample of **250 production tickets** showed **about 7% misrouted**, down from about 22% under manual routing.
- We used the same kind of check before and after (a QA sample review), so the two numbers can be compared directly.

**How confident to be in that drop:** With samples of 300 and 250, the before figure has a margin of roughly ±5 points and the after figure roughly ±3 points (95% confidence). The ranges don't come close to overlapping, so the improvement is real and not sampling noise.

---

## What went wrong, and how we fixed it

The first version treated every ticket as having **one** label. Tickets that combined billing and login issues (for example, "I can't log in and I think it's because my payment failed") were **all sent to Billing**. That was often wrong. When the customer is locked out, the login problem is usually the one blocking them.

**Fix:**
- Changed the classifier to **multi-label**, so a ticket can be tagged as both billing and login.
- Added **priority rules** that decide which queue owns a multi-issue ticket.

**What I took from it:** The test set had looked fine. The single-label design was a hidden assumption baked into the labels, so the eval could not catch it. I now check early whether the categories themselves overlap in real tickets, and I make sure the eval set includes overlapping cases.

---

## Results

| Metric | Before | After | Notes |
|---|---|---|---|
| Misroute rate | ~22% (QA sample, n=300) | ~7% (prod sample, n=250, 1 month after launch) | Directly comparable. The main result. |
| Classifier accuracy (offline) | n/a | 94% on held-out test set (400 labeled tickets total) | Pre-launch check |
| Avg first response time | Not measured / unknown | 3.1 hours | No baseline, so no improvement is claimed |

**Context, not claimed as impact:** Company-wide CSAT went up 6 points in the same quarter. Many things affect CSAT, and we did not isolate routing's share, so I don't credit this project with it.

---

## What I'd do next / differently

- **Capture baselines before launch** for first response time and time-to-resolution, so downstream impact can be shown and not just inferred.
- **Track re-routes as a live metric** (tickets moved between queues after first assignment). It's a continuous, low-cost proxy for misroutes and doesn't need periodic manual sampling.
- **Add a confidence threshold.** Low-confidence tickets go to a human, and the system measures how much of the volume is fully automated versus reviewed.
- **Monitor drift.** New products, features, or incidents change what tickets look like. Re-run the eval set on a schedule and refresh it with recent tickets.

---

## Talking points for interviews

- **The headline:** "Misroutes fell from about 22% to about 7%, measured the same way before and after."
- **The AI PM signal:** eval set before launch, plus production sampling after. Knowing that 94% offline is not the same as 93% in production.
- **The failure story:** single-label to multi-label. Shows you can find a failure in production, diagnose the root cause in how the problem was framed, and fix it.
- **The judgment signal:** not taking credit for CSAT or cost. Interviewers notice when someone separates correlation from contribution.

---
---

## Notes for you (not part of the case study)

**What I kept out, and why:**
- **"Total support cost down maybe 15%?"** I left this out. It's uncertain ("maybe") and has no source. If an interviewer asks for the source, it falls apart and hurts the credibility of the solid numbers. If you can confirm it (from finance, or headcount/hours data), add it with its source.
- **CSAT +6.** Included only as context, explicitly not claimed. Claiming it invites the "how do you know it was your project?" question, and you don't have an answer for it.
- **First response time.** There's no before number, so 3.1h shows a state, not an improvement. Kept it in the table and labeled it that way. If you can recover a pre-launch number from the helpdesk tool's history (Zendesk, Intercom, etc. usually keep it), this becomes a strong second result.

**Assumptions I made (check these):**
- The 94% was on a held-out test portion of the 400 labeled tickets. Confirm the train/test split, or whether all 400 were eval-only (e.g., with a prompted LLM and no fine-tuning).
- The 22% and 7% came from comparable QA review processes (same reviewers or rubric). If the method changed, say so.
- "Rules for VIP" means VIP tickets are routed or prioritized by fixed rules. Adjust the wording to what the rules actually did.
- The billing+login example ticket is illustrative. Swap in a real (anonymized) example if you have one.

**Questions to prepare for:**
- Which LLM, and prompted or fine-tuned? Why? Cost per ticket? Latency?
- How were the 400 tickets labeled, by whom, and how did you handle labeler disagreement?
- What happens when the model is unsure? Is there a human fallback?
- Why did 94% offline become about 93% correct in production? (That's actually close agreement, which is a good sign. Be ready to say so.)
- What was your role versus the engineers' role?
- How did tier-1 agents react, and what changed in their job?

**Worth adding if you have it:** ticket volume per day/month, time to build, how the rollout was staged (shadow mode? percentage rollout?), and any agent hours saved.
