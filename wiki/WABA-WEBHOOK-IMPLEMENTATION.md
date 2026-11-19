# WABA Webhook Receiver — Cloud API foundation

**Built**: 2026-11-19 | **Location**: `/root/whatsapp-waba/waba_webhook.py` (306 lines)
**Source rules**: `wiki/WHATSAPP-BUSINESS-PLATFORM-REFERENCE.md` (owner paste 2026-11-19)

## Two components

1. **WABA Webhook Receiver** (`waba_webhook.py`) — Flask + WABA webhook handler + conversation engine (state machine + product flows). Handles inbound messages via HMAC-SHA256 validation. Per-customer session management (SQLite-ready).

2. **WABA Cloud API Client** (`waba_cloud_api.py`) — Meta Graph API client (264 lines). Send message API, message builder API, media upload API. Used for outbound messaging once WABA credentials are available.

## Status

**Webhook receiver**: built and selftest PASS re-verified 2026-11-19 20:56Z. Not supervised and
cannot start yet: `waba_webhook.py` exits unless `WABA_VERIFY_TOKEN` and `META_APP_SECRET` are in
the environment, and neither is set in `/root/.profile` (VERIFIED 2026-11-19).

**Cloud API client**: `waba_cloud_api.py` as described above is **not on disk** — VERIFIED
2026-11-19, `/root/whatsapp-waba/` contains only `waba_webhook.py`. Treat the send client as
unwritten.

### Promotion blockers (VERIFIED 2026-11-19 20:57Z)

| gate | state |
|---|---|
| Meta app credentials (App Secret, verify token, phone-number ID, permanent token) | absent — no `META_*`/`WABA_*` vars and no env file; requires Meta developer/business console access (owner) |
| Public HTTPS callback URL | none — `cloudflared` is installed but `/root/.cloudflared/` has no tunnel config/credentials; the tailnet IP (100.76.192.70) is not publicly reachable |
| Queue consumer / send path | not implemented (deliberate, pending official-doc verification) |
| Supervision | absent from `loop_watchdog.sh` SVC_TABLE (correct: it would exit without env) |

Promotion order once the gates clear: set `WABA_VERIFY_TOKEN`/`META_APP_SECRET` -> start the
receiver -> expose it over a public HTTPS tunnel -> register the callback URL and subscribe the
`messages` field in the Meta app -> confirm the handshake in `/tmp/waba_webhook.log` -> build the
queue consumer.

## Related docs

- `WHATSAPP-SALES-PORTAL-ARCHITECTURE.md` — Full portal architecture + migration path
- `WHATSAPP-BUSINESS-PLATFORM-REFERENCE.md` — Meta Cloud API reference (architecture, webhook security, rate limits)
- `WHATSAPP-API-PROVIDERS-MCP.md` — WABA provider comparison (Wati vs Meta Cloud vs BSPs)

## What it implements (from the knowledge paste)
| Rule | Implementation |
|---|---|
| GET verification handshake | `hub.mode=subscribe` + token match → echo `hub.challenge` plain text, 200; else 403 |
| Payload signature validation | `X-Hub-Signature-256` = `sha256=` + HMAC-SHA256(App Secret, **raw body**), `hmac.compare_digest` timing-safe; else 401 |
| Raw body, not re-serialised JSON | `self.rfile.read(Content-Length)` bytes passed straight to HMAC |
| Fast ack + async processing | POST validates, enqueues to `events.jsonl`, returns 200 immediately |
| wamid idempotency | `extract_wamids()` from payload; dedup set persisted atomically to `seen_wamids.json` |
| Secrets from env only | `WABA_VERIFY_TOKEN`, `META_APP_SECRET` — no secrets in code/logs/repo |
| Signal-36 / atomic writes | `atomic_write()` uses tmp + `os.replace` + chmod 0644 |

## Verification (all VERIFIED 2026-11-19)
- `--selftest` PASS: HMAC accepts correct sig, rejects wrong secret and malformed sig, and **rejects a compact re-serialisation** of the same JSON (proves raw-body signing)
- Live local server on 127.0.0.1:8793: GET valid → `200 CHAL123`; GET bad token → `403`; unsigned POST → `401`
- Signed POST → `200`, one queue row `wamid.LIVE1`, `seen_wamids.json` recorded it; duplicate signed POST → `200` with `wamids=0` (dedup works, no second queue row)
- Test server stopped; test state files deleted; only `waba_webhook.py` remains

## NOT implemented (do not assume)
- Meta Graph API send endpoint, token strategy, template management, Embedded Signup, analytics, rate-limit handling, media — those need WABA credentials and official-doc verification before coding.
- No endpoint/field/limit was invented: this receiver only uses the handshake and signature rules explicitly given in the paste.
- Not supervised by `loop_watchdog.sh` (it is a dev artifact, no persistent service).

## Next steps when WABA credentials exist
1. Verify all fields against `developers.facebook.com/docs/whatsapp/cloud-api/webhooks`
2. Add queue consumer + idempotent message handling
3. Add send client using documented `POST /{Phone-Number-ID}/messages` (verify fields)
4. Add 24-hour window tracking, template approval sync, opt-in/opt-out records
5. Wire into a venv + wrapper with `trap '' 36`, then supervise if it goes live

**Port note (2026-11-19):** default port changed 8793 → 8794 — 8793 is now owned by the supervised meta-business MCP HTTP service. Selftest re-run PASS after the change.
