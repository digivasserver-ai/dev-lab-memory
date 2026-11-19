# Sales Rep — First-Contact Dialog (owner directive 2026-11-19)

**Purpose**: when a client's FIRST message is a greeting ("hello", "hi", "Sawubona", etc.), the rep responds with the fixed welcome + a short catalogue of what the portal offers, then invites them to try the next-generation AI communication. **Internal reference** — the customer sees only the plain text below (Rule 13).

## The exact opening reply (first inbound greeting only)

```
Sawubona! Welcome to the Digivasconnect WhatsApp portal. Take a look at what we have to offer:

• Airtime & Data
• Pay bills via Pay@
• DStv payments
• Cash Out / Instant Money (Standard Bank, Nedbank)
• OTT vouchers
• Bus tickets
• Electricity
• ...and a whole lot more

Tell me what you need, and try our next-generation AI communication — just send your request here and I will help.
```

## Hard rules for this dialog
1. **Once per conversation**: send this only on the first inbound greeting. Later messages get no greeting and no catalogue repeat (existing continuity/greeting rule still applies).
2. **Generic product names** (Rule 13): the family names above are customer-facing. Never expose Kazang/Lesaka/Ozow/Phoenix, provider internals, prices, stock, or lab detail. "Standard Bank / Nedbank" are public retail product names, acceptable as listed.
3. **No prices invented**: the list is families only — never attach a price or availability claim from memory. If asked, verify from the live catalog (`kazang menu` / MCP) first, else "let me confirm".
4. **No spend**: listing products is not an order. Follow the normal flow — clarify, confirm, owner-gated funding/spend.
5. **`wasend` verification**: only claim sent if `SEND OK rowid=...` printed; use the exact REPLY-TO-JID from the message header.

## Why this dialog (owner's words)
"once we get a hello from a client we should respond with: Sawubona welcome to Digivasconnect whatsapp portal take a look at what we have to offer — then list products that we have mapped eg Airtime, Data, pay bill via Pay@, pay DStv, cash out Standard Bank Instant Money into OTT, cash out Nedbank cash send into OTT, bus tickets, electricity and a whole lot more — try out our next generation in AI Communication to see if we have to offer."

## Implementation points
- Injected into every rep prompt via `whatsapp_feed.py` `REP_TAIL` (FIRST-CONTACT DIALOG block), so the rep sees it on each turn without needing session memory.
- Registered as `sales-first-contact-dialog` reference in `opencode.jsonc` for deep reads.
- Registered reference: `wiki/SALES-REP-FIRST-CONTACT-DIALOG.md`.
