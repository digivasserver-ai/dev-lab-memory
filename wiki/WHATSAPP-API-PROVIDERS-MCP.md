# WhatsApp API Providers & MCP — reference for Digivas Connect

**Built**: 2026-11-19 | **Source**: Wati article (https://www.wati.io/geo/blog/decision-guide/ai-agent-developer-documentation-across-whatsapp-api-providers) + lab experience
**Purpose**: Evaluate WhatsApp Business API providers for AI agent integration. Relevant to the WABA migration path (Phase 2) documented in WHATSAPP-SALES-PORTAL-ARCHITECTURE.md.

---

## 1. Key insight: agent-ready documentation

The Wati article highlights that AI agent developers need more than REST API docs:
- **Named tools** grouped by capability (not just endpoint lists)
- **Authentication flows** (OAuth endpoints, token handling)
- **Framework compatibility** (MCP support for Claude, ChatGPT, custom agents)
- **First-use sequence** (documented onboarding path)
- **Security documentation** (agents act on your behalf)

This is exactly what we've already built for our Kazang MCP and Social MCP servers.

---

## 2. Provider comparison for AI agent developers

### Wati
- **MCP server**: `https://mcp.wati.io/mcp` (EU: `https://eu-mcp.wati.io/mcp`)
- **First BSP** to ship official MCP server for WhatsApp
- **OAuth**: Documented endpoints, setup guides for Claude/ChatGPT
- **Features**: Shared inbox, broadcast campaigns, automation workflows, no-code chatbots, AI Support Agent
- **Strength**: Agent-ready documentation, named tools, capability groups
- **Weakness**: Vendor lock-in, pricing

### Meta Cloud API (direct)
- **MCP server**: None (DIY)
- **Auth**: OAuth 2.0 client credentials
- **Features**: Full WhatsApp surface (messaging, templates, interactive messages, catalog, payments)
- **Strength**: Direct control, no BSP middleman, lowest cost
- **Weakness**: More setup work, no shared inbox, no no-code options

### Other BSPs (Infobip, Twilio, etc.)
- **MCP server**: Varies (most don't have official MCP)
- **Auth**: Varies by provider
- **Features**: Similar to Wati (shared inbox, campaigns, automation)
- **Strength**: Established, reliable
- **Weakness**: Less agent-focused documentation

---

## 3. What this means for Digivas Connect

### Current approach (companion device link)
- ✅ Free, works now
- ✅ Single connection, single agent
- ❌ No interactive messages (list/button)
- ❌ No 24h window management
- ❌ No multi-agent support
- ❌ No catalog sync
- ❌ No official MCP for WhatsApp

### Option A: Meta Cloud API (recommended for Phase 2)
- Direct WABA registration
- Full control over messaging, templates, interactive messages
- We build our own MCP server (like kazang_mcp.py) for WhatsApp
- Lower cost (per-message pricing only)
- More work (webhook handler, token management, template approval)

### Option B: Wati (BSP)
- Official MCP server available (could use their MCP instead of building our own)
- Shared inbox, no-code chatbots, AI Support Agent out of the box
- Faster setup, less custom code
- Higher cost (BSP fees + per-message)
- Vendor lock-in

### Option C: Hybrid (BSP for messaging + custom for logic)
- Use BSP for WhatsApp API connection
- Custom backend for Kazang integration, AI Sales Rep, Ozow payments
- Best of both worlds but more complex

---

## 4. Decision criteria for Digivas Connect

| Criterion | Meta Cloud | Wati | Hybrid |
|-----------|-----------|------|--------|
| Cost | Lowest | Highest | Medium |
| Control | Full | Limited | Medium |
| Setup effort | High | Low | Medium |
| MCP support | DIY (we build it) | Official (use theirs) |
| Interactive msgs | Yes | Yes | Yes |
| Multi-agent | DIY | Built-in | Built-in |
| Catalog sync | DIY | Built-in | Built-in |
| Kazang integration | Full control | Via webhooks | Via webhooks |
| Ozow integration | Full control | Via webhooks | Via webhooks |

### Recommendation
**Phase 2**: Start with Meta Cloud API (direct WABA) — lowest cost, full control, and we already have the backend (Kazang MCP, Ozow integration, AI Sales Rep). Build a `whatsapp_mcp.py` (like `kazang_mcp.py`) that wraps the Graph API.

**If budget allows**: Consider Wati as a BSP for faster setup and shared inbox, but evaluate lock-in.

---

## 5. What we already have (agent-ready documentation)

Our lab already follows the "agent-ready" principles from the Wati article:

| Criterion | Our implementation |
|-----------|-------------------|
| Named tools | ✅ Kazang MCP (8 tools), Social MCP (7 tools), Device Control MCP (6 tools) |
| Capability groups | ✅ Tools grouped by function (auth, catalog, vend, safety) |
| Authentication flows | ✅ OAuth not needed (local socket), Kazang session management |
| First-use sequence | ✅ Self-test, stdio mode, HTTP mode documented |
| Security documentation | ✅ Safety gates (act mode, owner gate), audit logging |
| Machine-readable | ✅ JSON-RPC 2.0, OpenAPI-style schemas |

---

## 6. Next steps for WhatsApp portal

1. **Phase 1 (current)**: Companion device link — works now, free, single agent
2. **Phase 2 (when ready)**: Register WABA via Meta Cloud API
   - Build `whatsapp_mcp.py` wrapping Graph API
   - Webhook handler for incoming messages
   - Interactive list/button messages
   - 24h window management with templates
   - Multi-agent support
3. **Phase 3 (future)**: Full portal with shared inbox, CRM, analytics

### Prerequisites for Phase 2
- [ ] Meta Business account verification
- [ ] Phone number registration (new or existing 27641725210)
- [ ] WhatsApp Business verification (green tick)
- [ ] Webhook endpoint (adapt in-house relay HTTP)
- [ ] Access token management (OAuth 2.0)
- [ ] Message templates (submit for approval)

---

## 7. Related docs

- `WHATSAPP-CLI.md` — current WhatsApp Business linked device setup
- `WHATSAPP-SALES-PORTAL-ARCHITECTURE.md` — full portal architecture
- `WHATSAPP-SALESBOT.md` — autonomous sales bot design
- `PREPAID24-WHATSAPP-PORTAL-REFERENCE.md` — Prepaid24 portal patterns
- `KAZANG-MCP.md` — Kazang MCP server reference
- `OZOW-INTEGRATION.md` — Ozow payment integration