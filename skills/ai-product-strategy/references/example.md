# Worked example: Reply Assist one-page strategy

**Bottom line.** Build Reply Assist as a $49 add-on that drafts order, return and refund replies inside the ticket. What lasts is our place in the workflow and 3,000 existing workspaces, not the model. Stop if fewer than half of drafts go out with light or no edits in the 8-week pilot.

**Scenario (fictional).** Tandem sells helpdesk software to about 3,000 small e-commerce support teams (5 to 30 agents). Larger helpdesk vendors already ship AI reply features. Evidence labels: **[O]** observed in data, **[R]** reported by customers, **[A]** assumed.

**1. The user and the job.** Support agents at small online stores spend most of their day on order status, returns and refunds. At Oakline, 45% of 3,000 monthly tickets are these types [O]; agents average 6 minutes each [O]. Leads say hiring for the holiday peak is their hardest problem [R, 14 of 20 interviews].

**2. Why AI, and why now.** These replies need the store's policy, the order's facts and the shop's tone together. Macros cover the policy but not the facts, so agents copy order details by hand [O, screen recordings]. Models can now combine retrieved policy, live order data and a house style reliably enough to draft, at a cost per draft below a cent or two. A rule engine would cover order status alone; it would not handle mixed questions, which are 30% of these tickets [O].

**3. What makes it ours.**
- *Workflow position.* The draft appears inside the ticket where the agent already works, with the store integration, permissions and audit log already in place. A standalone AI tool would have to rebuild all three.
- *Data that feeds back.* Every draft produces an outcome: sent, edited, or discarded with a reason. Edits become per-workspace examples and retrieval boosts. Metric: median edit size per workspace should fall week over week for the first 8 weeks [A, to be tested in the pilot].
- *Distribution.* 3,000 existing workspaces; Reply Assist is offered in-product to the admin [O]. No sales cycle.
- Not a moat: the model, the prompt, or "AI replies" as a feature.

**4. Stress tests.**
- *Better model next year.* A better model drafts better from the same inputs; it still needs the ticket, the order, the policy and a place to send. We benefit from it. Risk: the value of our prompt work goes to zero, so we do not invest heavily there.
- *Large helpdesk ships the same thing.* They already have. Our customers chose Tandem for price and simplicity [R]; the larger vendors' AI tiers are priced per resolution and aimed at bigger teams [A, check current pricing]. We win if Reply Assist is cheaper per seat-month and better at e-commerce actions (orders, returns, refunds). We lose if a large vendor launches a cheap small-business tier.

**5. The product bet.** Phase 1: drafts for order, return and refund tickets, for teams using the store integration. Phase 2: one-click refunds with approval. Not building: a customer-facing chatbot, email marketing, or voice.

**6. Trade-offs.** Quality over autonomy: drafts stay suggestions until reopen rates match human replies. Cost over latency on the long tail: multi-order threads go to a larger model even though they are slower.

**7. How it makes money.** $49 per workspace per month including 2,000 drafts, $0.04 per draft above that. Model cost per draft about $0.019; typical margin 42%, heavy 46%, rising as model prices fall.

**8. How we will know.** User outcome: handle time on these tickets down 30%. Business: 15% of eligible workspaces on the add-on within 6 months of launch. Quality: eval bars held, reopen rate on AI-drafted replies no higher than human. Advantage metric: falling edit size per workspace.

**9. Risks and kill criteria (decide by the end of the 10-workspace pilot, 8 weeks).**
- Fewer than 50% of drafts sent with light or no edits → stop and rethink scope
- Edit size not falling in at least 6 of 10 workspaces → drop the data-advantage claim; compete on price and integration only
- Any wrong refund or wrong-customer data incident → pause phase 2
