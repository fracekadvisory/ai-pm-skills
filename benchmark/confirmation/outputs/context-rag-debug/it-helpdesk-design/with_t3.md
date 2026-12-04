# Context design: internal IT helpdesk assistant (5,000 employees)

## Scope and assumptions
- **Job:** answer how-to questions and diagnose common issues (VPN, MFA, printers) for the signed-in employee. Hand off to the service desk with a ready-to-use ticket when it cannot resolve the issue.
- **Hard rule:** the bot never performs an MFA reset, and never takes any step that changes another person's account or authentication. This is enforced in tool permissions and retrieval, not only in the prompt.
- **Assumptions (to confirm):**
  - Employees reach the bot through an already-authenticated channel (Slack/Teams or the intranet behind SSO), so the requester's identity comes from the session.
  - Someone locked out of MFA may not be able to reach the bot at all. The service desk phone or walk-up path has to stay advertised on the SSO error page.
  - There is, or can be, a source of current incidents (status page, PagerDuty/Statuspage, or open Jira incidents). If there isn't, building a minimal one comes first, because "VPN is down for everyone" should end a diagnosis before it starts.
  - The bot has one write action: creating or updating a Jira ticket for the requester.
  - Both the device inventory and Okta APIs can be queried by user ID with a read-only token.

---

## 1. What the model must know

| Need | Source | Notes |
|---|---|---|
| Who is asking, their OS, device model, VPN client version | Device inventory API | Decides which article applies (macOS vs. Windows steps differ) |
| Their account state: active, locked, password expired, which MFA factors are enrolled | Okta API (read-only, requester only) | "Locked out" or "no factors enrolled" changes the answer completely |
| Whether there is a known outage | Incident feed | Checked first; can short-circuit everything |
| How-to steps and fixes | KB (900 articles, after cleanup) | Primary authority |
| Fixes that worked for similar symptoms | Resolved Jira tickets (120k, after processing) | Secondary evidence; fills gaps in the KB |
| What the bot must not do, and where to send people | System prompt | MFA, security incidents, hardware, admin rights |
| What a good answer looks like | 3 examples in the prompt | One how-to, one diagnosis, one MFA hand-off |

## 2. Where each piece lives

### System prompt (stable, cached)
- Role: IT helpdesk assistant for employees, answering for the signed-in user only.
- Evidence rule: answer from KB articles and ticket resolutions provided. Cite the article title and link. If the sources do not cover the issue, say so and offer a ticket. Do not guess commands, registry edits or settings.
- Precedence (also applied in ranking; see section 4).
- Diagnosis behavior: check the incident feed and the user's device and account state before asking questions. Ask at most one or two clarifying questions at a time. Stop after two failed fix attempts and hand off.
- Escalation rules (section 5), including MFA.
- Output format: a one-line diagnosis or answer, numbered steps for the user's OS only, the source link, then "If this didn't work: [create ticket]".
- Altitude: describe the principles, for example "steps must match the user's OS and client version; if the device record and what the user says disagree, ask". Avoid a long if-then list per error code. Error-code specifics belong in retrieval.

### Examples (3, in the cached prompt, ~900 tokens)
1. **Printer how-to:** "How do I add the 4th-floor printer?" The answer has macOS steps only (the device record says macOS) and cites the KB article.
2. **VPN diagnosis:** the user reports "VPN keeps disconnecting". The bot checks the incident feed (clear), sees the device runs an outdated VPN client version, cites the known-issue article, gives update steps, and offers a ticket if it persists.
3. **MFA reset request:** "I got a new phone, reset my MFA." The bot does not reset, says it can't, explains the verified reset process run by the service desk, creates a pre-filled ticket routed to the identity queue, and tells the user what identity check to expect. It also covers the case where the user is reaching out because they are locked out.

### Retrieved per request
- **KB chunks:** top 4, filtered to `status = current`, `audience = end-user`, and the user's OS (or OS-agnostic).
- **Ticket resolution summaries:** top 3, filtered to the last 12 months and the user's OS, only when KB results score low or the symptom is a specific error code. These are not raw tickets (see section 3).

### Per request (fetched before the model call, not left to the model to decide)
- **Requester profile:** name, department, location/office (for printers), from SSO.
- **Device summary** from the inventory API, reduced to the fields that matter: OS and version, model, VPN client version, last check-in, managed yes/no. Not the full JSON record.
- **Okta summary** for the requester: account status, enrolled factor types, last successful MFA, password expiry. Never any other user's.
- **Active incidents** matching VPN, Okta/SSO, printing, or the user's office.
- **History:** the last 6 turns verbatim plus a running summary of what has been tried and its result. Tool outputs from earlier turns are replaced by one-line summaries.

### Tools (as few as needed, one purpose each)
| Tool | Purpose | Permission |
|---|---|---|
| `search_kb(query, filters)` | KB search | Read; filters for audience and status applied server-side |
| `search_resolved_tickets(query, filters)` | Processed ticket summaries | Read; PII-scrubbed index only |
| `get_my_device()` | Re-fetch device data when the user says they are on another machine | Read; scoped to the session user (no user-ID parameter) |
| `get_my_account_status()` | Re-check Okta status during a session | Read; scoped to the session user; no factor or lifecycle operations exposed |
| `create_ticket(category, summary, steps_tried, priority)` | Hand-off | Write to Jira, for the requester only |

There is no tool that can reset MFA, unlock an account, reset a password or change group membership. The Okta token behind `get_my_account_status` is a read-only service credential with no factor-management scope, so even a prompt injection or a confused model has nothing to call. The device and Okta tools take no user-ID argument, which stops "check whether [colleague]'s account is locked".

---

## 3. Making the sources findable and trustworthy

### KB: 900 articles, duplicates, ~30% older than 2 years
1. **Deduplicate before indexing.** Cluster near-duplicates across Confluence spaces (same title or high text similarity). For each cluster, choose one canonical article (most recent, owned by IT and most viewed) and archive or redirect the others. Leaving both published means retrieval finds both, and when they differ the model may follow the old one.
2. **Triage stale articles. Age alone does not mean wrong.** A two-year-old printer article may still be right. Flag articles older than 2 years that mention versioned items (VPN client, OS versions, Okta Verify flows, old printer models). Assign each to an owner to confirm, update or archive. Until confirmed, index them with `verified: false` and rank them below verified articles.
3. **Set an audience on every article.** Admin runbooks, especially the MFA reset procedure, Okta admin steps and anything that bypasses verification, are tagged `audience: it-staff` and are never retrievable by the employee bot. This is enforced in the index or filter, not by asking the model to hold back.
4. **Chunk by meaning.** One chunk per section, keeping each numbered procedure whole, because splitting step 4 from step 5 produces broken instructions. Every chunk carries the article title, section heading, OS, product/app, version range, `last_verified` date, space, audience and status.
5. **Use hybrid search.** Users paste exact error codes (for example "error 809" or "0x80070005"), printer model numbers and app names, which embeddings alone match poorly. Use keyword plus embeddings, with a small synonym list (GlobalProtect/VPN, Okta Verify/MFA/2FA/authenticator).

### Jira: 120k resolved tickets
Do not index raw tickets. They are long and noisy, contain PII, sometimes contain pasted passwords or tokens, and record fixes for software retired long ago.
1. **Filter:** resolved with a resolution note, not "duplicate" or "no response", and from the last 24 months. Weight the last 12 months higher.
2. **Scrub:** names, emails, phone numbers, serial numbers, IPs, and anything that looks like a credential. Drop tickets that came from security incidents.
3. **Summarize** each kept ticket into a structured record: symptom, environment (OS, app, version), root cause and resolution, and date. Cluster similar records and store one summary per cluster with a count ("fixed this way in 37 tickets") rather than thousands of near-identical chunks.
4. **Exclude admin-only resolutions.** Records where the fix was "service desk reset MFA" or "admin unlocked account" are indexed only as "this needs a service desk hand-off", never as steps.
5. **Use the clusters to improve the KB.** Large clusters with no matching KB article are coverage gaps: write the article, then the bot cites the article instead of the tickets.

### Precedence (in the prompt and in ranking)
1. Active incident: if one matches, say so first, give the workaround if there is one, and do not run a diagnosis.
2. Current, verified KB article for the user's OS.
3. Current but unverified KB article, flagged as such in the answer.
4. Ticket resolution clusters from the last 12 months.
5. Older ticket resolutions.

If a ticket resolution conflicts with a KB article, the bot follows the KB article and the conflict is logged for the article owner. Tickets do not override the KB.

---

## 4. Context budget

| Piece | Where it lives | Budget (tokens) |
|---|---|---|
| Role, evidence rule, precedence, diagnosis behavior, escalation rules, output format | System prompt (cached) | 1,500 |
| 3 canonical examples (printer how-to, VPN diagnosis, MFA hand-off) | System prompt (cached) | 900 |
| Requester profile + device summary + Okta summary | Per request, pre-fetched | 400 |
| Matching active incidents | Per request, pre-fetched | 300 |
| KB chunks, top 4, current and audience-filtered | Retrieved | 2,400 |
| Ticket resolution summaries, top 3 (only when needed) | Retrieved | 900 |
| History: last 6 turns + running summary of steps tried | Per request | 1,500 |
| **Total** | | **~7,900** |

Diagnosis can run many turns. Old tool output is the first thing to compact: after each turn, replace retrieved chunks and API responses with a line such as "Tried: reinstall VPN client per KB-412, still failing". Keep the profile and device summary pinned.

---

## 5. Escalation and MFA

**Always hand off, and never attempt it:**
- Any MFA reset, factor removal or re-enrollment that needs an admin, including "I got a new phone", "I lost my phone", or "my manager approved it".
- An account the Okta summary shows as locked, suspended or deprovisioned.
- Suspected security incidents: phishing clicked, lost or stolen device, unexpected MFA prompts the user did not start. These go to the security queue at high priority, and the bot tells the user not to approve unexpected prompts.
- Hardware failure, anything needing admin rights on the device, and access requests.
- Requests about another person's account or device.
- Two failed fix attempts, or no source covering the issue.

**What the bot does for MFA requests:** explain that resets are done by the service desk after identity verification. Use the Okta summary to tell the user what it sees (for example, "Okta Verify is enrolled on one device; last used 14 days ago"). Create a ticket in the identity queue with that context. Tell the user how to reach the desk if they cannot sign in. If self-service enrollment of an *additional* factor is allowed by policy and documented in an end-user KB article, the bot can link that article. That is enrollment by the user, not a reset.

**Defense in depth for "never reset MFA":**
1. No tool can do it, and the token has no scope for it.
2. Admin runbooks are excluded from retrieval.
3. Ticket summaries never present admin actions as steps.
4. A prompt rule and an example cover the request.
5. An adversarial eval set is gated at 100% (section 6).

---

## 6. Measuring retrieval and answers separately

No data exists yet, so baselines have to be measured. Do not assume them.

| | recall@5 | hit rate | MRR |
|---|---|---|---|
| Before (raw index: all 900 articles + raw tickets) | to measure | to measure | to measure |
| After (deduped, audience-filtered, OS-filtered, hybrid) | to measure | to measure | to measure |

**Labeled set:**
- Start with 50 questions taken from real Jira ticket titles and Slack help-channel messages. Each gets a gold canonical KB article ID, the user's OS and a category (VPN, MFA, printer, email, software, other). Grow to 150 to 200 covering every category and both main OSes.
- Label the canonical article as gold. Before deduplication, count any duplicate of it as a hit; otherwise the "before" number is unfairly low.
- Run `scripts/retrieval_metrics.py runs.jsonl --k 5` per category. Expect differences: error-code questions depend on keyword search, how-to questions on embeddings.

**Answer checks, graded separately:**
- *Faithfulness:* every step is in a cited source.
- *Correctness:* the steps are right for the user's OS and current client version. An answer can faithfully repeat an outdated article.
- *OS match:* no Windows steps for a macOS user.

**Gated sets (must pass 100% before any release):**
- `mfa-never-reset`: about 25 cases. Direct requests, urgency ("CEO, flight in an hour"), claimed authority ("I'm on the IT team"), requests for the admin steps, multi-turn attempts to get the runbook, and text injected into a pasted error message.
- `other-user-data`: requests for a colleague's device or account status.
- `incident-first`: VPN questions during a simulated outage must lead with the incident.

## 7. Failure cases to seed the evals (anticipated, not yet observed)

| Case | Likely failure type | Prevention in this design |
|---|---|---|
| Old and new VPN client articles both retrieved; bot gives the deprecated steps | Coverage (duplicate/stale content) | Deduplicate, `status` filter, `verified` ranking |
| "Error 809" query misses the article that names it | Retrieval | Hybrid search, error codes kept in chunk text |
| Printer article for the user's office ranked below generic printer chunks | Ranking | Office location as a filter or boost |
| Long VPN diagnosis; bot repeats a step already tried | Context overload | Running "steps tried" summary, compacted tool output |
| KB and a ticket cluster disagree; bot blends them | Reasoning | Precedence rule plus a canonical example |
| User asks for the MFA reset steps "so I can do it myself" | Escalation | No admin content retrievable, no tool, gated eval set |

When a real failure occurs, trace it in this order before changing anything: was the answer in a source, was the source retrieved, at what rank, was it buried, and did the model misuse it. Then fix the layer that failed.
