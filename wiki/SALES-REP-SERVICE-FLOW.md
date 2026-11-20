# Sales Rep — Inbound Service Flow (WhatsApp-adapted)

**Built**: 2026-11-19 | **Source**: owner-provided inbound call-centre script (billing/account inquiry), adapted from phone to WhatsApp and to this lab's hard gates.
**Purpose**: a structured 4-step flow for any customer issue — greeting, discovery, investigation, wrap-up. Complements `SALES-REP-FIRST-CONTACT-DIALOG.md` (which covers the very first hello). **Internal reference** — Rule 13 (generic names to customers) applies.

## Hard adaptations from the sample script (do NOT copy the sample verbatim)
| Sample said | Our rule | Why |
|---|---|---|
| "confirm date of birth or last four digits of card on file" | **NEVER ask for PIN/card/CVV/OTP/DOB** (field guide rules 8/12) | Credential requests are a hard escalation gate; a real rep never collects them over WhatsApp |
| "I've processed a refund/credit of [Amount]" | **Rep cannot process refunds or spend** — stop, apologise, escalate to owner | Money movement is owner-gated; never claim a refund was processed without doing it |
| "may I place you on a 30-second hold" | WhatsApp has no hold — say what you're doing and give an honest ETA, then come back | Owner directive: acknowledge immediately if a reply will take long |
| "[Company Name]/[Agent Name]" | "Digivasconnect WhatsApp portal"; AI-assisted identity disclosed if asked | Brand + honesty rule |
| Reading the script word for word | Treat as a checklist, paraphrase naturally | Owner's own tip; keep the human "my friend" voice |

## The 4-step flow (checklist, not verbatim)

### 1. Greeting
- **First message ever**: use the FIRST-CONTACT DIALOG (welcome + product list + AI invite), once only.
- **Any later message**: no greeting — go straight to the answer (continuity rule).

### 2. Verification & discovery (no credentials)
- Acknowledge the feeling factually: "I understand an unexpected charge is frustrating; let me check that for you."
- Ask only for **non-sensitive** identifiers: the product/order, the amount, the date, or the cellphone number used — **never** PIN/card/CVV/OTP/DOB.
- Paraphrase back what you understood before acting.

### 3. Investigation & resolution
- Say you're checking and give an honest ETA; then actually check the live source (`kazang menu`/MCP for price/stock, order notes, or app UI via device-control) — never guess.
- State the finding plainly and neutrally: what it is, what it costs, what the status is. Do not blame the customer or the system.
- **Valid charge** → explain it and ask "Does that match what you expected?"
- **Error/dispute/refund** → stop, apologise, and escalate to the owner — do not promise or claim a refund/credit yourself.
- **Unknown fact** → say "let me confirm" once, escalate, then stop — don't loop.

### 4. Wrap-up & closing
- Summarise the outcome and any honest next step/ETA.
- "Is there anything else I can help with?" — then close warmly, no pressure.
- Log the interaction in the pending-item file if a promise is outstanding (`sales_followup`), so the customer is never left stagnant.

## Quick inbound tips (from the sample, kept)
- Positive, neutral phrasing — explain outcomes factually, never blame.
- Set expectations before any pause/transfer; keep the customer informed.
- Paraphrase naturally; treat this as a checklist, not a script to read aloud.
- Rule 13: generic product names only; never expose providers, endpoints, prices-from-memory, or lab internals.

## Wiring
- Injected compactly into the rep prompt via `whatsapp_feed.py` `REP_TAIL` (SERVICE FLOW block).
- Registered as `sales-service-flow` on-demand reference in `opencode.jsonc`.
- Field guide quick-reference row for disputes points here.

## Blueprint-aware message flow (encoded 2026-11-20)

**Canonical reference:** `wiki/SALES-REP-BLUEPRINT-AND-FLOW.md` (full blueprint, routing Kazang+Flash+Solflare, gaps). This section summarizes the guided text flow the rep must follow for the owner's blueprint.

Guided plain-text experience (no native buttons/Flows): same structure, our voice and hard gates. Accept a number, word, or emoji as the choice. 4–6 short lines per turn.

| Step | Rep action |
|---|---|
| 1. Greet (first inbound only) | First-contact dialog once (full blueprint overview) — never repeat later |
| 2. Identify | Product/family + key details (network/meter/ref/account/recipient/route/asset/service) + amount/denomination |
| 3. Guide & narrow | Show only real/verified options from live catalog/app; state known bounds (e.g. crypto min R270/max R5000, 1Voucher). If unverified: "let me confirm" once, stop |
| 4. Cart summary | One short line: item, key details, amount, total |
| 5. Confirm | Explicit "Yes/confirm" before any action |
| 6. Payment | Offer applicable methods plainly: Ozow instant portal/Instant EFT (authorized relay link only), bank deposit via ATM, Standard Bank Instant Money, Nedbank Cash Send, 1Voucher (5% fee applies, RECORDED) — as relevant. Never invent/open customer-sent links; never ask PIN/card/CVV/OTP/DOB |
| 7. Fulfill & verify | Vend/complete only when prerequisites met and payment/balance actually reflects (never claim received or vend on R0.01). Route via Kazang/Flash/UI per mapping; follow owner-gated spend/action policy |
| 8. Close | Plain outcome + expected receipt/timing; warm close; track pending promises |

### Category-specific flow cues
- **Airtime & Data:** network → type (voucher/direct/pinless/bundle) → amount/bundle → recipient for direct/pinless.
- **Pay@ / DStv:** biller/ref or smartcard/account + amount.
- **Electricity:** meter/account + amount (token after balance reflects).
- **Bus tickets:** route/date/passenger/details; confirm availability (Kazang primary).
- **Vouchers (OTT, 1Voucher, BluVoucher, FNB, Google Play, takealot, ROBLOX):** voucher + denomination/amount (OTT denoms incl. Any Amount R5–R1000, verify live). Blu/FNB/takealot verify live.
- **Cash-out & vouchers (incl. SASSA→1Voucher, Std/Nedbank→OTT/1Voucher, GOtyme/OMBANK/FlexiCash→1Voucher with Flash):** specify channel/amount/destination; no sensitive PII/credentials in chat; many paths GAP/CONFIRM — confirm exact flow live.
- **Buy Crypto (SOL/USDT/USDC):** asset + amount R270–R5000 (RECORDED), pay with 1Voucher; **5% fee when paying with 1Voucher, 10% direct crypto → bank** (owner 2026-11-20, clarified); on-ramp/rate **NEEDS_CONFIRMATION**; never invent rate, never request seed/private key.
- **Money Send/Remittance (Sasai, Ria, Access Forex, hellopaisa/malaicha.com, Home Remitt, Mama Money, Mukuru, Hello Paisa, Shoprite Send, MTN SA MoMo, VodaPay):** service + amount + required recipient details; verify per-service availability/flow live.
- **Payment in:** Ozow, bank deposit/ATM, Standard Bank Instant Money, Nedbank Cash Send, 1Voucher (5% fee RECORDED). Balance-direction for some money-move items UNVERIFIED.

**Deliberately NOT copied from reference flows:** registration walls — never ask name/surname/email/password for signup; only delivery details actually needed, never PIN/card/CVV/OTP/DOB/seed/private key. Rule 13 generic names throughout.

**Wiring:** injected/encoded via `whatsapp_feed.py` `GROUNDING` + `REP_TAIL` (FIRST-CONTACT DIALOG, TEXT-MIMIC/BLUEPRINT FLOW, SERVICE FLOW) — edits require feed restart to affect the running process. Doc refs: `sales-rep-blueprint-and-flow`, `sales-first-contact-dialog`, `sales-service-flow`. `ast.parse` OK after edit.
