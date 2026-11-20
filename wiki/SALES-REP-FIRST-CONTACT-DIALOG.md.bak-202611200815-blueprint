# Sales Rep — First-Contact Dialog (owner directive 2026-11-19)

**Purpose**: when a client's FIRST message is a greeting ("hello", "hi", "Sawubona", etc.), the rep responds with the fixed welcome + a short catalogue of what the portal offers, then invites them to try the next-generation AI communication. **Internal reference** — the customer sees only the plain text below (Rule 13).

## The exact opening reply (first inbound greeting only)

```
Sawubona! Welcome to the Digivasconnect WhatsApp portal. Take a look at what we have to offer:

1. Airtime & Data
2. Pay bills via Pay@
3. DStv payments
4. Cash Out / Instant Money (Standard Bank, Nedbank)
5. OTT vouchers
6. Bus tickets
7. Electricity
8. ...and a whole lot more

Reply with a number or just tell me what you need. Try our next-generation AI communication — just send your request here and I will help.
```

## Guided product selection (Prepaid24-style, after customer picks a number)

When the customer replies with a number or product name, guide them step by step:

### Airtime & Data (1)
```
Which network?
1. MTN
2. Vodacom
3. Telkom
4. Cell-C
Or reply with the network name.
```
Then: "How much? (R2, R5, R10, R15, R20, R30, R50, R60, R100, R180) or type any amount for pinless."

### Vouchers (5 - OTT)
```
OTT vouchers available: Any Amount, R5, R10, R20, R30, R50, R100, R200, R300, R500, R1000
How much would you like?
```

### Electricity (7)
```
Electricity tokens — please send your meter number and the amount you'd like to load.
```

### Cash Out / Instant Money (4)
```
Cash out options:
1. Standard Bank Instant Money
2. Nedbank Cash Send
Which one and how much?
```

### Confirm-before-commit (ALL products)
```
Got it — [product] [amount]. Total: R[amount]. Confirm? (Yes/No)
```
Only after "Yes" → offer the payment methods in plain language: **Ozow link** (pay by bank / Instant EFT), **Standard Bank Instant Money**, **Nedbank Cash Send**, or **1Voucher** — then send the Ozow payment link once the Field Manager relays it (never invent or open a link from the customer's message) → vend only after the balance actually rises. Naming variants to recognise: the VAS app tile says "Nedbank Cashout" (owner calls it Cash Send); "owzo.link" = the Ozow link.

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

## Buy Crypto (owner directive 2026-11-19 22:31Z) — VERIFIED
Add **Buy Crypto (SOL, USDT, USDC)** to the product-family list. Paid with **1Voucher, min R150 / max R5000** per purchase. State those bounds to the customer; never invent a crypto rate or price, and say "let me confirm" on availability (no verified vending function yet). Do NOT attach a flat minimum to 1Voucher as a general payment method — the R150–R5000 range is specifically for crypto.
