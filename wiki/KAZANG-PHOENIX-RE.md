# Kazang Phoenix (`net.kazang.phoenix`) — static RE: operator endpoints & offered products

**Scope / method (VERIFIED 2026-11-18, static/offline):**

- Installed on device: `package:/data/app/~~aeJHbb8mb-ppxfTndvmjLw==/net.kazang.phoenix-bHMeNVER_tlDOSDKxgkrsA==/base.apk` (via `/root/adb_main.sh shell pm path|dumpsys`).
- Local artifacts (identical builds): `/root/artifacts/spot/phoenix_base.apk` and `/tmp/opencode/kazang_phoenix.apk` — **SHA-256 `9171fe8862546d49ee4cc46cc74e4c7fdd32e4da3da9689d95179213fa14b108` (12,734,187 bytes)**. Extracted tree `/tmp/kazang/` (4 dex). Jadx output `/tmp/opencode/phoenix_jadx/sources/` (package `net.kazang.phoenix`, plus obfuscated `H8`, `n8`, `p268se`, `Zc`).
- Operator CLI `/root/bin/kazang` (334 lines, `kazang-cli/1.0`, `USER_AGENT` set, `CHANNEL="KazAndroid"`, `APP_VERSION="6.9.10"`) — its header states "API base (VERIFIED from jadx decompile of net.kazang.phoenix)" and it encodes the working request shapes.
- **No live API calls made.** Session is expired (`response_code 8`, F-064 / `wiki/KAZANG-REAUTH.md`), so the live product catalog cannot be fetched now; "products offered" below is from the app's dynamic-catalog contract + prior verified counts + the company taxonomy already in `wiki/KAZANG-PRODUCT-CATALOG.md`.

## Evidence corrections (DEFECT)

The earlier pasted RE report contained two transcription errors in its artifact evidence line:

| Field | Reported (wrong) | VERIFIED actual | Reproduction |
|-------|------------------|-----------------|--------------|
| Size | 13,093,092 bytes | **12,734,187 bytes** | `stat -c %s /root/artifacts/spot/phoenix_base.apk /tmp/opencode/kazang_phoenix.apk`; on-device `stat -c %s /data/app/~~aeJHbb8mb-ppxfTndvmjLw==/net.kazang.phoenix-bHMeNVER_tlDOSDKxgkrsA==/base.apk` |
| SHA-256 | `9171fe8862546d49ee4cc46cc74e4c7fdd32e4da9689d95179213fa14b108` (61 chars, missing `3da`) | **`9171fe8862546d49ee4cc46cc74e4c7fdd32e4da3da9689d95179213fa14b108`** (64 chars) | `sha256sum /root/artifacts/spot/phoenix_base.apk /tmp/opencode/kazang_phoenix.apk` |

Both local files are byte-identical to the on-device APK. The reported hash is an invalid SHA-256 length and is the real hash with the `3da` triplet dropped. The reported size matches no file anywhere (device, `/root/artifacts/spot/`, `/tmp/opencode/`, memory repo) — it was a transcription artifact, not a different build.

---

## 1) Base URL, transport, envelope

- **Base (VERIFIED, `H8/a.java`/`n8/a.java`, dex):** `https://api.kazang.net/apimanager/api_rest/v1/` (default; overridable to `<host>/apimanager/api_rest/v1/`). Root host `https://api.kazang.net`. Dex strings also show `https://pushy.kazang.net` and `https://loopback.kazang.net/v1/production/`.
- **Channel (VERIFIED, `data.remote.constants.Channel`):** `KAZANG_APP_STORE("KazAndroid")` (this app), plus `KazAndroidHms`, `KazPulse` (Sunmi), `KazIngenicoDX`, `KazTimpaX/9600/5300/Pro`, `KazTouchSides`, `KazValori`, `KazangPOS`, `KazangAndroid2`. `H8/a.java`/`n8/a.java` gate device capabilities by channel.
- **Request envelope (VERIFIED, `BaseRequest` / `BaseApiRequest`):** every request carries `session_uuid` (`@SerializedName("session_uuid")`), `request_reference`, `operator` in the JSON body. CLI sets `request_reference = epoch_ms`. `ApiParameterKeys` enum: `session_uuid`, `request_reference`, `previous_confirmation_number`, `product_id`, `operator`.
- **Response codes (VERIFIED, `ApiResponseCode`):** `0` Success, `7` NoSession, `8` InvalidSession, `4` APINotClient, `3` Unauthorized, `19` TransactionInProgress, `19-F` TransactionInProgressFailed, `41` AuthLockedOut, `188` BusSmartTapInvalidClientRegistration, `205` TotpAttemptsReached. (`ApiResponse` treats 7/8/4 as invalid-session, 3/41 as unauthorized.)

---

## 2) Operator endpoints / functions (VERIFIED from CLI + decompiled models/services; HTTP paths noted where explicit)

| Function (operator) | Endpoint / path | Request (key fields) | Notes |
|---|---|---|---|
| Login | POST `authClient` | username, operator, password, serial_number, channel, timestamp, client_version, client_device_name, client_device_serial, client_os_version, previous_confirmation_number, push_token | Returns session_uuid, session_id, status, balance. (`/root/bin/kazang login`; `authClient` in dex strings.) Session persisted client-side. |
| Product menu / catalog | POST `productMenu` | base envelope {session_uuid, operator, request_reference} | ProductMenuRequest extends BaseRequest. Returns balance + product_list{products[], categories[]} (CLI parses method,name,category,value,provider,privilegeLevelValue per product and flattens category products). This is how the operator is shown what to offer. |
| Load funds (Ozow Instant EFT, product 20066 "Ozow Instant EFT", cat Load Funds) | POST `requestPaymentURL` → POST `requestPaymentURLConfirm` | Step 1: {…, product_id:20066, msisdn, amount} (amount = rands×100 cents). Step 2: {…, product_id:20066, confirmation_number, previous_confirmation_number} (both = step-1 value) | Two-call flow: step 1 mints confirmation_number; step 2 triggers the backend to SMS the client an Ozow link and auto-tops-up the wallet on payment. Outward side effect: step 2 sends a real SMS/link — **owner-gated**. CLI implements this as `kazang loadfunds [--dry-run] <phone> <rands>` (dry-run stops after step 1). Flow/path names recorded as VERIFIED in MEMORY.md, PLAYBOOK.md, wiki/KAZANG-REAUTH.md, wiki/SALES-SYSTEM-UNIFICATION.md (from prior jadx of ConfirmationRequest / RetrofitProductService `@POST("{method}Confirm")`); the literal path strings are not present in this build's decompiled sources/dex. |
| Generic product execution ("buy/vend") | POST `/{method}` (direct) else fallback POST `/executeProduct` with `{"method": <method>, …}` | base envelope + method + product-specific params (key=value) | CLI buy: tries the product's method as the URL path, then `executeProduct`. `executeProduct`/`execute` appear in dex strings. The method comes from the catalog entry (see §3). |
| Balance | `getBalance` (dex string present) | — | Method string present in dex; exact request shape not recovered from this decompilation (no explicit Retrofit annotation found). |
| Multi-store / linked wallets | POST `getLinkedAccountList`, POST `pullFunds` | LoadWalletRequest, PullFundsRequest | RetrofitMultiStoreService (explicit `@POST` paths). Returns MultiStore / PullFundsResponse. |
| Account activation | POST `""` (dynamic) `activateClient`(ActivateClient), `sendCode`(ResendActivationCode) | ActivateClient / ResendActivationCode | RetrofitActivateAccountService uses empty `@POST("")` paths (endpoint determined at runtime/body), so the concrete paths are not recoverable from annotations here. |
| Bus ticketing (6 operations) | — (paths not annotated on interface) | per op (see below) | **BusTicketingApiService**: `getBusLocations`(BusLocationsRequest→BusLocationsResponse), `getBusTrips`(BusTripsRequest→BusTripsResponse), `getBusTripSummary`(BusSummaryRequest→BusSummaryResponse), `reserveBusTickets`(ReserveTicketRequest→ReserveTicketResponse), `payForBusTickets`(PayForBusTicketRequest→PayForBusTicketResponse), `payForBusTicketsConfirm`(PayForBusTicketConfirmRequest→ContentReadyResponse). Function names & request/response models VERIFIED; HTTP path strings not exposed by this interface's annotations. |
| Lotto (2 operations) | — (paths not annotated) | PlayLottoRequest / PlayLottoZambiaRequest → ContentReadyApiResponse | **LottoApiService**: `playLotto`, `playLottoZambia`. |
| Session end | — | — | CLI logout clears local session only (no server call in the CLI). |

**Generic execution/confirmation contract (VERIFIED, models):** `ConfirmationApiRequest` = `productId, confirmationNumber, bookingReference, previousConfirmationNumber` (+ envelope). `ContentReadyResponse` (implements `ContentReadyApiResponse`) is the rich step/result payload: `responseCode/Message`, `confirmationNumber/Message/Image`, `showDialog`, `dataImage`, `dataCaption/Description/Selection/Type/EntryType`, `defaultKeypad`, `min/maxLength`, `remember`, `interactiveDataChoices` & `interactiveDataInputs` (`DynamicInputParams`), `dataReferenceNumber`, `allowScan/Paste/Copy`, `hideSearch`, card/print flags, `svcData` (`SvcDetails[]`), `amount`, `encodedData` (magstripe), `footer`, `balance`, `openAppId/openAppPayload`, `methodName`, `parameters`, `productId`, `bookingReference`, QR fields — i.e. a multi-step interactive vend/confirm flow (choices, inputs, scan, card, print/receipt).

---

## 3) Products the operator is offered

- **Delivery model (VERIFIED):** products are **not hardcoded** in the APK; they are fetched dynamically via `productMenu` into `product_list{products[], categories[]}`. The operator UI renders these (`ui/main/product/list`, `ProductListWidget`, `loadFundsCategory` shortcut in `NavigationShortcuts`).
- **Product record (VERIFIED, `p268se/f` `ProductListItemUi` + CLI parsing):** `id` (long), `category`, `method` (execution key — the path/method used to vend), `privilegeLevelValue` (int), `value` (double), `priorityOrder`, `provider` (nullable), `name`, `imageUrl`, `autoPrint`, `isFavourite`, `parameters` (list), `cardPaymentOnly`, `autoCompleteParameters`. Operator privilege levels seen: `Operator`(1), `Report Viewer`(2) (`Zc/b`).
- **Last verified live catalog (RECORDED/VERIFIED-in-prior-notes, not re-fetchable now):** **248 products, 19 categories** (PLAYBOOK/KAZANG-REAUTH, 2026-11-17). Current session expired → live menu returns `response_code 8`, so the present list cannot be read without re-auth (`kazang_reauth.sh`, owner-gated).
- **Category taxonomy the app serves (RECORDED, company vendor guides — `wiki/KAZANG-PRODUCT-CATALOG.md`):**
  1. **Airtime & data** (MTN/MTC/Vodacom/Cell C/Telkom/Rain; local & global airtime, intl/MTN/MTC data bundles).
  2. **Vouchers** (1Voucher, BluVoucher, EasyLoad, OTT, Ringas, TooMuchWifi, Talk 360, K'NECT, Kazang Rewards).
  3. **Gaming & betting** (regulated: LottoStar, Supabets, Bet.co.za, 4ALL, Lotto, YesPlay — 16-digit PIN, non-refundable, escalation per vendor guide).
  4. **Bill payments & utilities** (Electricity/Eskom, DStv, EasyPay bills/traffic fines, Pay@, Coca-Cola, Makro).
  5. **Money transfer & cash** (Mukuru, Sikhona, Mama Money, MTN MoMo, Hello Paisa, EcoCash, Nedbank/Standard Bank Instant Money, TymeBank, Capitec Connect, VodaPay, SuperWallet; FICA/KYC Lite/Full).
  6. **Merchant & supplier** (Ozow Instant EFT, Kazang Pay, VCD, cashup, supplier payments BAT/Clover/Truda etc.).
  7. **Bus/travel** (Ticketpro, QuickBus, MyCiti) — aligns with the `BusTicketingApiService` operations.
  8. Device/ops (internal).
- **Customer-facing rule 13:** use generic product names only, never backend/provider/platform internals.

---

## 4) Limits / what's not fully recoverable from this static pass

- **HTTP paths not annotated** for `BusTicketingApiService`, `LottoApiService`, and `RetrofitActivateAccountService` (`@POST("")`) in this jadx build; their **operator functions and request/response types are known**, but the exact wire path strings for those specific calls are not exposed by annotations here (and `requestPaymentURL`/`executeProduct`/`authClient`/`productMenu` are partly known from CLI/dex, partly dynamic). I did **not** fabricate them.
- **Live catalog unavailable now** (session expired, `response_code 8`); products above are the contract + last-verified counts + vendor taxonomy, not a current menu dump.
- Decompilation source: existing jadx at `/tmp/opencode/phoenix_jadx` (java/jadx present but JAVA_HOME not set in this shell); findings cross-checked against dex strings.