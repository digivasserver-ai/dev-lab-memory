# SYSTEM-ARCHITECTURE — Dev Lab Unified Automation System

Synthesized from PLAYBOOK.md, MEMORY.md, DEV-PAPERS.md, MASTER_MAP.md, and live state (2026-10-26).
This is the single source of truth for how the dev lab's pieces fit together.

---

## 1. Core Identity

| Fact | Detail |
|------|--------|
| Host | Samsung SM-S721B (S24 FE), **Android 17 / SDK 37** (VERIFIED 2026-11-18), Exynos 2400, aarch64 |
| Container | openSUSE Tumbleweed proot inside Termux, no root, locked bootloader, SELinux Enforcing |
| Kernel | 6.1.157-android14-11, /dev/kvm present but SELinux-denied (no real VM kernel) |
| Storage | /data f2fs inline_data, 224G /data (33% used), /sdcard shared fuse |
| RAM | ~7.1 GiB total, ~2.2 GiB free typical |
| Identity | `ro.product.device = r12s` (stable, never wireless transport IP:port) |

---

## 2. The Signal-36 Rule (everything builds on this)

`traced_perf` (BIONIC_SIGNAL_PROFILER, signal 36) kills short-lived processes with exit 164.
- **Fix: `trap '' 36` inline at the top of EVERY script.** SIG_IGN survives fork+exec and cannot be reset by children.
- **Exposure = spawn COUNT, not process length.** Batch probes: one python doing 30 checks beats 30 shell commands.
- **setsid/nohup do NOT help.** Only `trap '' 36` works.
- **Write atomically** (mkstemp + chmod 0644 + os.replace) — a kill mid-write truncates tracked files.
- **Empty/killed probe = INCONCLUSIVE**, never "absent" or "zero".

---

## 3. System Layers

### Layer 0 — Memory & State (`/root/dev-lab-memory`)
- Git repo, branch `master`, dual mirrors (GitHub `origin` + GitLab `gitlab`)
- Auto-pushed every 30min by `map_storage_loop.sh`; manual via `savepoint.sh`
- Always-on instructions: MEMORY.md, MASTER_MAP.md, DEV-PAPERS.md, STORAGE_MAP.md, sessions/LATEST.md
- Audit trail: `audit.jsonl` (every tool call / savepoint)

### Layer 1 — Background Services (supervised by `loop_watchdog.sh`)
| Service | Path | Pattern |
|---------|------|---------|
| Mapper loop | `/root/map_storage_loop.sh` | 30 min scan |
| Relay watch | `/root/relay_watch.sh` | endpoint receiver |
| Healthchecks | `/root/hc_loop.sh` | hc_ping heartbeat |
| Endpoint sync | `/root/endpoint_sync.py` | :8399 HTTP receiver |
| Autoconnect | `/root/autoconnect.sh` | ADB reconnect watcher |
| Inbox watch | `/root/inbox_watch.sh` | cross-tab messages |
| Devlab watch | `/root/devlab_watch.sh` | loop health |
| Watchdog | `/root/loop_watchdog.sh` | supervises the 7 above |

Watchdog detected by **pattern** (`pgrep -f`), never pidfile. The watchdog itself is supervised from outside proot by `~/devlab_keepalive.sh` (Termux, 5-min cycle).

### Layer 2 — Linux Containers (proot, chroot inside proot)
| Container | Rootfs | Launch | Package Manager | GUI |
|-----------|--------|--------|-----------------|-----|
| openSUSE Tumbleweed | `.../containers/tumbleweed/rootfs` | You're in it | `zypper` | No |
| BackBox / Ubuntu 24.04 | `/home/flux/backbox-fs/` | `/home/flux/start-backbox.sh` | `apt` (hangs in nested chroot — use wget+dpkg) | No |
| Alpine 3.20.3 | `.../containers/alpine/rootfs/` | `/root/start-alpine.sh` | `apk` ✅ | No |
| Chimera Linux | `.../containers/chimera/rootfs/` | `/root/start-chimera.sh` | `apk` ✅ | **✅ XFCE4 + VNC** |

Chimera GUI: Xvfb virtual display + XFCE4 + x11vnc on `127.0.0.1:5900`, password `digi1234`.

### Layer 3 — Android Device Control (ADB, uid 2000)
| Tool | Path | Purpose |
|------|------|---------|
| ADB main | `/root/adb_main.sh` | Resolves `product:r12s`; never hardcode IP:port (rotates) |
| ADB TV | `/root/adb_tv.sh` | Secondary device `product:DVB99OB` |
| Control toolkit | `/root/android_ctl.sh` | url, app, text, tap, swipe, notif, get/put, shot, info, focus |
| Shizuku | `moe.shizuku.privileged.api` | Elevated app-context calls (`rish`) |
| rish | `/data/local/tmp/rish` | Root-ish shell via Shizuku (must run from real Termux, not proot) |

**Never select a device by bare serial.** Use `product:` string. Two devices share the ADB bus.

### Layer 4 — Automation Bridge (webhook runner, `:8322`)
| Component | Path | Purpose |
|-----------|------|---------|
| Runner | `/root/webhook-runner/server.py` | Bearer auth, `{code}` → `scripts/`/`automations/`, per-run timeout, `runs.jsonl` |
| Scripts | `/root/webhook-runner/scripts/` | health, sync, backup, adb-devices, endpoint, sessions |
| Automations | `/root/webhook-runner/automations/` | status, nightly |
| Async | `?wait=false` → HTTP 202 + `run_id` | Long-running tasks |
| Presentation | `GET /presentation` | 10-slide deck over LAN |

### Layer 5 — Virtual Machines (Limbo QEMU emulator)
| Component | Detail |
|-----------|--------|
| APK | `/sdcard/Download/limbo-android-arm-6.0.1-qemu-5.1.0.apk` (installed: `com.limbo.emu.main`) |
| Main activity | `com.limbo.emu.main/.LimboEmuActivity` |
| Architectures | x86/x86_64, ARM/ARM64, PowerPC, Sparc |
| Use case | Full VM with own kernel — run Linux/Windows images that proot cannot |
| VM storage | `/sdcard/limbo/` or app data dir |

---

## 4. The Automation Engine (the missing piece)

**Status: NOT STARTED** (PLAYBOOK line ~126). User directive 2026-10-03:
> Playbook-driven automation — Termux proot → ADB shell + screen taps → deeplink/app control. Focus on shell, not screen.

### Design principles
1. **Shell-first, screen-second.** ADB shell commands before input taps.
2. **Signal-36 resilient.** `trap '' 36`, parent-shell retries, atomic writes.
3. **No root required.** Everything runs as uid 2000 via ADB + Shizuku.
4. **YAML-defined playbooks.** Human-readable sequences of actions.
5. **Idempotent.** Re-running a playbook is safe.
6. **Audited.** Every run appended to `audit.jsonl` + `runs.jsonl`.

### Playbook format (YAML)
```yaml
name: "morning-check"
description: "Verify lab health and sync mirrors"
steps:
  - id: check_adb
    type: adb_shell
    command: "getprop ro.product.device"
    expect: "r12s"
    on_fail: "stop"
  - id: sync_memory
    type: webhook_trigger
    code: "sync"
    wait: true
  - id: check_mega
    type: python
    script: "/root/check_mega_sync.py"
    on_fail: "warn"
```

### Engine actions
| Action | Description |
|--------|-------------|
| `adb_shell` | Run `/root/adb_main.sh shell <command>` |
| `adb_cmd` | Run `/root/adb_main.sh <subcommand>` (via android_ctl.sh) |
| `webhook_trigger` | POST to `:8322/trigger/script/<code>` |
| `python` | Run a python script in the proot |
| `bash` | Run a bash command in the proot |
| `tap` | `android_ctl.sh tap <x> <y>` (screen, last resort) |
| `text` | `android_ctl.sh text <string>` |
| `wait` | Sleep N seconds |
| `condition` | Check a condition, branch on result |

---

## 5. Data Flow

```
playbook.yaml → engine → adb_shell/webhook/python/bash → device/proot
                                             ↓
                                     runs.jsonl + audit.jsonl
                                             ↓
                                     memory repo (git)
                                             ↓
                                     GitHub + GitLab mirrors
```

---

## 6. Security Boundaries

| Boundary | Rule |
|----------|------|
| No root | Never assume `su` exists. Use ADB + Shizuku for elevation. |
| No secrets in git | `check_evidence.sh` blocks token-shaped matches before commit. |
| No reading `/root` from APKs | App uid cannot read proot files. Route through webhook `:8322` HTTP. |
| No screen taps as primary | Shell commands are auditable and repeatable; taps are fragile. |
| Device identity by product string | Never hardcode wireless IP:port (rotates every restart). |

---

## 7. Immediate Next Steps (build order)

1. **Build the playbook engine** (`/root/playbook_engine.sh` + YAML runner)
2. **Create starter playbooks** (health check, memory sync, backup, GUI status)
3. **Wire into webhook runner** (add `playbook` automation code)
4. **Test end-to-end** (trigger playbook via webhook, verify audit trail)
5. **Add Limbo VM workflow** (download ISO, create VM, boot, snapshot)

---

*Built 2026-10-26. This document is generated from PLAYBOOK.md, MEMORY.md, DEV-PAPERS.md, and live system state. Keep it in sync with `/root/dev-lab-memory/`.*
