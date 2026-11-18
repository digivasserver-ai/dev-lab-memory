# DEVLAB-TUI — 4-tab console, and why there is no second supervisor

**Built 2026-11-18.** Origin: a "paste-to-build" document generated in a `plan`
session (nemotron-3-ultra-550b, session `ses_e11dd62a2ffe9Bsag46RBPQc2g`,
exported as `/root/session-8c8be269-*.json`) proposing `devlab-supervisor` +
a multi-tab TUI + device hardening. This page records what was built, what was
**refused**, and the evidence for each refusal.

## 1. The headline finding

The document's own summary said *"loop_watchdog.sh: Untouched — runs
side-by-side"*. **That is the defect, stated as a feature.**

`loop_watchdog.sh` already supervises 22 services by `/proc` pattern and is
itself supervised from Termux (`devlab_keepalive.sh` + `devlab_keeper_guard.sh`).
A second daemon with `restart_policy='always'` over the same process set does not
add redundancy: each daemon reads the other's respawn as a crash and restarts it,
producing mutually-sustained restart loops. It is actively destructive for the
WhatsApp bridge, which permits exactly one connection — a second
`whatsapp serve` causes `StreamReplaced` (see `wiki/WHATSAPP-CLI.md`).

## 2. The nine defects found in the source document

All VERIFIED 2026-11-18 against this host, not inferred.

| # | location | defect | consequence |
|---|---|---|---|
| 1 | `Service.__init__` / `SELECT *` | `PRAGMA table_info` returns **13** columns; the unpack target names **11** | `ValueError: too many values to unpack` — daemon dies on first load |
| 2 | §11 appends `--keepalive)` to `adb_main.sh` | that script has **zero** `case`/`esac` and ends in `exec adb -s "$t" "$@"` | bare pattern at top level = **shell syntax error**, breaks the lab's primary ADB wrapper |
| 3 | §2 seed `whatsapp-bridge` | duplicates the already-supervised bridge | `StreamReplaced`; one connection only |
| 4 | §2 seeds `whatsapp-feed`, `healthcheck-loop`, `webhook-runner`, `endpoint-sync`, `token-watchdog` | all five already in `SVC_TABLE` | duplicate processes, supervisor war |
| 5 | §2 seed `termux-wake-lock` | `termux-wake-lock` fails from inside proot (rc=126) | permanent crash loop; the document's own §8 puts it Termux-side, contradicting §2 |
| 6 | §2 seed `mem-sync` = `memory_sync.sh --daemon` | `memory_sync.sh` has no `--daemon` handler | runs once and exits → crash loop |
| 7 | §7 `05-devlab-device-settings` | calls `dumpsys` in a Termux boot script; `dumpsys` is **MISSING** from PATH | battery check always "fails" silently (`2>/dev/null`), so it re-notifies every boot |
| 8 | §6 `devlab-ctl` | pipes JSON into `socat`; `socat` is **MISSING** | CLI dead on arrival |
| 9 | §5 TUI | builds 5 tabs (launch/build/plan/sales/dev) | owner asked for **4** |

Also noted: `jq` IS present; `getprop`/`cmd`/`settings` resolve in the Termux
PATH, so only `dumpsys` and `socat` are the missing pieces.

## 3. The safety guard (do not remove)

`devlab_supervisor.py` **refuses to manage any service already owned by
`loop_watchdog.sh`** — matched by name *or* command, with `-`/`_`/space
normalised so `whatsapp-bridge` cannot slip past `whatsapp_bridge`.

VERIFIED 2026-11-18 (`--selftest`):

```
watchdog entries claimed: 44
managed by supervisor   : 0 []
refused (watchdog owns) : 22
guard probe 'whatsapp bridge' -> name 'whatsapp bridge' is in loop_watchdog SVC_TABLE
```

Against the document's own 11 seeds, the guard refuses **6**:
`whatsapp-bridge`, `whatsapp-feed`, `healthcheck-loop`, `webhook-runner`,
`endpoint-sync`, `token-watchdog`.

The 5 it allows are still not all safe — `adb-main`/`adb-tv` reference
`--keepalive` handlers that do not exist, `mem-sync` has no daemon mode, and
`termux-wake-lock` cannot run in proot. **Only `devlab-init` is genuinely valid**,
and it is a one-shot that must not carry `restart_policy='always'`.

## 4. What was built

| artifact | state |
|---|---|
| `storage_map.db` + `supervisor_services/_desired/_actual/_events` | created additively; `integrity_check` = ok; existing tables untouched |
| `/root/devlab_supervisor.py` | compiles; guard refuses 22/22; socket protocol `status_all/start/stop/restart/set_desired/logs` |
| `/root/devlab_tui.py` | 4 tabs — Launch / Build / Plan / Sales; 22/22 up |
| `/root/venvs/devlab-tui` | textual 8.2.8 in an isolated venv (uv-managed interpreter refuses `pip install`, PEP 668) |

Deliberately **not** done: no daemon started, no seeds inserted, no
`adb_main.sh` patch, no `android_ctl.sh` gate patch, no new boot entries from
this document. The lab's supervision is unchanged.

### Signal-36 note
Both tools read `/proc/<pid>/cmdline` in **one directory walk** per refresh and
spawn nothing. A naive `pgrep -f` per service would be 22 spawns every 5 s, and
exposure is spawn *count*, not duration (`wiki/SIGNAL-36.md`).

## 5. Usage

```bash
/root/venvs/devlab-tui/bin/python /root/devlab_tui.py            # TUI, Launch tab
/root/venvs/devlab-tui/bin/python /root/devlab_tui.py --tab sales
/root/venvs/devlab-tui/bin/python /root/devlab_tui.py --check     # text, no TTY
/root/venvs/devlab-tui/bin/python /root/devlab_supervisor.py --selftest
```

TUI keys: `q` quit, `R` refresh. Watchdog-owned rows are **read-only by design** —
stopping one from the TUI would be undone by the watchdog within 30 s, and
fighting it is how restart storms start.

## 6. Decision taken

**Option (a) — keep the watchdog as sole supervisor; the TUI is a console.**
Zero risk, and the console is what was actually requested.

Migrating control to `devlab_supervisor.py` is a **cutover**, not a parallel
daemon: retire the `SVC_TABLE` entry and hand the service over in the same
commit, with a rollback. First candidate is `devlab-init` (one-shot, no restart
loop risk). Not started.
