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

**Gaming category** (`GAMING` header) — 10 products: **OTT**, Bet.co.za, LottoStar, BluVoucher, Marshalls, TabGold, Yesplay.bet, Steam, Uber, Easyload Gaming.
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
