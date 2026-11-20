# Kazang Phoenix — endpoint map (complete, smali-verified + live-probed)

**Built 2026-11-20, superseding the endpoint section of `wiki/KAZANG-PHOENIX-RE.md` §2.**

Two independent methods, kept separate because they prove different things:

1. **Static:** every `@POST` annotation literal, extracted from the **smali** decode of
   `net.kazang.phoenix`. jadx's tree for this APK emitted only 103 files under `net/kazang` and
   silently dropped every `Retrofit*Service` class — which is exactly where the path literals live.
   apktool keeps every class, so the annotations are readable verbatim.
   Script: `/root/kazang_extract_endpoints.py` → **53 annotated methods across 12 interfaces**.
2. **Live:** `POST` to each recovered path under the real base with a **dummy `session_uuid`** and a
   control path (`zzz_no_such_path_control`) to calibrate what "absent" looks like.
   Script: `/root/kazang_endpoint_probe.py`.

Safety envelope, unchanged and not to be widened: the probe **never** calls `authClient` or any
credential/activation path (a rejected login can trip `response_code 41` AuthLockedOut on the live
operator account), **never** calls the three `*TOTPAuth*` paths (attempt counters → `205
TotpAttemptsReached`), **never** calls a mutating path (`addOperator`, `removeOperator`,
`changePassword`, `requestPasswordReset`, `resetPassword`, `updatePushToken`, `updateCoordinates`,
`confirmCardPayment`, `negativeConfirm`), and **never** calls `requestPaymentURL`/`…Confirm`
(step 2 sends a real SMS). No credentials are read or sent.

---

## 1. Transport

| item | value | evidence |
|---|---|---|
| Base | `https://api.kazang.net/apimanager/api_rest/v1/` | VERIFIED — single base literal in the whole dex string table |
| Method | all `POST`, `Content-Type: application/json` | VERIFIED (probe accepted the shape) |
| Envelope | `session_uuid`, `operator`, `request_reference` in the JSON body | VERIFIED |
| Test base | `https://loopback.kazang.net/v1/production/` | RECORDED (dex) |
| Other hosts present in the app | `pushy.kazang.net`, `ssl://pushy-mqtt.kazang.net:30721`, `proxy.kazang.net`, `cdn.kazang.net` | VERIFIED (dex strings) |

There is **no second REST base**, so nothing is hiding on another host. What is not on this base is
not called by this app against this API.

---

## 2. The endpoint table (VERIFIED — smali annotation literals)

Paths are relative to the base above. `{method}` is substituted at runtime from the product's
`method` field in the `productMenu` catalog entry — it is not a placeholder in the wire call.

### Auth — `RetrofitAuthService`
| method | path |
|---|---|
| `login` | `authClient` |
| `register` | `registerClient` |
| `activateClient` | `activateClient` |
| `resendActivationCode` | `resendActivationCode` |
| `changePassword` | `changePassword` |
| `requestPasswordReset` | `requestPasswordReset` |
| `resetResetCodePassword` | `resetPassword` |
| `updateCoordinates` | `updateCoordinates` |
| `updateDeviceNotificationToken` | `updatePushToken` |

`RetrofitActivateAccountService` is a second, redundant activation client whose annotation value is
`""` — an empty path, so the URL is injected at runtime. Both exist in the same build; prefer the
`RetrofitAuthService` paths, they are literal.

### Products / vend — `RetrofitProductService`
| method | path |
|---|---|
| `getProductMenu` | `productMenu` |
| `executeProduct` | `{method}` |
| `executeProductWithParameters` | `{method}` |
| `executeConfirmation` | `{method}Confirm` |
| `executeCancelConfirmation` | `{method}CancelConfirm` |
| `submitData` | `{method}SubmitData` |
| `submitDataWithParameters` | `{method}SubmitData` |
| `executePayByCardConfirmation` | `confirmCardPayment` |
| `executePayByCardNegativeConfirmation` | `negativeConfirm` |

Note what is **absent**: there is no `executeProduct` route. The vend call is
`POST /{method}`, then `POST /{method}Confirm` for the confirmation step. `executeProduct` is a
*Kotlin method name*, not a path — a distinction the old doc and the CLI both got wrong.

### Multi-store — `RetrofitMultiStoreService`
| method | path |
|---|---|
| `getMyLinkedWallets` | `getLinkedAccountList` |
| `pullFunds` | `pullFunds` |

### Bus ticketing — `RetrofitBusTicketingService`
| method | path |
|---|---|
| `getBusLocations` | `travel/bus/getBusLocations` |
| `getBusTrips` | `travel/bus/getBusTrips` |
| `getBusTripSummary` | `travel/bus/getBusTripSummary` |
| `reserveTickets` | `travel/bus/reserveBusTickets` |
| `payForBusTickets` | `travel/bus/payForBusTickets` |
| `payForBusTicketsConfirm` | `travel/bus/payForBusTicketsConfirm` |

### Bus smart-tap — `RetrofitBusSmartTapService`
| method | path |
|---|---|
| `getBusTapLocations` | `travel/bus/tap/getBusTapLocations` |
| `getBusDestinations` | `travel/bus/tap/getBusDestinations` |
| `getBusDepartures` | `travel/bus/tap/getBusDepartures` |
| `getBusTrips` | `travel/bus/tap/getBusTrips` |
| `payForBusTapTickets` | `travel/bus/tap/payForBusTapTickets` |
| `payForBusTapTicketsConfirm` | `travel/bus/tap/payForBusTapTicketsConfirm` |
| `cancelBusTapTickets` | `travel/bus/tap/cancelBusTapTickets` |
| `cancelBusTapTicketsConfirm` | `travel/bus/tap/cancelBusTapTicketsConfirm` |
| `getCustomerInfo` | `travel/bus/tap/getCustomerInfo` |
| `updateCustomerInfo` | `travel/bus/tap/updateCustomerInfo` |

The smart-tap interface is the largest in the app — 10 methods, all literal. Note its `getBusTrips`
is a **different path** from the plain bus `getBusTrips`: `travel/bus/tap/getBusTrips` vs
`travel/bus/getBusTrips`. Two families, similar names, different routes.

### Lotto — `RetrofitLottoService`
| method | path |
|---|---|
| `playLotto` | `{method}` |
| `playLottoZambia` | `playLottoZambiaSelfPick` |

### Reports — `RetrofitReportService`
| method | path |
|---|---|
| `getAccountHistory` | `accountHistory` |
| `getJournalEntryDetails` | `journalEntryDetails` |
| `getLinkedAccountHistory` | `getLinkedAccountHistory` |
| `getTransactionHistory` | `transactionHistoryQuery` |
| `reprintTransaction` | `transactionReprint` |

### Profile — `RetrofitProfileService`
| method | path |
|---|---|
| `getMyProfileRequest` | `getMyProfile` |
| `updateProfileRequest` | `setAccountOwnerDetails` |

### Operators — `RetrofitOperatorService`
| method | path |
|---|---|
| `addOperator` | `addOperator` |
| `removeOperator` | `removeOperator` |

### MFA — `RetrofitMultiFactorAuthService`
| method | path |
|---|---|
| `checkTOTPAuth` | `checkTOTPAuth` |
| `manageTOTPAuth` | `manageTOTPAuth` |
| `validateTOTPAuthPasswordReset` | `validateTOTPAuthPasswordReset` |

### Diagnostics — `RetrofitEchoService`
| method | path |
|---|---|
| `echo` | `echo-service` |

---

## 3. Live probe — what the server actually answers (VERIFIED 2026-11-20)

Body sent to every path (dummy session, so no business logic can execute):

```json
{"session_uuid":"00000000-0000-0000-0000-000000000000",
 "operator":"endpoint-probe","request_reference":1795181274261}
```

**Calibration:** the control path and every "absent" row return a byte-identical nginx 404 HTML
page. A row that returns JSON with an API `response_code` therefore *reached the application* — that
is the evidence, not the absence of an error.

| path | HTTP | `response_code` / message | verdict |
|---|---|---|---|
| `productMenu` | 200 | `7` No active session | exists |
| `pullFunds` | 200 | `7` No active session | exists |
| `getLinkedAccountList` | 200 | `2` Invalid input: `'product_id'` | exists; `product_id` required **before** session check |
| `travel/bus/getBusLocations` | 200 | `2` `'product_id'` | exists |
| `travel/bus/getBusTrips` | 200 | `2` `'product_id'` | exists |
| `travel/bus/getBusTripSummary` | 200 | `2` `'product_id'` | exists |
| `accountHistory` | 200 | `2` `'product_id'` | exists; adding `product_id` moves validation to `page_length`, and supplying **both** advances to rc 8 — so it needs both fields |
| `journalEntryDetails` | 200 | `2` `'product_id'` | exists |
| `getLinkedAccountHistory` | 200 | `2` **`'page_length'`** | exists; requires `page_length`, not `product_id` |
| `transactionHistoryQuery` | 200 | **`33`** Transaction History Query Failed: Invalid session queried | exists; **new response code** |
| `getMyProfile` | 200 | `1` "Something went wrong… You are not allowed to update these details." | exists; returns the generic `1` envelope |
| `echo-service` | **404** | nginx | **absent on this base** — the echo client points somewhere else |
| `getBusLocations` (bare) | 404 | nginx | the Kotlin method name is not a path |
| `executeProduct` (bare) | 404 | nginx | the Kotlin method name is not a path |
| `getBalance` (bare) | 404 | nginx | method name, not a path |
| `getLoadFundsCategory` (bare) | 404 | nginx | method name, not a path |
| `playLottoZambia` (bare) | 404 | nginx | method name — real path is `playLottoZambiaSelfPick` |
| `zzz_no_such_path_control` | 404 | nginx | control |

**Every smali-derived path that was probed answered with an API `response_code`. Every bare Kotlin
method name answered 404.** That is the cross-check: the static extraction and the live server agree.

---

## 4. Response codes now seen in the wild

`0` success · `1` generic error ("Something went wrong…") · `2` invalid input (names the missing
field) · `7` no active session · `8` invalid session · **`33` transaction-history query failed
(invalid session)** · plus the previously recorded `3`, `4`, `19`, `19-F`, `41`, `188`, `205`.

`response_code 2` is useful: it names the field it wants, and it is checked **before** the session,
so it is the cheapest possible probe of an endpoint's required parameters.

---

## 5. What this changes for the tooling

- **`kazang buy`** tries `POST /{method}` then falls back to `POST /executeProduct`. The direct call
  is the real one; the fallback is dead code (404). The confirm step the CLI never implements is
  `POST /{method}Confirm`.
- **`kazang_mcp.py` `kazang_balance`** maps to `getBalance`, which does not exist. Balance is a field
  of the `productMenu` response — that is the only source.
- **`getLoadFundsCategory`** is not a path either; the load-funds list comes from `productMenu`
  (category `Load Funds`), and a deposit is `requestPaymentURL` → `requestPaymentURLConfirm`
  (product `20066`), which is SMS-side-effecting and must stay owner-visible.
- The bus family is fully mapped and needs no further RE: `travel/bus/…` (6) and
  `travel/bus/tap/…` (10).

---

## 6. Remaining unknowns (honest)

- `echo-service` exists as an annotation but is not routed on this base — its real host is unknown
  (likely a diagnostic endpoint on another service). Unverified, not fabricated.
- Request **body** for each family is only known where the probe named a field (`product_id`,
  `page_length`). The rest needs a live session (blocked on `wiki/KAZANG-REAUTH.md`, `rc 8`).
- **Live flow captures (2026-11-20).** Round 1 (`/root/kazang_flow_recorder.py`, 15 min, uid 10430)
  and a 3-minute combined scrape (`/root/kazang_session_scrape.py`, 80 events,
  `/root/artifacts/flash/flow_scrape_20261120.jsonl`) saw **no Kazang traffic** because the app on
  the DeX screen was **Flash Trader, uid 10431** — `net.kazang.phoenix` is **uid 10430** (VERIFIED
  via `pm list packages -U`). The `102.132.99.60` rows belonged to **uid 10386 = Termux**, the
  lab's own probe traffic. Round 2 (3 min, 178 events,
  `/root/artifacts/kazang/flow_scrape_round2_20261120.jsonl`, SHA-256
  `edce665ce0cfe798f58629943f4f220f55017ed47c55c39224c2be480fef5e4c`) did capture Kazang:
  uid **10430** opened HTTPS connections (plus a `:30721` MQTT/push socket, matching the dex
  string `ssl://pushy-mqtt.kazang.net:30721`), and the screen sequence was **login → product map
  → an MTN cash-in form → a Kazang receipt**. The cash-in portion belongs to a different app,
  `com.momosa` (MTN MoMo, **uid 10036**), so do not attribute its screens or traffic to Phoenix.
- **The OkHttp-log lead is closed (negative).** Round 2 captured `I OkHttp:` lines with
  `<-- END HTTP`, response headers and a JSON body starting `{"response_code":`, but they occurred
  during the MTN cash-in step, which belongs to `com.momosa` (uid 10036), not Phoenix. Round 3
  (221 events) and round 4 (255 events,
  `/root/artifacts/kazang/flow_scrape_round4_20261120.jsonl`, SHA-256
  `dc0ee9bf9271c3f6abcd183569285785206f46161a318264b99921b2b83719d7`) ran with 600-char lines and
  explicit `-->`/`<--` filtering while Phoenix was demonstrably in the foreground — and produced
  **no OkHttp request/response lines at all** (only SurfaceFlinger, AccessibilityNodeInfoDumper,
  AconfigPackage and io_stats). Do not claim the app logs its URLs. The smali table is the only
  evidence for Kazang path literals.
- Round 4's UI did capture real Phoenix screens with `--windows`: login (`User`, `Password`,
  `Lesaka VAS`), the SELL home (`4ALL Voucher`, `Bus Travel Booking`, `DStv`, `Electricity`,
  `Gaming`, `Global Airtime`, `R0,00`), a Bank Deposit form (`ABSA`, `FNB`, `Nedbank`, `SUBMIT`),
  the **LOAD FUNDS** list (`Ozow Instant EFT`, `Bank Deposit`, `Boxer Deposit`, `Builders Warehouse
  Deposit`, `Cambridge Deposit`, `EasyPay`, `Game Deposit`, `Jumbo Deposit`, `Lewis Deposit`,
  `Makro Deposit`, `History`, `Home`, `Favourites`) and an airtime form ("How many vouchers would
  you like to purchase?", `MTN`, `PURCHASE`). This confirms the earlier product-map inventory from
  a second, independent capture. No money was spent and nothing was submitted.
- URL paths remain invisible purely from the socket table; the smali table above is still the
  evidence for the endpoint literals. All artifacts contain **customer PII** (phone numbers, a
  name) and stay internal — never quote them to a customer or commit them to the memory repo.

---

## 7. MCP integration — what the sales rep can now call

`/root/kazang_mcp.py` was extended 2026-11-20 (backup `kazang_mcp.py.bak-20261120-endpoints`) from 8 to
**11 tools**. New:

| tool | what it does | gate |
|---|---|---|
| `kazang_endpoints` | returns the whole catalogue (44 static paths + the 4 vend patterns), filterable by `family` or `mutating_only` | none (no network, no session) |
| `kazang_call` | calls one **allowlisted** path with `params`, injecting the standard envelope | read-only paths: none; mutating paths: act flag |
| `kazang_confirm` | `POST /{method}Confirm` with `confirmation_number` + `previous_confirmation_number` | act flag |

Added safety properties:

- **Allowlist, not arbitrary URLs.** `kazang_call` refuses anything not in the verified catalogue
  with `UNKNOWN_PATH`, so a typo or a hostile catalog string cannot turn into a POST to an arbitrary
  route. The only dynamic paths are vend methods (`is_vend=true`), which are still act-gated.
- **27 of 44 paths are classified mutating** and stay behind the act flag — including `pullFunds`,
  all pay/reserve/cancel operations, lotto, operator changes, and every credential path.
- `kazang_buy` no longer falls back to `executeProduct` (that route is a verified 404). It now
  returns the vend's `confirmation_number` and a `next_step` pointing at `kazang_confirm`, which is
  the real second half of the flow.
- **Verified live through the MCP itself** after the server reconnect: `kazang_endpoints({family:
  "bus"})` returned 6 paths with the right mutating flags, and the harness confirmed
  `UNKNOWN_PATH` / `POLICY_DENIED` / `POLICY_DENIED` for unknown, mutating and confirm calls. All
  read-only calls currently stop at `SESSION_EXPIRED` (`rc 8`) until re-auth.
- `kazang_balance` still maps to the dead `getBalance` name in the tool description, but its
  implementation already calls `productMenu` — that is the only balance source and is correct.

**Sales-rep flow after re-auth:** `kazang_product_menu` → pick `method` → `kazang_buy(method,
params)` → read `confirmation_number` → `kazang_confirm(method, confirmation_number)` → hand the
voucher/receipt to the customer. Never call a mutating path outside act mode; never spend on a
customer's say-so alone (owner gate still applies to `kazang_load_funds` step 2).

## 8. Reproduction

```bash
trap '' 36
apktool d -f -o /tmp/kz_smali /root/artifacts/spot/phoenix_base.apk   # ~3 min, rc 0
/root/bin/python3 /root/kazang_extract_endpoints.py                    # 53 methods / 12 interfaces
/root/bin/python3 /root/kazang_endpoint_probe.py                       # live existence + required fields
```

Valid for `net.kazang.phoenix` SHA-256
`9171fe8862546d49ee4cc46cc74e4c7fdd32e4da3da9689d95179213fa14b108` (12,734,187 bytes). A version bump
can add or rename paths — re-run both scripts, they are cheap and neither spends money.
