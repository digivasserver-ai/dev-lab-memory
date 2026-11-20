# Business Model Research & Documentation — Digivas Connect

**Version**: 1.0 | **Compiled**: 2026-11-18 | **Sources**: All memory layer docs + live verification

---

## 1. Business Model Overview

### 1.1 One-Line Summary
> **Digivas Connect** = "My friend's counter in your pocket" — a WhatsApp-based Kazang/Lesaka VAS reseller that brings the spaza shop to the customer via messenger, serving anyone "lazy or smart" without them walking to the physical shop.

### 1.2 Core Model
| Element | Detail |
|---|---|
| **Business Type** | VAS (Value-Added Services) Reseller / Digital Spaza Agent |
| **Platform** | WhatsApp Business (primary) + multi-platform awareness |
| **Supplier** | Kazang / Lesaka (via `net.kazang.phoenix` app on phone) |
| **Payment Gateway** | Ozow Instant EFT (wallet top-up) + Kazang wallet (fulfilment) |
| **Target Market** | South African township spaza shops, takeaways, small businesses, individuals |
| **Relationship Model** | Personal ("my friend") — neighbourly, warm, cheeky (Nando's RSA lane) |
| **Fulfilment** | Real-time via Kazang CLI + Phoenix app (ADB-operated) |
| **Revenue** | Margin on airtime, data, vouchers, bill pay, money transfer, betting |

---

## 2. Product Portfolio (From Integration — Internal Only)

**Rule 13**: Customers see **generic names only**. Providers/endpoints never disclosed.

| Family | Customer-Facing Name | Key Products | Providers (Internal) |
|---|---|---|---|
| **Airtime & Data** | "Airtime" / "Data bundles" | Local & global airtime, MTN/MTC/Vodacom/Cell C/Telkom/Rain data | MTN, MTC, Vodacom, Cell C, Telkom, Rain |
| **Vouchers** | "Vouchers" / "1Voucher" | 1Voucher, BluVoucher, EasyLoad, OTT, Ringas, TooMuchWifi, Talk360, K'NECT, Kazang Rewards | 1Voucher, BluVoucher, EasyLoad, Ringas, OTT providers |
| **Gaming & Betting** ⚠️ | "Sports & betting vouchers" | LottoStar, Supabets, Bet.co.za, 4ALL, Lotto, YesPlay | LottoStar, Supabets, Bet.co.za, 4ALL, YesPlay |
| **Bill Payments** | "Bill payment" / "Electricity" / "DStv" | Eskom electricity, DStv, EasyPay, Pay@, Coca-Cola, Makro, Traffic fines | Eskom, MultiChoice, EasyPay, Pay@, Coca-Cola, Makro |
| **Money Transfer & Cash** | "Money transfer" / "Cash out" | Mukuru, Sikhona, Mama Money, MTN MoMo, Hello Paisa, EcoCash, Nedbank/Standard Bank/TymeBank/Capitec/VodaPay/SuperWallet | Mukuru, Sikhona, Mama Money, MTN, Hello Paisa, EcoCash, major banks |
| **Merchant & Supplier Payments** | "Merchant payment" / "Supplier payment" | Ozow Instant EFT, Kazang Pay, VCD, supplier payments (BAT, Clover, etc.) | Ozow, Kazang, major suppliers |
| **Bus / Travel** | "Bus tickets" | Ticketpro, QuickBus, MyCiti | Ticketpro, QuickBus, MyCiti |
| **Devices & Operations** | *Internal only* | Timpa devices, device lock, rental, TID updates, blind vending | Kazang hardware |
| **Travel & Digital Goods** (added 2026-11-20) | "Flights" / "Stays" / "Gift cards" / "eSIM" / "Data bundles" / "Cash out crypto" | Flights (AMS→JNB sample, fare + taxes in USDT), stays, gift cards (retail/gaming/utility brands), eSIM, data bundles, mobile top-up, crypto cash-out | Wider-range crypto commerce miniapp inside the linked wallet — third party, VERIFIED UI in `wiki/MINIPAY-ONRAMP.md` §§3b–3e; Rule 13: never name it to a customer |

**Wider-range notes:** 5% fee on crypto purchases of airtime, gift cards and flights (owner RECORDED
2026-11-20); funding by customer **EFT/eWallet deposit into the wallet** or **owner-side USD
transfer** (owner RECORDED; rails/reference/rate UNVERIFIED, internal only). Flight tickets are
issued by the airline via an IATA-accredited partner (VERIFIED UI). Availability, prices and stock
are dynamic — never quote without re-verifying.

### 2.1 Product Constraints
| Constraint | Detail |
|---|---|
| **Betting** | 18+ gate mandatory, responsible gambling note, non-refundable disclosure, **owner go before any spend** |
| **Kazang session** | Currently **EXPIRED** (response_code 8) — no fulfilment until owner re-auth |
| **Wallet balance** | R0.01 — insufficient for real orders; needs periodic `loadfunds` |
| **Payment confirmation** | Device-UI only (Ozow); no API confirm endpoint; rep never claims "settled" |

---

## 3. Customer Demographics & Psychographics

### 3.1 Primary Segments
| Segment | Profile | Needs | Language |
|---|---|---|---|
| **Spaza Shop Owners** | Township convenience store keepers ("my friend") | Daily stock: airtime, electricity, vouchers, bill pay for customers | "load airtime", "lights out", "betway R30", terse + emoji |
| **Takeaway/Food Owners** | Fast food, kotas, vetkoek shops | Quick supplier payments, cash-out for float | "supplier payment", "cash out" |
| **Individual Township Residents** | Households, students, workers | Personal airtime, data, electricity, money transfer | "airtime R50", "send money to mom" |
| **Informal Traders** | Street vendors, market sellers | Low-denom vouchers, quick top-ups | "1Voucher R20", "EasyLoad" |

### 3.2 Behavioral Patterns (From Customer Language Research)
| Pattern | Example | Internal Mapping |
|---|---|---|
| **Terse/messy input** | "Hi", "Price", "50", 😂 | Greeting → clarify need |
| **Symptom reporting** | "money deducted but not showing", "no OTP", "invalid token" | Map to first-line framing (proof of payment + merchant + bank; resend OTP; expired password) |
| **Community framing** | "no electricity in zone 4" | Municipal outage ≠ vending failure |
| **Trust signals** | Ask for receipt, confirm before pay | "Confirm before committing" — core rule |

### 3.3 Channel Preferences
| Channel | Role | Status |
|---|---|---|
| **WhatsApp DM** | Primary counter — orders, status, receipts | **LIVE** (27641725210) |
| **WhatsApp Channel** | Broadcast (memes, notices) | Planned |
| **Facebook Groups** | Township community reach | Planned |
| **TikTok/Instagram** | Mzansi comedy/meme exposure | Planned |
| **X/Twitter** | News-jacking, cheeky takes | Planned |
| **Google Business** | Local discovery | Planned |

---

## 4. Operational Flow (End-to-End)

### 4.1 Customer Order Flow
```
Customer (WhatsApp)
    │
    ▼ "Hi / load airtime / betway R30"
Sales Rep (sales-rep mode, nested :49375)
    │ 1. Greet (Sawubona once) → listen → clarify (network, amount, recipient)
    │ 2. Quote from mapped catalog (kazang menu when live)
    │ 3. Repeat order → wait for explicit "confirm"
    │ 4. If betting: 18+ gate + responsible gambling note
    │ 5. Propose app action → **await owner go** (spend gate)
    ▼
Owner Approval (via in-house relay or direct)
    │
    ▼
Kazang Fulfilment (via ADB → Phoenix app)
    │ kazang buy <method> mobile=<msisdn> amount=<rands>
    │ OR kazang loadfunds (wallet top-up via Ozow 2-step)
    ▼
Customer Receives
    │ SMS with PIN/voucher/receipt
    ▼
Sales Rep Closes Loop
    │ "Done — you'll receive SMS with PIN. Receipt: [details]. Expect within 2 min."
```

### 4.2 Wallet Top-Up Flow (Ozow → Kazang)
```
Customer wants to buy → Rep sends Ozow payment link
    │
    ▼ kazang loadfunds (2 calls):
    1. requestPaymentURL (product_id=20066, msisdn, amount×100)
       → confirmation_number + "Please confirm to continue"
    2. requestPaymentURLConfirm (same confirmation_number)
       → SMS sent to customer with Instant EFT link
    ▼
Customer pays in banking app → Kazang **auto-credits wallet**
    │ (No webhook on our side — detect via kazang session balance poll)
    ▼
Rep fulfils order → kazang buy → wallet debited
```

### 4.3 Money Send Redemption Flow
```
Customer: "Std Bank Money R200 to 082xxxxxxx"
    │
    ▼ Rep: kazang buy standardBankInstantMoneyRedeem mobile=082xxxxxxx amount=200
    ▼ Backend: response_code:0 + confirmation
    ▼ Customer receives SMS with Instant Money voucher
    ▼ Wallet debited → verify via kazang session balance
```

---

## 5. Team Structure (Small Team Model)

| Role | Session | Responsibility |
|---|---|---|
| **Sales Rep** | `ses_e05a4e30affe5izYMQVi1CgY1G` | Customer conversations, autonomous replies, field relays |
| **Main Build** | `ses_e11f60ab2ffeLSE9bTWVAtWW8b` | Build/extract/implement/patch/evolve, product mapping |
| **Developer** | (Function) | Integration extract → product mapping (Kazang/Ozow/API) |
| **DevLab Ops** | `ses_e171d2f9bffec4oZWU66tQLp5J` | Supervision (23 services), boot recovery, mirror parity |
| **Owner** | `ses_e157920e5ffez18XptiQmXZE6Q` | Final authority, spend approval, escalation |

### 5.1 Relay Protocol
- **FIELD RELAY** (Sales → Build): Gaps, bugs, feature requests, integration issues
- **BUILD RELAY** (Build → Sales): Fixes, features, docs updates, capabilities
- **Channel**: In-house relay `:8390` (session-aware, `sender_session` tracked)

---

## 6. Technology Stack

| Layer | Technology | Status |
|---|---|---|
| **Messaging** | WhatsApp Business (patched `whatsapp-cli`, companion device) | **LIVE** |
| **Bridge** | `whatsapp serve` → `127.0.0.1:8787` (Bearer token) | **LIVE** |
| **Feed** | `whatsapp_feed.py` → nested OpenCode `:49375` (agent `sales-desk`) | **LIVE** |
| **Sales Rep** | `sales-rep` agent (autonomous replies via `wasend`) | **READY** |
| **Fulfilment** | `/root/bin/kazang` CLI + `android_ctl.sh` → Phoenix app (ADB) | **BLOCKED** (session expired) |
| **Payment** | Ozow Instant EFT (2-step) → Kazang wallet auto-credit | **VERIFIED** (code ready) |
| **Ledger** | `salesbot.py` (DRY, `replies_enabled:false`) | **STANDBY** |
| **Supervision** | `loop_watchdog.sh` (23 services) + `devlab_supervisor` (TUI) | **LIVE** |
| **Memory** | `ai_memory_layer_v2.py` (5-min cycle, guardrails) | **LIVE** |
| **Mirrors** | GitHub + GitLab (parity enforced via `--push-only`) | **LIVE** |

---

## 7. Brand & Awareness Strategy

### 7.1 Brand Identity
| Element | Value |
|---|---|
| **Name** | Digivas Connect |
| **Tagline** | "My friend's counter in your pocket" |
| **Voice** | Warm, familiar, cheeky, neighbourly (Nando's RSA) |
| **Palette** | Dracula terminal: #1E1E2E (onyx), #FF79C6 (signal) |
| **Glyph** | `>` caret |
| **Business** | Digivasconnect (Pty) Ltd reg 2026/025791/07 |

### 7.2 Content Pillars
1. **Meme/joke** — Mzansi humour (load-shedding, queue, price)
2. **Counter utility** — "How to top up from your couch"
3. **Human/spaza stories** — Shopkeeper features, "my friend"
4. **Trend-jacking** — Shoprite fintech, R750bn hidden economy
5. **Trust/receipt** — Confirmed orders, "we never ask for PIN"

### 7.3 Awareness Gates (Honest)
1. **Fix fulfilment first** — Kazang re-auth (owner-gated)
2. **Story fixed** — Master narrative + language docs done
3. **Owned accounts** — WhatsApp live; FB/TikTok/Insta/X/YouTube = owner creates
4. **Content engine** → Radar → AI draft → Owner approve → Schedule
5. **Seed circles** — RSA groups (value first, promote sparingly)
6. **Measure** — Served customers, not likes

---

## 8. Current Blockers & Risks

| Blocker | Impact | Resolution | Owner Gate |
|---|---|---|---|
| **Kazang session expired** | Zero fulfilment capability | `/root/kazang_reauth.sh` with creds | **YES** — owner credentials only |
| **Wallet balance R0.01** | Cannot fulfil real orders | `loadfunds` after re-auth | **YES** — per transaction |
| **Held orders** | R30 betting + R4 1Voucher stuck | Re-auth + owner go + 18+ gate | **YES** |
| **Brand accounts** | Only WhatsApp live | Owner creates FB/TikTok/Insta/X | **YES** |
| **AI drafting** | OpenRouter/DeepSeek blocked (403/402) | Use OpenClaw gateway (NVIDIA) | Works now |

---

## 9. Key Metrics & Definitions of Done

| Metric | Target | Measurement |
|---|---|---|
| **Fulfilment success** | 100% confirmed orders | `kazang session` balance delta + customer SMS receipt |
| **Response time** | <2 min first reply | Bridge rowid timestamps |
| **Order accuracy** | Zero wrong denominations | Confirm-before-commit rule |
| **Trust signals** | Receipt shown, no PIN asked | Customer feedback + audit |
| **Awareness conversion** | WhatsApp channel → DM → order | Link clicks + order attribution |

---

## 10. Evolution Roadmap

| Phase | Trigger | Deliverable |
|---|---|---|
| **1. Re-auth & Live** | Owner runs `kazang_reauth.sh` | Live catalog, fulfil held orders, real revenue |
| **2. Brand Launch** | Owner creates social accounts | Multi-platform content from radar |
| **3. Salesbot v2** | Main Build enables `replies_enabled:true` | Salesbot = send guard + ledger |
| **4. Automation** | Volume demands | Scripted FIELD/BUILD RELAY, auto-TUI alerts |
| **5. Scale** | Consistent fulfilment | Multiple agents, broader product, franchise model |

---

## 11. Evidence Index (Verification Tags)

| Claim | Tag | Source |
|---|---|---|
| Kazang product families (8) | **VERIFIED** | `KAZANG-PRODUCT-CATALOG.md` (webfetch 2026-11-17) |
| Ozow 2-step flow | **VERIFIED** | `SALES-SYSTEM-UNIFICATION.md` §42+ (jadx + live backend) |
| Customer language patterns | **VERIFIED** | `CUSTOMER-LANGUAGE-AND-ISSUES.md` + `CUSTOMER-LANGUAGE-3-PASSES.md` |
| Nando's RSA positioning | **VERIFIED** | `SELLING-THE-SPAZA-LESSON.md` (webfetch Wikipedia + Nando's) |
| WhatsApp bridge/feed | **VERIFIED** | `WHATSAPP-CLI.md` + `WHATSAPP-SALESBOT.md` (live 2026-11-17) |
| Kazang session expired | **VERIFIED** | `KAZANG-REAUTH.md` (direct productMenu call, response_code 8) |
| Brand voice/pillars | **RECORDED/OWNER** | `BRAND-AWARENESS-AND-CONTENT.md` (owner request 2026-11-17) |
| Team/relay model | **POLICY** | `DEVLAB-ROLES-AND-RELAY.md` (formalized 2026-11-18) |

---

## 12. Quick Reference for Any Agent

### If You're Sales Rep
- Load: `SALES-REP-FIELD-GUIDE.md`, `KAZANG-PRODUCT-CATALOG.md`, `THE-DIGIVAS-SALES-STORY.md`, `KAZANG-REAUTH.md`
- Brand: Nando's lane — warm, cheeky, local
- Blocker: "Kazang re-connect needs supervisor approval"
- Relay: `SENDER_SESSION=ses_e05a4e30affe5izYMQVi1CgY1G /root/inhouse-send "..." "sales-rep" "field" "ses_e11f60ab2ffeLSE9bTWVAtWW8b"`

### If You're Main Build
- Extract from integration → map products → deliver to Sales Rep
- Relay: `SENDER_SESSION=ses_e11f60ab2ffeLSE9bTWVAtWW8b /root/inhouse-send "BUILD RELAY: Telkom bundles added" "build-mode" "ops" "ses_e05a4e30affe5izYMQVi1CgY1G"`

### If You're DevLab Ops
- Monitor: `/root/loop_watchdog.sh --status` (23 services)
- Verify: Mirror parity (`git rev-parse HEAD` = origin = gitlab)
- Harden: Signal-36 (`trap '' 36`, atomic writes, parent-shell retries)

### If You're Owner
- Re-auth: `printf 'KAZ_USER=...\nKAZ_OPERATOR=...\nKAZ_PASSWORD=...\n' > /root/.config/kazang/creds.env && /root/kazang_reauth.sh`
- Spend go: Explicit approval per `kazang buy` / `loadfunds`
- Accounts: Create FB/TikTok/Insta/X/YouTube when ready

---

**End of Document** — This is the consolidated business model reference. Update via `memory sync` when model evolves.
