# VAS App Product Map — live UI observation

**Built**: 2026-11-18 (extended same day) | **Source**: `net.kazang.phoenix` (Lesaka VAS) on the SM-S721B, read via the `device-control` MCP skill (`ui_snapshot`, observe/act gated) while the app was authenticated.
**Purpose**: the actual products the operator app offers, mapped from the live UI — complements the owner's vendor-portal catalogue (`KAZANG-PRODUCT-CATALOG.md`) with on-device truth. **Rule 13**: generic product names to customers; this doc is internal.

## Balance & state (at capture)
- App wallet balance: **R0,01**
- Home has two sections: **SELL** and **PAY** (PAY below fold).
- Bottom navigation: Home / Favourites / History / Users.
- Navigation drawer + Add Funds button + product search bar at top.

## SELL categories (9 visible on home)
`4Connect Airtime`, `Airtime`, `Data`, `Electricity`, `DStv`, `Gaming`, `Global Airtime`, `4ALL Voucher`, `Bus Travel Booking`

### Airtime (drilled in)
Two sub-products:
1. **Airtime Voucher**
2. **Direct Airtime** → networks:
   - Vodacom Pinless Airtime / Vodacom Voice Bundle
   - Telkom Pinless / Telkom Voice Bundle
   - **MTN Pinless Airtime** / **MTN Voice Bundle**
   - Cell-C Pinless Airtime / Cell-C Voice Bundle

**MTN Pinless Airtime** detail: a data-entry form (Phone Number + Amount, `SUBMIT`) — no fixed denominations in the app UI; amount is user-entered. This is what the customer's "MTN airtime" ask maps to.

### 4Connect Airtime (drilled in)
Purchase dialog ("How many vouchers would you like to purchase?") with denominations: **R2, R5, R10, R12, R15, R20, R25, R29** (snapshot truncated; more below fold). `CANCEL` / `PURCHASE` buttons — never tapped PURCHASE.

### OTT vouchers (found via search "OTT")
`PRODUCTS` result with denominations: **Any Amount, R5, R10, R20, R30, R50, R100, R200, R300, R500, R1000** (and more below fold). Denominations are NOT prices.

## Voucher brands (cross-reference from SAVEPOINT-v1-20261027)
Betway Bucks, Hollywood Bets, OTT Voucher, Bet.co.za, LottoStar, BluVoucher, Marshalls World of Sport, TabGold, YesPlay, Steam, Uber, Easyload Voucher, 1Voucher

## Bank cash-out (cross-reference)
Nedbank Cashout, Std Bank Money

## Travel (cross-reference)
Bus Booking (location, destination, departure date, adults/children/infants)

## Load funds (cross-reference)
Ozow Instant EFT (phone for SMS link, amount), Add to Balance

## Airtime & Data listings (mapped 2026-11-19 — device-control UI, read-only)
### Airtime Voucher — 14 networks/providers (VERIFIED, snapshot s53/s60)
MTN · MTN Voice Bundles · Telkom Mobile · Telkom Mobile Voice Bundles · Cell-C · Cell-C Voice Bundles · Vodacom · Vodacom Voice Bundles · Talk360 · Telkom World Call · C-Connect · Capitec Connect · KNECT (SHOPRITE) · RINGAS

**MTN** denominations (snapshot s55, header `MTN`): **R2, R5, R10, R15, R20, R30, R50, R60** (truncated below fold — more likely). This is the customer's earlier MTN airtime ask, now answered at item level.
**Telkom Mobile** denominations (s42): R5, R10, R20, R30, R50, R100, R250.
**Telkom Mobile Voice Bundles** (s44): Voice 10min 7d–R5.50, 20min 7d–R9.50, 25min 30d–R16, 50min 30d–R32, 100min 30d–R63, 200min 30d–R105.
**Cell-C Voice Bundles** (s48): Voice 10min 1d–R5, 20min 1d–R9, 15min 7d–R10, 35min 7d–R19, 50min 7d–R25, 100min 7d–R39, 90min 30d–R50, 240min 30d–R99.
Earlier observed in the app (2026-11-18): On-Net Voice 1d 55min–R5, 5min All-Net Daily–R3.50, 30min All-Net Daily–R10, 60min All-Net Daily–R12, 70min All-Net Weekly–R30, 120min All-Net Daily–R20.

**NOTE**: these are app catalog **denominations/prices as displayed**, but the CLI (`/root/bin/kazang`) is still `response_code 8` — the rep/bot cannot vend or re-quote them until CLI re-auth. The customer-facing rule remains generic names only (Rule 13).

### Data category (mapped 2026-11-19 — owner enabled split-screen, coordinate taps)
Data has **3 sub-products** (s73): **Data Voucher**, **Direct Data**, **Wi-Fi Voucher**.

**Data Voucher** — 9 providers (s80): Vodacom Bundle Data, Vodacom Social, Cell-C Bundle Data, Cell-C Social, MTN Bundle Data, MTN Social, Telkom Bundle Data, Telkom Social, Lycamobile Data.
- MTN Bundle Data (s81): 35MB Hour–R3.50, 150MB Hour–R8 (truncated below fold).
- Telkom Bundle Data (s76): All-Net 150MB + 150MB 6 Months–R27, All-Net 1.2GB + 1.2GB 60d–R79.
- Direct Data and Wi-Fi Voucher listing detail: INCONCLUSIVE (not drilled this pass).

Method note: split-screen (VAS + Termux) made `ui_snapshot` reliable; `node_ref` taps unstable (8s TTL, wrong tiles), so `adb input tap <x> <y>` by bounds coordinates was used — this worked. All taps were on category tiles or CANCEL; PURCHASE never tapped.

### Earlier focus noise (resolved by split-screen)
Before split-screen, focus flipped to Termux repeatedly and some snapshots captured only Termux toolbar (ESC/HOME/...) — those were INCONCLUSIVE, not "no products". Owner enabling split-screen fixed it.

## PAY / LOAD FUNDS section (mapped 2026-11-18 second pass)
Scrolled to the `LOAD FUNDS` section (header `txtCategoryHeader` = "LOAD FUNDS") — **14 deposit methods**:
- Ozow Instant EFT (the 2-step `requestPaymentURL` flow, product 20066 in the CLI)
- Bank Deposit
- Boxer Deposit
- Builders Warehouse Deposit
- Cambridge Deposit
- EasyPay
- Game Deposit
- Jumbo Deposit
- Lewis Deposit
- Makro Deposit
- Pick N Pay Deposit
- Rhino Deposit
- Shield Deposit
- Woolworths Deposit

**Gaming category** (`GAMING` header) — 13 products (cross-referenced with SAVEPOINT-v1-20261027 catalog + DIGIVAS-CONNECT-DESCRIPTIONS):
Betway Bucks, Hollywood Bets, OTT Voucher, Bet.co.za, LottoStar, BluVoucher, Marshalls World of Sport, TabGold, YesPlay, Steam, Uber, Easyload Voucher, 1Voucher.
Gaming products are 18+ regulated — see KAZANG-PRODUCT-CATALOG.md §3 for betting rules (16-digit PIN, non-refundable, escalation via Trusted Centre).
This confirms OTT vouchers live under Gaming (not a top-level SELL tile), and resolves the earlier "OTT where?" question.

### Note on mapping method
The skill has no scroll tool; a single `adb input swipe` (act mode) was used to reveal LOAD FUNDS. Several rapid category taps earlier lost focus to Termux (captured only Termux toolbar) — those were retried with a forced `monkey` launcher until the VAS tree was confirmed (`isVAS=true`). Anything not confirmed is marked INCONCLUSIVE, not "empty".

## Safety / method
- `act-enabled` flag touched only for `launch_app` and navigation taps; removed immediately → skill back to **observe-only**.
- Taps used ONLY on category tiles and a CANCEL button. Never tapped PURCHASE / SUBMIT / CONFIRM. No number or amount entered, no spend, no login credentials handled.
- Every call recorded in the MCP audit log.

## Reconciliation with the vendor portal catalogue
- Portal (2026-11-18 re-fetch) has 9 categories incl. VAS (Bus/DSTV/Gaming/SRD), How-to Guides(84). App SELL categories map to the portal's families; **SRD** and **Granary** are portal families not visible in the app's first screen (likely deeper/PAY or privileged) — not confirmed present here.
- The app is the **fulfilment** surface; the portal is the **orientation** surface. The CLI (`/root/bin/kazang`) is still `response_code 8` (stale `session_uuid 91f24cf9…`) — this app login does not refresh the bot's CLI session, so the rep still cannot quote prices through the sales pipeline until CLI re-auth.
