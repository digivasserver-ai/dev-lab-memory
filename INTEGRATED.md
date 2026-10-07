# INTEGRATED — list of integrated programs

Every program, server, skill, service and endpoint wired into the dev lab, with
its **live state** as observed 2026-10-07 23:03Z. Companion to `MASTER_MAP.md`
(which maps data flow and storage) — this file answers *"what is connected?"*.

Status key: `LIVE` = process confirmed running · `DOWN` = on disk, not running ·
`PARKED` = integrated but deliberately not used · `BROKEN` = installed but non-functional.

---

## 1. Agent skills — 38 in two locations

| where | count | source | scope |
|---|---|---|---|
| `/root/.config/opencode/skills/` | **25** | `github.com/android/skills` (byte-identical to source; mirrored in `/root/devspace/.opencode/skills/`) | global |
| `/root/.agents/skills/` | **13** | `firebase/agent-skills` via `npx skills add` | project (`/root`) |

Both locations are discovered by opencode — the Firebase set already surfaced as new
available skills the moment it landed. Integrity for the Firebase set is in
`/root/skills-lock.json` (one `computedHash` per skill, used by `skills update` /
`experimental_install` to detect drift). Verified: 13 dirs, each with a `SKILL.md`,
installed **copy** mode (real files, not symlinks).

### Firebase skills — 13

Installed 2026-10-07. Every one reported `gen: safe`, `socket: 0 alerts`, `snyk: low`
(https://skills.sh/firebase/agent-skills).

| skill | what it does |
|---|---|
| `firebase-basics` | CLI setup/login (`--no-localhost`), project create/use, download `google-services.json` / `GoogleService-Info.plist` |
| `firebase-auth-basics` | Firebase Authentication: sign-in, user management, secure data access |
| `firebase-firestore` | Firestore databases, data modelling, rules, indexes, SDKs (Web/Python/iOS/Android/Flutter) |
| `firestore-rules-creation` | Author and harden production `firestore.rules` |
| `firebase-security-rules-auditor` | Audit Firestore/Storage rules for vulns, privilege escalation, red-team scoring |
| `firebase-crashlytics` | Crashlytics provisioning, SDK usage, crash reporting |
| `firebase-data-connect` | Firebase Data Connect (SQL/PostgreSQL): schemas, queries, typed SDKs |
| `firebase-hosting-basics` | Classic Hosting for static/SPA/microservices, preview channels |
| `firebase-app-hosting-basics` | App Hosting for Next.js/Angular SSR, `apphosting.yaml`, GitHub CI/CD, Blaze billing |
| `firebase-remote-config-basics` | Remote Config templates, feature flags, fetch/activate, SDK setup |
| `firebase-ai-logic-basics` | Firebase AI Logic (Gemini API): setup, multimodal, structured output |
| `extension-to-functions-codebase` | Firebase Extension → standalone Cloud Functions codebase, V1→V2 triggers |
| `xcode-project-setup` | iOS/Xcode project configuration |

### Android skills — 25

Installed from `https://github.com/android/skills` into
`/root/.config/opencode/skills/` (byte-identical to source; mirrored in
`/root/devspace/.opencode/skills/`). Verified: 25 dirs, each with `SKILL.md`.

### Build & migrate
| skill | what it does |
|---|---|
| `agp-9-upgrade` | Migrate a project to Android Gradle Plugin 9 (not for KMP) |
| `android-cli` | Install/use the `android` CLI — projects, devices, AVDs, docs, skills |
| `migrate-xml-views-to-jetpack-compose` | Step-by-step XML View → Compose migration |
| `leanback-to-compose-tv-migration` | Leanback/Views/Support Fragments → Compose for TV |
| `navigation-3` | Install/migrate to Jetpack Navigation 3; backstacks, scenes, deep links |
| `edge-to-edge` | Adaptive edge-to-edge, IME insets, system-bar legibility |
| `testing-setup` | Testing strategy: unit, UI, screenshot, end-to-end harnesses |
| `r8-analyzer` | Find redundant/broad R8 keep rules, shrink app size |
| `play-billing-library-version-upgrade` | Migrate legacy Play Billing Library versions |
| `styles` | **Jetpack Compose Styles API** — *EXPERIMENTAL, needs alpha Compose* |

### UI & device form factors
| skill | what it does |
|---|---|
| `adaptive` | Adapt UI to phone/tablet/foldable/laptop/TV/Auto/XR via MediaQuery |
| `wear-compose-m3` | Wear OS Compose Material3 screens, ambient mode, previews |
| `display-glasses-with-jetpack-compose-glimmer` | XR display-glasses apps with Compose Glimmer |
| `camerax` | CameraX capture lifecycles, interop, ML Kit / Media3 |
| `media3-cast-integration` | Google Cast via Media3 (`CastPlayer`, OptionsProvider) |
| `navigation-event` | Back gestures + Predictive Back via `androidx.navigationevent` |

### Security & policy
| skill | what it does |
|---|---|
| `android-intent-security` | Audit Intents to stop Intent Redirection / unauthorised access |
| `android-permissions-security` | Audit Manifest permissions, IPC, signatures, runtime flows |
| `play-policy-insights` | Cross-reference code vs Play Store declarations → compliance report |

### Platform features
| skill | what it does |
|---|---|
| `appfunctions` | Expose user workflows as AppFunctions agents can trigger |
| `ml-kit-genai-prompt-api` | ML Kit GenAI Prompt API → on-device Gemini Nano |
| `restore-credentials` | Silent sign-in on new devices via Restore Credentials |
| `verified-email` | OTP-less email verification via Credential Manager |
| `engage-sdk-integration` | Play Engage SDK integration/debugging |
| `android-profiler` | Traces, heap dumps, method recording, jank/leak diagnosis |

---

## 2. MCP servers — 3

Configured in `/root/.config/opencode/opencode.jsonc`.

| server | type | launcher | state |
|---|---|---|---|
| `suse-linux` | local | `/root/.local/bin/uv` | **LIVE** — 22 tools, proot-safe read-only set (`SUSE.md`) |
| `gitlab` | remote | — | **LIVE** — backs `glab` 1.120.0 mirror work |
| `nutstore` | local | `uvx nutstore-mcp` | **PARKED** — auth 401, no DISPLAY/Xvfb (MASTER_MAP §9.1) |

Local server tree: `/root/mcp/suse-mcp/` + `suse-mcp-tumbleweed.patch`.
Probe: `suse_mcp_check.sh` (one-word `suse check`, 11 read-only calls).

> MCP servers are **process-bound**: fixes on disk need an opencode restart, and
> a killed server does not respawn (`PLAYBOOK.md` §3).

---

## 3. Memory layer wiring — 5 + 14

What the AI actually loads, read from `opencode.jsonc` (verified, not remembered):

**Always-on (5):** `MEMORY.md` · `MASTER_MAP.md` · `DEV-PAPERS.md` ·
`/root/STORAGE_MAP.md` · `/root/sessions/LATEST.md`

**On-demand references (14):** `dev-papers` `memory` `master-map` `playbook`
`session-index` `credentials` `github` `gitlab` `mega` `post-tumbleweed`
`suse-linux` `knollage` `consciousness` `prompt-header`

Integrity check: `memory_sync.sh` (one-word `memory sync`).

---

## 4. Webhook runner — 1 service, 6 scripts, 2 automations

`/root/webhook-runner/server.py`, **LIVE** (pid 24383, `0.0.0.0:8322`), Bearer-token auth.

**Scripts** (`/trigger/script/{code}`): `health` `sync` `backup` `adb-devices` `endpoint` `sessions`
**Automations** (`/trigger/automation/{code}`): `status` `nightly`
**Deck:** `GET /presentation` (no token — single hardcoded file)

Token accepted as `Authorization: Bearer` or `?token=`; every run appended to `runs.jsonl`.

---

## 5. Digivas Homelab APK — 17 connectors

`dev.digivas.homelab` — HOME-screen launcher, installed and running (pid 7833), verified on device 2026-10-07.

| # | connector | reads | state |
|---|---|---|---|
| 1 | `heartbeat` | `tail -1 /root/hc_ping.log` | **dead source** — app uid can't read `/root` (DEFECT-12) |
| 2 | `adb endpoint` | `head -1 /root/adb_endpoint.txt` | **dead source** — same |
| 3 | `watchers` | `pgrep … \| wc -l` | works (reported `1`; under-counts, DEFECT-11) |
| 4 | `webhook runner` | `nc` → `127.0.0.1:8322/health` | **LIVE** — `HTTP/1.0 401 Unauthorized` |
| 5 | `storage` | `df -h /root` | false-green (DEFECT-11) |
| 6 | `memory` | `/proc/meminfo` | works |
| 7 | `mega storage` | `STORAGE_MAP.md` | works |
| 8 | `github sync` | `github_sync.sh` present | works |
| 9 | `gitlab sync` | `gitlab_sync.sh` present | works |
| 10 | `memory sync` | `memory_sync.sh` present | works |
| 11 | `suse mcp` | server binary present | works |
| 12 | `devlab init` | `devlab_init.sh` present | works |
| 13 | `savepoint` | `savepoint.sh` present | works |
| 14 | `gmail` | Gmail cache | works |
| 15 | `gmail oauth` | `oauth_token.json` | works |
| 16 | `gmail imap` | `python3 -c import imaplib…` | broken — no `python3` for app uid |
| 17 | `cloudflare` | `pgrep -f cloudflared` | broken — `cloudflared` ABSENT on host |

Menus: List / Add / Test / Configure / Apply connector; `Test Connector` reports real probe output.

---

## 6. Background services — 8 of 8 running ✅ (restored 2026-10-07 23:20Z)

Liveness tested with `kill -0` on the pidfile pid — never `[ -s pidfile ]`, because a
stale pidfile is non-empty while its process is dead. For a `setsid` orphan use
`ps -eo ppid,args | awk '$2==1'` instead of `pgrep -f`: **the pattern appears in your
own command line**, so a bare `pgrep -f` counts the shell asking the question.

| service | script | pid | state |
|---|---|---|---|
| storage mapper loop | `map_storage_loop.sh` | 7608 | **LIVE** (was already) |
| relay watcher | `relay_watch.sh` | 27649 | **LIVE** (recovered via `devlab_init.sh`) |
| healthchecks watchdog | `hc_loop.sh` | 12398 | **LIVE** (was DOWN ~33h) |
| endpoint receiver | `endpoint_sync.py` | 12372 | **LIVE** — `127.0.0.1:8399` |
| adb autoconnect | `autoconnect.sh` | 12386 | **LIVE** (60s watch) |
| inbox watcher | `inbox_watch.sh` | 28172 | **LIVE** (restarted twice by the kill test) |
| periodic init loop | `devlab_watch.sh` | 12371 | **LIVE** — 300s, skip-gated |
| **loop watchdog** | `loop_watchdog.sh` | 26859 | **LIVE** — `--daemon`, 30s, supervises 7 |

*Pids are a snapshot at 2026-10-07 23:33Z and drift by design — `loop_watchdog.sh --status`
is the live source of truth.*

**Not a service:** `screen_buffer.sh` is an on-demand `start`/`stop`/`status` capture tool.
A dead `screen_buffer.pid` is its normal idle state and was mis-counted as a failure in
the first draft of this file. Likewise `demo.pid` / `fallback_hold.pid` are one-shot tools.
Supervising `screen_buffer` would start permanent device-side screencaps and burn its 5GB
buffer — it must stay **unsupervised**, and that is written into `SVC_TABLE`'s header.

**Who can restart what (this is the actual supervision topology):**

| reviver | covers |
|---|---|
| `boot_tasks.sh` (runs at boot) | mapper loop + Shizuku **only** |
| `devlab_init.sh` (invoked by `devlab_watch` every 300s) | mapper loop **and** relay loop — separate blocks, each with its own `kill -0` pidfile guard |
| `loop_watchdog.sh` (30s tick) | **7 of 8** — everything except itself |

Before 2026-10-07 the watchdog covered only mapper + relay, so `hc_loop`, `endpoint_sync`,
`autoconnect`, `inbox_watch` and `devlab_watch` were restarted by **nobody**. That gap is
what let five services die and stay dead while every per-check stayed green.

**Launch contract:** every one of these is `setsid nohup <script> >/tmp/<name>.out 2>&1 </dev/null &`,
which is what lets them survive the Android foreground freeze. Nothing is started by a
supervisor at boot — on a cold boot only the mapper comes back, so the watchdog must be
started by hand:

```
setsid setsid nohup /root/loop_watchdog.sh --daemon >/tmp/loop_watchdog.out 2>&1 </dev/null &
```

**The one-pass liveness check** (answers *"is anything scheduled at all?"*):

```
/root/loop_watchdog.sh --status     # every service + pid, then "N/7 up, supervision gap: ..."
```

**What was silent before the fix (kept as evidence):**
- `hc_ping.log` last written **2026-10-06 13:50** — **~33h29m with no external heartbeat**,
  and every one of those last entries was `DOWN ... failing: autoconnect`.
- `endpoint_sync.log` last written **2026-10-06 13:40** — no auto-reconnect, which is why
  ADB dropped mid-session on 2026-10-07 and had to be re-established by hand.
- First successful ping after the fix: `2026-10-07T23:20:03 UP auto 2319 | mapper=up
  receiver=up autoconnect=up adb=device scan=25m (ping=200)` — healthchecks.io returned
  **200**. A local log line alone would not have proved that.

**Even a running watchdog could not have caught that outage** — at the time it supervised only
mapper + relay, so five of the six dead services were invisible to it. It now supervises all
seven, and that claim was tested rather than asserted: kill a live service, watch the watchdog
bring it back, then kill it again inside the backoff window and watch it *refuse* to. See
`PLAYBOOK` DEFECT-15 (outage + restoration), DEFECT-16 (the pidfile self-deletion bug found while
fixing it), and the *"Supervision extended from 2 to 7 services"* evidence table.

---

## 7. Cloud stores — 4

| store | role | how it is integrated | state |
|---|---|---|---|
| **Mega** | primary byte store | `/root/mega_cli.py` + `/root/map_mega.py` (custom SDK; **no `mega` binary**) | LIVE — 1,423,216 files mapped, folder `/Tumbleweed-Dev-Lab` |
| **GitHub** | versioned mirror | `/root/bin/gh` 2.102.0 + `github_sync.sh` | LIVE — `digivasserver-ai/dev-lab-memory` |
| **GitLab** | 2nd mirror | `/root/bin/glab` 1.120.0 + `gitlab_sync.sh` | LIVE — `digivas.server/dev-lab-memory` |
| **Nutstore** | parked | `/root/.nutstore/dist` (SWT/JRE tray client) | **PARKED** — 401 + headless |

---

## 8. Device / ADB tooling

| program | path | purpose |
|---|---|---|
| `adb_main.sh` | `/root/` | default `$ADB`; pins SM-S721B by `product:r12s` |
| `adb_tv.sh` | `/root/` | AI PONT TV, `product:DVB99OB` @ 192.168.1.12:5555 |
| `android_ctl.sh` | `/root/` | url / app / text / tap / swipe / notif / grant / shot |
| `playbook_run.sh` | `/root/` | playbook-driven ADB automation |
| `shizuku_up.sh` + `rish` | `/root/`, `/sdcard/sui/` | Shizuku 13.6.0 privileged shell |
| `endpoint_sync.py` | `/root/` | webhook receiver on `:8399` (loopback-only since DEFECT-8) |
| `autoconnect.sh` | `/root/` | wireless-debug reconnect |
| `screen_buffer.sh` / `screen_record.sh` | `/root/` | screencap helpers |

Two devices kept apart by **product string**, never bare serial (`MEMORY.md` "Device mix-up").

---

## 9. Build toolchain

| tool | version / path | state |
|---|---|---|
| `build_apk.sh` | `/root/` — kotlinc → d8 → aapt2 → zipalign → apksigner | LIVE (keystore now stable, DEFECT-10) |
| `kotlinc` | 2.4.20, Termux toolchain | LIVE |
| `java` | 17.0.20 (build) + 21 (d8/apksigner) | LIVE |
| `gradle` | 9.8.0 | **BROKEN for Kotlin plugin** — `NoSuchMethodError`, hence `build_apk.sh` |
| `aapt2` | Termux native `2.20-android-16.0.0_r4` via `aapt2FromMavenOverride` | LIVE |
| `cargo` / `rustc` | aarch64-linux-android target | simple crates OK; NDK cross-compilers are x86_64 → blocked |
| `uv` / `uvx` | `/root/.local/share/../bin/` | LIVE (drives MCP + python shim) |
| `python3` | `/root/bin/python3` → uv CPython 3.10 shim | LIVE (no system python) |

**APKs built here:** `dev.digivas.homelab` (launcher), PureShell (1.4 MB, no proot/ptrace),
UniHub, `ktdemo`.

---

## 10. Integration endpoints (names only — values never listed)

Environment hooks sourced from `/root/.profile`, by variable **name**:

`GITHUB_TOKEN` `GITHUB_USER` `GITLAB_TOKEN` `GMAIL_USER` `GMAIL_APP_PASSWORD`
`HC_API_KEY` `HC_PING_URL` `MEGA_EMAIL` `MEGA_PASSWORD` `SERVICE_KEY`

External services: **healthchecks.io** watchdog, **Gmail** (OAuth + IMAP),
**Mega**, **GitHub**, **GitLab**. `cloudflared` is probed by the APK but **not installed**.

Secrets are free/disposable by policy — `CREDENTIALS.md` is a swap runbook, not a defence
plan (`chmod` is not enforced in this proot).

---

## 11. One-word commands

| say | runs |
|---|---|
| `Dev-Lab-init` | `devlab_init.sh` |
| `save point` | `savepoint.sh` |
| `master map` | `master_map.sh` |
| `memory sync` | `memory_sync.sh` |
| `leak scan` | `leak_scan.sh` |
| `scrub history` | `scrub_history.sh` |
| `suse check` | `suse_mcp_check.sh` |
| `opensuse setup` | `opensuse_setup.sh` |

---

## 12. Known-broken integrations

| program | state |
|---|---|
| `node` / `npx` | **BROKEN** — `/usr/bin/node` is a libalternatives stub; real binary needs `libcares.so.2`. RPM is cached: `zypper in libcares2`. Blocks `npx skills add`. |
| `bun` | ABSENT — needed for `opencode` on Android (only runtime with an Android build) |
| `rclone` | ABSENT — proposed Termux Connector Patch not built |
| `cloudflared` | ABSENT — yet the APK has a `cloudflare` connector probing for it |
| `mega` CLI | ABSENT — Mega integration is the custom `mega_cli.py`, not a vendor CLI |
| Nutstore | PARKED — 401 + no X display |

---

*Regenerate the live numbers with `master map`. Add a row when an integration is
added or removed; never silently drop one.*
