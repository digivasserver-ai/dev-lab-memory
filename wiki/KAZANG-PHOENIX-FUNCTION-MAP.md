# Kazang/Lesaka Phoenix — Function Map (static RE)

**Built**: 2026-11-19 | **Source**: jadx decompile `/tmp/opencode/phoenix_jadx/sources/` (101 `net.kazang.phoenix` Java files) + `strings` over the 4 dex in `/tmp/kazang/`. Complements `KAZANG-PHOENIX-RE.md` (endpoints/taxonomy) — this doc is the **function inventory** (what the app can do). **Internal only** (Rule 13).

## Evidence method (reproducible)
```bash
J=/tmp/opencode/phoenix_jadx/sources/net/kazang/phoenix
find "$J" -name '*.java' | wc -l                    # 101
find "$J" -type d | sed 's#.*/ui/##' | sort -u      # UI areas below
strings /tmp/kazang/classes*.dex | grep -iE '^(authClient|productMenu|...)' | sort -u
```
Base URL (VERIFIED prior): `https://api.kazang.net/apimanager/api_rest/v1/`; channel `KazAndroid`.

## 1. API / service functions (from dex strings + decompiled interfaces)

### Authentication & session
- `authClient` / `AuthClient` — login, returns session_uuid, balance
- `activateClient` / `activateClientResponse` — account activation
- `authenticate`, `authenticationFlowType`, `authTokenType`
- `SessionRequestValidator`, `ReferenceNumberService` / `DefaultReferenceNumService` — request reference generator (`currentRequestReference`, `generateRequestReference`)

### Product / vending
- `productMenu` — catalog fetch (`product_list{products[],categories[]}`)
- `getProducts` / `getProductById` / `getProductId` — local product lookup
- `executeProduct` / `executeProductWithParameters` (`ExecuteProductRequest(method=...)`) — vend
- `requestPaymentURL` (+ Confirm) — Ozow Instant EFT funding (product 20066)
- `getPaymentOptions` / `setPaymentOptions` / `paymentOptions`
- `getBusinessStatus` / `businessStatus`
- `confirm` / `confirmationNumber` / `confirmationCode` / `confirmationMessage` / `confirmationReceipt` / `confirmationImage` / `confirmationProcessJob` — multi-step confirm flow
- `confirmationNFCResponse` / `confirmationPayByCardView` — NFC/card payments
- `shouldLoadVoucher`, `addProduct` — voucher handling

### Balance / multi-store / wallet
- `getBalance`
- `getLinkedAccountList` / `isLinkedWallet` — multi-store
- `pullFunds` — linked-wallet transfer
- `getBranchCodes` / `branchCode` / `branchCodes` — banking branch lookup
- `banking` model (selfserviceonboarding/model/banking/response/BranchCodesResponse)

### Bus ticketing (9 decompiled files + dex strings)
- `getBusLocations`, `getBusDestinations`, `getBusDepartures`, `getBusTrips`, `getBusTripSummary`, `getBusType`
- `reserveBusTickets`, `payForBusTickets`, `payForBusTicketsConfirm`
- Bus **smart tap**: `getBusTapLocations`, `payForBusTapTickets`, `payForBusTapTicketsConfirm`
- `busSmartTapApiService`, `busSmartTapRepository`, `busSmartTapRegistrationJob` — tap registration
- UI: `busTicketingSearchView`, `busTicketingBusTripListView`, `busTicketingReserveTicketView`, `busTicketingSummaryView`, `busSmartTapPurchaseTicketView`, `busSmartTapSelectBusTripView`, `busSmartTapTicketListingView`

### Lotto (regulated)
- `playLotto`, `playLottoZambia`
- `playLottoSelfPick`, `playLottoDailySelfPick`, `playLottoZambiaSelfPick`
- `LottoApiService` ( Retrofit, path not annotated )

### QR / document
- `getQrCodeDisplay`, `getQrCodeImageString`, `getQrCodePrint`, `getQrCodeToDisplay`, `getQrCodeToPrint`
- `QRCode` ( data/remote/dto/QRCode ), `qrScannerView` — barcode scanner UI

### Self-service onboarding / sync
- `syncProfile` / `SyncRequest` / `SyncResponse` ( data/remote/selfserviceonboarding/model/syncprofile )
- `getSettingsSync`, `getSettingsAsync`, `getSync`, `getAllSync`, `putSync`, `editSync`, `syncContext` — settings/profile sync
- `getFCMTokenSync` — push notification token
- `updateCoordinates` / `coordinates` / `loadWithCoordinates` — geo update
- `accountHistoryListView` / `isAccountHistory` — transaction history

### Activation / registration UI
- `activateAccountService`, `activateAccountView`, `activateButton`, `sendCode`
- `auth/register/` + `accounttype/` + `signup/` — new vendor registration flow

### Other
- `openProductScreen`, `productListView`, `productView`
- `openAppId`/`openAppPayload` (from prior RE) — external app handoff
- `asyncOperationComplete`, `confirmationProcessJob` — background jobs

## 2. UI areas (decompiled `ui/` tree)
`auth` (activateaccount, register/accounttype/signup), `common/widget`, `main` (barcodescanner, device, document, multistore, openapp, product/list), `notification`, `util/navigation`.

## 3. What this means for the lab
- The FIRST RE pass documented ~10 endpoints; this function map adds **bus smart-tap, QR display/print, self-service onboarding/sync, FCM token, geo coordinates, lotto self-pick variants, NFC/card confirm** — capabilities the app has that our CLI (`/root/bin/kazang`) does not currently expose.
- These are **operator-app functions**, not all available via the CLI/API the rep uses. Use this map to decide what is worth exposing next (e.g. QR voucher display, bus smart-tap) — do NOT assume CLI support.
- `productMenu`/`requestPaymentURL`/`executeProduct` remain known from CLI/dex, not literal annotated paths (keep the §4 caveat from `KAZANG-PHOENIX-RE.md`).

## Limits
- jadx resolved only 101 named `net.kazang.phoenix` classes; the rest of the 8,908-file tree is obfuscated (`A`, `B4`, `F0`, …) — method names there are mostly unreadable, so this list is from readable classes + dex strings.
- No dynamic instrumentation (Frida absent in proot); runtime behavior VERIFIED only for the functions the lab has exercised (login, productMenu, executeProduct via CLI; UI screens via device-control snapshots).
