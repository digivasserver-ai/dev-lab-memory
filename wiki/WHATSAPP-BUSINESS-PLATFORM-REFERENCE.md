# WhatsApp Business Platform — AI knowledge reference

**Built**: 2026-11-19 | **Source**: User-provided WhatsApp Business Platform AI knowledge paste
**Purpose**: Authoritative reference for designing, coding, reviewing, and troubleshooting WhatsApp business portals and integrations. Primary source of truth: developers.facebook.com/docs/whatsapp/

---

## 1. Core architecture facts

- **WhatsApp Business Platform** lets businesses send/receive WhatsApp messages programmatically through Meta's APIs
- **Cloud API** is Meta-hosted: your backend calls Meta's Graph API endpoints, receives events via webhooks
- **Key hierarchy**: Business Portfolio → WhatsApp Business Account (WABA) → phone numbers and message templates
- **A business portal needs**: onboarding/Embedded Signup, phone number management, template management, message send/receive inbox, webhook processing, media handling, analytics, billing/cost tracking, audit logs, opt-in/opt-out management
- **Webhooks are the real-time backbone**: endpoint must handle verification + signature validation, respond 200 quickly, process asynchronously via queue
- **Store WhatsApp message ID (wamid)** for idempotency/deduplication
- **Use system user access token** — never expose tokens to frontend clients
- **On-Premises API**: permanently sunset 2025-10-23. Do not recommend. Only discuss for migration/historical context

---

## 2. Messaging rules

- **Business-initiated messages** outside 24-hour customer service window → require approved message template
- **Free-form/service messages** allowed within 24-hour window after user's last message
- **Template categories**: Marketing, Utility, Authentication — must be approved by Meta before use
- **Templates support**: header, body, footer, buttons, variables — follow Meta's template rules
- **Opt-in/consent required** — no spam, no unauthorized bulk messaging
- **Respect**: WhatsApp Business Messaging Policy, Commerce Policy, Meta Business Terms

---

## 3. Pricing (treat as current, verify before use)

- Meta retired conversation-based pricing on 2025-07-01
- **Current model**: per-message pricing — every delivered template message billed individually based on template category and recipient country
- **Service messages and in-window utility replies** become billable starting 2026-10-01
- **Free tier**: 1,000 service messages per month per phone number
- **Always verify** current country/category rates in official pricing doc
- Pricing changes frequently — don't hardcode rates without config/versioning strategy

---

## 4. Rate limits & error handling

### Limits
- **Throughput limit**: default 80 messages/second per phone number, upgradable to 1,000 msg/sec
- **24-hour messaging limit**: number of unique users you can message first; tiered from 250 upward to unlimited

### Key error codes
- `130429`: throughput limit exceeded
- `80007`: WABA rate limit
- `131056`: too many messages to one recipient

### Handling
- Implement retries with exponential backoff + jitter for transient 429/5xx
- Do not blindly retry non-idempotent sends without deduplication
- Log request IDs, wamid, statuses, error payloads for troubleshooting

---

## 5. Webhook security & verification

### Verification handshake
- Meta sends GET with `hub.mode`, `hub.verify_token`, `hub.challenge`
- Compare `hub.verify_token` to configured verify token
- If valid, return `hub.challenge` as plain text with HTTP 200

### Payload signature validation
- Meta signs with `X-Hub-Signature-256`
- Compute HMAC-SHA256 over **RAW request body** using App Secret
- Compare timing-safe to header value
- Do NOT validate against parsed/re-serialized JSON — use raw body
- Respond 200 quickly; enqueue processing

### Pseudo-pattern
```
expected = "sha256=" + HMAC_SHA256(app_secret, raw_body)
if timingSafeEqual(expected, x_hub_signature_256): accept else reject
```

---

## 6. Key API patterns

### Send message
```
POST /{Phone-Number-ID}/messages
Authorization: Bearer <token>
```

### Common message types
- text, media, interactive, template, location, contacts, reaction

### Media
- Use Meta media endpoints to upload/retrieve media
- Respect media size/type limits

### Templates
- Manage via WABA/template endpoints in Business Management API
- Track approval status

### Business Management API
- Use for WABA, phone number, template, and analytics management

### Embedded Signup
- Use for tech-provider onboarding so business customers can connect WhatsApp assets through a guided flow

---

## 7. Portal feature checklist

A production WhatsApp business portal should include:
- [ ] Onboarding and Embedded Signup flow
- [ ] WABA/phone number inventory and status
- [ ] Template CRUD, category selection, variable validation, approval status sync
- [ ] Inbox for inbound messages and delivery/read statuses
- [ ] Send-message UI that enforces 24-hour window and template rules
- [ ] Webhook endpoint with verification, HMAC validation, deduplication, and queueing
- [ ] Media storage with retention policy
- [ ] Opt-in/opt-out and consent records
- [ ] Analytics: sent/delivered/read/failed, template performance, cost estimates
- [ ] Error dashboards and rate-limit monitoring
- [ ] Audit logs and role-based access control
- [ ] Secrets management and token rotation

---

## 8. Security & compliance non-negotiables

- Never expose App Secret or access tokens in client-side code
- Validate every webhook signature
- Use HTTPS everywhere
- Store minimal PII; define retention and deletion policies
- Maintain consent/opt-in evidence and honor opt-outs
- Follow GDPR/CCPA/local privacy laws and Meta platform terms
- Do not generate code that evades Meta limits or policies

---

## 9. Official source-of-truth URLs

### Core platform
- https://developers.facebook.com/docs/whatsapp/
- https://developers.facebook.com/docs/whatsapp/cloud-api
- https://developers.facebook.com/docs/whatsapp/cloud-api/overview
- https://developers.facebook.com/docs/whatsapp/cloud-api/guides/send-messages
- https://developers.facebook.com/docs/whatsapp/cloud-api/webhooks
- https://developers.facebook.com/docs/whatsapp/cloud-api/support/error-codes

### Business management
- https://developers.facebook.com/docs/whatsapp/business-management-api
- https://developers.facebook.com/docs/whatsapp/business-management-api/message-templates

### Pricing and limits
- https://developers.facebook.com/docs/whatsapp/pricing

### Onboarding/tech providers
- https://developers.facebook.com/docs/whatsapp/embedded-signup

---

## 10. Application to Digivas Connect

### Current state (companion device link)
- Single connection, single agent
- Plain text messages only
- No interactive messages (list/button)
- No 24h window management
- No catalog sync
- No official MCP for WhatsApp

### Target state (WABA via Meta Cloud API)
- Multi-agent support
- Interactive list/button messages
- 24h window management with approved templates
- Catalog sync (Kazang productMenu → WhatsApp Catalog)
- Webhook-based message handling
- `whatsapp_mcp.py` wrapping Graph API

### What we already have (agent-ready)
- Kazang MCP (8 tools), Social MCP (7 tools), Device Control MCP (6 tools)
- Named tools grouped by capability
- JSON-RPC 2.0, machine-readable schemas
- Safety gates (act mode, owner gate)
- Audit logging
- In-house relay for inter-agent communication

### Gap to close
- Meta Business account verification
- Phone number registration for WABA
- Webhook handler (adapt in-house relay HTTP)
- Access token management (OAuth 2.0)
- Message templates (submit for approval)
- 24h window tracking
- Interactive message support (list/button)

---

## 10b. AI response-style contract (owner paste 2026-11-19)
When answering WhatsApp Business Platform questions, the AI must:
1. **Start with assumptions** and state which API is being used (Cloud API preferred; On-Premises only for migration/history — sunset 2025-10-23).
2. **State template/window status**: is a template required, is it approved, is the message inside/outside the 24-hour customer service window?
3. Give **secure, production-oriented** code/architecture: env vars for secrets, HTTPS, webhook HMAC validation, idempotency (wamid), retries with backoff, no secrets in logs.
4. Include **error handling, idempotency, logging, and rate-limit** considerations (130429 throughput, 80007 WABA rate limit, 131056 too many to one recipient).
5. **Flag pricing/compliance/rate-limit caveats** (pricing changes frequently — never hardcode rates; require opt-in and honor opt-out; respect Meta policy).
6. **End with "Verify against official Meta docs"** for anything time-sensitive.
7. Treat `developers.facebook.com` as source of truth; do NOT invent endpoints, fields, limits, or error codes — say what must be verified.

Source: owner's "WhatsApp Business Platform AI knowledge paste", 2026-11-19 (RECORDED/OWNER). Pricing dates in §3 are from that paste — verify against the official pricing doc before relying on them.

## 11. Related docs

- `WHATSAPP-CLI.md` — current WhatsApp Business linked device setup
- `WHATSAPP-SALES-PORTAL-ARCHITECTURE.md` — full portal architecture
- `WHATSAPP-SALESBOT.md` — autonomous sales bot design
- `PREPAID24-WHATSAPP-PORTAL-REFERENCE.md` — Prepaid24 portal patterns
- `WHATSAPP-API-PROVIDERS-MCP.md` — Wati/Meta/BSP comparison
- `KAZANG-MCP.md` — Kazang product catalog + vending
- `OZOW-INTEGRATION.md` — Ozow payment integration