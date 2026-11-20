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

## Text-mimic guided flow (owner ask 2026-11-19) — VERIFIED

Owner asked whether we can mimic Prepaid24's WhatsApp Flow **via text** (our companion link cannot render native buttons/Flows). Answer: yes — same structure, our voice and hard gates. Injected into `whatsapp_feed.py` `REP_TAIL` (owner 2026-11-19; backup `.bak-20261119-textflow`), live feed restarted by the watchdog (pid 9025).

| Prepaid24 native step | Our text equivalent |
|---|---|
| Section greeting ("This is the OTT section") | Name the section plainly: "Let's do OTT vouchers" |
| Native list of amounts / min-max note | List only real denominations from the live product map + any stated min/max; never invent a price |
| Add to Cart form | Short **cart summary**: item, amount, order total |
| Check-out button | Say you'll send the payment link once the Field Manager provides it (authorized relay link only) |
| Payment + instant vend | Confirm only when the balance actually rises; never claim payment received or vend on R0.01 |
| Native Flow input | Accept a number, word or emoji as the choice (KFC pattern) |

**Deliberately NOT copied:** their registration wall — we never ask name/surname/email/password/cell for signup; only the delivery cell actually needed for the product, and never PIN/card/CVV/OTP/DOB. Keep each turn to 4-6 short lines so it reads like a chat, not a form. Rule 13 generic names throughout.

Verified: `format_prompt(m, rep_mode=True)` output contains the `TEXT-MIMIC FLOW` block; `ast.parse` OK; feed process restarted and supervised.
