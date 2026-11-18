# VAS App Product Map — live UI observation

**Built**: 2026-11-18 | **Source**: `net.kazang.phoenix` (Lesaka VAS) on the SM-S721B, read via the `device-control` MCP skill (`ui_snapshot`, observe/act gated) while the app was authenticated.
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

## PAY section
Header visible; contents below fold — not enumerated in this pass (INCONCLUSIVE, not "empty").

## Safety / method
- `act-enabled` flag touched only for `launch_app` and navigation taps; removed immediately → skill back to **observe-only**.
- Taps used ONLY on category tiles and a CANCEL button. Never tapped PURCHASE / SUBMIT / CONFIRM. No number or amount entered, no spend, no login credentials handled.
- Every call recorded in the MCP audit log.

## Reconciliation with the vendor portal catalogue
- Portal (2026-11-18 re-fetch) has 9 categories incl. VAS (Bus/DSTV/Gaming/SRD), How-to Guides(84). App SELL categories map to the portal's families; **SRD** and **Granary** are portal families not visible in the app's first screen (likely deeper/PAY or privileged) — not confirmed present here.
- The app is the **fulfilment** surface; the portal is the **orientation** surface. The CLI (`/root/bin/kazang`) is still `response_code 8` (stale `session_uuid 91f24cf9…`) — this app login does not refresh the bot's CLI session, so the rep still cannot quote prices through the sales pipeline until CLI re-auth.
