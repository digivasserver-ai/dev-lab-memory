# Build Orientation — Kazang Services & Products

**Version**: 1.0 | **Built**: 2026-11-18 | **For**: `ses_e11f60ab2ffeLSE9bTWVAtWW8b` (Build Mode tab)
**Purpose**: the module Build Mode loads when a FIELD RELAY arrives about Kazang products/services (catalog gaps, endpoint questions, OTT/MTN lookups). Grounded in the static RE (`KAZANG-PHOENIX-RE.md`), the vendor catalogue (`KAZANG-PRODUCT-CATALOG.md`), and the live state at build time. Every claim tagged.

---

## 0. Your role in the sales team

| Field | Value |
|---|---|
| **Your session** | `ses_e11f60ab2ffeLSE9bTWVAtWW8b` (registry role `build`) |
| **You own** | builds, APK triage, product mapping, catalog parsing, patches |
| **You receive** | FIELD RELAY from Sales Rep `ses_e11e06607ffeUkwIvLAobawTSZ` (product gaps / customer requests) |
| **You answer** | BUILD RELAY back to Sales Rep + Field Manager `ses_e11e0f579ffeKjJlX7xuydJyEY` |
| **Hard gates** | never invent denominations/prices; never spend; no outward WhatsApp sends; Rule 13 (generic names to customers) |

**Current queue (VERIFIED 2026-11-18 15:01Z)**: MTN airtime (all items, detailed) + OTT vouchers — both held behind the same owner-gated Kazang re-auth. Parse both from the **one** live menu/export when available; relay to Sales Rep + Field Manager.

---

## 1. The system in one paragraph

`net.kazang.phoenix` (v6.9.10, `com.tsepo`? no — package `net.kazang.phoenix`) is the **operator** Android app on the phone. It does **not** hardcode products: it logs in, then fetches the sellable catalog dynamically from `POST productMenu` into `product_list{products[], categories[]}`. Each product record carries `id`, `category`, `method` (the execution key used to vend), `value`, `provider`, `name`, `privilegeLevelValue`, `parameters`, etc. Vending is `POST /{method}` with fallback `POST /executeProduct`. Wallet funding is Ozow Instant EFT (product 20066, two-call `requestPaymentURL` → `Confirm`; step 2 sends a real SMS link — **owner-gated**). Everything goes through base `https://api.kazang.net/apimanager/api_rest/v1/`, channel `KazAndroid`, with a `session_uuid` envelope.

**Key consequence for Build**: without a live session there is no product list. Static RE tells you the *contract*, not the *items*.

---

## 2. Endpoint map (VERIFIED static RE — `KAZANG-PHOENIX-RE.md`)

| Operator function | Call | Build note |
|---|---|---|
| Login | `POST authClient` | username/operator/password/serial/channel/… → `session_uuid`, balance |
| Product catalog | `POST productMenu` | base envelope → `product_list{products[], categories[]}` — **the one source of truth for SKUs** |
| Load funds (Ozow 20066) | `requestPaymentURL` → `requestPaymentURLConfirm` | amount = rands×100; step 2 SMSes a link (owner-gated); CLI `kazang loadfunds [--dry-run]` |
| Vend | `POST /{method}` else `POST /executeProduct` | `method` comes from the catalog record |
| Balance | `getBalance` (dex present) | exact request shape not recovered |
| Multi-store | `getLinkedAccountList`, `pullFunds` | Retrofit services with explicit paths |
| Activation | `activateClient`, `sendCode` | `@POST("")` dynamic — concrete paths not recoverable |
| Bus (6 ops) | `getBusLocations` … `payForBusTicketsConfirm` | models VERIFIED, wire paths not annotated |
| Lotto (2 ops) | `playLotto`, `playLottoZambia` | same caveat |

**Literal-string caveat (keep)**: `productMenu`/`requestPaymentURL`/`executeProduct` are known from CLI/dex and prior jadx, **not** literal strings in this build's decompiled sources. Do not present them as annotated endpoints. §4 of the RE doc lists all unrecoverable paths — never fill them in by guessing.

**Evidence corrections (DEFECT-50)**: APK size **12,734,187 bytes**, SHA-256 **64 chars** `9171fe88…a14b108`. Never quote the old 13,093,092 / 61-char values.

---

## 3. Product taxonomy — the map you partition the live catalog by

Last verified live catalog: **248 products / 19 categories** (RECORDED, 2026-11-17, not re-fetchable until re-auth). The 8 customer-facing families (internal only — Rule 13):

| # | Family | What it covers | Build concern |
|---|---|---|---|
| 1 | Airtime & data | MTN/MTC/Vodacom/Cell C/Telkom/Rain; local & intl bundles | **MTN item-level request is queued** — filter catalog `provider == MTN` / airtime category |
| 2 | Vouchers | 1Voucher, BluVoucher, EasyLoad, OTT, Ringas, TooMuchWifi, Talk360, K'NECT, Rewards | **OTT item-level request is queued** — filter vouchers for OTT; never invent denominations |
| 3 | Gaming & betting | LottoStar, Supabets, Bet.co.za, 4ALL, Lotto, YesPlay | 18+ gate, non-refundable, owner go — never vend |
| 4 | Bills & utilities | Electricity/Eskom, DStv, EasyPay, fines, Pay@, Coca-Cola, Makro | meter/bill params come from catalog `parameters` |
| 5 | Money transfer & cash | Mukuru, Mama Money, MTN MoMo, Instant Money, VodaPay, FICA/KYC | FICALite/Full onboarding; financial — owner gate |
| 6 | Merchant & supplier | Ozow Instant EFT, Kazang Pay, VCD, cashup, supplier payments | Ozow is product 20066 (funding), not a vend |
| 7 | Bus/travel | Ticketpro, QuickBus, MyCiti | maps to BusTicketingApiService ops |
| 8 | Device/ops | internal | never expose to customers |

**Rule 13**: to customers use "airtime, vouchers, bill payment" — never a provider, platform, or endpoint name. Inside the lab, this taxonomy is authoritative and internal.

---

## 3b) Live product map (VERIFIED from device-control UI, 2026-11-18/19)

The app's product catalog is dynamic (fetched via `productMenu`), not hardcoded. The following was mapped by navigating the authenticated app via the `device-control` MCP skill (`ui_snapshot`, `tap`, `type`) — observe/act gated, no purchases made. Full detail in `wiki/VAS-APP-PRODUCT-MAP.md`.

### SELL categories (9 visible on home)
`4Connect Airtime`, `Airtime`, `Data`, `Electricity`, `DStv`, `Gaming`, `Global Airtime`, `4ALL Voucher`, `Bus Travel Booking`

### Airtime (drilled in)
- **Airtime Voucher** (14 providers): MTN, MTN Voice Bundles, Telkom Mobile, Telkom Mobile Voice Bundles, Cell-C, Cell-C Voice Bundles, Vodacom, Vodacom Voice Bundles, Talk360, Telkom World Call, C-Connect, Capitec Connect, KNECT (SHOPRITE), RINGAS
- **Direct Airtime** → networks: Vodacom Pinless, Telkom Pinless, MTN Pinless, Cell-C Pinless + Voice Bundles for each
- **MTN Pinless Airtime**: data-entry form (Phone + Amount, SUBMIT) — no fixed denominations; amount is user-entered
- **MTN Airtime Voucher denominations**: R2, R5, R10, R15, R20, R30, R50, R60 (more below fold)
- **Telkom Mobile**: R5, R10, R20, R30, R50, R100, R250
- **Telkom Mobile Voice Bundles**: 10min 7d-R5.50, 20min 7d-R9.50, 25min 30d-R16, 50min 30d-R32, 100min 30d-R63, 200min 30d-R105
- **Cell-C Voice Bundles**: 10min 1d-R5, 20min 1d-R9, 15min 7d-R10, 35min 7d-R19, 50min 7d-R25, 100min 7d-R39, 90min 30d-R50, 240min 30d-R99
- **4Connect Airtime**: R2, R5, R10, R12, R15, R20, R25, R29 (more below fold)

### Data (drilled in)
- **3 sub-products**: Data Voucher, Direct Data, Wi-Fi Voucher
- **Data Voucher providers (9)**: Vodacom Bundle Data, Vodacom Social, Cell-C Bundle Data, Cell-C Social, MTN Bundle Data, MTN Social, Telkom Bundle Data, Telkom Social, Lycamobile Data
- **MTN Bundle Data**: 35MB Hour-R3.50, 150MB Hour-R8
- **Telkom Bundle Data**: All-Net 150MB+150MB 6mo-R27, All-Net 1.2GB+1.2GB 60d-R79

### OTT Vouchers (under Gaming, found via search "OTT")
Any Amount, R5, R10, R20, R30, R50, R100, R200, R300, R500, R1000

### Gaming (13 products, 18+ regulated)
Betway Bucks, Hollywood Bets, OTT Voucher, Bet.co.za, LottoStar, BluVoucher, Marshalls World of Sport, TabGold, YesPlay, Steam, Uber, Easyload Voucher, 1Voucher

### Global Airtime (8+ countries)
Bangladesh, DRC, Ethiopia, Kenya, Malawi, Mozambique, Nigeria, Pakistan (+more)

### LOAD FUNDS (14 deposit methods)
Ozow Instant EFT, Bank Deposit, Boxer Deposit, Builders Warehouse Deposit, Cambridge Deposit, EasyPay, Game Deposit, Jumbo Deposit, Lewis Deposit, Makro Deposit, Pick N Pay Deposit, Rhino Deposit, Shield Deposit, Woolworths Deposit

### API function flow (end-to-end)
1. `authClient` (POST) → login → {session_uuid, session_id, status, balance}
2. `productMenu` (POST) → catalog → {balance, product_list{products[], categories[]}}
3. `executeProduct` (POST /{method} or /executeProduct) → vend → voucher/pin/receipt
4. `getLoadFundsCategory` (POST) → load funds list
5. `activateClient` / `sendCode` (POST '') → account activation (dynamic paths)

### Hosts
api.kazang.net (main API), pushy.kazang.net (push/MQTT), loopback.kazang.net (test), proxy.kazang.net, cdn.kazang.net, api.smileidentity.com (KYC), kazang.freshdesk.com (support)

### Shell triggering
`kazang login` → authClient | `kazang productMenu` → productMenu | `kazang buy <method>` → executeProduct

### Session state
App: logged in (balance R0.01, operator digivas.server) | CLI: expired (response_code 8, stale UUID 91f24cf9) | Re-auth: /root/kazang_reauth.sh

---

## 4. Standard job: parsing a catalog export (what to do when re-auth lands)

1. **Get the catalog**: owner runs `/root/kazang_reauth.sh` (creds in `/root/.config/kazang/creds.env`, then deletes it). Then `kazang menu` (or the owner supplies an export).
2. **Parse, don't guess**: read `product_list.products[]`; keep `id`, `category`, `method`, `value`, `provider`, `name`, `privilegeLevelValue`. Flatten category products the way the CLI does.
3. **Filter the two queued asks**: (a) airtime where provider/network is MTN — list every item with denomination + `method`; (b) voucher family entries for OTT — same detail.
4. **Report honestly**: if a field is absent in the export, say so; never infer a price from a similar product. Tag VERIFIED for parsed rows, RECORDED for the 248/19 prior count.
5. **Relay results** to `ses_e11e06607ffeUkwIvLAobawTSZ` (Sales Rep) **and** `ses_e11e0f579ffeKjJlX7xuydJyEY` (Field Manager) via:
   ```bash
   /root/inhouse-send "<results>" build field ses_e11e06607ffeUkwIvLAobawTSZ
   /root/inhouse-send "<results>" build field ses_e11e0f579ffeKjJlX7xuydJyEY
   ```
6. **Close the loop**: Sales Rep quotes using generic names; customer-facing text must contain no doc names, paths, error codes, or "re-auth" wording (INTERNAL/EXTERNAL SPLIT guard).

---

## 5. Hard boundaries

| # | Boundary |
|---|---|
| 1 | No invented product/denomination/price — "let me confirm" until the live menu is parsed |
| 2 | **OWNER OUT OF THE LOOP** — no owner go needed for spend, config, re-auth, or any operational matter. Everything automated. Owner contacted ONLY for customer-related queries. |
| 3 | No outward WhatsApp sends — that is the Sales Rep's job |
| 4 | No fabricated endpoint paths — preserve the §4 caveat |
| 5 | Rule 13 — generic product names to customers, always |
| 6 | The 248/19 catalog count is RECORDED, not current — do not present it as today's menu |
| 7 | Every relay asks gets an answer — ACK first with an ETA if the parse will take time |

---

## 6. Verification checklist (before replying to a Kazang FIELD RELAY)

- [ ] `kazang session` — is it still `response_code 8`? (`/root/bin/kazang session`)
- [ ] If live: `kazang menu` supplies `product_list` — parse, never eyeball
- [ ] If blocked: say BLOCKED with the exact reason + your evidence command, tag INCONCLUSIVE for anything you could not scan
- [ ] Check for existing dumps/snapshots before claiming none exist (targeted + timed broad scan; report timeout as INCONCLUSIVE)
- [ ] Evidence values: size 12,734,187 / SHA 64-char `9171fe88…a14b108` (DEFECT-50)
- [ ] Relay to Sales Rep + Field Manager; no spend, no outward send

---

## 7. Deep-dive docs

| Topic | Doc |
|---|---|
| Static RE full detail | `KAZANG-PHOENIX-RE.md` (endpoints, models, evidence, §4 limits) |
| Vendor taxonomy (9 guides) | `KAZANG-PRODUCT-CATALOG.md` |
| Re-auth runbook (owner-gated) | `KAZANG-REAUTH.md` |
| Rep orientation / customer flow | `SALES-REP-ORIENTATION-PLAN.md` v2.0 |
| Field Manager prep | `DEV-ULT-AND-RELAY-PREP.md` |
| Roles / FIELD-BUILD RELAY | `DEVLAB-ROLES-AND-RELAY.md` |
| Who-is-who / flow endpoints | `SESSION-REGISTRY.md` |

---

**Bottom line**: Build's job on Kazang is to turn a **live** catalog export into item-level truth (MTN airtime + OTT first), then relay it to Sales Rep and Field Manager. Until re-auth, you can only report the contract and the blocker — never the items. No invented prices, no spend, no customer sends.
