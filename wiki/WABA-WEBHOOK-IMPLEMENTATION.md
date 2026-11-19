# WABA Webhook Receiver — Cloud API foundation

**Built**: 2026-11-19 | **Location**: `/root/whatsapp-waba/waba_webhook.py` (234 lines, stdlib only)
**Source rules**: `wiki/WHATSAPP-BUSINESS-PLATFORM-REFERENCE.md` (owner paste 2026-11-19)

## Two components

1. **WABA Webhook Receiver** (`waba_webhook.py`) — `ThreadingHTTPServer` + `BaseHTTPRequestHandler`
   (no Flask, no framework): GET verification handshake, raw-body HMAC-SHA256 validation,
   timing-safe compare, fast 200 + queue append, wamid dedup persisted to `seen_wamids.json`.
   **No conversation engine, state machine or product flows exist yet** — earlier revisions of
   this page described them; they were never written.

2. **WABA Cloud API Client** (`waba_cloud_api.py`, 305 lines, stdlib `urllib` only) — outbound
   half: `send_text`, `send_template` (positional + named body parameters), `mark_read`.
   Built 2026-11-19 strictly from the official pages fetched that day; every field used is
   verbatim from those pages (endpoint `POST graph.facebook.com/{v27.0}/{Phone-Number-ID}/messages`,
   bearer header, text/template/read payloads). **No media upload** — deliberately absent.

## Status

**Webhook receiver**: built and selftest PASS re-verified 2026-11-19 20:56Z. Not supervised and
cannot start yet: `waba_webhook.py` exits unless `WABA_VERIFY_TOKEN` and `META_APP_SECRET` are in
the environment, and neither is set in `/root/.profile` (VERIFIED 2026-11-19).

**Cloud API client**: on disk and offline-verified 2026-11-19 21:59Z — `--selftest` runs a local
mock Graph API and asserts exact path/version, `Authorization: Bearer`, and byte-level payloads
for text, template (positional and named), read receipt, plus error mapping with no token leak.
**Live send is untested** (no `WABA_ACCESS_TOKEN`/`WABA_PHONE_NUMBER_ID`). It refuses a `to`
without `+country code`, per the docs' misdelivery warning.

### Promotion blockers (VERIFIED 2026-11-19 20:57Z)

| gate | state |
|---|---|
| Meta app credentials (App Secret, verify token, phone-number ID, permanent token) | absent — no `META_*`/`WABA_*` vars and no env file; requires Meta developer/business console access (owner) |
| Public HTTPS callback URL | **partial milestone 2026-11-19**: a Cloudflare quick tunnel did serve the receiver publicly and passed the full handshake/auth suite (see below). But quick-tunnel URLs are ephemeral and rotate with no uptime guarantee, so a durable Meta callback still needs a **named tunnel** — `/root/.cloudflared/` holds no credentials and `cloudflared tunnel login` needs the owner's Cloudflare account. Tailnet IP is not publicly reachable. |
| Queue consumer / send path | not implemented (deliberate, pending official-doc verification) |
| Supervision | absent from `loop_watchdog.sh` SVC_TABLE (correct: it would exit without env) |

Promotion order once the gates clear: set `WABA_VERIFY_TOKEN`/`META_APP_SECRET` -> start the
receiver -> serve it over a **named** tunnel (quick tunnel proven; `cloudflared tunnel login`
needed) -> register the callback URL and subscribe the `messages` field in the Meta app ->
confirm the handshake in `/tmp/waba_webhook.log` -> build the queue consumer.

## Ingress verification 2026-11-19 (VERIFIED)

Proved the receiver works through a real public HTTPS URL, using Cloudflare quick tunnels and
probe credentials (`WABA_VERIFY_TOKEN=tunnel-probe-verify`, a throwaway app secret; nothing was
written to disk and the tunnel was up ~2 minutes).

| public request | result |
|---|---|
| `GET /webhook?hub.mode=subscribe&hub.verify_token=<ok>&hub.challenge=CHAL123` | **200 `CHAL123`** |
| same with wrong token | 403 |
| unsigned POST | 401 |
| POST signed with the probe secret | 200, queue row written |
| exact duplicate POST | 200, `wamids=0`, still one queue row |

**Operational finding that will bite again:** in this proot the default connector never registers.
`cloudflared tunnel --url ...` prints a `*.trycloudflare.com` URL, but logs stop at
"ICMP proxy will use … for IPv4" and the public URL answers Cloudflare error **1033**. Cause:
the proot has **no IPv6** (`curl -6` → 000) while `region1.v2.argotunnel.com` resolves AAAA
first, so the connector hangs. The working invocation is:

```
cloudflared tunnel --edge-ip-version 4 --protocol http2 --url http://127.0.0.1:8794 --no-autoupdate
```

With that, registration logs `Registered tunnel connection … location=jnb04` and public
requests succeed. The ICMP-proxy warnings about `ping_group_range` are harmless.

Cleanup: tunnel and receiver stopped, `events.jsonl`/`seen_wamids.json` and the probe files
deleted; only `waba_webhook.py` remains in the directory.

### Defect found while verifying — FIXED 2026-11-19 21:50Z

The original `extract_wamids()` treated **any** key named `id` as a dedup key, so one message
yielded `wamids=2` — the message `wamid` plus the WABA account `id`. Dedup itself still worked
(the wamid is unique), but `seen_wamids.json` filled with account/phone ids and the per-event
count misled the future consumer.

Fix: extraction is now structural — only `entry[].changes[].value.messages[].id` and
`…statuses[].id`. Verified 2026-11-19:

- `--selftest` PASS, now including a realistic fixture with `entry.id`, `metadata.phone_number_id`,
  `contacts[].wa_id`, a message and a status: yields exactly
  `["wamid.TEST1", "wamid.STATUS1"]`, account ids excluded; junk/missing structures yield `[]`.
- Live local signed POST of the same shape → `wamids=2`, `seen_wamids.json` holds only the two
  message/status ids, one queue row; identical duplicate → `wamids=0`.

Backup of the pre-fix file: `waba_webhook.py.bak-20261119-wamid` (same directory).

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
| wamid idempotency | `extract_wamids()` collects `messages[].id` / `statuses[].id` only (account/phone ids ignored); dedup set persisted atomically to `seen_wamids.json` |
| Secrets from env only | `WABA_VERIFY_TOKEN`, `META_APP_SECRET` — no secrets in code/logs/repo |
| Signal-36 / atomic writes | `atomic_write()` uses tmp + `os.replace` + chmod 0644 |

## Verification (all VERIFIED 2026-11-19)
- `--selftest` PASS: HMAC accepts correct sig, rejects wrong secret and malformed sig, and **rejects a compact re-serialisation** of the same JSON (proves raw-body signing)
- Live local server on 127.0.0.1:8793: GET valid → `200 CHAL123`; GET bad token → `403`; unsigned POST → `401`
- Signed POST → `200`, one queue row `wamid.LIVE1`, `seen_wamids.json` recorded it; duplicate signed POST → `200` with `wamids=0` (dedup works, no second queue row)
- Test server stopped; test state files deleted; only `waba_webhook.py` remains

## NOT implemented (do not assume)
- Template management (create/list/status), Embedded Signup, analytics, rate-limit handling,
  media upload — those need WABA credentials and further official-doc verification.
- No endpoint/field outside the fetched official pages was invented.
- Not supervised by `loop_watchdog.sh` (dev artifacts, no persistent service).

## Next steps when WABA credentials exist
1. ~~Verify fields against the official docs~~ — DONE 2026-11-19 (webhook payload reference, message API, template fundamentals, mark-as-read)
2. Add queue consumer + idempotent message handling
3. ~~Add send client~~ — DONE 2026-11-19 (`waba_cloud_api.py`, offline-verified; run a live send once a token exists)
4. Add 24-hour window tracking, template approval sync, opt-in/opt-out records
5. Wire into a venv + wrapper with `trap '' 36`, then supervise if it goes live

**Port note (2026-11-19):** default port changed 8793 → 8794 — 8793 is now owned by the supervised meta-business MCP HTTP service. Selftest re-run PASS after the change.
