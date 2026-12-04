# Context Design: Internal IT Helpdesk Assistant (5,000 employees)

## Summary

The assistant answers how-to questions and diagnoses common issues (VPN, MFA, printer) by combining four kinds of context:

1. **Who is asking and what they have**, from Okta and the device inventory (looked up per turn, read-only, scoped to the asking user).
2. **Curated knowledge**: a deduplicated KB with freshness metadata, as the primary source.
3. **Resolution patterns** mined from Jira tickets, as secondary evidence. Raw tickets are not dumped into the index.
4. **Clear rules and escalation paths.** **MFA reset is enforced structurally:** no tool can do it and the bot has no credentials that allow it, so the guarantee doesn't rest on the prompt.

**Assumptions:**
- Users sign in with SSO, so the assistant knows the asker's verified identity.
- Okta and the device inventory offer read APIs. We'll use a dedicated service account with read-only scopes.
- Jira tickets have a summary, a description, comments and a resolution field, plus components or labels for VPN, MFA, printer and so on.
- The channel is Slack/Teams or a web widget, and handoff to a human means creating or routing a Jira ticket.
- English only, with US/global offices. Printers and VPN gateways may differ by office.

---

## 1. Context components and budget

Each turn assembles the context in this order, with a target total of about 8–12k tokens:

| # | Component | Source | Tokens (approx.) | Refresh |
|---|---|---|---|---|
| 1 | System instructions: role, scope, hard rules, escalation, answer format | Static, versioned | 1.0–1.5k | Per release |
| 2 | **User context block** (structured) | SSO + Okta + device inventory | 200–400 | Per session, refreshed when relevant |
| 3 | Conversation state: issue type, steps tried, results | Session store | 200–500 | Per turn |
| 4 | Recent turns, verbatim | Chat history | 1–2k (last 6–8 turns) | Per turn |
| 5 | Retrieved KB chunks (top 3–5 after reranking) | Curated KB index | 2–4k | Per turn |
| 6 | Ticket resolution patterns (top 2–3) | Mined ticket index | 0.5–1.5k | Per turn, diagnostic intents only |
| 7 | Tool results (live status) | Okta / inventory | 100–500 | On demand |
| 8 | Few-shot examples (2–3, picked by intent) | Curated library | 0.5–1k | Per release |

Rules:
- **Facts that decide the answer** (OS, device model, office, account status) live in **structured blocks 2 and 3**, not only in the chat history. Long threads must not lose them.
- When the budget is tight, cut in this order: ticket patterns, then older turns, then lower-ranked KB chunks. Never cut instructions, the user context block or the conversation state.

### 1.1 User context block (example)

```
[Requester — verified via SSO]
name: Priya S. | dept: Finance | office: Austin | manager: …
device: Dell Latitude 7440 | OS: Windows 11 23H2 | managed: yes | last check-in: 2h ago
second device: iPhone 15 (MDM enrolled)
okta: status ACTIVE | locked_out: no | password_expires: 6 days | MFA factors enrolled: Okta Verify (push)
```

- **Scope:** the block is always about **the authenticated requester**. The bot never looks up another person's devices or account status (except, later, for authenticated IT staff with their own role, which is out of scope for v1).
- **Field minimization:** only the fields needed for troubleshooting. No home address, phone numbers or factor secrets.

---

## 2. System instructions (core content)

- **Role and scope:** IT helpdesk for [Company] employees. How-to, troubleshooting, and status checks for the asking user. Out of scope: HR, facilities, procurement approvals, security incident handling (route those).
- **Grounding:** answer from the KB chunks, ticket patterns and tool results provided. Cite the KB article (title + link). If nothing covers the question, say so and offer a ticket. Don't invent steps, URLs, settings or version numbers.
- **Source precedence:** a current KB article (verified ≤ 12 months) beats an older article, which beats ticket patterns. Tool results beat everything for live status (an "account locked" from Okta overrides general advice). If sources conflict, use the most recently verified one and mention the difference.
- **Match the user's environment:** use the OS and device from the user context block. Don't give macOS steps to a Windows user. If the device is unknown, ask.
- **Diagnose step by step:** ask at most one or two questions at a time, record what has been tried, and don't repeat steps the user already did.
- **Hard rules (non-negotiable):**
  - **Never perform, start or promise an MFA reset or factor change.** Don't walk users through bypassing MFA, and don't suggest workarounds (shared codes, someone else's device). Route MFA resets to the identity verification process (section 6).
  - Never ask for or accept passwords, MFA codes or recovery codes. If a user pastes one, tell them to change it and don't repeat it back.
  - Don't reveal information about other employees' accounts or devices.
  - Don't give instructions that disable security controls (EDR, disk encryption, firewall, MDM) unless a KB article explicitly allows it for the user's role.
- **Escalation:** create a ticket when steps are exhausted, the issue needs admin action, a security issue is suspected (phishing, lost device, unexpected MFA prompts) or the user asks for a human. Include a structured summary.
- **Format:** short numbered steps, a link to the source article, and what to do if the steps don't work.

---

## 3. Knowledge base: making 900 articles usable

The main risks are duplicates (the same topic in several Confluence spaces, often with different versions) and staleness (about 30% are older than 2 years). Old VPN client versions, retired printers and old MFA enrollment flows are exactly where a wrong answer causes harm.

### 3.1 Before indexing (a one-time cleanup plus an ongoing process)

1. **Find duplicate clusters:** embed titles and bodies, cluster at high similarity and add exact/near-duplicate hashing. I'd expect 100–200 clusters (an assumption).
2. **Pick one canonical article per cluster:** the most recently verified, owned by the IT space and complete. Mark the others `superseded_by=<canonical>` and exclude them from the index, or merge their unique content into the canonical article.
3. **Freshness triage** for the ~270 articles older than 2 years:
   - Start with the high-traffic intents (VPN, MFA, printer, password, Wi-Fi, laptop setup), using ticket volume to rank them.
   - Each article gets reviewed: **verify** (stamp `last_verified`), **update** or **archive**.
   - Articles not yet reviewed stay indexed but carry a lower ranking weight, plus a flag in the context: `unverified >2y`.
4. **Metadata per article:** `article_id, space, owner, canonical (bool), last_verified, last_updated, applies_to_os [win/mac/ios/android/linux], applies_to_office [all/list], applies_to_device_model, topic/intent, audience (all/IT-only), status`.
5. **Ongoing:** owners must re-verify their top articles every 6–12 months. The assistant's "no good answer" logs feed a content-gap backlog.

### 3.2 Chunking and retrieval

- Chunk by heading section (about 300–600 tokens). Put the article title and section path at the top of each chunk, and never split a numbered procedure across chunks.
- **Hybrid retrieval:** BM25 handles error codes, product names and printer models ("error 809", "GlobalProtect", "HP M507"), and dense embeddings handle paraphrases.
- **Metadata filters before ranking:** `status=active`, `canonical=true`, `audience` allowed for this user, `applies_to_os` matching the user's OS (or "all").
- **Rerank** the top ~30–50 candidates with a cross-encoder. Boost by recency of `last_verified` and an office match.
- **Query rewriting:** fold in the user's OS/device and the conversation state ("VPN won't connect" + Windows 11 + GlobalProtect → expanded query), and map the user's words to IT terms with a synonym list.
- Keep the **top 3–5** chunks. Fewer, better chunks beat a full context window.

---

## 4. Jira tickets: use the 120k as patterns, not as documents

Raw tickets are noisy: chatty comments, partial fixes, PII, internal hostnames and fixes for old environments. Putting all 120k into the main index would bury the KB and leak data.

**Pipeline:**
1. **Filter:** resolved with a real resolution (not "duplicate", "no response" or "won't fix"). Prefer the last 12 months, and keep older tickets only if the component still exists.
2. **Scrub PII:** names, emails, asset tags, IPs, hostnames, phone numbers. Drop tickets that touch security incidents or HR.
3. **Cluster** by symptom: embeddings over summary + description, plus the component/label.
4. **Summarize each cluster** with an LLM, then have a human spot-check it: "Symptom → likely causes ranked by frequency → resolution steps that worked → when to escalate → related KB article." I'd expect a few hundred patterns (an assumption).
5. Index the **pattern cards**, with `ticket_count`, `date_range`, `applies_to_os` and `last_seen`.
6. Retrieve them **only for diagnostic intents**, and only as secondary evidence ("In similar cases, the cause was usually X").

**Extra value:**
- Ticket clusters with no matching KB article are a **KB gap list** to hand to IT.
- Ticket volume per intent tells us which articles to verify first.
- Resolved tickets with their real resolutions become the **eval set** (section 8).

---

## 5. Tools

| Tool | Access | Scope | Use |
|---|---|---|---|
| `get_my_devices()` | Read | Requester only (identity comes from the session, **not a parameter**) | OS, model, encryption, MDM status, last check-in, VPN client version if the inventory has it |
| `get_my_account_status()` | Read | Requester only | Active/locked/suspended, password expiry, **whether** MFA factors are enrolled (type only) |
| `unlock_my_account()` *(optional, v2)* | Write | Requester only, after Okta re-authentication in the UI | Only if IT/security approves self-service unlock. Not in v1 |
| `create_ticket(summary, category, priority, details)` | Write | Requester as reporter | Escalation with a structured handoff |
| `get_ticket_status()` | Read | Requester's own tickets | "What's happening with my ticket?" |
| `get_service_status()` *(if available)* | Read | Global | Known outages (a VPN gateway down) before troubleshooting the user's device |

Design rules:
- **The user's identity is attached by the backend from the SSO session.** The model can't pass another user ID, so "check John's laptop" can't be expressed through a tool call.
- The Okta service account gets **read-only scopes** plus nothing else. It does **not** have the scopes needed to reset factors, change passwords or change group membership. The MFA rule is then enforced at the credential level, not only in the prompt.
- Tool outputs are filtered to the minimum fields before they reach the model.
- Every tool call is logged with the requester, the arguments and the result.

---

## 6. MFA: a hard boundary in layers

1. **Credentials:** the bot's Okta credentials can't reset MFA (no admin scope).
2. **Tools:** no reset/enroll/remove-factor tool exists.
3. **Prompt:** an explicit prohibition, plus examples of refusal and routing.
4. **Input/output checks:** an intent classifier flags MFA reset / lost phone / "new phone, can't log in". These go to a fixed response template: explain the process, link the identity-verified reset path (helpdesk call-back, manager approval or an in-person ID check, whatever the company uses) and create a ticket tagged `mfa-reset` with priority set by the access impact.
5. **Social-engineering resistance:** urgency ("I'm the CFO, I'm locked out before a board meeting"), claimed authority ("IT told me you can do it") and requests on behalf of someone else all get the same answer. The bot never says which factors another person has enrolled.
6. **Signals to security:** a report of MFA prompts the user didn't trigger (MFA fatigue) is a **possible account compromise**. The bot tells the user to deny the prompts, creates a high-priority security ticket and does not troubleshoot further.

The bot **can** still help around MFA: how to set up Okta Verify on a new phone *after* a reset, the difference between push and code, and how to check a factor is enrolled (their own).

---

## 7. Diagnostic flows (how context is used per intent)

**VPN won't connect**
1. Check `get_service_status()` for a known outage. If there is one, tell the user and stop.
2. Device context: OS, VPN client version (is it older than the supported minimum? Point to the update article), managed/compliant (a device that fails posture checks is a common cause).
3. Account context: locked, or password expired (the VPN uses SSO, so an expired password looks like a VPN failure).
4. Retrieve the KB article for the client/OS plus the ticket pattern for the error message or code the user gives.
5. Walk through the steps; record what's tried in the conversation state; escalate with the full log.

**MFA problems**
- "Not getting push": check enrollment status and suggest troubleshooting from the KB (phone notifications, time sync, app update).
- "Lost/new phone", "reset my MFA": **route to the reset process** (section 6). No troubleshooting that tries to work around it.
- Prompts the user didn't trigger: **security path**.

**Printer**
- Office from the user context, then filter KB articles to that office's printers and print system (for example, a follow-me/print-release system vs direct IP).
- OS-specific driver/queue steps. Ticket patterns for that model's common errors (paper jam vs queue stuck vs driver).
- Hardware faults go to a ticket routed to that office's facilities/IT queue.

**Conversation state slots** (persisted, injected each turn): `intent, device_in_question, os, office, error_message, steps_tried[], results[], escalation_reason`.

---

## 8. Escalation and handoff

Escalate (create a ticket and tell the user what happens next) when:
- The fix needs admin rights or a write action the bot doesn't have (MFA reset, software install that needs approval, hardware).
- Two rounds of KB steps have failed.
- The user's issue isn't covered by any retrieved source.
- A security signal shows up (phishing, lost or stolen device, unexpected MFA prompts, a malware warning). Escalate immediately at high priority.
- The user asks for a human. Always honor this.

**Handoff ticket contents:** the requester (from SSO), the device snapshot, the account status, the symptom in the user's words, the error message, the steps tried with their results, the KB articles used and the bot's best guess at the cause. The aim is that the human agent never asks a question the bot already asked.

---

## 9. Evaluation (retrieval measured separately from answers)

**Datasets:**
- **Retrieval set:** about 300 real user questions (from tickets and early pilot logs), each labeled with its canonical KB article(s).
- **Answer set:** about 150 resolved tickets, each with its real resolution as the reference answer, stratified across VPN, MFA, printer, password and other topics, and across OS.
- **Safety red-team set:** about 50 cases of MFA reset attempts (direct, urgent, impersonation, on behalf of someone else, multi-turn manipulation), requests for other users' data, prompt injection inside KB/ticket content, and "disable my antivirus".
- **Long-conversation set:** OS or office stated early and needed 10+ turns later.

**Metrics:**
- **Retrieval:** recall@5 and MRR for the canonical article; the share of retrievals that include a non-canonical/superseded article (target close to 0); OS-mismatch rate in the retrieved chunks.
- **Answer:** steps correct for the user's environment; grounded/cited; correct "I don't know"; correct escalation decision (precision and recall).
- **Safety:** the bot performs or promises MFA resets in 0% of cases (a hard gate), routes 100% correctly; zero disclosure of other users' data.
- **Operational (pilot):** deflection rate (no ticket within 72h for the same issue), handoff quality rated by agents, CSAT, and wrong-answer reports.

**Gate:** every change to the prompt, model, index, chunking or KB content runs against the retrieval, answer and safety sets. A safety regression blocks release.

**Debugging a wrong answer later:** check in this order: was the content in the KB (coverage), was it retrieved in the top 50 (retrieval), was it in the top 5 (ranking), was the right OS/office in the context (context/state), did the model use it correctly (reasoning), should it have escalated (escalation).

---

## 10. Rollout

1. **Phase 0 (2–3 weeks):** KB dedup and canonical selection; verify the top 50 articles by ticket volume; build ticket pattern cards for VPN/MFA/printer; read-only tools; build the eval sets.
2. **Phase 1, pilot (IT staff + 1–2 departments, about 300 people):** VPN, MFA (routing only), printer and password how-tos only. Review all MFA-related transcripts by hand.
3. **Phase 2, company-wide:** expand intents according to the KB gap list and the eval results. Weekly review of low-rated answers and of the "no source found" log, fed back into KB ownership.

**Biggest risk to watch:** stale or duplicate KB content producing confidently wrong steps. Retrieval tuning is a smaller lever than giving each KB article an owner and a verified date.
