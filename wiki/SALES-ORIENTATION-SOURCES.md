# Sales orientation — genuine company material + serious operational findings

Prepared 2026-11-17 at the owner's explicit request: "look for genuine material
companies use to orientate" and treat this as important/serious, not a test.
This doc does two things: (A) real orientation material we can draw on, and
(B) hard operational findings from the live WhatsApp sale that must be faced.

## A. Genuine orientation material (VERIFIED via webfetch 2026-11-17)

The best source is the **vendor/contact-centre orientation material the company
itself publishes** — `kazang.freshdesk.com` (the "Kazang South Africa" /
connected.co.za support portal). This is exactly the material real vendors are
oriented with. Key structures to mirror in the rep's training:

1. **"Kazang App Know Your Customer and Info Guide"** (modified 30 Oct 2023) —
   genuine onboarding: new vendors must complete **FICA / KYC** (Lite = basic
   info; Full = full verification incl. proof of address); a **deposit hold** is
   released only after verification. Teaches: identity/verification is a real
   gate in this industry, not a formality. Also an "App Info Guide" (Kazang 101)
   with product/service overview as a PDF attachment.
2. **"Value Added Services (VAS)" folder** — the authoritative product taxonomy
   we should orient from: Bus Travel Booking (MyCiti Top-Ups), DStv (payments,
    reversals, transfers, SA summary), Gaming (LottoStar Betting; 4ALL Voucher),
   SRD grant. Plus folders for Banking, Software Assist, Device User-Guides,
   International Operations, Escalation Contacts. → Our rep's product list should
   be grounded in THIS taxonomy, not invented.
3. **"Contact Centre Processes → Call Center Processes 2026 (21)"** — the real
   resolution-process library: electricity FAQs/troubleshooting, funds transfer /
   auto-transfer, Kazang Pay troubleshooting, Vendor Cash Deposit (VCD), drop
   safe, deposit corrections, API-client-disabled process. Teaches: vendors are
   oriented with explicit, step-by-step **resolution steps** and escalation.
4. **"How-to Guides (84)"** — per-product how-tos (Supabets, Coca-Cola Payments,
   Mama Money, TooMuchWifi, Talk 360, EcoCash, YesPlay, Ringas, etc.). Teaches:
   orientation is product-by-product, not generic.
5. **Gaming (betting) article — "All Things Gaming: LottoStar Betting"** (modified
   1 Apr) — genuine betting-orientation facts that directly bear on our live R30
   order: betting deposits use a **16-digit voucher PIN**; the customer **must
   register an account** on the official betting site; the voucher is
   **NON-REFUNDABLE** (reversals only via escalation to Trusted Centre);
   **escalation matrix** is a named team/email, not ad-hoc. Minimum deposit is
   set by the platform. Also: no win/jackpot language in the article's own style.

These are **public vendor-orientation pages** — we summarise principles and cite
URLs; we do NOT copy proprietary text into customer replies. Consistent with
rule 13 (no endpoint/platform internals to customers).

## B. SERIOUS operational findings from the live sale (VERIFIED)

The live conversation with `34283234304034@lid` was reviewed in full (rows
2775–2823). Two problems are real and must be faced:

1. **We cannot actually fulfil what the rep promises.** The Kazang CLI
   (`/root/bin/kazang`) session shows **balance R0.01**, and `kazang menu`
   returns **products: 0, categories: 0** (VERIFIED 19:39Z). Earlier INBOX
   RECORDED "243 products / 19 categories" from an old session — no catalog
   snapshot was ever saved. So the rep is quoting a product list and telling
   customers "I can process that for you" while the live backend has no catalog
   and no balance. This is the central serious issue: **sales without fulfilment
   capability**. Do NOT let any spend proceed until this is resolved.
2. **The customer is confused about the response channel** (rowid 2819:
   "you go and respond via terminal instead of here or keeper"). This is a real
   trust problem — the customer can tell something is off about the relay setup.
   We must keep replies purely WhatsApp-facing and never expose the relay/terminal.

Also unresolved: **R30 betting voucher** and **R4 1Voucher** orders are confirmed
by the customer but HELD pending explicit owner go — and given finding B1, even
with owner go we may not be able to deliver. The betting case additionally needs
rule 14 (18+ gate, non-refundable disclosure, responsible-gambling note) and the
genuine betting facts from section A5 (16-digit PIN, account registration, no
reversal).

## C. Recommended path (for owner decision)
- Do NOT process either held order until the Kazang backend is re-verified
  (session login / catalog load / balance). `kazang menu` returning 0 is the
  blocker.
- Rebuild the rep's product list from the genuine VAS taxonomy (section A2),
  not from memory/invention.
- Add betting-specific orientation from section A5 to the field guide as the
  authoritative source for rule 14.
- Keep Keeper out of customer-facing replies; only the rep (Dev-Unlimited in the
  TUI) replies, strictly on WhatsApp.

## Evidence
- VERIFIED: webfetch of kazang.freshdesk.com solutions + two articles;
  `kazang session`, `kazang menu`, bridge message rows 2775–2823, relay logs.
- RECORDED: INBOX.md 10753-4 (old 243-product claim, no snapshot saved).
- POLICY: no secret values, no endpoint/platform internals to customers (rules 12/13).
