# Kazang Phoenix — endpoint map (live-verified against the real API)

**Built 2026-11-20.** Supersedes the endpoint table in `wiki/KAZANG-PHOENIX-RE.md` §2 where the
two disagree: that document was static-only (jadx + dex strings), this one adds a **live HTTP
probe** that proves which of those function names are real paths and which are not.

Method: `/root/kazang_endpoint_probe.py` — `POST` to each candidate path under the real base with a
**dummy `session_uuid`**, a control path (`zzz_no_such_path_control`) to calibrate "absent", and no
credentials. Full raw output is in the probe's own stdout; re-run with `/root/bin/python3
/root/kazang_endpoint_probe.py`.

Safety envelope (do not widen it): the probe **never** touches `authClient` (a rejected login can
trip `response_code 41` AuthLockedOut on the live operator account) and **never** touches
`requestPaymentURL` / `requestPaymentURLConfirm` (step 2 sends a real SMS to a customer).
`session_uuid` is a dummy, so every call is rejected at auth before any business logic runs.

---

## 1. Transport

| item | value | evidence |
|---|---|---|
| Base | `https://api.kazang.net/apimanager/api_rest/v1/` | VERIFIED (dex string `./apimanager/api_rest/v1/`, single base in the whole string table) |
| Method | all calls `POST`, `Content-Type: application/json` | VERIFIED (probe) |
| Envelope | `session_uuid`, `operator`, `request_reference` in the JSON body | VERIFIED (probe accepted this shape) |
| Channel header value | `KazAndroid` (app), CLI uses UA `kazang-cli/1.0` | VERIFIED (dex `Channel` enum) |
| Test base | `https://loopback.kazang.net/v1/production/` | RECORDED (dex string) |

Hosts seen in the dex string table, nothing else: `api.kazang.net` (API), `pushy.kazang.net` +
`ssl://pushy-mqtt.kazang.net:30721` (push/MQTT), `proxy.kazang.net`, `cdn.kazang.net`,
`loopback.kazang.net` (test). There is **no second API base** — so the endpoints the probe could not
find are not on another host; they are on this one under different path names (§4).

---

## 2. Live probe result — which paths actually exist (VERIFIED 2026-11-20)

Body sent to every path (dummy session, so no business logic can execute):

```json
{"session_uuid":"00000000-0000-0000-0000-000000000000",
 "operator":"endpoint-probe",
 "request_reference":1795180310068}
```

| path | HTTP | response body | verdict |
|---|---|---|---|
| `productMenu` | 200 | `{"response_code":"7","response_message":"No active session. Please log in"}` | **EXISTS** |
| `pullFunds` | 200 | `{"response_code":"7","response_message":"No active session. Please log in"}` | **EXISTS** |
| `getLinkedAccountList` | 200 | `{"response_code":"2","response_message":"Invalid input. Please check your details: 'product_id'"}` | **EXISTS**, and it validates `product_id` **before** the session — that field is mandatory |
| `getBalance` | 404 | nginx HTML error page | **ABSENT** |
| `executeProduct` | 404 | nginx HTML error page | **ABSENT** |
| `getLoadFundsCategory` | 404 | nginx HTML error page | **ABSENT** |
| `getBusLocations` | 404 | nginx HTML error page | **ABSENT** |
| `getBusTrips` | 404 | nginx HTML error page | **ABSENT** |
| `getBusTripSummary` | 404 | nginx HTML error page | **ABSENT** |
| `playLottoZambia` | 404 | nginx HTML error page | **ABSENT** |
| `zzz_no_such_path_control` | 404 | nginx HTML error page | control — calibrates what "absent" looks like |

Two more probes:

| request | result | verdict |
|---|---|---|
| `POST /apimanager/api_rest/v1/` (base root) | 404 + nginx HTML | the base is not a callable endpoint |
| `GET /general/ads/loginScreen?country=ZA` | 404 + body `Not Available for this region` | **path exists**, and the 29-byte app-level message proves it reached application logic; gated by region/country |

**Calibration check:** the control path and the "absent" rows are byte-identical nginx error pages.
The three "EXISTS" rows return JSON with an API `response_code`. That is what makes the verdicts
evidence rather than a guess — `404` here means *no route*, not *server down* (the same host answered
200/JSON on three paths in the same run).

---

## 3. Endpoint catalogue by family

**Legend:** `PATH` = the literal wire path is known · `FUNC` = the operator function and its
request/response models are known but the wire path is **not** recovered · `DYN` = path is derived at
runtime from the product's `method` field, so there is no fixed path to list.

| family | function | path | status |
|---|---|---|---|
| Auth | login | `authClient` | **FUNC** (name in dex; not probed — lockout risk) |
| Catalog | product menu / balance | `productMenu` | **PATH** — VERIFIED live; also the only source of the wallet balance |
| Vend | generic product execution | `{method}` (direct) | **DYN** — method string comes from the `productMenu` entry |
| Vend | generic fallback | `executeProduct` | **DOES NOT EXIST** — 404. The CLI's fallback branch is dead code |
| Balance | wallet balance | — | **NO PATH** — `getBalance` is 404; balance is a field of the `productMenu` response |
| Load funds | Ozow Instant EFT (product 20066) | `requestPaymentURL` → `requestPaymentURLConfirm` | **FUNC** (name absent from dex; flow shape known; step 2 sends a real SMS → never auto-probe) |
| Load funds | deposit method list | `getLoadFundsCategory` | **DOES NOT EXIST as a path** — 404 |
| Multi-store | linked wallets | `getLinkedAccountList` | **PATH** — VERIFIED live; requires `product_id` |
| Multi-store | pull funds between wallets | `pullFunds` | **PATH** — VERIFIED live |
| Account | activation | `""` on `RetrofitActivateAccountService` (`activateClient`, `sendCode`) | **FUNC** — annotation is an empty path, so the URL is injected at runtime |
| Bus | 6 operations | not annotated | **FUNC** — `getBusLocations`, `getBusTrips`, `getBusTripSummary`, `reserveBusTickets`, `payForBusTickets`, `payForBusTicketsConfirm`; camelCase names are **not** the paths (probed, 404) |
| Lotto | 2 operations | not annotated | **FUNC** — `playLotto`, `playLottoZambia`; `playLottoZambia` is 404 as a path |
| Ads | login-screen ads | `GET /general/ads/loginScreen?country=<CC>` | **PATH** (outside `api_rest`) — region-gated |

Only **4** Retrofit annotations survive anywhere in the decompiled tree
(`retrofit2.http.*` is imported by exactly two files: `RetrofitActivateAccountService`,
`RetrofitMultiStoreService`). That is why most families are `FUNC` and not `PATH` — the app builds
its calls through an obfuscated dispatcher (`H8/a`, `n8/a`) rather than one annotated interface per
service.

---

## 4. What is still unknown, and the honest way to close it

The bus/lotto/load-funds paths are the only real gap. The function names are known, the request and
response models are known, and the host is known — but the literal strings are not in the
decompiled package and camelCase guesses 404 (VERIFIED above), so **do not guess them into a
client**.

Options, cheapest first:

1. **Smali pass** — `apktool d` the APK (`/root/artifacts/spot/phoenix_base.apk`) and grep the
   smali for `@POST` / `const-string` inside `L.../DefaultBusTicketingApiService;` and
   `L.../LottoApiService;`. jadx dropped these classes (the tree holds 103 files under
   `net/kazang` but 8,908 overall), smali will not. Cost: a few minutes; no device needed.
2. **Live catalog, post re-auth** — `productMenu` returns every product's `method`, which *is* the
   vend path for that product. This is the only reliable way to get the `DYN` rows, and it is
   blocked on `$wiki/KAZANG-REAUTH.md` (`response_code 8`).
3. **Device traffic capture** — needs a TLS-pinning bypass; not worth it for a path string.

---

## 5. Consequences for the tooling

- `/root/bin/kazang buy <method>` tries `POST /{method}` then falls back to `POST /executeProduct`.
  The fallback **cannot** succeed (404). Either the direct path works (that is the real one) or the
  vend flow is a different shape — the fallback should be treated as broken, not as a safety net.
- `/root/bin/kazang` has no `balance` command that can work standalone: the balance arrives with
  `productMenu`.
- `kazang_mcp.py`'s `kazang_balance` maps to `getBalance`, which 404s. It currently only surfaces
  `SESSION_EXPIRED` because the session is dead, so the 404 has been masked. Fix or drop it after
  re-auth.

---

## 6. Reproduction

```bash
trap '' 36
/root/bin/python3 /root/kazang_endpoint_probe.py            # full probe table
curl -sS -X POST -H 'Content-Type: application/json' \
  -d '{"session_uuid":"00000000-0000-0000-0000-000000000000","operator":"probe","request_reference":1}' \
  https://api.kazang.net/apimanager/api_rest/v1/productMenu   # single path
```

`2026-11-20`: 3 of 10 function names are real paths; the rest are not. Re-run after the app is
updated — a version bump can add or rename paths, and this table is only valid for
`net.kazang.phoenix` SHA-256 `9171fe8862546d49ee4cc46cc74e4c7fdd32e4da3da9689d95179213fa14b108`
(12,734,187 bytes).
