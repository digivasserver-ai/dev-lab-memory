# WhatsApp Sales Portal Architecture — reference & build plan

**Built**: 2026-11-19 | **Source**: WhatsApp Business Platform docs + web research + lab WhatsApp CLI experience
**Purpose**: Reference architecture for building a full WhatsApp sales portal for Digivas Connect — upgrading from the current companion-device link to a proper multi-agent, catalog-integrated, payment-enabled portal.

---

## 1. Current state vs. target

### Current (lab implementation)
- **WhatsApp Business** (com.whatsapp.w4b) linked as companion device (27641725210)
- **Bridge**: `whatsapp serve` on 127.0.0.1:8787 (single connection owner)
- **Feed**: `whatsapp_feed.py` injects inbound messages into Sales Rep session
- **Sales Rep agent**: AI handles customers autonomously via in-house relay
- **Limitations**: Single connection, no interactive messages, no catalog sync, no multi-agent, no 24h window management

### Target (WhatsApp Business Platform)
- **WABA**: Official WhatsApp Business API via Meta Cloud or BSP
- **Multi-agent**: Multiple sales reps can handle concurrent chats
- **Interactive messages**: List messages (dropdowns), button messages (quick replies), WhatsApp Flows
- **Catalog sync**: Product feed synced to WhatsApp Catalog
- **Payment integration**: In-chat checkout via Ozow payment links
- **Webhook layer**: Real-time message events, delivery/read receipts, cart events
- **CRM integration**: Lead tracking, quote/invoice actions, conversion tracking

---

## 2. Core architecture components

### A. WhatsApp Business API (WABA)
- **Meta Cloud API**: Hosted by Meta, simpler setup, no BSP needed
- **BSP (Business Solution Provider)**: Third-party hosting (Infobip, Twilio, etc.)
- **Capabilities**: Multi-agent access, interactive buttons, WhatsApp Flows, approved message templates for re-engagement outside 24h window
- **Authentication**: OAuth 2.0 / access tokens
- **Webhooks**: Real-time incoming messages, delivery/read receipts, catalog events

### B. Sales Portal & Shared Inbox
- Web dashboard for sales reps
- View active threads, customer profiles, order history
- Pipeline stages (lead → qualified → quoted → paid → fulfilled)
- Handover status from bots to humans
- Quick replies, template senders, quote/invoice actions
- Conversion tracking

### C. Webhook & Automation Layer
- Listens for incoming messages, delivery/read receipts, catalog cart events
- Triggers workflows (custom backend code or n8n/automation tools)
- Message routing to appropriate agent
- Auto-responses for common queries
- Lead qualification and routing

### D. WhatsApp WABA Components (Cloud API Foundation)
| Component | Purpose | Location |
|-----------|---------|----------|
| `waba_webhook.py` | Flask + WABA webhook + conversation engine (state machine + product flows) | `/root/whatsapp-waba/waba_webhook.py` |
| `waba_cloud_api.py` | Meta Graph API client (send message, message builder, media upload) | `/root/whatsapp-waba/waba_cloud_api.py` |

### E. Catalog, CRM & Payment Integrations
- Syncs product inventory/pricing to WhatsApp Catalog
- Logs leads and quotes into CRM
- Generates payment links (Ozow) or in-chat checkout flows
- Order creation and status notifications
- Settlement reconciliation

---

## 3. Development steps

### Step 1: Set Up Meta Business & API Access
- Verify Meta Business account
- Register phone number for WABA (new number, not existing WhatsApp)
- Configure webhooks and access tokens
- Apply for WhatsApp Business verification (green tick)
- **Note**: This replaces the companion-device link with an official API connection

### Step 2: Build Backend & Webhook Handler
- Create endpoints to receive incoming WhatsApp events
- Store message logs (already have SQLite DB pattern)
- Send outbound messages/templates via Graph API
- Handle delivery/read receipts
- Manage 24-hour window (free-form messages only within 24h of customer message; templates needed after)

### Step 3: Connect Product Catalog & Checkout
- Link product feed to WhatsApp Catalog (from Kazang productMenu)
- Integrate order creation (from Kazang buy/executeProduct)
- Payment links (Ozow Instant EFT)
- Status notifications (order confirmed, payment received, voucher delivered)

### Step 4: Add Lead Qualification & Routing
- Automated menus (interactive list messages)
- AI qualification prompts (Sales Rep agent)
- WhatsApp Flows for data collection (meter number, phone, amount)
- Assign hot leads to sales reps with full chat context
- Escalation to human (owner) for disputes/refunds

### Step 5: Create Agent Portal
- Front-end console (web dashboard)
- Chat assignment and handover
- Quick replies (template senders)
- Quote/invoice actions
- Conversion tracking (lead → sale → revenue)

---

## 4. Build vs. Buy considerations

### Custom Portal (recommended for Digivas Connect)
- **Best for**: Deep ERP/inventory logic, custom quoting, proprietary workflows
- **We maintain**: webhook reliability, template management, UI
- **Advantage**: Full control over Kazang integration, Ozow payments, AI Sales Rep
- **Effort**: High (but we already have the backend: Kazang MCP, Ozow integration, product catalog)

### BSP / Workflow Hybrid (faster to launch)
- **Best for**: Quick launch with less custom code
- **Approach**: Pair a BSP (Infobip, Twilio) with lightweight custom CRM via webhooks
- **Advantage**: Faster, less maintenance
- **Disadvantage**: Less control, ongoing BSP fees

### Our recommended approach: Custom Portal
We already have:
- Kazang MCP (product catalog + vending)
- Ozow integration (payment links)
- AI Sales Rep agent (autonomous customer handling)
- Product map (1119 products, 107 categories)
- Social MCP (content distribution)
- In-house relay (inter-agent communication)

The main gap is the WABA connection (official API instead of companion device).

---

## 5. Migration path: companion device → WABA

### Phase 1 (current): Companion device link
- `whatsapp serve` on 127.0.0.1:8787
- Single connection, single agent
- Plain text messages only
- No interactive messages (list/button)
- No 24h window management
- No catalog sync

### Phase 2 (WABA migration): Official API
- Register phone number with Meta WABA
- Webhook endpoint for incoming messages
- Graph API for outbound messages
- Interactive list/button messages
- 24h window management with approved templates
- Multi-agent support

### Phase 3 (full portal): Custom dashboard
- Web-based shared inbox
- Chat assignment and handover
- CRM integration (lead tracking, quotes, invoices)
- Conversion tracking and analytics
- Full Ozow payment integration (in-chat checkout)

---

## 6. What we need for WABA migration

### Prerequisites
- [ ] Meta Business account verification
- [ ] Phone number registration for WABA (can use existing 27641725210? or new number)
- [ ] WhatsApp Business verification (green tick)
- [ ] Webhook endpoint (can use in-house relay HTTP, port 8390)
- [ ] Access token management (OAuth 2.0)
- [ ] Message templates (submit for approval, 24-48h review)

### Technical requirements (WABA phase)

| Component | Status |
|-----------|--------|
| `waba_webhook.py` (Flask + conversation engine) | ✅ Built, Syntax OK |
| `waba_cloud_api.py` (Graph API client) | ✅ Built, Syntax OK |
| WABA phone registration | 🔴 Blocked (Meta Business account needed) |
| WABA credentials | 🔴 Blocked (Meta Cloud API access needed) |
| WABA Webhook supervision | ⏳ Pending (add to SVC_TABLE) |

### Technical requirements
- [ ] Webhook handler for incoming messages (adapt `whatsapp_feed.py`)
- [ ] Outbound message sender via Graph API (replace `whatsapp serve` bridge)
- [ ] 24h window management (track customer message timestamps)
- [ ] Template message sender for re-engagement (approved templates only)
- [ ] Interactive message support (list messages, button messages)
- [ ] Catalog sync (Kazang productMenu → WhatsApp Catalog)

### What changes
| Component | Current | WABA |
|-----------|---------|------|
| Connection | Companion device link | Official API (Meta Cloud) |
| Multi-agent | Single (Sales Rep) | Multiple (admin, field, sales) |
| Interactive msgs | Plain text only | List/button/flow messages |
| 24h window | Not managed | Enforced (templates after 24h) |
| Catalog | Manual product list | Synced WhatsApp Catalog |
| Payments | Ozow link via text | In-chat checkout (future) |
| Cost | Free (companion link) | Per-message pricing |

---

## 7. Related docs

- `WHATSAPP-CLI.md` — current WhatsApp Business linked device setup
- `WHATSAPP-SALESBOT.md` — autonomous sales bot design
- `SALES-REP-FIRST-CONTACT-DIALOG.md` — first-contact dialog
- `SALES-REP-SERVICE-FLOW.md` — 4-step service flow
- `KAZANG-MCP.md` — Kazang product catalog + vending
- `OZOW-INTEGRATION.md` — Ozow payment integration
- `PREPAID24-WHATSAPP-PORTAL-REFERENCE.md` — Prepaid24 portal patterns
- `COMPETITOR-ANALYSIS.md` — competitive landscape
- `MARKETING-AND-BRAND-AWARENESS-PLAN.md` — admin marketing responsibility