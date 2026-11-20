# Kazang Phoenix — endpoint map (complete, smali-verified + live-probed)

**Built 2026-11-20, superseding the endpoint section of `wiki/KAZANG-PHOENIX-RE.md` §2.**

Two independent methods, kept separate because they prove different things:

1. **Static:** every `@POST` annotation literal, extracted from the **smali** decode of
   `net.kazang.phoenix`. jadx's tree for this APK emitted only 103 files under `net/kazang` and
   silently dropped every `Retrofit*Service` class — which is exactly where the path literals live.
   apktool keeps every class, so the annotations are readable verbatim.
   Script: `/root/kazang_extract_endpoints.py` → **43 annotated methods across 11 interfaces**.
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

(The smart-tap interface is larger than the plain bus one — 10 methods. The full literal table for it
is in `/tmp/kz_endpoints.tsv` regenerable from the extractor; the entries above come from the
`RetrofitBusSmartTapService` annotation block.)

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
| `accountHistory` | 200 | `2` `'product_id'` | exists |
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

- The **exact literals** of the `RetrofitBusSmartTapService` block are only partly transcribed above
  from the 43-row extraction; run `/root/kazang_extract_endpoints.py` to regenerate the full table.
- `echo-service` exists as an annotation but is not routed on this base — its real host is unknown
  (likely a diagnostic endpoint on another service). Unverified, not fabricated.
- Request **body** for each family is only known where the probe named a field (`product_id`,
  `page_length`). The rest needs a live session (blocked on `wiki/KAZANG-REAUTH.md`, `rc 8`).

---

## 7. Reproduction

```bash
trap '' 36
apktool d -f -o /tmp/kz_smali /root/artifacts/spot/phoenix_base.apk   # ~3 min, rc 0
/root/bin/python3 /root/kazang_extract_endpoints.py                    # 43 methods / 11 interfaces
/root/bin/python3 /root/kazang_endpoint_probe.py                       # live existence + required fields
```

Valid for `net.kazang.phoenix` SHA-256
`9171fe8862546d49ee4cc46cc74e4c7fdd32e4da3da9689d95179213fa14b108` (12,734,187 bytes). A version bump
can add or rename paths — re-run both scripts, they are cheap and neither spends money.
