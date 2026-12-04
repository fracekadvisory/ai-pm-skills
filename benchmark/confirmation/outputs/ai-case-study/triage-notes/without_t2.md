# Case Study: AI Ticket Triage at Brightwave

**Role:** Product Manager (team of 2 engineers)
**Company:** Brightwave, B2B SaaS
**Scope:** Automatic routing of inbound support tickets to 9 queues

---

## TL;DR

Brightwave's tier-1 agents routed support tickets to 9 queues by hand, and a QA sample of 300 tickets showed about 22% landing in the wrong queue. I led a two-engineer team that built a hybrid classifier: an LLM for routing, plus deterministic rules for VIP customers. It scored 94% accuracy on a 400-ticket labeled eval set. One month after launch, a production sample of 250 tickets showed about 7% misrouted, roughly a two-thirds cut in misroutes. The first version failed on tickets that mixed billing and login issues. We fixed that by moving from single-label to multi-label classification with priority rules.

---

## 1. The Problem

- Inbound tickets were routed to one of 9 specialist queues by tier-1 agents reading each ticket.
- **Baseline:** about 22% of tickets were misrouted, measured by QA on a sample of 300 tickets.
- A misrouted ticket gets bounced between queues, so the customer waits longer and specialists spend time on work that isn't theirs. Tier-1 time spent sorting tickets also isn't spent solving them.

**Why AI was a fit:** Tickets are free text with messy, overlapping intent, so keyword rules break down. The cost of a wrong guess can be recovered (a ticket can be re-routed), and we had a measured human baseline to beat.

**Why AI was not the whole answer:** VIP handling is a business rule, not a prediction. It needs to be right every time and easy to audit, so we kept it out of the model.

---

## 2. What We Built

```
Inbound ticket
   │
   ├─► VIP rules (deterministic) ──► VIP handling
   │
   └─► LLM classifier ──► labels (multi-label in v2)
                             │
                             └─► Priority rules resolve conflicts ──► 1 of 9 queues
```

- **LLM classifier:** reads the ticket and assigns queue labels.
- **Rules layer for VIPs:** deterministic, applied regardless of what the model says.
- **Priority rules (added in v2):** when a ticket carries more than one label, a fixed ordering picks the destination queue.

---

## 3. Evaluation

| Item | Detail |
|---|---|
| Eval set | 400 hand-labeled tickets |
| Offline accuracy | 94% on the test set |
| Production check | 250-ticket sample, 1 month after launch |
| Production misroute rate | ~7% (about 93% routed correctly) |

**What the numbers support:** The offline score (94%) and the production result (~93% correct) are close, which suggests the eval set represented real traffic reasonably well.

**Statistical confidence (my own calculation from the sample sizes):**
- Baseline 22% on n=300 → 95% interval about 17–27%.
- Post-launch 7% on n=250 → 95% interval about 4–10%.
- The intervals don't overlap, so the drop is well outside sampling noise.

**Assumptions to confirm before presenting:**
- That the baseline and post-launch samples were graded the same way (same QA reviewers or rubric, same definition of "misrouted"). If not, say so.
- How the 400-ticket set was split, and whether the 94% is on a held-out portion or the full set.

---

## 4. Failure Analysis: The Billing + Login Problem

**What failed:** v1 treated routing as single-label. Tickets that combined a billing issue with a login issue (for example, "my card was declined and now I'm locked out") were all sent to Billing. That was wrong for the cases where the login problem was the one blocking the customer.

**Why it happened:** A single-label setup forces the model to pick one intent. On combined tickets it consistently chose billing, so this was a systematic error, not random noise.

**The fix:**
1. **Multi-label classification:** the model tags every intent present in the ticket instead of picking one.
2. **Priority rules:** a deterministic ordering decides which queue gets a multi-intent ticket, so the decision is consistent and the team can explain and change it without retraining or re-prompting.

**What this shows:** The failure came from how the problem was framed, not from the model's ability. Changing the output format and moving the tie-break decision into rules fixed a whole category of errors.

*To strengthen this section, add:* how many billing+login tickets were in the eval set, accuracy on that slice before and after the fix, and what the priority order was and who set it.

---

## 5. Key Decisions and Trade-offs

| Decision | Alternative | Why we chose it |
|---|---|---|
| LLM for classification | Keyword rules or a trained classifier | Ticket language varies too much for keywords. An LLM works with a small labeled set (400) and no training pipeline, which suits a 2-engineer team. |
| Deterministic rules for VIPs | Let the model detect VIPs | VIP status is a known fact about the account, not something to infer. Rules are guaranteed and auditable. |
| Multi-label + priority rules | Keep single-label and tune the prompt | Prompt tuning would just move the error around. Multi-label captures what the ticket actually says, and rules make the routing policy explicit and easy to change. |
| Measure with a production sample | Rely on offline accuracy alone | Offline tests can't catch drift or traffic that differs from the eval set. Matching the baseline method (a QA sample) made before and after directly comparable. |

---

## 6. Results

**Measured and attributable:**
- **Misroute rate: ~22% → ~7%** (QA sample of 300 before, 250 after one month). About a 68% relative reduction.
- **Offline accuracy: 94%** on a 400-ticket labeled set, consistent with production.

**Measured but not attributable to this project alone:**
- **Company CSAT rose 6 points that quarter.** This is company-wide, and other changes happened in the same quarter. Present it as context ("CSAT rose 6 points the same quarter"), not as a result of triage.

**Not used, because there is no baseline or the figure is unconfirmed:**
- **Average first response time of 3.1h:** there's no "before" number, so this can't show improvement. Use it only as a current-state figure, or find the baseline in the helpdesk tool's historical reports (Zendesk, Intercom and similar tools usually keep this).
- **"Support cost down maybe 15%":** this is an estimate with no source. Leave it out unless finance or support ops can confirm it and show how much came from triage.

---

## 7. What I'd Do Next

- **Confidence-based fallback:** send low-confidence classifications to a human triage queue instead of guessing, and track how often the fallback is used.
- **Ongoing monitoring:** a regular QA sample (for example, monthly) to catch drift as products and ticket types change.
- **Use re-routing as a signal:** every time an agent moves a ticket to another queue, that's a free label. Feed those back into the eval set.
- **Per-queue metrics:** overall accuracy can hide a weak queue. Report accuracy for each of the 9 queues.

---

## 8. Interview Version (about 90 seconds)

> "At Brightwave, tier-1 agents were routing support tickets to 9 queues by hand, and a QA sample of 300 showed about 22% were misrouted. I led two engineers to build a hybrid system: an LLM classifier for routing, with deterministic rules for VIP accounts, because VIP handling has to be guaranteed and auditable. We built a 400-ticket labeled eval set and reached 94% accuracy offline. Our first version had a systematic failure: anything mentioning both billing and login went to billing, because we'd framed it as single-label. We switched to multi-label and added explicit priority rules to resolve conflicts. A month after launch, a 250-ticket production sample showed misroutes down to about 7%, so roughly two-thirds fewer, and it held up close to our offline number. The main lesson was that the biggest error came from how we framed the problem, not from the model."

**Likely follow-up questions to prepare for:**
- How were the 400 tickets labeled, and how did you check the labels agreed with each other?
- What happens when the model is unsure?
- What's the cost per ticket, and what's the latency?
- How did you decide the priority order for multi-label tickets?
- How do you know the CSAT change wasn't caused by triage? (Answer: I don't claim it was.)

---

## Assumptions Made in This Draft

- "Misrouted" means the same thing in the baseline and post-launch samples.
- The 94% figure is on the eval/test portion of the 400 labeled tickets.
- The billing+login example ticket is illustrative. Replace it with a real (anonymized) example.
- The architecture diagram reflects the description in the notes (LLM + VIP rules, then multi-label + priority rules in v2). Correct it if the VIP rules ran at a different point.
