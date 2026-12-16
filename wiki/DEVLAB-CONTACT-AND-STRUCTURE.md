# DevLab Contact Info & Structure Layout

**Version**: 1.0 | **Updated**: 2026-11-18 | **Owner**: Digivas.server

---

## 1. Contact & Identity

| Field | Value |
|---|---|
| **Lab Name** | Digivas DevLab |
| **Owner** | Digivas.server (Jean-Pierre van der Schyff) |
| **Primary Phone** | Samsung SM-S721B (Galaxy S24 FE) — `r12s` / Android 17 (SDK 37) |
| **Proot** | aarch64 openSUSE Tumbleweed (Termux / proot-distro) |
| **Tailscale IP** | 100.76.192.70 (phone) |
| **ADB Main** | `/root/adb_main.sh` (resolves `product:r12s`) |
| **ADB TV** | `/root/adb_tv.sh` (Changhong DVB99OB, 32-bit) |
| **WhatsApp Business** | 27641725210 (companion device, patched `whatsapp-cli`) |
| **WhatsApp Bridge** | `whatsapp serve` → 127.0.0.1:8787 (Bearer token) |
| **WhatsApp Relay Target (Sales Rep)** | `ses_e05a4e30affe5izYMQVi1CgY1G` — title "Sales-Rep", agent `sales-rep`, **MAIN** OpenCode server. ALL 1:1 inbound DMs route here (`whatsapp_feed.py --mode rep`). Set 2026-11-18 per owner directive; supervised in `loop_watchdog.sh` SVC_TABLE |
| **In-house Relay (internal contact / escalation)** | `127.0.0.1:8390` (`/root/inhouse_relay.py`, Bearer token `/root/inhouse/token`); producer `/root/inhouse-send "<text>" [source] [channel] [target]`; feed injects into an OpenCode session as untrusted data. Used by the rep to reach the owner/lab without touching WhatsApp |
| **Nested Sales Desk** | http://127.0.0.1:49375 (agent `sales-desk`) — kept for isolation; it does **not** define `sales-rep`, so it cannot host the current relay target |
| **Main OpenCode** | http://127.0.0.1:49374 (agent `dev-unlimited`) |
| **Webhook Runner** | http://127.0.0.1:8322 (`/root/webhook-runner/server.py`) |
| **OpenClaw Gateway** | ws://127.0.0.1:18789 (local) → inference: nvidia-api |

---

## 2. Repository & Storage Map

| Store | Path / URI | Purpose |
|---|---|---|
| **Memory Repo (Git)** | `/root/dev-lab-memory` | Durable knowledge, wiki, audit, sessions |
| **GitHub Mirror** | `git@github.com:digivasserver-ai/dev-lab-memory.git` | Private versioned mirror (`origin`) |
| **GitLab Mirror** | `git@gitlab.com:digivas.server/dev-lab-memory.git` | Private versioned mirror (`gitlab`) |
| **Mega Cloud** | `/Tumbleweed-Dev-Lab` (Digivas.server@gmail.com) | Bulk bytes, backup tarballs |
| **Local SQLite** | `/root/storage_map.db` | Scans, disks, files, sessions, mega_files |
| **Artifacts** | `/root/artifacts/<project>/` | APKs, tarballs, reports (SHA-256 + provenance) |
| **Tmp/Logs** | `/tmp/*.log` | Ephemeral, bounded retention |

---

## 3. Directory Structure (Projects & Builds)

```
/root/
├── dev-lab-memory/              # Git repo — durable knowledge (mirrored)
│   ├── MEMORY.md                # Full long-term memory (89 KB)
│   ├── MEMORY-CORE.md           # Compressed always-loaded layer
│   ├── MASTER_MAP.md            # Auto-generated system map
│   ├── STORAGE_MAP.md           # Auto-generated storage map
│   ├── DEV-PAPERS.md            # LLM entry point / reading order
│   ├── PLAYBOOK.md              # Implementations, defects, limitations
│   ├── wiki/                    # Topic docs (see §4)
│   ├── sessions/                # Terminal snapshots (LATEST.md → latest)
│   └── audit.jsonl              # Append-only tool-call trail
│
├── tools/                       # Mirrored tooling (committed to memory repo)
│   ├── devlab-supervisor/       # devlab_supervisor.py, devlab_tui.py
│   ├── devlab_bench/            # SM-S721B benchmarks
│   └── ...
│
├── devspace/                    # OpenCode workspace
│   ├── .opencode/               # Config, skills (25 Google android/skills)
│   ├── consciousness/           # Integrated assistant scaffold
│   ├── scripts/                 # Lab ops scripts
│   └── reports/                 # KNOLLAGE.md, etc.
│
├── Awesome-Android-Reverse-Engineering/  # Cloned reference (docs only)
│
├── cloudstream/                 # Upstream: recloudstream/cloudstream (GPL-3.0)
│
├── digivas-connect/             # **Project**: Branded fork of Cloudstream
│   ├── BRAND.md                 # 'Signal' concept (Dracula palette, play-caret glyph)
│   ├── arm-build-env.sh         # ARM build env (AGP 9.1.1, compileSdk 36)
│   └── app/...                  # Kotlin multi-module Gradle build
│
├── streamit/                    # Upstream: sinnedpenguin/streamit (MIT, SvelteKit)
│
├── webhook-runner/              # :8322 script runner (server.py + scripts/)
│
├── salesbot/                    # **Project**: WhatsApp sales bot (v1 DRY)
│   ├── salesbot.py              # Order flow, catalog, admin commands
│   ├── salesbot.db              # SQLite: catalog/orders/order_items
│   └── config.json              # admin_jids, replies_enabled:false
│
├── rishrelay/                   # **Project**: loopback relay for the rish-mcp agent (service 44)
│   ├── relay.py                 # WS face 127.0.0.1:8395 (app) + HTTP face :8396 (lab)
│   ├── selftest.py              # 14/14 mock-agent test, zero device involvement
│   └── audit.jsonl              # per-exec audit with stdout SHA-256 (NOT in git)
├── venvs/                       # Python virtual environments
│   └── devlab-tui/              # textual 8.2.8 (uv shim blocks pip)
│
├── .termux/                     # Termux:Boot scripts
│   └── boot/
│       ├── 05-devlab-device-settings
│       ├── 10-devlab-wake-lock
│       └── 99-devlab-supervisor
│
├── devlab_supervisor.py         # Supervisor daemon (Unix socket /run/devlab-supervisor.sock)
├── devlab_tui.py                # 4-tab Textual TUI (Launch/Build/Plan/Sales)
├── devlab-ctl                   # CLI wrapper for android_ctl.sh
├── adb_main.sh                  # ADB resolver + keepalive (product:r12s)
├── adb_tv.sh                    # ADB for TV device
├── adb_profile.sh               # Shared ADB functions
├── memory_sync.sh               # Memory layer verification + mirror push
├── master_map.sh                # Regenerates MASTER_MAP.md
├── map_storage.sh               # Local storage scan → storage_map.db
├── map_mega.py                  # Mega scan → storage_map.db:mega_files
├── map_storage_loop.sh          # 30-min loop (mapper + mega + master_map + git push)
├── savepoint.sh                 # Scan + commit + tag + tarball + dual sync + audit
├── devlab_init.sh               # One-word "Dev-Lab-init" (health + restart)
├── loop_watchdog.sh             # 22-service supervisor (Termux-supervised)
├── devlab_keepalive.sh          # Termux-side watchdog keeper (60s cadence)
├── devlab_ensure_stack.sh       # Proot-side stack recovery (called by keeper)
├── kazang_reauth.sh             # Kazang re-auth helper (owner-gated)
├── leak_scan.sh                 # Read-only credential hunt
├── scrub_history.sh             # History rewrite + force-push
├── android_ctl.sh               # ADB command toolkit (url, app, tap, shot, etc.)
├── list_apps.sh                 # Package inventory (pm list packages)
├── fetch_re_tools.sh            # jadx 1.5.6 + apktool 3.0.3 installer
├── re_apk.sh                    # 7-step offline APK triage
├── model_probe.sh               # LLM model verification (MODEL-400.md)
├── hf_probe.sh                  # HuggingFace MCP probe
├── suse_mcp_check.sh            # SUSE MCP server probe
├── opensuse_setup.sh            # openSUSE registration steps
│
├── .profile                     # Secrets: MEGA_*, GITHUB_*, GITLAB_TOKEN, HF_TOKEN
├── .config/opencode/opencode.jsonc  # OpenCode config (agents, permissions, refs)
└── opencode.db                  # Session database (v2 schema)
```

---

## 4. Wiki Index (Memory Repo → `/root/dev-lab-memory/wiki/`)

### Core Operations
| Doc | Purpose |
|---|---|
| `BUILD-AND-ROLE-BRIEF.md` | **START HERE** — consolidated role + all builds 2026-11-17 |
| `DEVLAB-TUI.md` | 4-tab console + supervisor guard + 9 defects |
| `MASTER_MAP.md` | Auto-generated system map (components, DB, mirrors) |
| `STORAGE_MAP.md` | Auto-generated storage map (disks, /sdcard/Download) |
| `METADATA-TIER.md` | Data-call economics (local 0.37ms vs adb 155ms+) |
| `SIGNAL-36.md` | Signal-36 killer: measurements, repro scripts |
| `TERMUX-PROCESS-HOLD.md` | Hardening: 60s keeper + boot entry (pending owner) |
| `WATCHDOG-FLAP-KILL-ON-EXIT.md` | Proot `--kill-on-exit` bug + fix |

### Android & Device
| Doc | Purpose |
|---|---|
| `ANDROID-INSTALLED-APPS.md` | Live inventory (664 total / 185 third-party / 30 disabled) |
| `APP-REGISTRY.md` | ID'd registry LAB-A01..A33 (Termux, Shizuku, root managers, etc.) |
| `ANDROID-RE-REFERENCES.md` | RE tool inventory (jadx/apktool PRESENT; ghidra/frida NOT) |
| `ADB-AUTOMATION-HANDBOOK.md` | Proot→Android command reference |
| `ADB-LINK-VIA-SHELL.md` | ADB link restore runbook (pairing code, endpoint receiver) |
| `SM-S721B-TUNING.md` | Measured memory/CPU profile (Exynos 2400) |
| `USB-C-HDMI-NO-VIDEO.md` | Dock diagnosis: no DP Alt Mode negotiation |
| `USB-DRIVE.md` | Two USB disks (80GB Seagate ro + unreadable SSD) |
| `VNC-CONTAINER.md` | UserLAnd Fedora 44 + Xtightvnc :5951 |
| `RISHMCP-RELAY.md` | rish-mcp agent RE + self-hosted loopback relay (adb-independent shell channel, service 44) |

### Sales & Kazang
| Doc | Purpose |
|---|---|
| `SALES-REP-FIELD-GUIDE.md` | **Rep operating rules** (activate on "sales mode") |
| `KAZANG-PRODUCT-CATALOG.md` | 8 product families + providers (internal only) |
| `KAZANG-REAUTH.md` | Re-auth runbook (owner-gated, 4 steps) |
| `SALES-SYSTEM-UNIFICATION.md` | TUI rep = voice; salesbot = ledger/guard |
| `THE-DIGIVAS-SALES-STORY.md` | Master narrative (north star, culture, stack, blocker) |
| `OWNER-FOCUS-SPAZA-CONTEXT.md` | Owner's personal framing (spaza = daily function) |
| `SELLING-THE-SPAZA-LESSON.md` | Nando's RSA positioning lesson |
| `CUSTOMER-LANGUAGE-AND-ISSUES.md` | How humans actually speak + error vocabulary |
| `CUSTOMER-LANGUAGE-3-PASSES.md` | 3 more passes (WhatsApp bot, Ozow FAQ, SARS T&C) |
| `KAZANG-ORIENTATION-SOURCES.md` | Genuine vendor material + live backend = 0 products |
| `WHATSAPP-CLI.md` | WhatsApp Business as OpenCode skill (patched, verified) |
| `WHATSAPP-SALESBOT.md` | Autonomous sales bot (v1 DRY, v2 pending) |
| `WHATSAPP-BOT-BENCHMARKS.md` | Real WhatsApp portal patterns (SARS, KFC, banks) |

### AI & Memory
| Doc | Purpose |
|---|---|
| `AI-MEMORY-LAYER.md` | v2 (5-min cycle, guardrails, service 15/15); v1 killed; code HELD |
| `TWO-MODEL-LINK.md` | Two OpenCode models (lab vs owner TUI) + relay |
| `PROMPT-HEADER.md` | Reusable prompt scaffold |
| `TYPESAFE-AI.md` | Structured LLM eval SDK (noul/num/bool/enum) |
| `HF-INFERENCE.md` | HuggingFace MCP (VERIFIED working; Inference Providers 402) |

### External References
| Doc | Purpose |
|---|---|
| `ANDROID-AI-DEV-WIKI.md` | Research: Termux assistants, MCP servers, docs pipeline |
| `ANDROID-RE-REFERENCES.md` | Cloned Awesome-Android-RE + tool inventory |
| `SPAZZAONE-RE.md` | Third-party SpazaOne assessment (Flutter/Firebase POS) |
| `GEMINI-OVERLAY-AND-OPENCLAW-RE.md` | Gemini overlay (Velvet/Robin) + OpenClaw gateway (VERIFIED) |
| `POST-TUMBLEWEED.md` | Original Tumbleweed data post + build study |
| `REINIT.md` | Rebuild lab from wiped phone |
| `CONTROL-CENTER.md` | Planned single-app consolidation |
| `HEYPUTER-BUILDER.md` | HeyPuter/builder collaboration assessment |
| `ASHELLYOU.md` | aShellYou ADB client assessment (prior art) |
| `TV-LINK-FLOATING-CONTROLLER.md` | Phone→TV remote concept (stills vs live video) |
| `MODEL-400.md` | Which LLMs actually work here (catalog ≠ entitlement) |
| `PYTHON-ANDROID-GUI.md` | Research: Kivy vs BeeWare, Buildozer vs Briefcase |
| `CONTRIBUTED-WORK.md` | Ledger of third-party contributions (aShellYou build) |
| `MIRROR-PARITY.md` | GitHub/GitLab must end at SAME commit (--push-only fix) |

---

## 5. Project & Build Separation

### Active Projects (Have Build Outputs)

| Project | Type | Build Location | Artifacts | Status |
|---|---|---|---|---|
| **Digivas Connect** | Android (Kotlin/Gradle) | `/root/digivas-connect/` | `/root/artifacts/digivas-connect/*.apk` | ARM build ready (AGP 9.1.1, sdk 36) |
| **WhatsApp Salesbot** | Python (asyncio) | `/root/salesbot/` | `/root/artifacts/salesbot/salesbot.db` | v1 DRY running (service 11) |
| **DevLab Supervisor + TUI** | Python (asyncio + textual) | `/root/tools/devlab-supervisor/` | `/root/tools/devlab-supervisor/*.py` | Committed, watchdog-only mode |
| **Cloudstream (upstream)** | Android (Kotlin/Gradle) | `/root/cloudstream/` | GitHub Releases (v4.8.0) | GPL-3.0, no illegal extensions |
| **Streamit (upstream)** | Web (SvelteKit) | `/root/streamit/` | `build/` (npm run build) | MIT, local experiments |
| **rish-relay** | Python (websockets asyncio) | `/root/rishrelay/` | RE'd APK at `/root/artifacts/rishmcp/`; audit.jsonl local | LIVE 2026-12-16, service 44/44, self-test 14/14 — `RISHMCP-RELAY.md` |

### Reference Repos (No Build Here)

| Repo | Path | Purpose |
|---|---|---|
| Awesome-Android-RE | `/root/Awesome-Android-Reverse-Engineering/` | Docs only (tools, CTFs, training) |

### Build Environment Scripts

| Script | Purpose |
|---|---|
| `/root/arm-build-env.sh` | **Source this** for ARM builds (NDK paths, cargo-arm, gradle-arm, aapt2 override) |
| `/root/fetch_re_tools.sh` | Install/verify jadx 1.5.6 + apktool 3.0.3 |
| `/root/model_probe.sh` | Verify LLM models (--quick, --providers, --check, --json) |

---

## 6. Service Architecture (Supervised)

### `loop_watchdog.sh` — 30 services @ 2026-11-19 (Termux-supervised; always derive with `--status`)
> Count has moved since this snapshot: **44 services @ 2026-12-16** (added since: camview relay, rish relay, device metrics recorder/watcher, thermal alarm relay, fork-check relay, IntelliJ, social listening, and others — the table below is the 2026-11-19 view; `--status` is the only truth).

| # | Service | Command | Healthcheck |
|---|---|---|---|
| 1 | `mapper_loop` | `/root/map_storage_loop.sh` | pidfile + pgrep |
| 2 | `relay_watch` | `/root/relay_watch.sh` | pgrep |
| 3 | `hc_loop` | `/root/hc_loop.sh` | pgrep |
| 4 | `endpoint_sync` | `/root/endpoint_sync.py` | pgrep |
| 5 | `autoconnect` | `/root/autoconnect.sh` | pgrep |
| 6 | `inbox_watch` | `/root/inbox_watch.sh` | pgrep |
| 7 | `devlab_watch` | `/root/devlab_watch.sh` | pgrep |
| 8 | `token_watchdog` | `/root/token_watchdog_loop.sh` | pgrep |
| 9 | `whatsapp_bridge` | `whatsapp serve` | curl :8787/health |
| 10 | `whatsapp_feed` | `/root/whatsapp_feed.py` (→ nested :49375) | pgrep |
| 11 | `whatsapp_salesbot` | `/root/salesbot/salesbot.py` | pgrep |
| 12 | `tailscale_vpn` | `tailscaled --tun=userspace-networking` | pgrep |
| 13 | `nostr_bus` | `/root/nostr_bus.py` | pgrep |
| 14 | `openclaw_gateway` | `npx openclaw@2026.11.1` | pgrep + nodes list |
| 15 | `ai_memory_layer` | `/root/ai_memory_layer_v2.py` | pgrep |
| 16 | `android_settings_sync` | `/root/android_settings_sync.sh` | pgrep |
| 17 | `webhook_runner` | `/root/webhook-runner/server.py` | curl :8322/health |
| 18 | `in_house_relay` | HTTP inbox :8390 | pgrep |
| 19 | `in_house_feed` | injects → OpenCode session | pgrep |
| 20 | `conn_health` | connectivity probe | pgrep |
| 21 | `apkvision_mail_watch` | mail monitor | pgrep |
| 22 | `nested_sales_desk` | OpenCode :49375 (sales-desk agent) | curl :49375/api/config |

> **Count from**: `loop_watchdog.sh --status` (never from prose)

### `devlab_supervisor` — 0 Managed Services (Watchdog-Only Mode)

| Service | Status | Reason |
|---|---|---|
| All 10 cross-cutting | **Refused** | Guard: already in `SVC_TABLE` |
| `devlab-init` | Available | One-shot, not in watchdog |
| `termux-wake-lock` | Available | Monitor only (runs Termux-side) |

---

## 7. One-Word Commands

| Say | Script | Effect |
|---|---|---|
| `"Dev-Lab-init"` | `/root/devlab_init.sh` | Health check, ensure loop, fresh scans, env checks |
| `"save point"` | `/root/savepoint.sh` | Scan + mega + commit + tag + tarball + dual sync + audit |
| `"master map"` | `/root/master_map.sh` | Regenerate MASTER_MAP.md |
| `"memory sync"` | `/root/memory_sync.sh` | Verify + repair memory layer, push both mirrors |
| `"leak scan"` | `/root/leak_scan.sh` | Read-only credential hunt |
| `"scrub history"` | `/root/scrub_history.sh` | Rewrite history from .profile + force-push |
| `"suse check"` | `/root/suse_mcp_check.sh` | Probe SUSE MCP (11 read-only calls) |
| `"opensuse setup"` | `/root/opensuse_setup.sh` | Print registration steps + profile path |

---

## 8. Secrets & Credentials (Never in Git)

| Secret | Home | Used By |
|---|---|---|
| `MEGA_*` | `/root/.profile` | `map_mega.py`, `mega_cli.py`, `savepoint.sh` |
| `GITHUB_*` | `/root/.profile` | `github_sync.sh`, `memory_sync.sh` |
| `GITLAB_TOKEN` | `/root/.profile` | `gitlab_sync.sh`, `memory_sync.sh` |
| `HF_TOKEN` | `/root/.profile` | `hf-mcp-server` MCP |
| `NUTSTORE_PASS` | `/root/.config/opencode/opencode.jsonc` | Nutstore client (parked) |
| Kazang session | `/root/.config/kazang/session.json` | `/root/bin/kazang` CLI |
| Kazang creds (transient) | `/root/.config/kazang/creds.env` | `/root/kazang_reauth.sh` (delete after) |
| WhatsApp bridge token | `/root/.config/whatsapp-cli/token` | `whatsapp serve` + `wasend` |
| OpenClaw creds | Keystore `openclaw.node.secure` | `openclaw` CLI + gateway |

> **Policy**: Disposable by design; `chmod 600` not enforced in proot. Rotate via `CREDENTIALS.md`.

---

## 9. Verification Commands (Quick Health)

```bash
# Supervisor + TUI
echo '{"cmd":"status_all"}' | socat - UNIX-CONNECT:/run/devlab-supervisor.sock
devlab_tui.py --tab dev

# Watchdog
/root/loop_watchdog.sh --status
/root/loop_watchdog.sh --health

# ADB
/root/adb_main.sh --check && echo "ADB OK"
adb devices -l | grep r12s

# Mirrors
git -C /root/dev-lab-memory rev-parse HEAD
git -C /root/dev-lab-memory rev-parse origin/master
git -C /root/dev-lab-memory rev-parse gitlab/master

# Kazang
/root/bin/kazang session
/root/bin/kazang menu 2>&1 | head -3

# WhatsApp
curl -sf http://127.0.0.1:8787/health && echo "Bridge OK"
pgrep -f whatsapp_feed.py && echo "Feed OK"

# Memory
/root/memory_sync.sh --check

# Storage
/root/map_storage.sh --quick
```

---

## 10. Adding a New Project

1. **Create project dir**: `/root/<project-name>/`
2. **Add build script**: `/root/<project-name>/build.sh` (signal-36 hardened)
3. **Artifacts to**: `/root/artifacts/<project-name>/` with `SHA256SUMS` + provenance
4. **Document in**: `/root/dev-lab-memory/wiki/<PROJECT-NAME>.md`
5. **If supervised**: Add to `loop_watchdog.sh` `SVC_TABLE` + restart watchdog
6. **If cross-cutting**: Add to `devlab_supervisor` DB (guard will allow if not in watchdog)
7. **Commit**: `memory sync` → dual mirror push

---

## 11. Key Principles (From MEMORY-CORE)

- **F-010**: Signal 36 — `trap '' 36` first line; exposure = spawn count; batch probes
- **F-011**: Atomic writes — tmp + `os.replace`/`mv`; `chmod 0644`
- **F-012**: Never bluff — VERIFIED/RECORDED/DEFECT only; empty probe = INCONCLUSIVE
- **F-013**: Device actions gated by `/root/devscope/devscope.py` (deny-first)
- **F-014**: `/root/check_evidence.sh` blocks screenshots/dumpsys/APKs from commits
- **F-015**: Secrets in `/root/.profile` + opencode config only
- **F-016b**: Both mirrors must end at SAME commit (`--push-only` reconcile)
- **F-017**: Three maps — MASTER_MAP (system) ≠ STORAGE_MAP (scan) ≠ Memory Repo (knowledge)
- **F-018**: Data-location rule — durable→memory repo, builds→project dir, artifacts→/root/artifacts, secrets→.profile, logs→/tmp
- **F-019**: Sales-rep mode OFF by default; activate only on "sales mode"

---

**End of Document** — This is the canonical structure reference. Update via `memory sync` after changes.