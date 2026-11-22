# Webhook runner port move — 8322 → 8323 (VERIFIED 2026-11-22)

Owner asked to "fix" the supervised `webhook runner`, which was in a
start→die loop (`loop_watchdog.sh` reported `START FAILED` every 120 s backoff).

## What broke
- Root cause: `OSError: [Errno 98] Address already in use` binding `0.0.0.0:8322`.
- An unrelated, Node-built HTTP service had held loopback :8322 since before the
  session. It is NOT our runner: it answers every GET with `{"error": "Not found"}`
  (capital N), POST trigger with `{"status": "accepted", "script_code": ...}` [202],
  has no `/health`, and sends `HTTP/1.1` + keep-alive. Our runner uses lowercase
  `{"error": "not found"}`, `/health` = `{"status":"ok","service":"webhook-runner"}`,
  and trigger responses shaped `not_found`/`exit_code`/`duration_ms`.
- It cannot be safely evicted from this uid: no root (uid 2000), Shizuku's server
  shares our uid, and `am force-stop` would kill every lab service (F-055: one
  proot holds the whole lab). Left untouched.

## Second defect found
`webhook-runner/stop.sh` used `curl /health` to decide the port was free. `curl`
exits 0 on a 404, so a squatter answering the old port made the script print
"port free" while the socket was still held — the check was on the wrong
artifact (same family as DEFECT-48/49: rc=0 from one thing is not evidence about
another). Replaced with an authoritative Python bind test.

## Fix
- Relocated the supervised runner to :8323 via its built-in `WEBHOOK_PORT`
  (`server.py` default 8323; `WEBHOOK_PORT` still overrides).
- Watchdog keys on the process cmdline `/root/webhook-runner/server.py`, NOT the
  port, so relocation needs no SVC_TABLE change.
- `stop.sh` rewritten with a bind test; `trap '' 36` added to start.sh/stop.sh.
- Functional callers updated: `playbook_engine.py` (`WEBHOOK_BASE`),
  `session_registry.py` (endpoint + label), `demo.sh`, `test_endpoint.sh`,
  `webhook-runner/README.md`. Backup: `playbook_engine.py.bak-20261122-port8323`.
- Historical session transcripts, snapshots and a "or similar" planned Ozow
  note in `SALES-SYSTEM-UNIFICATION.md` were left as-is (not live callers).

## Verification (evidence)
| check | result | tag |
|---|---|---|
| `8322` bind / `8323` bind | BUSY Errno 98 / FREE | VERIFIED 2026-11-22 |
| `start.sh` | `port 8323 free` → `started webhook runner` → `/health` 200 `{"status":"ok",...}` | VERIFIED |
| `/health` without token | `{"error":"unauthorized"}` [401] | VERIFIED |
| trigger bogus code on 8323 | our `not_found`/`exit_code`/`duration_ms` shape [404] (≠ squatter's `accepted`) | VERIFIED |
| stop→start cycle | `port 8323 free`, process NONE after stop, healthy after start | VERIFIED |
| `loop_watchdog.sh --status` | `webhook runner up (pid 17587)` | VERIFIED |
| `/tmp/loop_watchdog.out` webhook failures | all ≤ 21:04:34Z (pre-fix); none after | VERIFIED |

## Rules learned
- A port collision you cannot safely evict → relocate via the service's own
  port override; do not force-stop unknown supervised services as an unprivileged uid.
- "Port free" must be proven by binding the socket, never by an HTTP response
  code (404 still exits 0 in curl).
- All failure-log timestamps predate the fix: check timestamps before blaming a
  still-broken service.

Tags: VERIFIED = command re-run 2026-11-22. Internal only (Rule 13): never quote
ports/paths to a customer.
