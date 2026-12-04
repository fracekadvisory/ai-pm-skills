# Interview Coaching: "AI usage tripled, gross margin fell from 70% to 52%. What do you do?"

**Role:** Senior PM, AI (B2B writing-assistant company)
**Question type:** AI unit economics / business judgment under pressure

---

## 1. Verdict

**Score: 1.5 / 5. As given, this answer would likely end the loop for a Senior AI PM role.**

The answer has the right instincts buried in it (costs matter, pricing matters, data matters) but in the wrong order and with no depth. Specific problems:

| Issue | Why it hurts |
|---|---|
| **"First I'd celebrate."** | An 18-point gross margin drop is a business-level event. It probably affects valuation, runway, and the board conversation. Opening with celebration signals you don't see that. Usage growth is only good if it's *profitable* usage or a deliberate investment. |
| **Solution before diagnosis.** | "Switch to a cheaper model" and "raise prices" come before understanding *why* margin fell. If the cause is a handful of power users or one inefficient feature, both fixes are wrong and could hurt quality or churn good customers. |
| **"I'd also look at the data" comes last.** | This should be step one, and it should be specific: which data, cut which ways. |
| **No quality consideration.** | Swapping models in a writing product risks the core value proposition. No mention of evals or measuring quality before switching. |
| **No customer/business framing.** | B2B pricing changes involve contracts, renewals, sales, and customer trust. "Maybe raise prices" ignores all of it. |
| **No targets or trade-offs.** | Is 52% acceptable? What's the target? What's the company strategy (land-grab vs. profitability)? Not asked. |
| **Very short.** | Three sentences for a Senior-level open-ended question leaves the interviewer doing all the work. |

---

## 2. What a strong answer does

1. **Takes the margin drop seriously** while acknowledging usage growth is a positive signal.
2. **Clarifies context**: pricing model, strategy, target margin.
3. **Diagnoses with specific cuts** of the data before acting.
4. **Separates levers**: cost-to-serve (engineering), pricing/packaging (business), and usage shaping (product).
5. **Protects quality** with evals before any model change.
6. **Sequences actions** by speed and risk, with a target and timeline.
7. **Names the trade-offs** and how they'll be monitored.

---

## 3. The math worth doing out loud

Interviewers love candidates who quickly size the problem. A simple model (assumption: revenue roughly flat because pricing is per seat, and non-AI cost of revenue is fixed):

- Before: COGS = 30% of revenue. After: COGS = 48% of revenue.
- If AI cost tripled with usage: non-AI COGS + AI cost = 30%; non-AI COGS + 3 × AI cost = 48%.
- So **AI cost went from ~9% to ~27% of revenue**; non-AI COGS is ~21%.

What this tells you:
- To get back to 70% with revenue flat, AI cost per unit of usage would need to drop by roughly two-thirds, *or* revenue needs to rise, *or* a mix.
- It also shows the real issue: **pricing doesn't scale with the cost driver.** Revenue is tied to seats; cost is tied to usage. That mismatch will keep getting worse as usage grows.

(If revenue also grew, the picture changes. That's why the first clarifying question is about the pricing model.)

---

## 4. Model answer (about 2.5 minutes spoken)

> "Usage tripling is a strong signal of value, but an 18-point margin drop is serious, so I'd treat this as urgent rather than a win. The underlying issue is probably that our revenue scales with seats while our costs scale with usage.
>
> **First, a few clarifying questions:** How do we price: per seat, tiered, or usage-based? What's our target gross margin and what's leadership's stance: are we deliberately buying growth right now, or do we need to protect margin? And did revenue grow with usage, or stay flat?
>
> **Second, diagnose before fixing.** I'd break down AI cost by:
> - **Customer and user:** Is this broad-based or are the top 5% of users driving most of the cost? In writing tools it's often concentrated.
> - **Feature/workflow:** Which features drive token spend: long-document rewriting, chat, autocomplete? Is one new feature responsible?
> - **Cost per request:** Did tokens per request rise (bigger prompts, more context, more retries, agent loops), or just request volume?
> - **Value per request:** Are outputs accepted, edited, or discarded? Regenerations and discarded outputs are pure waste.
> - **Revenue side:** Is the heavy usage coming from customers who are expanding, or flat-fee accounts on old contracts?
>
> **Third, pull levers in order of speed and risk:**
>
> *Cost-to-serve, quick wins (weeks):* prompt caching, trimming context and system prompts, capping output length where appropriate, cutting retries, and deduplicating repeated calls. Usually meaningful savings with no quality impact.
>
> *Model routing (weeks to a quarter):* not 'switch to a cheaper model,' but route by task. Simple tasks like grammar fixes or short completions go to a smaller model; complex long-form generation stays on the frontier model. Every routing change is gated by our eval suite and an A/B test on acceptance rate and retention, because quality is the product.
>
> *Product design:* reduce wasteful usage: better first outputs so users regenerate less, smarter triggering of autocomplete, and fair-use limits for extreme outliers.
>
> *Pricing and packaging (a quarter or more, with sales and finance):* align revenue with cost. Options include usage tiers, an AI add-on, credits included in seats with paid overages, or premium tiers for heavy workflows. Apply to new customers first and at renewal for existing ones, and be careful with B2B contracts and customer trust.
>
> **Fourth, set a target and a dashboard.** For example: back to 65% in two quarters, ~70% in three, with gross margin by feature and customer segment, cost per active user, cost per accepted output, and guardrails on quality, acceptance rate, and net revenue retention. I'd want to make sure we don't fix margin by degrading the product and losing the customers who are getting the most value.
>
> The goal isn't to suppress usage; it's to make sure each unit of usage is valuable to the customer and profitable for us."

---

## 5. Coaching notes

**Reframe your instincts, don't drop them.**
- "Celebrate" becomes: *"Usage tripling validates demand. Now I need to make sure that growth is sustainable."* One sentence, then move on.
- "Switch to a cheaper model" becomes: *"Route tasks to the cheapest model that meets our quality bar, validated by evals."*
- "Raise prices" becomes: *"Align pricing with the cost driver, likely usage-aware packaging, rolled out at renewals with sales."*
- "Look at the data" becomes the **first** step, with named cuts.

**Use a repeatable structure for business-problem questions:**
1. Acknowledge the severity and frame the core issue.
2. Clarify (2 to 3 questions max, then state assumptions and continue).
3. Diagnose (specific cuts).
4. Levers, sequenced by speed and risk.
5. Targets, metrics, guardrails.
6. One-line summary of the principle.

**Show AI-specific fluency.** A Senior AI PM should mention, unprompted: token economics (input vs. output tokens, context length), caching, model routing/cascades, evals as a gate for model changes, and cost per *successful* output rather than per call.

**Mind the B2B context.** Pricing changes affect contracts, sales comp, renewals, and procurement. Mentioning grandfathering, renewal timing, and partnering with sales/finance shows seniority.

**Length.** Aim for 2 to 3 minutes. Three sentences signals either a lack of depth or a lack of engagement.

### Likely follow-ups to prepare

1. **"Leadership says growth matters more than margin right now. Does that change your answer?"** Yes: you'd still do the no-regret cost work (caching, prompt trimming), set a margin floor, and track margin trajectory, but defer pricing changes. Ask how long the investment period lasts and what margin must look like at the end.
2. **"Your top 3 customers drive 40% of AI cost. What do you do?"** Look at their contracts and value delivered; talk to them; consider a custom tier or usage commitments; optimize their specific workflows first since that's the highest ROI.
3. **"The cheaper model scores 5% lower on your evals. Ship it?"** Depends where the drop is. Check whether it's on tasks users care about; A/B test on acceptance and retention; consider routing only the tasks where the gap is negligible.
4. **"How would you prevent this from happening again?"** Cost-per-feature as a launch requirement, cost dashboards with alerts, margin targets in feature PRDs, and pricing that scales with usage.

### Assumptions made in this coaching

- The company primarily prices per seat (most common for B2B writing assistants), so revenue didn't scale with usage. The math in Section 3 depends on this and changes if revenue grew.
- The AI feature is built on third-party model APIs with per-token pricing.
- The 65%/70% targets are illustrative; the right target depends on company strategy and peer benchmarks.
