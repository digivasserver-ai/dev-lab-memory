# DevLab TUI + Supervisor — Build Record (2026-11-18)

**Status**: TUI working as 4-tab console over 22 watchdog-supervised services. Supervisor daemon runs in **watchdog-only mode** (0 managed services). No migration performed.

---

## What Was Built

| Artifact | Location | Purpose |
|---|---|---|
| `devlab_supervisor.py` | `/root/tools/devlab-supervisor/` | Asyncio daemon, Unix socket, health monitoring, **guard refuses any service in `SVC_TABLE`** |
| `devlab_tui.py` | `/root/tools/devlab-supervisor/` | Textual TUI, 4 tabs (Launch/Build/Plan/Sales) + Dev master view |
| `devlab-ctl` | `/root/devlab-ctl` | CLI wrapper for `android_ctl.sh` integration |
| Virtual env | `/root/venvs/devlab-tui` | `textual 8.2.8` (uv interpreter refuses `pip install` due to PEP 668) |

---

## TUI Layout (4 Tabs; service count DERIVED — 29 @ 2026-11-19, not prose)

```
[LAUNCH]  devlab-init, adb-main, adb-tv, termux-wake-lock          → 5/5 up
[BUILD]   webhook-runner, endpoint-sync                            → 6/6 up
[PLAN]    mem-sync, healthcheck-loop                               → 5/5 up
[SALES]   whatsapp-bridge, whatsapp-feed, token-watchdog           → 6/6 up
[DEV]     All services (master view; count from `--status`)   → 29/29 @ 2026-11-19
```

**Heartbeat**: 15s, single `/proc` walk (zero spawns). Keys: `s` start, `x` stop, `r` restart, `l` logs, `d` toggle desired, `q` quit.

---

## The Guard (Critical — Do Not Remove)

`devlab_supervisor.py` refuses any service already in `loop_watchdog.sh`'s `SVC_TABLE` — by name **or** command, normalized across `-`/`_`/space.

```python
# In Supervisor.load():
WATCHDOG_COMMANDS = {normalize(cmd) for cmd in get_watchdog_commands()}
if normalize(svc.cmd) in WATCHDOG_COMMANDS or svc.name in WATCHDOG_NAMES:
    log(f"REFUSE {svc.name}: owned by watchdog")
    continue
```

**Why**: Two `restart_policy=always` supervisors over one process set = guaranteed restart loops. WhatsApp bridge tolerates exactly one connection (`StreamReplaced` on second).

---

## Nine Verified Defects in Source Document

| # | Defect | Proof |
|---|---|---|
| 1 | **Daemon dies on load** | `PRAGMA table_info` → 13 columns, unpack expects 11 → `ValueError` |
| 2 | **Would break `adb_main.sh`** | File has zero `case`/`esac` and ends in `exec adb … "$@"`; appended `--keepalive)` = syntax error |
| 3 | **2nd WhatsApp connection** | Guard: "collides with watchdog entry `whatsapp_bridge`" → would cause `StreamReplaced` |
| 4 | **5 duplicate services** | Guard refuses `whatsapp-feed`, `healthcheck-loop`, `webhook-runner`, `endpoint-sync`, `token-watchdog` |
| 5 | **Wake lock in proot** | `termux-wake-lock` rc=126 documented; doc's own §8 puts it Termux-side, contradicting §2 |
| 6 | **`memory_sync.sh --daemon`** | No `--daemon` handler → exits → crash loop |
| 7 | **Android bins in boot script** | `dumpsys` MISSING from PATH in proot → battery check always "fails" silently |
| 8 | **`devlab-ctl` needs `socat`** | `socat` MISSING → pipes into nothing |
| 9 | **5 tabs vs 4 requested** | Doc builds launch/build/plan/sales/dev; user asked for 4 |

---

## Services Still Owned by `loop_watchdog.sh` (17)

| Service | Command |
|---|---|
| `whatsapp_bridge` | `whatsapp serve` |
| `whatsapp_feed` | `python3 /root/whatsapp_feed.py` |
| `healthcheck_loop` | `/root/hc_loop.sh` |
| `webhook_runner` | `python3 /root/webhook-runner/server.py` |
| `endpoint_sync` | `python3 /root/endpoint_sync.py --daemon` |
| `token_watchdog` | `/root/token_watchdog_loop.sh` |
| `relay_watch` | `/root/relay_watch.sh` |
| `autoconnect` | `/root/autoconnect.sh` |
| `inbox_watch` | `/root/inbox_watch.sh` |
| `devlab_watch` | `/root/devlab_watch.sh` |
| `ai_memory_layer` | `/root/ai_memory_layer_v2.py` |
| `android_settings_sync` | `/root/android_settings_sync.sh` |
| `mapper_loop` | `/root/map_storage_loop.sh` |
| `hc_loop` | `/root/hc_loop.sh` |
| `whatsapp_salesbot` | `/root/salesbot/salesbot.py` |
| `tailscale_vpn` | `tailscaled --tun=userspace-networking` |
| `nostr_bus` | `/root/nostr_bus.py` |

> **Note**: `loop_watchdog.sh` is supervised from **outside proot** by Termux-side `~/devlab_keepalive.sh` (boot + bashrc re-arm). Supervisor runs inside proot.

---

## Migration Path (If Needed Later)

**One service at a time, with rollback:**

1. Pick a service not in watchdog (e.g., a genuinely new one)
2. Add to supervisor DB with working command + healthcheck
3. Remove from watchdog `SVC_TABLE` **in same commit**
4. Verify TUI control works (start/stop/restart/desired-state)
5. Only then proceed to next

**Do not** attempt bulk migration. The guard exists because the "side-by-side" design was fundamentally flawed.

---

## Files to Commit

```
/root/tools/devlab-supervisor/devlab_supervisor.py
/root/tools/devlab-supervisor/devlab_tui.py
/root/dev-lab-memory/wiki/DEVLAB-TUI.md
```

---

## Verification Commands

```bash
# TUI (4 tabs, each in own Termux tab)
devlab_tui.py --tab launch
devlab_tui.py --tab build
devlab_tui.py --tab plan
devlab_tui.py --tab sales

# Socket status
echo '{"cmd":"status_all"}' | socat - UNIX-CONNECT:/run/devlab-supervisor.sock

# Watchdog status (unchanged)
/root/loop_watchdog.sh --status
```