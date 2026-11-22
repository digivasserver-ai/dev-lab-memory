# Products & Flows — End-to-End (what we offer → checkout)

**Built 2026-11-21.** Single source for the sales side: the full catalogue we actually hold, what to
collect per family, and where the end-to-end flow currently stops. Rule 13: generic names to
customers; this page is internal.

## 0. The numbers (VERIFIED live 2026-11-19, `response_code 0`, balance R0.01)

| level | count |
|---|---|
| top-level categories | 19 (Airtime, Data, Electricity, DStv, Gaming, Global Airtime, 4Connect Airtime, 4ALL Voucher, Bus Travel Booking, Money Send, Load Funds, Pay Suppliers, Bill Payments, Lesaka Transfer, Lesaka Pay Advance, SuperWallet, QR Payment Links, Reports, Security) |
| sub-categories | **107** |
| products | **1,119** |
| vend methods in the API surface | **125** (each with a parameter schema) |

⚠️ **Update 2026-11-22: the session is LIVE again** (`response_code 0`, `session_uuid 4d9c8fcd…`,
balance **R0.00**, **251 products / 19 categories** as counted by `kazang menu`; full tree snapshot
saved to `/root/artifacts/kazang/full_catalog_summary_20261122.txt`). Re-auth is now self-healing
via `/root/kazang_creds_set.sh` + `/root/bin/kazang_autoauth.sh`, so this page no longer describes a
blocked system — but re-run `kazang_product_menu` on the day of quoting, because the catalog
changes without notice (25 Nov count differs from the Nov-19 export: 251 vs 248 at the top level,
so the deeper tree will differ too).

## 1. Families → what sits under each (107 sub-categories, mapped)

| Customer-facing family | Sub-categories (count) | Products |
|---|---|---|
| **1 Airtime** | 4Connect (28), C-Connect (12), Capitec Connect (13), Cell-C (10), Direct Airtime (4), Global Airtime (12), KNECT/SHOPRITE (4), MTN (12), RINGAS (19), Talk360 (12), Telkom Mobile (7), Telkom Pinless (44), Telkom World Call (3), Vodacom (8), + country airtime: Kenya/Malawi/Mozambique/Zimbabwe/DStv Zim (12) | 206 |
| **2 Bills & Utilities** | Electricity (8), Electricity Vouchers (7), DStv (1), Pay@ (16), Bill Payments (1), EasyPay (20), UniPay (14), Pay Suppliers (138), + supplier/wholesale/liquor (Ultra Liquors 72, Vhembe 13, Clover, Coca-Cola, Heineken, Makro…) | 309 |
| **3 Vouchers** | OTT (11), 4ALL (13), BluVoucher (1), Easyload (2), Easyload Gaming (18), Ikeja (9), Kazang Topup (8), Makro (4), Steam (3) | 99 |
| **4 Data** | MTN Bundle/Pinless/Social/Social Bundle/Voice (131), Telkom Bundle/Social/Social Bundle/Voice (94), Vodacom Bundle/Pinless/Social/Social/Voice (72), Cell-C Bundle/Pinless/Social/Voice (89), TooMuchWifi (9), Lycamobile (2) | 397 |
| **5 Bus & Travel (Kazang)** | Bus Travel Booking (1), Bus Ticket Payments (7) | 8 |
| **6 Crypto** | not a Kazang product — bought **with 1Voucher** (SOL/USDT/USDC, R270–R5000) and cashed out to FNB eWallet | — |
| **7 Cash Out & Money Send** | Money Send (8), Mukuru (1), Sasai (2), Lesaka Transfer (2), Lesaka Pay Advance (2), SuperWallet — Super Settle/Cashup (4), VodaPay (1), Partners (8) | 28 |
| **8 Load Funds (payment in)** | Load Funds (13), Bank Deposit (4), QR Payment Links (3) | 20 |
| **9 Gaming & Betting (18+)** | Bet.co.za (9), LottoStar (9), Yesplay (9), TabGold (5), Marshalls (1) | 23 |
| **Wider range (MiniPay, separate rail)** | Flights, Stays, Gift cards, eSIM, mobile top-up, data bundles — paid in crypto | see `minipay-onramp` |

## 2. What to collect per family (from the live API parameter schemas)

| Family | Collection fields (API params) | Method | Notes |
|---|---|---|---|
| Airtime voucher | denomination (`amount` for Any-Amount) | `buyVoucher` / `buyAnyAmountVoucher` | redeem later with `redeemVoucher` (pin) |
| Direct / pinless airtime | **msisdn + amount** | `directRechargeAirtime` | amount is user-entered — no fixed denominations |
| Data | **msisdn** | `directRechargeData` | bundles are priced products (voucher form) |
| Electricity | **meter_number + amount** | `buyElectricity` | `reissueElectricity`, `reprintElectricity`, blind-vend variant exist |
| DStv | account/smartcard `number` (+ change package) | `dstvAccountPayment` / `dstvVariableAmountPayment` / `dstvChangePackage` | |
| Pay@ / bills | `account_number` / `identifier` | `payAtBillPayment`, `blueLabelBillPayment`, `momentBillPayment` | |
| Supplier / wholesale | `customer_account_number (+ amount)` | `makePaymentFor*` | e.g. Clover, Ultra Liquors |
| Bus | route/date/passenger + amount | `makePaymentFor*` | UI-driven in the app |
| Gaming voucher (18+) | denomination | `buyVoucher` | non-refundable; disclose 18+ |
| Crypto buy | asset + R270–R5000 | 1Voucher → wallet | 5% fee when paying with 1Voucher |
| Money send | recipient details (varies: `order_reference`/`customer_account_number`/`reference_number`/`voucher_number + user_pin`) | per provider | **never collect PINs in chat** — escalate |
| Cash-out | `voucher_number + user_pin` (Std Bank) | `standardBankInstantMoneyRedeem` | escalate to owner/device UI |
| Load funds | **reference + amount (+ payment_reference / fee)** | `vendorCashDeposit`, `vendorCashDepositWithFee`, `vendorCashDepositQR`, `requestPaymentURL` (Ozow) | the customer supplies the reference |

## 3. End-to-end flow → where it stops today

```
1  greeting (Sawubona once)                WORKS — plain-text canonical welcome
2  family pick (numbered menu)             WORKS — 9 families incl. Travel & Digital Goods
3  sub-department (Airtime/Data/Vouchers/…) WORKS — drill-down scripted
4  provider/network                        WORKS — 14 airtime providers / 9 data providers / global
5  denomination / bundle                   WORKS — LIVE catalog (251 products / 19 categories, rc 0)
6  collect recipient/account details       WORKS — schema table above
7  cart summary + explicit confirm         WORKS — repeat item, details, amount, total
8  payment method                          WORKS — Ozow / EFT-eWallet / bank deposit / 1Voucher / crypto
9  link + reference                        ⚠ PARTIAL — Ozow step 1 works; step 2 (SMS) owner-gated
10 balance actually rises                  ⚠ NEEDS FUNDS — wallet R0.00; act gate ON, session live
11 vend (POST /{method})                   READY — act flag set; needs balance + explicit owner go
12 confirm (POST /{method}Confirm)         READY — act flag set; same
13 receipt / delivery to customer           WORKS once 11-12 clear
```

**What the sales side is missing (fix list):**
1. **Live catalog access** — the single blocker. Re-auth (`/root/kazang_reauth.sh`) restores steps 5,
   10-13 for all Kazang families.
2. **A cached price/denomination table per family** so step 5 can be answered from the snapshot with an
   explicit "verify live" caveat instead of "let me confirm" every time.
3. **Flash op-level endpoints** — hosts are known (`rb-auth-gateway.flash.co.za`, `rb-api-gateway…`),
   operation paths are not; needed before Flash can be offered as an alternate rail.
4. **MiniPay flight/gift-card prices and fees** — UI is mapped, pricing and the 5% crypto-purchase fee
   stack are not verified; never quote a figure.
5. **Ozow bank compatibility list** (owner-held) — customers ask "my bank isn't there".
6. **Four Flash bank accounts + reference format** (owner-held).

## 4. Payment methods — both directions, mapped from the live API

### 4a. Payment IN (how the customer funds us) — Load Funds

| Method | App UI name | API method + params | Notes |
|---|---|---|---|
| **Ozow Instant EFT** | Ozow Instant EFT | `requestPaymentURL` (**msisdn, amount**) → `requestPaymentURLConfirm` | 2-step: step 1 mints a confirmation number, step 2 sends the SMS link. **Product 20066.** Step 2 is owner-gated (real SMS). |
| **Cash deposit (any retail)** | Bank Deposit / Boxer / Builders Warehouse / Cambridge / Game / Jumbo / Lewis / Makro / Pick N Pay / Rhino / Shield / Woolworths | `vendorCashDeposit` (**reference, amount, payment_reference**) | **A reference is mandatory.** This is where the 10% admin fee on an incorrect reference bites. |
| Cash deposit with fee | (same 13 tiles) | `vendorCashDepositWithFee` (**reference, amount, fee, payment_reference**) | explicit fee field |
| Cash deposit via QR | QR Payment Links | `vendorCashDepositQR` (**amount, payment_reference**) | QR variant — **no reference field**, so say "scan and keep the reference" |
| **EasyPay** | EasyPay | `getEasyPayDepositNumber` → returns a deposit number | customer pays the returned number at any EasyPay kiosk |
| **EFT / eWallet into MiniPay** | (separate platform) | customer EFT/eWallet → MiniPay wallet | owner-recorded; rails/reference UNVERIFIED |
| **1Voucher** | 1Voucher | buy → `redeemVoucher` (pin) | 5% fee when paying this way |
| **Crypto** | (separate platform) | customer's own USDT/USDC/USDm | 5% on crypto purchases |

### 4b. Payment OUT (cash-out / money send) — the rep NEVER collects these in chat

| Method | App UI name | API method + params | Rule |
|---|---|---|---|
| **Standard Bank Instant Money** | Standard Bank Instant Money | `standardBankInstantMoneyRedeem` (**voucher_number, user_pin**) | **PIN required — device UI / owner only.** Never ask in chat. |
| **Nedbank Cash Send** | Nedbank Cashout | `nedbankCashOut` (**voucher_number, voucher_pin**) | same |
| **MTN SA MoMo** | MTN SA MoMo | `mtnSaCashOut` (msisdn, amount), `mtnSaCashIn`, `mtnSaCashOutApproval` (cash_transaction_id, msisdn, amount) | |
| **EcoCash** | — | `sendMoneyEcoCash` (order_id), `queryEcoCash` (order_id) | |
| **Mama Money** | Mama Money | `mamaMoneyPayment` (order_reference, amount) | |
| **Hello Paisa** | Hello Paisa | `helloPaisaPayment` (customer_account_number) | |
| **Home Remitt** | Home Remitt | `homeRemittPayment` (reference_number) | |
| **Sasai** | Sasai Money Transfers | (2 products in catalogue) | |
| **Mukuru** | Mukuru Money | (1 product in catalogue) | |
| **Crypto → bank** | FNB eWallet | wallet → bank | **10% fee**, owner-recorded |

**Security rule (hard):** every cash-out method above takes either a `voucher_pin` or a `user_pin`.
The rep must **never** ask a customer for a PIN in chat — that is a device-UI/owner action. Say "I'll
guide you through it" and escalate.

## 5. Where the data lives

| what | where |
|---|---|
| live catalogue snapshot (prices, ids, methods) | `/root/artifacts/kazang/full_catalog_summary.txt`, `/root/artifacts/kazang/live_catalog_20261119.json` |
| API surface + param schemas | `live_catalog_20261119.json` → `methods` (125) |
| endpoint map (44 paths + 4 vend patterns) | `wiki/KAZANG-ENDPOINT-MAP.md`, tool `kazang_endpoints` |
| money rails, fees, funding | `wiki/MONEY-MOVEMENT-RAILS.md` |
| wider-range platform (flights/gift cards/eSIM) | `wiki/MINIPAY-ONRAMP.md` |
| Kazang app product map (UI truth) | `wiki/VAS-APP-PRODUCT-MAP.md` |
| rep prompt / feed tail | both reference this page |