# Kazang Smart API / Kazang Online API — Zambia (NOT our Phoenix API)

**Recorded 2026-11-22.** Source PDFs downloaded to `/sdcard/Download/` and extracted to
`/root/artifacts/kazang/kazang_smart_api_zambia.txt` and `kazang_web_api_v1.txt`
(the PDFs themselves are not committed — `check_evidence.sh` blocks them; only extracted text).

## ⚠️ The distinction that matters

| | **Lab's Kazang (Phoenix)** | **These PDFs (Zambia, Chrilan)** |
|---|---|---|
| Base | `https://api.kazang.net/apimanager/api_rest/v1/` | `https://realtime.abc.co.zm:8443/kazangApi/api/V2` (Smart) and `…:8443/KazangPaymentGateway/api/GateWay` (Online v1) |
| App | `net.kazang.phoenix` (South Africa, Lesaka) | no app — server-to-server API |
| Auth | `session_uuid` + `operator` + `request_reference` JSON envelope, channel `KazAndroid` | **`Api-Key` request header** |
| Money | ZAR | **Kwacha** — mobile wallets MTN / Airtel / Zamtel / Spenn in **Zambia** |
| Idempotency | `request_reference` | **`localid`** (UUID) — a repeat `localid` returns the original response |
| Endpoint style | `POST /{method}` (catalog-driven, e.g. `buyVoucher`, `travel/bus/getBusTrips`) | fixed paths: `/pay/{client_id}`, `/CreateTransaction` |

**So: nothing in these PDFs is wired into the lab's tooling.** `kazang_mcp.py`, `/root/bin/kazang`,
the 44-endpoint catalogue and the Phoenix app all target `api.kazang.net`. Do not call
`realtime.abc.co.zm` from any lab tool — it is a different system in a different country.

## What is actually useful here

1. **Error-code vocabulary** — this API documents codes our own live work already hit:
   `0` processed, `7` no active session, `8` session expired, `9` session complete, `22` no session
   id. Same numbering as `ApiResponseCode` in Phoenix (`7` NoSession, `8` InvalidSession) — a
   shared convention worth knowing when reading any Kazang-family API.
2. **`processed` boolean semantics** — `true` = final state, `false` = still processing or a
   timeout (e.g. 524) where the server may still complete. Poll with backoff; do not re-post.
   Useful comparison for Phoenix's own `response_code`/confirmation flow.
3. **Idempotency pattern** — resubmitting the same `localid` returns the original result instead of
   duplicating a charge. Our `{method}Confirm` step is the equivalent guard: never re-confirm a
   vend that already returned a confirmation number.
4. **Product taxonomy for Zambia** (RECORDED, not our market): MTN/Airtel money, Zamtel Money cash
   in/out, Spenn deposit/cash out/pay. Nothing in the SA catalogue.

## Zambia Smart API quick reference (RECORDED)

| item | value |
|---|---|
| Base | `https://realtime.abc.co.zm:8443/kazangApi/api/V2` |
| Transaction endpoint | `POST /pay/{client_id}` — body `{localid, cell (0-prefixed), amount}` |
| Online payments (v1) | `POST /CreateTransaction` → returns a redirect URL; success/cancel callbacks carry `id`, `cell`, `network`, `kazang_ref` |
| Auth | `Api-Key` header (`Api-Key: {key}`) |
| Response wrapper | `{LocalID, response{…}, code, date, processed}` |

Error codes documented in that PDF: 0, 7, 8, 9, 22, 73 (MTN cash failed), 79 (MTN debit),
89/90 (Airtel pay/query), 93/107 (Spenn), 95 (Zamtel payment), 87/88 (Zamtel cash in/out),
107/120/124/129 (Spenn/Airtel/manage).

## Action for the sales side

None — this is a *different* operator API. If the owner ever wants Zambia as a market, it is a
greenfield integration (new host, API key, ZAR→ZMW pricing, wallet set) and not an extension of the
Phoenix work. Flagged so no agent mistakes it for the live catalogue.