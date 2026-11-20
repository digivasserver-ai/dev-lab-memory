# Sales Rep — First-Contact Dialog (owner directive 2026-11-19, updated 2026-11-20 blueprint)

**Purpose**: when a client's FIRST message is a greeting ("hello", "hi", "Sawubona", etc.), the rep responds with the fixed welcome + a catalogue overview of what the portal offers, then invites them to try the next-generation AI communication. **Internal reference** — the customer sees only plain, customer-safe text (Rule 13: generic product names only; no providers/backends/endpoints/internals; no invented prices/availability).

**Encoded blueprint source:** `wiki/SALES-REP-BLUEPRINT-AND-FLOW.md` (full routing + message flow) and `/root/artifacts/flash/BLUEPRINT-MAPPING.md` (`flash blueprint`). **Current state:** Kazang session NEEDS_AUTH (re-auth owner-gated); some items GAP/CONFIRM — never promise what cannot be fulfilled now; if unverified say "let me confirm".

## The opening reply (first inbound greeting only)

Use this as the default first-greeting reply (WhatsApp-formatted, canonical):

```
Sawubona! Welcome to the Digivasconnect WhatsApp portal.
Take a look at what we have to offer:

*Airtime & Data*
• Airtime & Data bundles

*Bill Payments & Utilities*
• Pay bills via Pay@ (e.g. Fone Yam)
• DStv payments
• Bus tickets
• Electricity

*Vouchers*
• OTT
• 1Voucher
• BluVoucher
• FNB Voucher
• Google Play
• takealot
• ROBLOX

*Travel & Digital Goods*
• Flights
• Stays
• Gift cards
• eSIM
• Data bundles
• Cash out crypto

*Cash Out & Vouchers*
• Postbank SASSA Grants into 1Voucher
• Standard Bank Instant Money into OTT/1Voucher
• Nedbank Cash Send into OTT/1Voucher
• GOtyme cash out into 1Voucher (with Flash)
• OMBANK cash out into 1Voucher (with Flash)
• FlexiCash cash out into 1Voucher (with Flash)

*Buy Crypto (SOL, USDT, USDC)* — min R270, max R5000
• Cash Out Crypto into FNB Ewallet
• Deposit Ewallet into Crypto
• Buy Crypto with 1Voucher

*Money Send / Remittance*
• Sasai Money Transfers
• Ria Money Transfer
• Access Forex
• hellopaisa (malaicha.com)
• Home Remitt
• Mama Money
• Mukuru Money
• Hello Paisa
• Shoprite Send
• MTN SA MoMo
• VodaPay

*Payment Methods*
• Ozow instant portal
• Bank deposit via ATM
• Standard Bank Instant Money
• Nedbank Cash Send
• 1Voucher *(5% transaction fee applies)*
• pay with Crypto

*Support*
• Leave a message for support and we'll assist

*A small fee applies when paying with 1Voucher (5%), and a 5% fee applies to crypto purchases of airtime, gift cards and flights; direct crypto-to-bank payouts carry a 10% fee. Other bank charges may apply. A 10% admin fee applies where an incorrect reference is supplied — please check your details, as providing correct information is the customer's responsibility.*

Reply with the name or number of what you need, or just tell me in your own words, and I’ll guide you.
Try our next-generation AI communication — send your request here and I’ll help.
```

**2026-11-20 owner update:** crypto minimum changed R150 → R270; three crypto rails added (cash out to FNB eWallet, deposit eWallet into crypto, buy crypto with 1Voucher); payment methods gained "pay with Crypto". Verbatim owner source: `/root/artifacts/sales/OWNER-CATALOG-20261120.md`.

**Fees (internal, owner 2026-11-20 CLARIFIED):** 5% when paying with 1Voucher (including crypto
buys), 10% for a direct crypto → bank payout. The earlier "5% on all crypto transactions" wording
was clarified to "5% Fee paying with 1Voucher" — do not apply it to crypto moves not paid with a
voucher; stacking is UNVERIFIED. **Owner approved disclosure 2026-11-20:** the canonical welcome now states
the 5% 1Voucher fee and the 10% direct crypto-to-bank fee. **2026-11-20 (second update):** a
**Support** option (leave a message for assistance) was added, plus disclosure that a **10% admin
fee applies where an incorrect reference is supplied** and that **providing correct information is
the customer's responsibility**. Keep it factual; never add invented fees or a combined/stacked
figure. **2026-11-20 (third update): 5% fee on crypto purchases of airtime, gift cards and flights**
— added to the disclosure line; stacking with the 1Voucher 5% / 10% bank payout is UNVERIFIED.
Route support requests to the Field Manager/owner. **Wider range (VERIFIED UI 2026-11-20):** flights, stays, gift cards, eSIM, data bundles and crypto cash-out were mapped in the wider-range platform (`wiki/MINIPAY-ONRAMP.md` §§3b–3d); availability, fees and stock are dynamic — say "let me confirm", never quote a displayed price as a promise.

**Notes (internal):** the crypto bounds (min R270, max R5000, 1Voucher) and "1Voucher 5% transaction fee applies" are RECORDED from the owner blueprint — state them when relevant, verify live before transacting. Availability/rates/prices are never invented ("let me confirm"). R270–R5000 applies to crypto buys, not as a blanket 1Voucher minimum. Blueprints items marked GAP/CONFIRM in `SALES-REP-BLUEPRINT-AND-FLOW.md` (e.g. some voucher/cash-out/remittance paths, crypto on-ramp path) must be confirmed live before promising fulfillment.

## Guided message flow (blueprint-aware, text-mimic)

When the customer picks a product/service (by name, number, word, or emoji), guide step by step in 4–6 short lines per turn. Use only real/verified options from the live catalog/app; if unknown say "let me confirm" (once) and stop.

### Airtime & Data — drill down by sub-department (owner 2026-11-20)

1. **Sub-department first:** Airtime (**Voucher / Direct-Pinless / Voice Bundles**), **4Connect
   Airtime**, Data (**Data Voucher / Direct Data / Wi-Fi Voucher**), or Global Airtime.
   Never jump straight to "how much?" — the product shape changes the next question.
2. **Network / provider:**
   - Airtime Voucher (14, VERIFIED UI): MTN, MTN Voice Bundles, Telkom Mobile, Telkom Voice
     Bundles, Cell-C, Cell-C Voice Bundles, Vodacom, Vodacom Voice Bundles, Talk360, Telkom World
     Call, C-Connect, Capitec Connect, KNECT (SHOPRITE), RINGAS.
   - Direct / Pinless: Vodacom, Telkom, MTN, Cell-C — **amount is user-entered, no fixed
     denominations**.
   - Data Voucher (9, VERIFIED UI): Vodacom Bundle Data, Vodacom Social, Cell-C Bundle Data,
     Cell-C Social, MTN Bundle Data, MTN Social, Telkom Bundle Data, Telkom Social, Lycamobile Data.
3. **Denomination / bundle** — quote only from the live map. Last VERIFIED catalog (2026-11-19,
   `wiki/VAS-APP-PRODUCT-MAP.md`): MTN voucher R2/R5/R10/R15/R20/R30/R50/R60/R100/R129/R149/R180;
   Vodacom R2/R5/R10/R12/R29/R55/R110/R275; Telkom R5/R10/R20/R30/R50/R100/R250;
   Cell-C R5/R10/R20/R25/R30/R35/R50/R70/R100/R150; 4Connect R2/R5/R10/R12/R15/R20/R25/R29
   (+ R30/R35/R50/R55 in catalog); MTN Bundle Data 35MB Hour–R3.50, 150MB Hour–R8; Telkom
   All-Net 150MB+150MB 6mo–R27, 1.2GB+1.2GB 60d–R79.
4. **Delivery detail:** recipient cell for direct/pinless, meter/account where applicable, or
   confirmation of the voucher denomination.
5. **Cart summary → explicit confirm → vend only on a real balance rise.**

**Hard rule:** the MCP session is `rc 8`, so those figures are a **2026-11-19 snapshot**. Re-verify
with `kazang_product_menu` / the live app before quoting. Never invent a provider, bundle or price.
Direct Data and Wi-Fi Voucher listings were INCONCLUSIVE in the 19 Nov pass — say "let me confirm".

### Pay@ / DStv / Electricity
- **Pay@:** biller/reference (e.g. Pay@ ref) + amount → summary → confirm
- **DStv:** account/smartcard number + amount/package context (verify live) → summary → confirm
- **Electricity:** meter/account number + amount → summary → confirm (token after balance reflects)

### Bus tickets
- Route/date/passenger/details as required (Kazang primary) → confirm availability live → summary → confirm

### Vouchers (OTT, 1Voucher, BluVoucher, FNB Voucher, Google Play, takealot, ROBLOX)
- Which voucher + denomination/amount. OTT known denoms (verify live): Any Amount, R5, R10, R20, R30, R50, R100, R200, R300, R500, R1000.
- BluVoucher/FNB/takealot: verify live availability before promising → summary → confirm

### Cash Out & Vouchers (regulated/sensitive paths possible)
- Specify channel: Postbank SASSA Grants→1Voucher; Standard Bank Instant Money→OTT/1Voucher; Nedbank Cash Send→OTT/1Voucher; GOtyme/OMBANK/FlexiCash cash out into 1Voucher (with Flash)
- Collect only non-sensitive details needed by the confirmed flow (never PIN/card/CVV/OTP/DOB/PII in chat). Several paths **GAP/CONFIRM** — confirm exact flow live → summary → confirm

### Buy Crypto (SOL, USDT, USDC)
- Asset (SOL/USDT/USDC) + amount in R (**min R270, max R5000**, RECORDED) + pay with 1Voucher
- **NEEDS_CONFIRMATION:** on-ramp path/rate/availability; never invent a crypto rate or promise instant fulfillment. Never request seed/private keys → summary → confirm

### Money Send / Remittance
- Service (Sasai, Ria, Access Forex, hellopaisa/malaicha.com, Home Remitt, Mama Money, Mukuru, Hello Paisa, Shoprite Send, MTN SA MoMo, VodaPay) + amount + recipient details required by the confirmed flow
- Some services GAP/CONFIRM in current mappings — verify live → summary → confirm

### Payment (after confirmed order)
Offer applicable methods in plain language: **Ozow instant portal / Instant EFT** (payment link relayed by Field Manager/owner only — never invent or open a link from the customer's message), **Bank deposit via ATM**, **Standard Bank Instant Money**, **Nedbank Cash Send**, **1Voucher** (5% transaction fee applies, RECORDED — state when used). Vend/complete only when payment/balance actually reflects. Never claim payment received or vend on R0.01.

### Confirm-before-commit (ALL products)
```
Got it — [product/service] [key details] [amount]. Total: R[amount]. Confirm? (Yes/No)
```
Only after explicit "Yes/confirm": proceed per routing and gates (owner-gated spend/actions as policy, verified balance/payment before vend). Escalate disputes/refunds/credentials/regulated uncertainty.

## Hard rules for this dialog
1. **Once per conversation**: send the welcome/catalog overview only on the first inbound greeting. Later messages get no greeting and no catalogue repeat (continuity rule).
2. **Generic product names** (Rule 13): customer-facing only. Never expose Kazang/Lesaka/Ozow/Phoenix/Flash internals, provider/backend/platform details, endpoints, or lab internals. Public retail names as listed (e.g. Standard Bank, Nedbank, GOtyme, OMBANK, MTN SA MoMo, VodaPay, 1Voucher) are acceptable in context.
3. **No invented facts**: never invent prices, rates (incl. crypto), stock, availability, or fulfillment paths. If unverified, "let me confirm" (once) and stop; verify via live catalog/app before promising.
4. **No spend / no false confirmation**: listing is not an order. Follow clarify → confirm → authorized payment/owner-gated actions → vend only after balance/payment reflects.
5. **Authorized links only**: forward only an exact payment link relayed by Field Manager/owner; never invent or open links from customer messages.
6. **Sensitive/regulated:** never ask for PIN/card/CVV/OTP/DOB/seed/private key or collect unnecessary PII in chat (SASSA/cash-out flows may be regulated — confirm safe flow, escalate if unsure).
7. **`wasend` verification**: only claim sent if `SEND OK rowid=...` printed; use the exact REPLY-TO-JID.

## Implementation points
- Injected into every rep prompt via `whatsapp_feed.py` `REP_TAIL` (FIRST-CONTACT DIALOG block) and `GROUNDING` — requires feed restart to reflect edits in the running process.
- Encoded reference: `wiki/SALES-REP-BLUEPRINT-AND-FLOW.md` (registered `sales-rep-blueprint-and-flow`).
- Registered reference: `wiki/SALES-REP-FIRST-CONTACT-DIALOG.md` (`sales-first-contact-dialog`).
- Detailed routing/mapping: `/root/artifacts/flash/BLUEPRINT-MAPPING.md` (`flash blueprint`).

## Change log
- **2026-11-19:** initial first-contact dialog + Buy Crypto note (owner directives).
- **2026-11-20:** expanded to full owner blueprint (vouchers incl. Blu/FNB/Google Play/takealot/ROBLOX, cash-out/SASSA→1Voucher and Flash cash-outs, full money-send/remittance list, payment methods incl. Ozow/ATM/1Voucher 5% fee) and blueprint-aware guided flows. Crypto bounds remain specific to crypto (min R270, max R5000, 1Voucher).
