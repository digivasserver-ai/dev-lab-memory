# inhouse-relay — identity-carrying local message bus + stack-down notifier

Mirrored from `/root` (byte-verified at copy time). Owner doc:
`wiki/INHOUSE-RELAY.md`.

| file | role |
|---|---|
| `inhouse_relay.py` | HTTP inbox `127.0.0.1:8390`, Bearer token, append-only JSONL queue | 
| `inhouse-send` | producer; resolves the sender's identity automatically |
| `inhouse_feed.py` | injects queued messages into a session as untrusted data |
| `inhouse_alert.py` | broadcasts a health transition into EVERY registered session |
| `devlab_restart_watchdog.sh` | detached, verified restart of `loop_watchdog.sh` |
| `sessions.json` | session id → role registry (no secrets) |

**Identity:** `OPENCODE_SESSION_ID` is exported into every agent shell. The first
implementation read `$OPENCODE_SESSION`, which does not exist, so every message
carried an empty sender and the receiver had no reply address. Do not reintroduce
that variable.

**Do not** turn `inhouse_alert.py` into a supervisor: it must only read the
heartbeat and speak. Two `restart_policy=always` supervisors over one process set
restart-loop each other.

**Restarts:** use `devlab_restart_watchdog.sh`, never a manual kill-and-start in a
shell — that once left the lab unsupervised for ~4 minutes (see the wiki incident
section).
