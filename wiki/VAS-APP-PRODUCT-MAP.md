# VAS App Product Map — live UI observation

**Built**: 2026-11-18 (extended same day) | **Source**: `net.kazang.phoenix` (Lesaka VAS) on the SM-S721B, read via the `device-control` MCP skill (`ui_snapshot`, observe/act gated) while the app was authenticated.
**Purpose**: the actual products the operator app offers, mapped from the live UI — complements the owner's vendor-portal catalogue (`KAZANG-PRODUCT-CATALOG.md`) with on-device truth. **Rule 13**: generic product names to customers; this doc is internal.

## Balance & state (at capture)
- App wallet balance: **R0,01**
- Home has two sections: **SELL** and **PAY** (PAY below fold).
- Bottom navigation: Home / Favourites / History / Users.
- Navigation drawer + Add Funds button + product search bar at top.
- **Wake lock verified (2026-11-19 07:19Z)**: App brought to foreground via `am start -n net.kazang.phoenix/.ui.startup.StartupActivity`. Screen state `mWakefulness=Awake`. Screenshot saved: `/root/artifacts/kazang/kazang_wake_20261119_071940.png`. PID 13698. App is logged in and active, all 9 SELL categories visible.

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

## Live catalog — exact prices (VERIFIED 2026-11-19, re-auth successful, response_code 0)

### MTN Airtime Vouchers (exact prices)
- R2.0 (id=4396, method=buyVoucher)
- R5.0 (id=673, method=buyVoucher)
- R10.0 (id=244, method=buyVoucher)
- R15.0 (id=243, method=buyVoucher)
- R20.0 (id=5690, method=buyVoucher)
- R30.0 (id=245, method=buyVoucher)
- R50.0 (id=5899, method=buyVoucher)
- R60.0 (id=246, method=buyVoucher)
- R100.0 (id=5294, method=buyVoucher)
- R129.0 (id=5691, method=buyVoucher)
- R149.0 (id=5692, method=buyVoucher)
- R180.0 (id=3980, method=buyVoucher)

### MTN Voice Bundles (exact prices)
- 5min All-Net-Voice Daily - R3.50 | R3.5 (id=7050)
- On-Net Voice 1d 55min - R5 | R5.0 (id=7283)
- 30min All-Net-Voice Daily - R10 | R10.0 (id=6667)
- 60min All-Net-Voice Daily - R12 | R12.0 (id=6668)
- 120min All-Net-Voice Daily - R20 | R20.0 (id=6669)
- 70min All-Net-Voice Weekly - R30 | R30.0 (id=6670)

### OTT Vouchers (exact prices)
- Any Amount | R0.0 (id=6734, method=buyAnyAmountVoucher)
- R5 | R5.0 (id=4577, method=buyVoucher)
- R10 | R10.0 (id=4543, method=buyVoucher)
- R20 | R20.0 (id=6047, method=buyVoucher)
- R30 | R30.0 (id=4578, method=buyVoucher)
- R50 | R50.0 (id=4544, method=buyVoucher)
- R100 | R100.0 (id=4545, method=buyVoucher)
- R200 | R200.0 (id=6247, method=buyVoucher)
- R300 | R300.0 (id=6248, method=buyVoucher)
- R500 | R500.0 (id=4834, method=buyVoucher)
- R1000 | R1000.0 (id=4835, method=buyVoucher)

### 4Connect Airtime (exact prices)
- 4Connect R2 | R2.0 (id=7599)
- 4Connect R5 | R5.0 (id=7600)
- 4Connect R10 | R10.0 (id=7601)
- 4Connect R12 | R12.0 (id=7602)
- 4Connect R15 | R15.0 (id=7603)
- 4Connect R20 | R20.0 (id=7604)
- 4Connect R25 | R25.0 (id=7605)
- 4Connect R29 | R29.0 (id=7606)
- 4Connect R30 | R30.0 (id=7607)
- 4Connect R35 | R35.0 (id=7608)
- 4Connect R50 | R50.0 (id=7609)
- 4Connect R55 | R55.0 (id=7610)
- 4Connect R60 | R60.0 (id=7611)
- 4Connect R70 | R70.0 (id=7612)
- 4Connect R75 | R75.0 (id=7613)
- 4Connect R80 | R80.0 (id=7614)
- 4Connect R85 | R85.0 (id=7615)
- 4Connect R100 | R100.0 (id=7616)
- 4Connect R110 | R110.0 (id=7617)
- 4Connect R129 | R129.0 (id=7618)
- 4Connect R149 | R149.0 (id=7619)
- 4Connect R150 | R150.0 (id=7620)
- 4Connect R180 | R180.0 (id=7621)
- 4Connect R200 | R200.0 (id=7622)
- 4Connect R250 | R250.0 (id=7623)
- 4Connect R275 | R275.0 (id=7624)
- 4Connect R500 | R500.0 (id=7625)
- 4Connect R1000 | R1000.0 (id=7626)

### Vodacom Airtime (exact prices)
- R2 | R2.0 (id=3972)
- R5 | R5.0 (id=3703)
- R10 | R10.0 (id=4117)
- R12 | R12.0 (id=234)
- R29 | R29.0 (id=247)
- R55 | R55.0 (id=250)
- R110 | R110.0 (id=677)
- R275 | R275.0 (id=3981)

### Telkom Mobile (exact prices)
- R5 | R5.0 (id=4119)
- R10 | R10.0 (id=4096)
- R20 | R20.0 (id=4097)
- R30 | R30.0 (id=4098)
- R50 | R50.0 (id=4477)
- R100 | R100.0 (id=4478)
- R250 | R250.0 (id=4479)

### Cell-C (exact prices)
- R5 | R5.0 (id=236)
- R10 | R10.0 (id=237)
- R20 | R20.0 (id=6257)
- R25 | R25.0 (id=238)
- R30 | R30.0 (id=6252)
- R35 | R35.0 (id=251)
- R50 | R50.0 (id=657)
- R70 | R70.0 (id=4116)
- R100 | R100.0 (id=4853)
- R150 | R150.0 (id=3983)

### Direct Airtime (pinless, amount is user-entered)
- Vodacom Pinless Airtime | method=directRechargeAirtime | provider=Vodacom Pinless (id=4208)
- Telkom Pinless | method=directRechargeAirtime | provider=Telkom Mobile Pinless Airtime (id=4211)
- MTN Pinless Airtime | method=directRechargeAirtime | provider=MTN Pinless (id=4209)
- Cell-C Pinless Airtime | method=directRechargeAirtime | provider=Cell-C Pinless (id=4210)

### Load Funds (exact methods)
- Ozow Instant EFT | method=requestPaymentURL | id=20066
- Boxer Deposit | method=getEasyPayDepositNumber | id=20128
- Builders Warehouse Deposit | method=getEasyPayDepositNumber | id=20132
- Cambridge Deposit | method=getEasyPayDepositNumber | id=20135
- EasyPay | method=getEasyPayDepositNumber | id=20125
- Game Deposit | method=getEasyPayDepositNumber | id=20131
- Jumbo Deposit | method=getEasyPayDepositNumber | id=20133
- Lewis Deposit | method=getEasyPayDepositNumber | id=20129
- Makro Deposit | method=getEasyPayDepositNumber | id=20130
- Pick N Pay Deposit | method=getEasyPayDepositNumber | id=20126
- Rhino Deposit | method=getEasyPayDepositNumber | id=20134
- Shield Deposit | method=getEasyPayDepositNumber | id=20136
- Woolworths Deposit | method=getEasyPayDepositNumber | id=20127

### Gaming Products (exact prices, 18+ regulated)
- [Bet.co.za] R5 R5.0, R10 R10.0, R20 R20.0, R30 R30.0, R50 R50.0, R100 R100.0, R200 R200.0, R500 R500.0, R1000 R1000.0
- [LottoStar] R5 R5.0, R10 R10.0, R20 R20.0, R30 R30.0, R50 R50.0, R100 R100.0, R200 R200.0, R500 R500.0, R1000 R1000.0
- [TabGold] R10 R10.0, R30 R30.0, R50 R50.0, R100 R100.0, R500 R500.0
- [Yesplay.bet] R5 R5.0, R10 R10.0, R20 R20.0, R30 R30.0, R50 R50.0, R100 R100.0, R200 R200.0, R500 R500.0, R1000 R1000.0
- [Steam] R80 R80.0, R150 R150.0, R250 R250.0
- [Uber] R50 R50.0, R100 R100.0, R200 R200.0
- [Easyload Gaming] R2 R2.0, R5 R5.0, Airtime - Ringas R10 R10.0, R12 R12.0, R15 R15.0, R20 R20.0, R25 R25.0, R29 R29.0, R30 R30.0, R35 R35.0, R50 R50.0, R55 R55.0, R60 R60.0, R100 R100.0, R110 R110.0, R150 R150.0, R180 R180.0, R250 R250.0
- [Marshalls] R1000 R1000.0
- [BluVoucher] BluVoucher Any Amount R0.0

### Global Airtime (country list)
Bangladesh, DRC, Ethiopia, Kenya, Malawi, Mozambique, Nigeria, Pakistan, Somalia, Zimbabwe, 150+ Countries, Data Bundles

### Balance: R0.01 | Total: 1119 products / 107 sub-categories
### Full catalog: /root/artifacts/kazang/live_catalog_20261119.json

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

**Buy Crypto — OWNER CORRECTION (RECORDED/OWNER 2026-11-19 22:31Z):** crypto (SOL, USDT, USDC) is a product family the owner wants offered. It is **paid for with 1Voucher**, with a **minimum of R150 and a maximum of R5000** per purchase. So 1Voucher is both a general payment rail AND specifically the way to pay for crypto; the R150–R5000 range applies to the crypto purchase, NOT to 1Voucher generally. The rep must state these bounds when a customer asks to buy crypto, and never invent a rate or price — confirm live. This is owner-declared intent; there is no verified Kazang/1Voucher crypto-vending function mapped yet, so the rep must say "let me confirm" on availability rather than promise fulfilment.

**Customer-facing payment methods — OWNER-DEFINITIVE (RECORDED/OWNER 2026-11-19 22:23Z):**
The owner states our payment methods are:
1. **Ozow link** (Instant EFT; the live links observed were `pay.ozow.io/...` — "owzo.link" in the owner's note refers to this Ozow payment link)
2. **Standard Bank Instant Money**
3. **Nedbank Cash Send** (the app tile is labelled "Nedbank Cashout" — same rail, owner uses the "Cash Send" name)
4. **1Voucher** (voucher-based funding/payment; also appears in the Gaming product list)

These are the methods to offer customers and to describe in the rep's guided flow. Note the naming variants (Cash Send vs Cashout, Ozow link vs "owzo.link") so the rep recognises either. Rules unchanged: never invent a price, never confirm payment until the balance actually rises, never ask for PIN/card/CVV/OTP, no spend without owner go.

**Money-transfer redemption as a payment/funding method (RECORDED/OWNER 2026-11-19):** the owner states **Standard Bank Instant Money redemption** and **Nedbank Cashout** ADD to the Kazang wallet balance — treat them as payment/funding methods alongside the deposits above. Live catalog confirms both (`nedbankCashOut` cat `Money Send` val 0.0; `standardBankInstantMoneyRedeem` in prior RE). NOTE: prior RE (`SALES-SYSTEM-UNIFICATION.md`:103-111) recorded these as wallet-DEBITING payouts — conflict flagged; verify with `kazang session` before/after the next real transaction. Internal only, never quoted to customers (Rule 13).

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
