# WHATSAPP-BOT-BENCHMARKS — how real WhatsApp portals work (RECORDED 2026-10-30)

**Status: RECORDED 2026-10-30.** Sources: direct webfetch of the SARS channel
page and a KFC SA case study + two DuckDuckGo HTML result sweeps (South African
two-pot portals). `websearch` tooling itself was 402-quota-blocked that day, so
DDG-HTML was the transport; NMG's WhatsApp-withdrawal PDF could not be parsed
(unsupported content-type) — only its search excerpt is quoted. Every claim
below is tagged per its source. Purpose: harvest patterns for the salesbot
(`wiki/WHATSAPP-SALESBOT.md`) from portals that already run at SA scale.

## 1. SARS WhatsApp channel — official, verified by fetch

Source: [sars.gov.za/latest-news/check-your-two-pot-application-status](https://www.sars.gov.za/latest-news/check-your-two-pot-application-status/)
(2024-11-21 notice). Channel `wa.me/27800117277`, mirrored by USSD `*134*7277#`.

- **Flow (3 steps, official wording):** send `Hi` → tap the menu option and
  select the service (`Two-Pot Progress`) → send SA ID number + tax reference
  → status returned `In Progress / Declined / Finalised`, **also sent by SMS**.
- **Patterns worth stealing:**
  1. Menu-first bot, but entry is a bare `Hi` — zero learning curve.
  2. Identification is *progressive data collection in-chat* (ID + tax number),
     not a login. Nothing is authenticated beyond what the customer supplies.
  3. **Parity with a second channel** (USSD) — high-value services never
     single-channel.
  4. **Redundant confirmation** of the outcome via SMS — the chat is the
     interaction, the SMS is the receipt.
  5. Status queries are a first-class menu item, not an afterthought.

## 2. KFC SA "Chat Commerce" — WhatsApp ordering at national scale

Sources: [ReachMax case study](https://www.reachmax.app/case-studies/kfc-south-africa-whatsapp-ordering/)
(+ KFC global press release 2021-08-11 via DDG). First SA QSR on WhatsApp.

- **100 % automated** guided-prompt ordering with **NLP**: customers could
  reply to each question with a **number, a word, or an emoji**.
- At launch: **click-and-collect only**; delivery and in-chat payment were
  explicitly "future plans" — discipline to ship a narrow first release.
- Stated rationale: **access & data cost** — ordering must not leave the chat
  or burn data; a WhatsApp link-out is treated as channel failure.
- Verified quote from the case study ("why it worked"): "*The questions were
  structured… customers could reply naturally… the first release had a clear
  boundary.*" (their reconstruction of KFC's own release; order volumes were
  not published).

## 3. Two-pot withdrawal portals (Sanlam / Momentum / NMG) — money stays off-chat

Sources: Sanlam knowledge-base + Momentum "steps to withdraw" poster +
twopotpayout.co.za step-by-step pages (DDG sweeps; NMG PDF excerpt only).

- The funds use WhatsApp massively for **education + initiation + status**,
  but the actual withdrawal request happens in the fund's **portal/app**:
  digital form → upload ID + bank statement → OTP-submit → SARS tax directive
  → payout 2–60 working days (per fund: Sanlam min R2 000, once per tax year,
  ~2–5 working days after directive).
- NMG advertises a WhatsApp service "created especially for you — not just a
  safe place to make withdrawals but a resource-rich platform" — i.e. WhatsApp
  as guided entry point, portal as the ledger of record.
- **Adjacent verified scale markers** (same provider index, secondary source):
  **Standard Bank** received ~3 000 insurance claims via WhatsApp in the
  feature's first month; **Absa ChatWallet** does money-in/purchase
  inside WhatsApp.

## 4. Cross-cutting patterns → what our salesbot inherits

| # | pattern | proven by | applied to salesbot |
|---|---|---|---|
| 1 | Bare `Hi` opens a text menu; numbers/words/emoji all accepted | SARS, KFC | v1 menus as plain text (we cannot use official interactive widgets on a companion link) |
| 2 | Confirm-before-commit | SARS OTPs, bank flows | customer-typed `confirm` gates order commits (already designed) |
| 3 | Ship ONE fulfilment mode first | KFC click-and-collect | launch: one delivery/collection area, payment OFF-chat (EFT/POD), in-chat pay is a later build |
| 4 | Money movement stays out of chat at every bank/fund | Sanlam/Momentum portals | no payment links in v1; order id + total, payment settled externally |
| 5 | Status query is first-class | SARS, Std Bank claims | `status <order-id>` customer command; states like `open/paid/collected` |
| 6 | Menu items added incrementally | SARS added two-pot status to an existing channel | salesbot menu grows per build, never big-bang |
| 7 | Receipts in a second channel | SARS SMS fallback | order confirmation message in-chat; optional later: e-mail/PDF from webhook-runner |
| 8 | Exceptions escalate to humans | KFC (automation for routine) | admin allow-list takes over anything the parser cannot classify |

## 5. Honest differences (wear the tag)

- All portals above run the **official WhatsApp Business Platform** with
  templates, list/reply buttons and Flows; our bot rides a **companion-device
  link** (whatsserve bridge) — same chat medium, no verified interactive
  widgets, so menus render as text. Message volumes should stay KFC-era
  human-scale (reactive), not blast-campaign shaped, to protect the account.
- KFC outcome metrics were never published — "why it worked" is the guide,
  not the numbers.
- This page is **RECORDED research on the same day as the 402-quota block**:
  re-verification of any single claim is a two-minute webfetch away.
