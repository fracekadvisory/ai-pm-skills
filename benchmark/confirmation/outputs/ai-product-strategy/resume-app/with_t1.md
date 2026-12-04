# AI Resume Tailoring App: honest strategy assessment

Evidence labels: **[O]** observed, **[R]** reported, **[A]** assumed. The founders have no users or data, so **nothing here is [O]**. Every user claim is [A] until tested.

## The verdict first

**As described ("upload your resume and a job post, get a tailored resume and cover letter"), this is a prompt on a public model, sold to episodic buyers, in a crowded category. It fails both stress tests and I would not fund or build it in that form.**

- A general-purpose chat assistant already does this task when a user uploads both documents, at no extra cost to the user [A, high confidence].
- Job boards and professional networks already offer AI resume and cover-letter help to their own users [A, verify current features], and dedicated resume tools already sell it [A].
- Job seekers stop paying when they get a job, so revenue per user is short-lived, and acquiring them in a crowded paid-search and SEO market is expensive [A].
- Model cost is not the problem. Distribution, retention and defensibility are.

It can become defensible only by choosing **one** of the routes in section 3 and building that from day one. My recommendation is route B (sell through institutions that already have job seekers and measure placement), with a narrow niche (route C) as the wedge. The rest of this page is written for that version, with the consumer app as a cheap experiment, not the business.

---

**1. The user and the job.**
- *User (consumer version):* an active job seeker applying to many roles who believes tailoring each application improves callback rates [A].
- *User (recommended version):* a job seeker inside a program that is accountable for placing them (university career centers, outplacement firms paid by employers during layoffs, workforce boards, bootcamps, transition programs for specific populations) and the **counselor** who reviews their materials [A].
- *Job:* get more interviews per application without stating anything untrue. For the institution: place more people faster with the same counselor headcount [A].
- *Cost today:* 20 to 60 minutes per tailored application by hand [A]; counselors reviewing resumes one-on-one, which limits how many seekers each can serve [A]; or seekers sending one generic resume everywhere [A].
- *Evidence to collect first:* 15 job-seeker interviews and 10 career-services or outplacement buyer interviews before writing code (section 9).

**2. Why AI, and why now.**
- Real: models can now read a job post and a career history, choose relevant experience, rewrite it to match, and draft a coherent cover letter, at a few cents per application. A template or form cannot do that.
- But "why now" applies equally to every competitor and to the general assistants themselves. AI is the right tool; it is not a reason this team wins.
- Counter-trend to take seriously: employers receive more AI-written applications, so generic tailoring may be worth less each quarter, and some employers screen for it [A]. The value shifts to **truthful, specific** content and to signals beyond the resume (referrals, counselor endorsements, verified skills).

**3. What could make it theirs.** None exists today. Options, ranked by how well they survive the stress tests:

- **A. Pure consumer app on a public model — not a moat.** Prompt quality, templates and "ATS optimization" can be copied in weeks. Survives neither test.
- **B. Institutional distribution + outcome data (recommended).**
  - *Distribution:* one signed career center or outplacement firm brings hundreds to thousands of seekers with no per-user acquisition cost [A]. Buyers pay per seat or per program, not per month of a job hunt, so churn on job-found stops being a revenue problem.
  - *Workflow position:* the counselor reviews, comments on and approves the seeker's materials inside the product; the institution sees cohort progress and placement reporting it is already required to produce [A]. That review workflow, plus integrations with the institution's case-management or career-platform systems, is costly to rebuild.
  - *Data that feeds back:* each application carries labeled outcomes: counselor edits (accepted, rewritten, rejected with reason), seeker edits, and then application outcome (no response, interview, offer), reported by the seeker or by the program's placement tracking. Counselor edits flow back as examples and checks within weeks. Application outcomes are noisy and slow, so treat them as a later signal: only claim an advantage once outcome data shows a measurable interview-rate difference between versions at a given role type. *Metric:* counselor edit size per document falling over a seeker's first five applications, and interview rate per application for program users vs the program's own prior-cohort baseline.
- **C. A niche with domain assets.** Pick a population whose resumes need translation or special formats that generic tools handle badly, for example: US federal-job resumes (long-form, specific required content), military-to-civilian role translation, licensed healthcare roles (licenses, certifications, clinical settings), or skilled trades. The asset is a tested library of translations, required fields and checks, plus an eval set scored by experts in that niche. Niches also come with ready institutional channels (transition programs, nursing schools, apprenticeship programs) that feed route B.
- **D. Trust: "never invents anything."** Every bullet in the output links to the source sentence in the seeker's history or to a fact the seeker confirmed. New claims are blocked until confirmed. Generic assistants do not do this by default and sometimes add skills or numbers the user never stated [A]. This is a differentiator and a selling point to counselors, not a moat on its own.

**4. Stress tests.**
- *Better model next year.* For the consumer app (A): users need nothing from the founders that the assistant does not already give them. **Fails.** For B + C + D: a better model writes better drafts, which the founders benefit from. Users still need the counselor review workflow, the program's placement reporting, the niche checks and evals, and the verified-facts record. **Passes, if those are built.**
- *Incumbent copy.* If a large job board, professional network or general assistant ships a polished one-click tailored resume tomorrow, consumers switch to the free or bundled option. **Fails for A.** Institutions stay if the product is embedded in their counseling workflow and reporting, priced per program, and proven on their own placement numbers; incumbents rarely build counselor tools for niche programs [A]. **Survives for B + C, but only once a few institutions depend on it.** Until then the founders have about a year of head start at most [A].

**5. The product bet.**
- *Building first:* for one niche (choose after interviews; the default is whichever niche gives the founders a warm introduction to 3 programs), a tool where:
  1. The seeker builds a verified career history once (import resume, confirm facts, add details through guided questions).
  2. For each job post, the tool drafts a tailored resume and cover letter in which every claim links to a verified fact; anything new is held for confirmation.
  3. A counselor queue shows drafts for review, with comments and approval.
  4. The program sees a cohort view: applications sent, interviews, offers.
- *Cheap consumer test in parallel:* a single landing page and paid version of the same seeker flow, to measure acquisition cost and willingness to pay, not to scale.
- *Not building:* auto-apply bots that submit hundreds of applications (they harm employer trust, generate heavy model cost, and conflict with the truthfulness position), an ATS-score gimmick, interview-practice avatars, a job board, or a general-purpose writing assistant.

**6. Trade-offs worth paying for.**
- *Truthfulness over persuasiveness.* An invented qualification can cost a seeker the offer or the job later. Accept blander drafts in exchange for zero unverified claims. The seeker reviews every document before export; the counselor reviews in the institutional version.
- *Quality over speed.* A tailored package can take 30 to 60 seconds; nobody needs it in two. Use a larger model for the first draft and cheaper models for small revisions.
- *Depth in one niche over breadth.* Accept a smaller addressable market in exchange for evals and checks that generic tools do not have.

**7. How it makes money.**
- *Cost per tailored package* [A: assumed blended model pricing of ~$3 per million input tokens and ~$15 per million output tokens; check current prices]: about 6,000 input tokens (instructions, verified history, job post) and 3,000 output tokens (resume + cover letter) ≈ $0.06 per draft; with two revisions ≈ **$0.15 per package**.
- *Consumer version, $24/month* [A]:
  - Typical user, 30 packages/month: $4.50 model + ~$1 payment fees → ~**77% margin**.
  - Heavy user, 300 packages/month uncapped: ~$45 model → **margin about −90%**. A flat price without a cap loses money on exactly the users who apply most. Fix: a cap of 100 packages per month and revisions routed to a model roughly 5 times cheaper → heavy cost ≈ $8 model + $1 fees → ~**60% margin**.
  - The real problem is not margin but lifetime value: if an average subscriber pays for 2 to 3 months [A], lifetime revenue is about $50 to $70, which has to cover acquisition cost in a market where paid acquisition is likely $30 to $80+ per subscriber [A]. Plausible to break even; unlikely to build a large business.
- *Institutional version* [A, test in buyer interviews]: **$75 per enrolled seeker per 6-month program**, minimum $10,000 per year per institution.
  - Typical seeker, 40 packages over the program: $6 model + ~$4 hosting and support ≈ $10 → ~**87% margin**.
  - Heavy seeker, 200 packages: $30 + $4 → ~**55% margin**. Apply the same 100-per-month cap.
  - The heavier costs are sales cycles (often tied to academic or budget years, 3 to 9 months [A]) and onboarding; those determine whether this works, not model cost.
- *As model prices fall:* margin rises on both versions, but so does the ability of anyone to give the feature away free, which is another reason the consumer version weakens over time while the institutional one does not.

**8. How we will know.**
- *User outcome:* interview rate per application for program seekers at least 1.5 times the same program's prior-cohort baseline [A on achievable lift; measure it], and time per tailored application under 10 minutes including review.
- *Business metric:* 3 paying institutions and 500 enrolled seekers within 9 months of the first pilot; at least 2 of 3 renew.
- *Eval bar (200-case set per niche, scored by niche experts):* zero unverified claims in exported documents; at least 80% of drafts rated "would submit with 5 minutes of edits or fewer"; all must-have requirements in the job post addressed or explicitly flagged as a gap.
- *Advantage metrics:* counselor edit size falling across a seeker's first five applications (feedback working); share of a program's applications created inside the product (workflow position); interview-rate difference between versions by role type once volume allows (outcome data, a later claim).

**9. Risks and kill criteria (today is December 4, 2026).**
- **By January 31, 2027 (discovery):** fewer than 6 of 10 institutional buyers say they would pay at or near the test price, or fewer than 3 agree to a pilot → drop route B; either pick another niche or stop.
- **By February 28, 2027 (consumer smoke test, ~$3,000 ad spend):** acquisition cost per paying subscriber above $60, or month-2 retention below 40% → do not pursue consumer as the primary business; keep it only as a lead source for institutions.
- **By June 30, 2027 (pilots, 3 programs):** pilot seekers do not show a higher interview rate than the prior-cohort baseline, or counselors do not reduce review time by at least 30% → the product does not change the outcome; stop or redesign.
- **Any time:** a fabricated claim found in an exported document → stop exports until the verification check is fixed and the eval set includes the failure.
- *Ongoing risks:* resume and job-history data is sensitive personal data (security and deletion obligations from day one); employers devaluing AI-written applications; a large platform bundling counselor tools for institutions.

**Assumptions made because the brief did not say:** the founders have no existing relationships with institutions or a niche (if they do, that decides the niche); they plan to use a public model rather than train their own; and they are funding this on limited runway, which is why the plan front-loads cheap tests before building.
