# Case Study: AI Ticket Triage at Brightwave

**Role:** Product Manager · **Team:** 2 engineers · **Company:** Brightwave (B2B SaaS)
**One line:** Replaced manual tier-1 ticket routing with an LLM classifier plus deterministic VIP rules, cutting production misroutes from ~22% to ~7%.

---

## 1. The problem

Every incoming support ticket had to land in one of **9 queues**. Tier-1 agents routed them by hand. A QA sample of **300 tickets** found **~22% were misrouted**. In practice that meant roughly 1 in 5 customers waited in the wrong queue, got bounced at least once, and reached the right specialist late.

**Why AI was a fit:** Ticket text is unstructured, the categories overlap, and the volume was steady. Keyword rules can't read intent, but a language model can, as long as the business-critical cases stay under hard rules.

## 2. What we built

- **LLM classifier** that reads the ticket and assigns its queue(s).
- **Deterministic rules for VIP accounts.** VIP handling was too important to leave to a probabilistic model, so a rule layer decides it before or alongside the model.
- **Multi-label output with priority rules** (added in v2, see section 4). When a ticket touches more than one area, the system tags all of them, and an explicit priority order decides which queue owns it.

## 3. How we measured it

| Stage | Data | Result |
|---|---|---|
| Baseline (manual routing) | QA sample, n = 300 | ~22% misrouted |
| Offline eval | 400 hand-labeled tickets, held-out test set | 94% accuracy |
| Production, 1 month after launch | QA sample, n = 250 | ~7% misrouted |

**Reading the numbers honestly:**
- **The production result is the headline.** Misroutes fell from ~22% to ~7%, about 15 percentage points, a ~68% relative reduction. The gap is far larger than sampling noise: approximate 95% intervals are ~17–27% before and ~4–10% after.
- **The offline and production numbers agree.** 94% test accuracy implies ~6% error, and production came in at ~7%. That match is evidence the eval set represented real traffic, and it's worth saying in an interview.
- **Comparability assumption:** I'm assuming both QA samples used the same definition of "misrouted" and the same reviewer process. If they didn't, say so.

## 4. What failed, and how we fixed it

**Failure:** v1 sent every ticket that mentioned **both billing and login** to the billing queue. Those tickets are usually access problems with a billing trigger, such as a lapsed payment locking an account, so many of them belonged elsewhere.

**Root cause:** The task was framed as single-label classification when real tickets are often multi-intent. Forced to pick one label, the model picked the most salient keyword domain.

**Fix:** We switched to **multi-label classification plus explicit priority rules**. The model tags every relevant area, and a transparent rule decides which queue owns combinations like billing + login.

**Why this matters as a story:** The fix wasn't "a better prompt." It was a change to the problem formulation. The model handles recognition, and the business owns the routing policy as rules it can read and audit.

*To strengthen this section (fill in if you have it):* how many billing + login tickets were in the eval set, the error rate on that slice before and after the fix, and how the failure was caught (eval slice, agent complaints, or QA sample).

## 5. Key decisions and trade-offs

1. **Hybrid instead of pure LLM.** VIP routing ran on deterministic rules. We gave up some flexibility to get guaranteed behavior on the accounts with the most revenue and the most escalation risk.
2. **Multi-label plus policy layer instead of retraining for edge cases.** Routing priorities stay explainable and changeable without touching the model.
3. **Measured against the real baseline.** We used the same kind of QA sample before and after rather than relying only on offline accuracy, so the claim rests on production outcomes.

## 6. Guardrails

- VIP accounts are always handled by rules, not the model.
- Priority rules settle multi-intent tickets in a predictable, auditable way.
- An ongoing QA sample of production routing (the 250-ticket check) catches drift.

*If true, add:* a confidence threshold that falls back to manual triage, and agents' ability to re-route with the corrections logged as new labeled data.

## 7. Business context (reported carefully)

- **Company CSAT rose 6 points that quarter.** Other things changed that quarter too, so I present this as context, not as an effect of triage. Fewer misroutes plausibly helped, but no controlled comparison isolates it.
- **Average first response time was 3.1 hours after launch.** No baseline was recorded, so this case study doesn't claim an improvement.
- **Support cost:** an estimated reduction is left out until it can be checked against finance data.

## 8. What I'd do next

- Build a regression eval set from production misroutes, starting with the multi-intent slice, and gate every prompt or model change on it.
- Track misroute rate per queue, not only overall, since a 7% average can hide a bad queue.
- Set up a before/after comparison on time-to-correct-queue so the operational impact can be stated with a baseline.

---

## Interview version (60 seconds)

"Brightwave routed support tickets into 9 queues by hand, and a 300-ticket QA sample showed about 22% went to the wrong queue. With two engineers, I shipped an LLM classifier with hard-coded rules for VIP accounts. We built a 400-ticket labeled eval set and reached 94% accuracy on held-out data. In production, a 250-ticket sample a month later showed misroutes at about 7%, which lined up with the offline number. The interesting failure was that v1 sent every billing-plus-login ticket to billing. The fix was reframing the task as multi-label with explicit priority rules, so the model recognizes intents and the business owns the routing policy."

---

### Assumptions and items to confirm before publishing
- The 94% figure is from a held-out test split of the 400 labeled tickets. Confirm the split size.
- Both QA samples (300 and 250) used the same misroute definition and review process.
- The CSAT, first-response-time and cost figures are left out of the impact claims. They need a baseline (first response time), an attribution method (CSAT) or verified data (cost) before they can be stated as results.
