# Consumer AI resume tailoring app: honest strategy assessment

Evidence labels: [O] observed, [R] reported, [A] assumed. The founders have no users or data, so **nothing here is [O] yet**. Every user claim is [A] until tested; market facts are from general knowledge and should be re-checked [A].

## Bottom line first

As described ("upload resume + job post, get tailored resume and cover letter"), this product has **no advantage that survives either stress test**. It is a prompt on a public model, sold into a crowded category, to customers who leave as soon as they succeed. Any general chat assistant does the core task today for free or for a subscription the user already pays for, and resume builders, job boards and professional networks already ship the same feature [A, check current offerings].

That does not mean "don't build." It means the generic version should not be the plan. A defensible version requires picking **one** of three paths below in the first 4 to 6 weeks, and testing it against a hard kill bar. My recommendation is Path A (a high-stakes niche) with Path B's workflow features as the retention layer.

---

1. **The user and the job.**
   Active job seekers sending many applications. The job: get more interviews per application without spending an hour rewriting each one. Cost today: 30 to 60 minutes per tailored application [A], and low callback rates on untailored applications [A]. Important property of this user: **the need ends when they get hired.** Paid lifetime is likely 1 to 4 months [A], which drives the whole business model (see 7).

2. **Why AI, and why now.**
   AI is genuinely the right tool: rewriting someone's real experience to match a specific role is language work that templates and keyword checkers do badly. But "now" cuts against the founders: frontier models already do this well enough that a user with a decent prompt gets a usable result in a general assistant. The product only has a reason to exist if it does something the general assistant does not:
   - **Never invents experience.** General assistants readily inflate titles, add skills the person lacks, or fabricate metrics [A, test it]. A product that builds a verified fact base from the user's real history and only rewrites from it is safer for the user, who has to defend every line in an interview.
   - **Does not parrot the job post.** Tailoring that copies the posting's distinctive phrases and headings reads as machine-written to recruiters and hiring managers [A, widely reported anecdotally]. Good tailoring maps the person's real work to the role's needs in their own plain language.
   - **Knows a format the general tool does not** (Path A), or **sits where applications are submitted** (Path B).

3. **What makes it ours.** Honest status of each advantage today:
   - *Workflow position:* none yet. Could be built (Path B).
   - *Data that feeds back:* none yet. The only data worth having is **outcomes**: did this application get a callback or an interview. Mechanism: users log outcomes (or the app infers them from a connected inbox, with permission); outcomes are tied to the version sent, its edits and the job's attributes; this tunes which rewrites and structures the product proposes for similar roles. Caveat: the signal is noisy, slow (weeks) and confounded by the candidate's own strength, so it needs thousands of tracked applications before it beats a strong base model. Metric: callback rate on product-tailored applications vs. the same users' untailored or self-written ones. Until that gap is measured, **no data moat should be claimed.**
   - *Distribution:* none. Consumer acquisition in this category is expensive and dominated by large players bidding on the same search terms [A].
   - *Domain assets:* none yet. Could be built (Path A).
   - *Trust:* none yet. "Never fabricates" is a trust position that can be earned and shown.
   - *Not a moat:* the model, the prompts, the templates, ATS keyword scoring.

4. **Stress tests.**
   - *Better model next year:* The generic product gets worse relative to free alternatives, because the quality gap it sells shrinks to zero. What users would still need from a product: a stored, verified history of their own work; format rules for specialized applications; a tracker of what they sent where and what happened; and someone (or something) accountable for not making things up. Those are what to build.
   - *Incumbent copy:* The largest job board or professional network shipping "tailor to this job" inside the apply button already beats the generic app on distribution and context (they have the profile and the posting). Users stay with a startup only if it serves a group the incumbent serves badly (Path A), or does the whole application process across all job sites (Path B), or is sold through a channel the incumbent does not own (Path C).

5. **The product bet: pick one path.**
   - **Path A: a high-stakes niche (recommended).** Choose a segment where applications are long, rule-bound and costly to get wrong, and where general tools are weak. Candidates: federal job applications (long-form resumes with specific required content and qualification questions), clinical roles (licenses, certifications, unit-specific experience), or academic job packets [A, rank these by interviews]. Build the domain rules, validators ("this resume is missing hours per week for each role") and an eval set graded by people who hire in that segment. Advantage: domain assets plus trust, with word of mouth inside a tight community.
   - **Path B: own the application workflow.** A browser extension and tracker: save a job from any site, generate the tailored version from the verified fact base, autofill the application, log the outcome. This is where the outcome data in (3) comes from. Risk: large, crowded, and incumbents can ship it.
   - **Path C: sell to the people who pay for job seekers.** Outplacement firms, university career centers, workforce and transition programs. One contract brings hundreds of users, CAC drops, and the buyer stays when individual users get hired. Slower sales, but the most durable economics.
   *Building first (for any path):* a fact-base interview that captures the person's real roles, results and numbers once; tailoring that only rewrites from verified facts and flags any line it cannot source; a side-by-side diff so the user approves every change; cover letter from the same base.
   *Not building:* job search/listings, auto-apply bots that submit without the user's review, interview coaching, career-coach marketplace, LinkedIn profile rewriting, in the first 6 months.
   *Human checkpoint:* the user approves every document before it leaves the product. No auto-submission.

6. **Trade-offs.**
   - **Truthfulness over persuasiveness.** The product will sometimes produce a less impressive document than a general assistant that embellishes. That is the point, and the marketing should say so.
   - **Quality over cost per document.** Use the strongest model available for the final rewrite; cost per application is small next to the price (see 7), while one fabricated claim that surfaces in an interview loses the user permanently.
   - **Depth in one segment over breadth.** Path A deliberately limits the market to win it.

7. **How it makes money.** Pricing unit: subscription with an included number of tailored applications.
   - Proposed: **$24/month including 60 tailored applications**; $9 per extra pack of 20. A one-time "job hunt pass" ($59 for 3 months) may fit the short need better; test both.
   - Cost per tailored application (resume + cover letter, with ~2 revision rounds, strong model): ~6K input and ~3K output tokens per pass, about $0.06 per pass, **~$0.18 per application** [A, at roughly $3/$15 per million input/output tokens].

   | | Typical user | Heavy user (capped at 60) | Heavy user (uncapped, 200/mo) |
   |---|---|---|---|
   | Applications/month | 20 | 60 | 200 |
   | Model cost | $3.60 | $10.80 | $36.00 |
   | Payment fees + infra | ~$1.50 | ~$1.50 | ~$1.50 |
   | Gross margin on $24 | ~79% | ~49% | **negative (~-56%)** |

   The cap is required: mass-appliers are exactly the users who would apply 200 times a month. As model prices fall, per-application cost drops and margin improves, but so does the free alternative, so price pressure grows too.
   **The real constraint is acquisition, not model cost.** At ~2.5 paid months [A] and ~$19 gross profit per month, lifetime gross profit is ~$47. Paid consumer acquisition must cost under ~$20 to $25 per paying user to work, which is unlikely in general paid search for resume terms [A]. That is why Path A (community word of mouth) or Path C (institutional buyers paying per seat, e.g. $8 to $15 per user per month on annual contracts [A]) is needed.

8. **How we will know.**
   - *User outcome:* interview/callback rate per application higher than the user's own baseline; time per tailored application under 10 minutes including review.
   - *Business metric:* free-to-paid conversion of at least 5% [A target]; paid acquisition cost under $25, or (Path C) 3 signed institutional pilots.
   - *Eval bar:* zero unsourced claims (every line in output traces to the fact base) on a 200-case test set; in blind side-by-side review by people who hire in the target segment, our output preferred over a well-prompted general assistant in at least 60% of pairs; under 10% of output text copied verbatim from the job post beyond role-specific terms and tool names.
   - *Advantage metric:* Path A: share of new users from referral or community (target over 40%). Path B: share of a user's applications started inside the product. Data claim: measured callback lift on tracked applications (minimum several hundred tracked outcomes before any conclusion).

9. **Risks and kill criteria** (run a 10-week test, **decide by 2027-02-15**).
   - Blind reviewers do not prefer our output over a well-prompted general assistant in at least 60% of pairs → there is no product beyond a prompt; stop or switch to Path C as a services-backed offering.
   - Fewer than 30 of 100 recruited users in the chosen niche use it for a second application within 2 weeks → wrong segment or wrong product; try the next niche once, then stop.
   - Any fabricated claim (experience, credential, metric) found in output that a user sent → halt sending features until the fact-base check catches it in evals.
   - Paid acquisition cost above $40 per paying user after $3,000 of tests, with referral share under 20% → consumer direct is not viable; move to Path C or stop.
   - No institutional buyer agrees to a paid pilot after 15 qualified conversations (Path C) → stop that path.
   - A major job board or professional network ships free tailoring inside its apply flow during the test → generic tailoring is dead; continue only if the niche shows the preference and retention bars above.
