# Sales-Rep Contingency Plan (2026-11-21)

**Trigger:** the 2026-11-20/21 internal-wording leak, caused by a retired sales session that stayed
live and kept `wasend`-ing customers. This plan hardens the send path and defines what to do when
the sales lane degrades. Internal only (Rule 13).

## 1. Hardening (in place)

| control | where | effect |
|---|---|---|
| Send-path allow-list | `/root/bin/wasend` → `/root/bin/wasend_guard.py` | **Only the registered sales session** (`ses_e05a4e30affe5izYMQVi1CgY1G`) may send customer messages. Any other identified session is refused (rc 7). An empty caller = a human shell (SSH/manual) and is still allowed. |
| Internal-wording block | same | Balances, `won't vend`, `SMS payment confirmation`, paths, session/relay internals, `response_code`/`rc 8` are refused in any text from any session. |
| Outbound scanning | `/root/whatsapp_feed.py` | Every new `is_from_me` bridge row is scanned; a match is logged and paged to ops (Field Manager `ses_e11e0f579ffeKjJlX7xuydJyEY`). |
| Prompt + tail rules | agent prompt / `REP_TAIL` | LEAK PREVENTION: never dump internal state; on "clear chat" or internal questions, answer only that it can't be shared and redirect. |
| Override | `WASEND_INTERNAL_OK=1` | owner-only escape hatch, logged. |

Log: `/root/artifacts/sales/wasend_guard.log` (tag `BLOCKED` / `BLOCKED-SESSION`).

## 2. Failure scenarios → action

| scenario | detection | action |
|---|---|---|
| **Sales session dies** (tab closed, model error) | feed inject failures in `/tmp/whatsapp_feed.log`; `hc_ping.sh` `/fail` | Keep the bridge warm; owner opens a new sales tab, registers it, then repoint the feed (see §3). No customer-facing stall message unless it will be long — then send a short "we'll be right back" via the phone. |
| **A rogue/retired session sends** | guard blocks it (rc 7) + outbound scan paging | Already impossible for unknown sessions. Close the tab in the TUI (no archive endpoint exists — verified 404). |
| **Feed/bridge down** | `kc_ping`/`/root/hc_ping.sh` `/fail`; `whatsapp serve` not listening | Customers queue on WhatsApp; once up, the feed replays by rowid (state file), so nothing is lost. Tell the owner if a backlog > 10 messages appears. |
| **Kazang session expires mid-order** (`rc 8`) | `kazang_balance` → `SESSION_EXPIRED` | Quote nothing new; say "let me confirm"; escalate to Field Manager. Re-auth via `/root/kazang_reauth.sh` (owner-gated). |
| **Bridge token rotated** | 401 on `/messages` | Restart `whatsapp serve` and the feed; both read the token file each run. |
| **Repointed session must change** | registry flow vs live feed | Update registry + watchdog SVC_TABLE + restart the feed; then close the old tab **and** update `ALLOWED_SESSIONS` in `wasend_guard.py`. |

## 3. Repoint runbook (90 seconds)

```bash
# 1. register the new sales tab and record it in the registry
/root/bin/python3 /root/session_registry.py register --session <NEW_ID> --role sales \
  --label "Sales Rep (<date>) -- ACTIVE" --owns "whatsapp relay replies, order intake"
/root/bin/python3 /root/session_registry.py refresh          # regenerate wiki/SESSION-REGISTRY.md

# 2. update the guard allow-list (retired ids move to DENIED_SESSIONS)
#    edit /root/bin/wasend_guard.py: ALLOWED_SESSIONS = { "<NEW_ID>": ... }

# 3. repoint and restart the feed
sed -i 's|/root/whatsapp_feed.py --session [^ ]* |/root/whatsapp_feed.py --session <NEW_ID> |' /root/loop_watchdog.sh
kill the live feed pid; the watchdog restarts it within 60s (verify in /tmp/whatsapp_feed.log)

# 4. close the old tab in the TUI, then relay the change to ops/build/admin/sales
/root/inhouse-send "SALES REPOINT: DMs now inject into <NEW_ID>; <OLD_ID> retired" build ops <TARGET>
```

## 4. Standing rules

- Customer text contains **only** a product answer or "let me confirm" — never balances, pending
  order detail, vend states, session states, paths, or tool output.
- Agent-to-agent traffic goes through `inhouse-send`, never `wasend`.
- Every block is logged; treat a cluster of `BLOCKED-SESSION` entries as an incident, not noise.
- Escalation: money disputes, refunds, credential requests, and any customer-specific exception →
  Field Manager (`ses_e11e0f579ffeKjJlX7xuydJyEY`) and owner.