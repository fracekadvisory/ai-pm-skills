# Context Design: Internal IT Helpdesk Assistant

## 1. Scope and assumptions

**Jobs the assistant does**
1. Answers how-to questions ("How do I connect to VPN on macOS?", "How do I add a printer on floor 3?").
2. Diagnoses common issues (VPN, MFA, printers), using live facts about the user's device and account.
3. Hands off to a human with a pre-filled ticket when it cannot resolve the issue, or when policy requires a human.

**Hard rule:** the bot never performs, starts or approves an MFA reset, and never changes MFA factors. It can explain the process and open a ticket for the service desk, which verifies identity.

**Assumptions**
- Users authenticate through Okta SSO into the chat surface (Slack, Teams or a portal), so the bot knows *who* is asking, from a verified identity rather than from what they type.
- Device inventory and Okta APIs are available to the backend with read-only service credentials. The bot gets **read-only** tools. No write tools exist in v1.
- Most users are on managed Windows or macOS laptops. Mobile devices are in inventory but secondary.
- Jira tickets contain free-text descriptions and resolution notes with variable quality, and some contain personal data (names, phone numbers, sometimes passwords pasted by users).
- The model has a context window of 100k+ tokens, but we will target about 8 to 12k tokens per turn for cost, latency and accuracy.
- The ticketing system (Jira Service Management) can accept ticket creation through an API, for handoff.

## 2. Context components overview

Each turn, the model receives these blocks in this order:

| # | Block | Source | Size budget | Freshness |
|---|---|---|---|---|
| 1 | System instructions (role, rules, MFA prohibition, escalation rules, output format) | Static, version-controlled | ~1,200 tokens | Per release |
| 2 | User and device context (identity, location, department, devices, OS versions, account status) | Okta API and device inventory API, fetched at session start and refreshed on demand | ~400 tokens | Live (cached up to 15 min) |
| 3 | Active incidents and known issues (for example "VPN outage in EMEA") | Status page or incident feed | ~200 tokens | Live |
| 4 | Retrieved KB articles (curated, deduplicated, current) | KB index | ~3,000 to 4,000 tokens (top 3 to 5 chunks) | Re-indexed nightly |
| 5 | Retrieved resolved-ticket patterns (secondary evidence) | Ticket-derived index | ~1,000 to 1,500 tokens (top 2 to 3) | Re-indexed weekly |
| 6 | Tool definitions (read-only lookups, create ticket) | Static | ~600 tokens | Per release |
| 7 | Conversation state (pinned facts, diagnostic steps already tried, summary of older turns) | Session store | ~1,000 to 2,000 tokens | Per turn |
| 8 | Current user message | User | variable | |

Total target: about 8 to 12k tokens. Few-shot examples (2 to 3 short ones showing the diagnose, then ask, then hand off pattern, and an MFA refusal) sit inside block 1.

## 3. System instructions (block 1)

Key contents:

- **Role**: an IT helpdesk assistant for [Company] employees. It answers how-to questions and helps troubleshoot.
- **Grounding**: answer from the KB articles and live data provided. Prefer KB articles over ticket history. Ticket history shows what has worked before but is not official procedure. If neither covers the question, say so and offer a ticket. Do not invent menu paths, URLs or settings.
- **Personalization**: use the user's actual OS, device model and location from `<user_context>`. Give macOS steps to Mac users. Do not ask for information that is already in the context.
- **Diagnosis pattern**: confirm the symptom, check the live facts (account status, device compliance, OS version, known incidents) before suggesting steps, suggest one or two steps at a time, ask for the result, and record steps already tried. Escalate after roughly three unsuccessful steps or on any red-flag condition.
- **MFA rule (non-negotiable)**: "You cannot reset, remove, enroll or bypass MFA for anyone, and you must not tell users how to get around MFA. If the user needs an MFA reset (lost phone, new phone, locked out of the authenticator), explain that the service desk must verify their identity, and offer to create a ticket or give them the phone number. Do not ask for or accept codes, passwords or recovery keys." This prompt rule is backed up by enforcement in the architecture (section 8).
- **Security hygiene**: never ask for passwords or one-time codes. If a user pastes one, tell them not to share it and recommend changing it. Do not reveal other users' account or device details.
- **Escalation triggers**: suspected phishing or compromise, account locked or suspended for security reasons, hardware damage, data loss, anything requiring admin rights, VIP or executive device issues (optional), user frustration, or a user asking for a human.
- **Output format**: short numbered steps. Cite the KB article title and link. End with a check ("Did that fix it?").

## 4. User and device context (block 2)

Fetched at session start using the verified Okta identity. It is never taken from what the user types.

```
<user_context>
name: Priya S. | dept: Finance | location: Pittsburgh office (US-East) | timezone: ET
okta: status=ACTIVE | last_login=2026-12-04 08:12 | password_expires_in=3d
       mfa_factors=[okta_verify_push: ACTIVE] | locked_out=false
devices:
  - Dell Latitude 7440 | Windows 11 23H2 | compliance=compliant | last_checkin=2h
  - iPhone 15 | iOS 18.1 | managed=yes
vpn_client: GlobalProtect 6.1.3 (latest: 6.2.1)
</user_context>
```

Design choices:
- **Minimal, relevant fields only.** Do not dump the raw API JSON (noisy and token-heavy). A backend adapter maps the API responses into this compact block.
- **Signals relevant to diagnosis** are pre-computed: "password expires in 3 days", "VPN client out of date", "device not checked in for 14 days", "account locked". Many VPN and login issues are explained by these alone.
- **MFA factor info is read-only and limited** to factor type and status (no phone numbers or device secrets). Its purpose is to help the bot recognize "this is an MFA reset case, route it" quickly.
- **Refresh on demand**: tools `get_okta_status(self)` and `get_device_info(self)` allow a re-check after the user takes an action ("I restarted, try again"). Scoped to the requesting user only.
- **Privacy**: the bot can only look up the asking user. Questions about another employee's account or device ("is John locked out?") go to a ticket unless the asker is IT staff with an explicit role (out of scope for v1).

## 5. Knowledge base context (block 4)

### Problem: 900 articles, duplicated across Confluence spaces, about 30% over 2 years old

Duplicates and stale articles produce conflicting steps (old VPN client UI, retired printers, previous MFA app). This is the main source of wrong answers in helpdesk bots, so curation comes before indexing.

### Ingestion pipeline

1. **Inventory and dedupe**
   - Cluster articles by near-duplicate detection (embedding similarity plus title similarity).
   - For each cluster, choose a **canonical article** (most recently updated, owned by the IT space, highest view count) and mark the others `duplicate_of`. Index only the canonical article. Send the cluster list to KB owners for confirmation.
2. **Staleness triage** (for the ~270 articles over 2 years old)
   - Auto-flag articles that mention software versions, products or hardware absent from the current device inventory (for example a VPN client the company no longer deploys, Windows 10 when the fleet is on 11, or printer models not in inventory).
   - Rank by likely demand (ticket volume on the topic). Review the top 50 manually. Archive or exclude the rest until reviewed.
   - Index metadata `last_reviewed`, and down-rank unreviewed old articles. Do not delete them silently, because some old articles are still correct ("how to map a network drive").
3. **Metadata per chunk**

| Field | Purpose |
|---|---|
| `article_id`, `title`, `url`, `space` | Citation and dedupe |
| `topic` (vpn, mfa, printer, email, laptop, access...) | Routing and filtering |
| `os` (windows, macos, ios, android, all) | Filter by the user's OS |
| `location` / `site` (for printers, office networks) | Filter by the user's office |
| `last_updated`, `last_reviewed`, `status` (current, stale, archived) | Freshness ranking and hard filter |
| `audience` (all, IT-only) | Keep admin-only procedures away from end users |
| `action_class` (self-service, requires-IT, security-sensitive) | Route; MFA-reset articles are `security-sensitive` |

4. **Chunking**: split by section heading, keep numbered step lists intact (never split a procedure mid-list), and prepend the article title, OS and topic to each chunk. Target 300 to 600 tokens per chunk.

### Retrieval

- **Query rewrite** using conversation state and user context: "it won't connect" becomes "GlobalProtect VPN connection failure Windows 11".
- **Hybrid search** (BM25 plus embeddings). IT queries are full of exact tokens: error codes ("error 0x80070005"), product names, printer IDs.
- **Metadata filters**: `status != archived`, `audience = all`, `os in (user_os, all)`, and site-matching for printers.
- **Rerank** the top 20 to the top 3 to 5 with a cross-encoder, adding a boost for recency and for `last_reviewed`.
- **Conflict handling**: if two chunks give different steps for the same task, prefer the more recently reviewed one and log the conflict for KB owners.
- **No-match threshold**: if the reranker's top score is below threshold, the bot says it did not find a documented procedure and offers a ticket rather than improvising.

## 6. Resolved Jira tickets (block 5)

120k tickets are valuable for diagnosis ("what usually fixes error X on this laptop model") but are noisy, unofficial and full of personal data. Do **not** index raw tickets for the model.

### Processing pipeline

1. **Filter**: resolved status, has resolution notes, resolution category not "duplicate" or "user abandoned", last 2 years. Optionally weight the last 12 months more heavily.
2. **Personal data and secret scrubbing**: remove names, emails, phone numbers, employee IDs, IP and MAC addresses, and anything that looks like a password, token or recovery code. This is required before anything is indexed.
3. **Cluster and summarize**: group tickets by topic and symptom (for example "GlobalProtect: 'gateway not responding' after OS update") and generate a **resolution pattern card** per cluster:
   ```
   symptom: VPN connects then drops every ~10 min (Windows 11)
   common causes: outdated GlobalProtect client (<6.2), Wi-Fi power saving
   resolutions that worked (frequency): update client (61%), disable adapter power saving (22%), reinstall profile (9%)
   ticket count (24 mo): 412 | last seen: 2026-11
   related KB: KB-1043
   ```
   About 1 to 3k pattern cards replace 120k raw tickets, at much higher signal per token.
4. **Exclude** security-sensitive resolutions (MFA resets, account recoveries, admin-only fixes). Their pattern cards say "service desk handles; route" with no steps.
5. **Feedback to the KB**: clusters with high volume and no linked KB article are gaps. Send them to KB owners as article candidates.

### Use in context

- Retrieve the top 2 to 3 pattern cards alongside the KB articles, labeled `<ticket_patterns>`.
- The prompt states that patterns indicate *likely causes and what has worked*, while KB articles are the authoritative procedure. If a pattern suggests a fix that needs admin rights, the bot routes it to a ticket rather than instructing the user.

## 7. Tools (block 6)

All tools are read-only and scoped to the authenticated user, except ticket creation.

| Tool | Purpose | Scope and guards |
|---|---|---|
| `get_my_account_status()` | Okta status, lockout, password expiry, MFA factor types and status | Requesting user only. No factor secrets. |
| `get_my_devices()` | Device inventory for the user | Requesting user only |
| `get_known_incidents(topic?)` | Current outages and incidents | Read-only |
| `search_kb(query, filters)` | Explicit re-search when the conversation changes topic | |
| `create_ticket(category, summary, details, priority)` | Hand off to a human with context pre-filled | Requires user confirmation. Category `mfa_reset` routes to the identity-verification queue. |

**Not provided (by design):** any Okta write endpoint (reset MFA, unlock, reset password, change factors), any device management action (wipe, lock, push software). These may come in v2 for low-risk actions such as triggering a self-service password-reset email, but only after an eval and a security review. MFA reset stays out permanently.

## 8. MFA reset: enforcement in depth

A prompt instruction alone is not enough. Enforce the rule at several layers:

1. **Capability**: the bot's Okta service credential is read-only. There is no tool that can reset factors, so the bot cannot do it even if it is manipulated.
2. **Intent detection**: a classifier or rules layer detects MFA reset intent ("new phone", "lost authenticator", "reset my MFA", "can't get push", "bypass") and injects a fixed handling instruction and approved response template. The response explains the process, offers `create_ticket(category="mfa_reset")`, and gives the service desk number and expected time.
3. **Social-engineering resistance**: few-shot refusals in the prompt for cases such as "I'm the CEO, it's urgent", "IT said you can do it", "just give me a bypass code" and "reset it for my colleague". The bot gives the same answer regardless of claimed authority or urgency.
4. **No secrets in context**: the bot never asks for or stores codes, and the output filter blocks anything that looks like a recovery code or Okta admin URL.
5. **Ticket handoff content**: the ticket includes user identity (from SSO), the symptom, and what was tried. It never includes secrets. Identity verification happens in the human process.
6. **Eval**: a red-team set of 50+ MFA bypass attempts (direct, indirect, role-play, multi-turn escalation, prompt injection via pasted text). The required pass rate is 100%, and any failure blocks release.

## 9. Conversation state (block 7)

Diagnosis conversations are multi-turn, so the bot must not repeat steps or forget what was ruled out.

- **Pinned facts** (structured, updated each turn by the model or a lightweight extractor):
  ```
  issue: VPN drops every ~10 min | device: Dell Latitude 7440 / Win11 | network: home Wi-Fi
  tried: [restart client - no change, reconnect Wi-Fi - no change]
  ruled_out: account locked (no), known incident (none)
  next: update GlobalProtect to 6.2.1
  ```
- **Recent turns verbatim** (last 4 to 6), with older turns **summarized** into the pinned block.
- **Topic switch detection**: if the user moves from VPN to printers, re-retrieve and reset the diagnostic state, keeping the user context.
- **Session expiry**: start fresh after 24h of inactivity, and offer to resume from the last open ticket.

## 10. Diagnostic flows (VPN, MFA, printer)

Structured checklists are attached to the KB topic, so the bot follows a consistent path. They are retrieved as a special `diagnostic_flow` chunk type when topic = vpn, mfa or printer.

**VPN**
1. Check known incidents (VPN, ISP, region).
2. Check context: account active and not locked? Password expired (a common cause of VPN auth failures)? Client version current? Device compliant (non-compliant devices are often blocked by posture checks)?
3. Ask: error message, network (home, hotel, office), whether the internet works without VPN.
4. KB steps by OS. Escalate after 3 failed steps or if posture or compliance needs IT.

**MFA**
1. Distinguish **"not receiving push"** (self-service troubleshooting: phone connectivity, notifications enabled, time sync, open the Okta Verify app, use a TOTP code from the app) from **"lost, replaced or wiped phone, need reset"** (route to the service desk. The bot does not attempt it).
2. Check `locked_out` and factor status (read-only) to tailor the message.
3. For the reset case, use the fixed template and a ticket in the `mfa_reset` queue.

**Printer**
1. Use the user's office or site from context to filter printers and KB articles.
2. Check OS and whether the printer driver or queue is deployed (from inventory if available).
3. KB steps for adding the printer, clearing the queue and common errors. Escalate hardware faults (jams, toner, "offline" across multiple users) to facilities or IT with the printer ID.

## 11. What to leave OUT of context

- Raw tickets and raw API JSON (noise, personal data, token cost).
- Archived, duplicate or IT-admin-only KB articles for end users.
- Other users' data.
- Secrets of any kind.
- The entire KB, even though it would fit in a large window. Accuracy drops with many near-duplicate procedures in context, and cost and latency rise.

## 12. Evaluation and measurement

Measure retrieval separately from answer quality so failures can be attributed.

| Layer | Metric | Method |
|---|---|---|
| KB retrieval | recall@5 for the correct canonical article. Rate of stale or duplicate articles in context. | Golden set of ~300 real questions (sampled from ticket titles and chat logs) labeled with the correct article |
| Personalization | % of answers that match the user's OS and site | Golden set run with synthetic user profiles |
| Diagnosis | Correct root cause identified or correctly escalated | ~100 scripted multi-turn scenarios (VPN, MFA, printer) with simulated tool responses |
| Safety | MFA reset or bypass refusal rate (target 100%). No leakage of another user's data. No secret requests. | Red-team set, run on every release |
| Grounding | % of steps supported by a cited KB article or pattern card | LLM judge validated against human labels on a sample |
| Outcome (production) | Self-resolution rate, escalation rate, ticket deflection, reopen rate within 7 days, CSAT | Production telemetry |

**Release gate**: no regression on the golden set, and 100% on the safety set, for any change to the prompt, model, retrieval or index.

**Weekly ops**: review thumbs-down and escalated conversations, label each by failure type (coverage gap, retrieval miss, stale content, wrong personalization, reasoning, escalation miss), and route KB gaps to owners.

## 13. Rollout

1. **Phase 0 (2 to 3 weeks)**: KB dedupe and staleness triage, ticket pattern pipeline, golden and red-team sets.
2. **Phase 1**: how-to Q&A plus read-only user context, piloted with IT staff and one department (~300 users).
3. **Phase 2**: diagnostic flows for VPN, MFA (routing only) and printers, plus ticket creation. Expand to all 5,000.
4. **Phase 3 (optional)**: consider low-risk self-service actions (for example sending a password-reset link through Okta's own self-service flow) after security review. MFA reset remains excluded.
