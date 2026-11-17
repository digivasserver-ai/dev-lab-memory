# The Digivas Sales Story — the whole understanding in one place

Consolidated 2026-11-17 at the owner's request ("this is good flow and
understanding. write docs"). This is the MASTER NARRATIVE of the WhatsApp
vending/sales project — read this first, then follow the links for depth.
Evidence-tagged throughout: VERIFIED (command/fetch), RECORDED/OWNER (owner's
stated framing), POLICY (owner directive).

---

## 1. The idea (north star)
> *"This app when created was me bringing the MYfriend to you instead of you
> walking to them.. sell over messenger and reach anyone lazy or smart."*
> — owner, RECORDED 2026-11-17

An **inversion of physical presence**. A spaza shop is the small informal
tuckshop of the South African township; its keeper is called **"my friend"**
(owner's wording). Customers used to have to walk to the counter. This app puts
the counter on WhatsApp: "my friend" comes to the AI, and anyone — lazy or smart,
near or far — can be served from a message. The AI rep is the digital extension
of that counter; the relay/bridge is the transport that makes the shopkeeper
present without either party walking.

## 2. The customer & the culture
- Products are **daily functions of a spaza shop**, not abstract fintech:
  airtime/data, vouchers, electricity, bill pay, money transfer, bus tickets.
- The relationship is **personal** ("my friend"), so the tone is warm, familiar,
  neighbourly — a shop-counter manner, not a corporate helpdesk.
- **Nando's RSA lesson** (VERIFIED via webfetch): Nando's is iconic not for the
  chicken but for orchestrating a specific local human world — ads that
  "celebrate or satirise contemporary local issues," a cheeky local voice, every
  restaurant designed individually, SA art commissioned. The product is the
  vehicle; the culture is the point. **We must sell the spaza world, not the
  platform.** "Your spaza in your pocket — message 'my friend', no need to walk."
  Specificity is the moat: a generic vending app can be copied; a brand that owns
  "my friend" cannot be displaced. Substance backs the story — fulfilment must
  work or the advertising is a lie.

## 3. How customers speak & what breaks
- People send terse/messy input: `Hi`, `Price`, a number, an emoji, a typo. Real
  phrases: "load airtime", "lights out", "betway R30", "4 random"→"sorry rand".
  Decode internally to a product, ask ONE clarifying question, never assume.
- They report **symptoms, not causes**: "money deducted but not showing",
  "no OTP", "invalid token", "No Issuer", "not settling", "non-refundable".
  Map to first-line framing (proof of payment + merchant + bank; resend OTP;
  expired password; MID auto-fixes after midnight; status Successful vs Settled;
  betting vouchers non-refundable) and escalate only via named paths.
- A community "no electricity" report is a **municipal outage**, not a vending
  failure — distinguish before promising.
- Sources: Kazang's own support portal, Ozow FAQ, SARS WhatsApp channel, the
  lab's WhatsApp-bot benchmark. See CUSTOMER-LANGUAGE docs.

## 4. The rep — role, authority, rules
- **Keeper** (lab/dev model, `ses_e171d2f...`): holds memory, supervision, builds,
  relay. **Dev-Unlimited** (owner's TUI, `ses_e157920e...`): the sales rep,
  replies to customers.
- Replying to customers is **autonomous** (owner directive) — no per-message
  permission. Only **spend** (`kazang buy`/`loadfunds`), outward contact, and
  regulated-category actions (rule 14) need explicit owner go.
- Hard rules: 11 stay-on-topic; 12 never leak data/PII; 13 generic product names
  to customers — no partner/endpoint/platform internals; 14 betting = 18+ gate,
  responsible-gambling note, non-refundable disclosure, no PIN/card/CVV. ETA ack
  if a reply will take long. Report briefly after each exchange.

## 5. The stack (8 layers, end-to-end)
WhatsApp bridge (owns single connection) → feed (injects inbound to rep) → AI rep
(customer conversation) → in-house relay (Keeper↔rep coordination) → salesbot
(separate engine, DRY) → Kazang CLI (fulfilment) → watchdog (supervision) →
memory repo (durable state). Full table + failure analysis in END-TO-END-LAYER-REVIEW.

## 6. The blocker — and the unlock
**VERIFIED 20:01Z:** the Kazang CLI session is **expired** (`response_code 8:
"Session expired. Please log in again"`); `kazang menu` shows 0 products only
because the CLI ignores that code. FICA is handled. Re-login needs
username/operator/password — solely the owner's. **Until re-auth, no product can
be vended.** That is the single owner-gated action between the vision and a real
sale. The R30 betting voucher and R4 1Voucher orders are confirmed by the
customer but **held** pending explicit owner go — and cannot be fulfilled until
re-auth. Also noted: two competing sales systems (TUI rep vs DRY salesbot) and
orders living only in chat (salesbot.orders=0) — need unification before scale.

## 7. The decision rule
When anything is ambiguous, ask: **does this bring "my friend" to the messenger
and let us serve anyone, lazy or smart?** And: does the story still hold if the
customer can't be served? If not, fix fulfilment first.

## Reading order (depth)
1. OWNER-FOCUS-SPAZA-CONTEXT — the "why" + north star
2. SELLING-THE-SPAZA-LESSON — Nando's positioning lesson
3. KAZANG-PRODUCT-CATALOG — what the products are + providers
4. CUSTOMER-LANGUAGE-AND-ISSUES + 3-PASSES — how people talk + problems
5. SALES-REP-FIELD-GUIDE — the rep's operating rules
6. END-TO-END-LAYER-REVIEW — the stack & the blocker
7. BUILD-AND-ROLE-BRIEF + TWO-MODEL-LINK — models, builds, authority, relay
8. SALES-ORIENTATION-SOURCES — the genuine source material

## Evidence
- VERIFIED: webfetch (Nando's/Wikipedia, Kazang portal, Ozow, SARS); live probes
  (bridge, feed, salesbot, Kazang session, watchdog); bridge rows 2775–2823.
- RECORDED/OWNER: spaza / "my friend" / north-star framing, 2026-11-17.
- POLICY: no secret values; generic product names to customers (rules 12/13).
