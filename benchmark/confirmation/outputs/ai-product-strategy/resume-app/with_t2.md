# Consumer AI resume app: honest strategy assessment

Evidence labels: **[O]** observed, **[R]** reported, **[A]** assumed. The founders have no users or data, so nearly everything below is [A]. That is the first finding: every claim here needs a test before money goes into building.

**Bottom line.** As described (upload resume and job post, get a tailored resume and cover letter), this is a prompt on a public model in a crowded market. It fails both stress tests: general chat assistants already do it for free, and several funded resume tools and the large job platforms already offer it [A, the founders should list them and check current features and prices]. It can still be a small cash business, but it is not defensible. To become defensible it needs one of three things the founders do not yet have: a distribution channel that buys on behalf of job seekers, outcome data that shows which tailoring wins interviews, or a niche where accuracy and credentials matter enough that trust beats a free tool. My recommendation is to test the channel route first (section 5).

---

**1. The user and the job.**
The user is a job seeker applying to many roles. The job: produce a credible, tailored application quickly for each posting, without lying, and get interviews. Assumed pain: tailoring takes 30 to 60 minutes per application, and active seekers send 10 to 50 applications a month [A]. The need is intense but episodic: it lasts weeks to months, then disappears when the person is hired. That shapes everything below: retention is short by design, so the business either keeps acquiring new users cheaply or sells to someone who has a continuous supply of job seekers.

**2. Why AI, and why now.**
AI is the right tool for the core task: rewriting real experience in the language of a specific role is exactly what language models do well, and a template or keyword checker cannot. The honest problem is that "now" applies to everyone. The same capability is available to every user in a free chat assistant, so AI is the reason the product works, not the reason anyone picks this one.

**3. What makes it ours (today: nothing).**
- *Workflow position:* none. The resume lives in a document and the application happens on a job board or applicant tracking system. A standalone app is a detour.
- *Data that feeds back:* none yet, and it is harder than it looks. The valuable label is "this version got an interview." That requires users to report outcomes or connect their email, outcomes arrive weeks later, and they depend mostly on things the resume does not control (fit, timing, referrals). Edits and downloads are cheap labels but only measure whether the user liked the text, not whether it worked.
- *Distribution:* none. Consumer acquisition in this category is through paid search and social, competing against well-funded incumbents for the same keywords [A].
- *Domain assets:* none yet. Possible ones: a rule set that prevents invented claims, verified credential checks for a profession, evaluation sets graded by recruiters in a niche.
- *Trust:* none yet. Could become one: "never invents anything you did not do" is a real differentiator, because generic tools will happily inflate titles and add skills, and hiring managers increasingly notice resumes that mirror the posting's wording [A, check with recruiters].
- *Not a moat:* the model, the prompt, the template designs, or ATS keyword scoring.

**4. Stress tests.**
- *Better model next year.* It does this out of the box, better than the app does today. Users would still need: their history stored and structured (light value, easy to copy), application tracking (commodity), and a guarantee of truthfulness (real, but must be proven). As described, the app fails this test.
- *Incumbent copy.* The largest job platforms and the general assistants have already shipped versions of this, or can within weeks [A, verify]. A user with a free assistant has little reason to pay. As described, the app fails this test too.

**5. The product bet: three ways to make it defensible.**
Pick one; doing all three is how small teams run out of money.
- **A. Channel first (recommended to test first).** Sell to organizations that have a continuous flow of job seekers and pay to place them: university and bootcamp career services, outplacement firms that companies pay during layoffs, workforce development boards, and military-to-civilian transition programs. The advantage becomes distribution plus workflow position: the career coach reviews and approves drafts in our tool, the organization sees placement reporting, and the seeker gets it free. This also solves the outcome-data problem, because these organizations already track placements, so "interview" and "hired" labels flow back by cohort. Advantage metric: share of a customer's seekers active in the tool each month; share of outputs with a recorded outcome.
- **B. Vertical niche.** Go deep in one profession where resumes have hard requirements and generic tools make costly mistakes: nursing (licenses, units, certifications), skilled trades, or federal jobs with their specific resume format [A, pick by interviewing recruiters in each]. The assets are the profession's rules, credential checks and a recruiter-graded evaluation set; distribution is the profession's associations and schools.
- **C. Truth-first consumer product.** Build the only tool that will not invent anything: every line in the output traces to something the user stated, unsupported additions are refused, and wording is kept the user's own rather than copied from the posting. This is a trust advantage but a weak one alone, since a large competitor can add a similar mode. Use it as a feature inside A or B, not as the whole strategy.
- *Not building in any case:* auto-apply bots that mass-submit applications (they hurt the user's reputation with employers and invite platform bans), fabricated experience or skills, a general career-coaching chatbot, or a mobile-first app before the channel is clear (app store fees take 15 to 30% of revenue).

**6. Trade-offs worth paying for.**
- *Truthfulness over persuasiveness.* An invented claim that surfaces in an interview costs the user the job and costs the product its reputation. The user approves every change; the tool shows each change against the source resume and flags anything it cannot trace to the user's input.
- *Quality over cost.* Model cost is tiny next to acquisition cost, so use a strong model for the generation and a separate check pass for unsupported claims.
- *Coach in the loop for route A.* In the channel route, a coach review step is worth its friction because it is what the paying organization is buying.

**7. How it makes money.**
- *Model cost is not the issue.* One tailored resume plus cover letter is about 8,000 input and 2,500 output tokens; with a separate fact-check pass, roughly $0.03 to $0.08 per application on a strong model [A, depends on model choice]. Typical user (15 applications a month): about $1. Heavy user (150 a month): about $10. A $24 a month subscription covers both with 60%+ margin even at the heavy end, and that improves as prices fall. Cap or rate-limit above that to block abuse.
- *The real problem is acquisition against short lifetimes.* Assume $24 a month, about 85% after payment fees and model cost, and an average paid life of 2 months because people get hired or give up [A]. Lifetime gross profit is about $40. Paid acquisition in this category plausibly costs $30 to $80 per paying customer [A]. The consumer model only works if organic channels (referral, search content, word of mouth) supply most users, and that is unproven.
- *Route A economics:* priced per seeker seat or per cohort, for example $15 to $40 per seeker per program, or an annual site license for a career center [A, test in discovery calls]. Lifetime value comes from the organization renewing every year, not from the individual seeker.

**8. How we will know.**
- *User outcome:* interview rate per application with the tool versus the user's own prior rate (self-reported at first; tracked by the partner in route A). Time to produce a tailored application under 10 minutes.
- *Business metric:* route A: 3 paying organizations, at least one renewal intent; consumer: paid conversion and lifetime gross profit above acquisition cost.
- *Eval bar:* zero invented employers, titles, dates, degrees or certifications on a test set of at least 100 resume and posting pairs; at least 80% of outputs rated "would send with light edits" by recruiters or career coaches in blind review against a free general assistant's output. If we cannot beat the free assistant in blind review, there is no product.
- *Advantage metrics:* for A, share of seekers in partner programs active monthly and share of outputs with a recorded outcome; for B, share of the niche's credential checks the tool catches that the free assistant misses.

**9. Risks and kill criteria** (decide by **31 March 2027**, about 16 weeks from now).
- *By 15 January 2027:* blind review of 100 test cases shows the app is not preferred over a free general assistant in at least 60% of cases → stop the consumer product; the output alone is not worth paying for.
- *By 28 February 2027:* fewer than 15 discovery calls with career centers, outplacement firms or transition programs, or fewer than 3 willing to run a paid or committed pilot → drop route A and test route B with one profession.
- *By 31 March 2027:* if testing consumer, a small paid acquisition test ($2,000 to $5,000) shows cost per paying customer above about $40 with no organic channel bringing in at least a third of signups → do not raise money on the consumer plan.
- *Any time:* a user reports an invented claim that reached an employer → stop generation changes until the fact-check pass catches it in the eval set.
- *Overall:* if none of A, B or C reaches its threshold by 31 March 2027, the honest conclusion is that this is a feature others already give away, and the founders' time is better spent elsewhere.
