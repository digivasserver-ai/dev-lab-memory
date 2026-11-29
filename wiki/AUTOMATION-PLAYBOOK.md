# Automation Playbook — ADB Deeplink & Shell Automation

Status: **IMPLEMENTED v1** (2026-10-03) | Goal: playbook-driven automation from Termux proot → ADB → phone

## What is live

- Executor: `/root/playbook_run.sh` (`list` | `validate <file>` | `run <file> [--dry-run]`) → dispatches to `/root/android_ctl.sh`. Fail-fast with one retry (the freeze SIGINTs pipelines spuriously).
- Playbooks: `/root/playbooks/` — `device-info.yaml`, `open-url.yaml`, `test-notification.yaml`, `take-screenshot.yaml`. All validated; `device-info` + `take-screenshot` + `notif` verified live on SM-S721B.
- Contract for any launcher: `adb shell am start -a android.intent.action.VIEW -d "digivas://playbook?name=<file>"` → host maps `<file>` to `/root/playbooks/<file>.yaml` → runs `playbook_run.sh run <file>` in the proot and reports the result (notification recommended as the out-of-band channel).

## Vision

Define automation sequences as YAML playbooks. Execute them from the proot via ADB shell commands + screen taps. Focus on shell, not screen. Live screen view is nice-to-have.

```
┌─────────────────────────────────────────────────────┐
│  Playbook YAML                                      │
│  (defined in /root/playbooks/)                      │
└────────────────────┬────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────┐
│  Playbook Engine (proot)                            │
│  - parse YAML → steps                               │
│  - execute steps via adb shell                      │
│  - log results                                      │
└────────────────────┬────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────┐
│  ADB shell (uid 2000, no root)                      │
│  - am start, pm, settings, input, screencap         │
└────────────────────┬────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────┐
│  Android Phone (SM-S721B, Android 17 / SDK 37)     │
│  - apps, deeplinks, notifications                   │
└─────────────────────────────────────────────────────┘
```

## APK housing model (user directive 2026-10-03)

Each APK is a housing for tool calls matching its function. The playbook is a
reference map: step → package → function → transport (ADB shell, intent, or proot).

| APK (housing) | function (tool calls it owns) | transport |
|---|---|---|
| `com.termux` | shell, proot (everything in `/root`) | proot direct |
| `com.termux.api` / `com.termux.tasker` | event-driven commands, Tasker bridge | intent / API |
| `io.github.swiftstagrime.termuxrunner` | widget/QS/event-triggered Termux runs **+ local HTTP trigger API** (see below) | widget / QS tile / receiver / **HTTP 127.0.0.1:8322** |
| `com.defang.launcher` | UI control (accessibility + notification listener) | accessibility service |
| `com.katoaapps.openminilaunch` | default HOME, app launching | HOME intent |
| `com.autopi` | image jobs (`convert-to-webp` profile verified in pastes) | AutoPie profile |
| `alsultan.shell` | `.sh`/`.apk` VIEW+SEND handling | VIEW/SEND intent |
| `moe.shizuku.privileged.api` | elevated app-context calls (rish) | Shizuku binder |
| `adb.captain` / `app.devswitch` | ADB endpoint mgmt (roles TBD live) | app UI |
| `in.hridayan.ashell` | on-device ADB shell (self-pair WiFi ADB + Shizuku + 10 QS tiles) | app UI (SEND/QS, no VIEW) |
| `dev.digivas.unihub` | unified messaging hub (NotificationListener connector + badge inbox + inline reply) | own APK, built offline in `/root/unihub` |

Routing rule: a playbook step names the housing (`package:`) and the function
(`action:` + params); the executor picks the transport. Shell-first still holds —
prefer the housing that exposes a non-visual function (API/intent/service) over taps.

## Playbook Format

```yaml
name: "Open Google Docs"
description: "Launch Google Docs and create a new document"
author: "digivas"
version: 1
tags: [docs, google]

steps:
  - action: app
    package: "com.google.android.apps.docs.editors.docs"
    description: "Launch Google Docs"

  - action: wait
    ms: 2000
    description: "Wait for app to load"

  - action: tap
    x: 540
    y: 1200
    description: "Tap the + button"

  - action: wait
    ms: 1000

  - action: text
    string: "Hello from playbook"
    description: "Type a title"

  - action: key
    keycode: "KEYCODE_HOME"
    description: "Go home"
```

## Actions

All actions map to `android_ctl.sh` commands:

| Action | Parameters | Description | android_ctl.sh equivalent |
|---|---|---|---|
| `app` | `package` | Launch app by package | `app <pkg>` |
| `url` | `url` | Open URL/deeplink in browser | `url <url>` |
| `deeplink` | `scheme`, `host`, `path`, `data` | Open custom deeplink | `url <scheme>://<host><path>` |
| `text` | `string` | Type into focused field | `text <string>` |
| `key` | `keycode` | Send keyevent | `key <keycode>` |
| `tap` | `x`, `y` | Tap screen coordinates | `tap <x> <y>` |
| `swipe` | `x1`, `y1`, `x2`, `y2`, `ms` (optional) | Swipe | `swipe <x1> <y1> <x2> <y2> [ms]` |
| `notif` | `title`, `body` | Post notification | `notif <title>\|<body>` |
| `grant` | `package`, `permission` | Grant runtime permission | `grant <pkg> <perm>` |
| `revoke` | `package`, `permission` | Revoke runtime permission | `revoke <pkg> <perm>` |
| `get` | `namespace`, `key` | Get setting | `get <ns> <key>` |
| `put` | `namespace`, `key`, `value` | Put setting | `put <ns> <key> <value>` |
| `putf` | `namespace`, `key`, `value` | Put setting (force secure) | `putf <ns> <key> <value>` |
| `shot` | `name` (optional) | Screenshot | `shot [name]` |
| `info` | — | Device info | `info` |
| `focus` | — | Current focus | `focus` |
| `wait` | `ms` | Wait milliseconds | (built-in) |
| `home` | — | Home key | `home` |
| `back` | — | Back key | `back` |
| `stop` | `package` | Force-stop app | `stop <pkg>` |
| `shade` | — | Open notification shade | `shade` |
| `qs` | — | Open quick settings | `qs` |

## Deeplink Examples

```yaml
name: "Open specific Google Doc"
steps:
  - action: deeplink
    scheme: "https"
    host: "docs.google.com"
    path: "/document/d/1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms/edit"
    description: "Open a specific Google Doc"
```

```yaml
name: "Open WhatsApp chat"
steps:
  - action: deeplink
    scheme: "whatsapp"
    host: "send"
    path: "?text=Hello"
    description: "Open WhatsApp with pre-filled text"
```

```yaml
name: "Open app settings"
steps:
  - action: deeplink
    scheme: "package"
    host: "com.example.app"
    description: "Open app's settings page"
```

## Example Playbooks

### 1. Open Google Docs and create new document
```yaml
name: "New Google Doc"
steps:
  - action: app
    package: "com.google.android.apps.docs.editors.docs"
  - action: wait
    ms: 2000
  - action: tap
    x: 540
    y: 1200
  - action: wait
    ms: 1000
  - action: text
    string: "Playbook test document"
```

### 2. Open a URL in browser
```yaml
name: "Open URL"
steps:
  - action: url
    url: "https://example.com"
```

### 3. Post a notification
```yaml
name: "Test notification"
steps:
  - action: notif
    title: "Playbook"
    body: "Automation works!"
```

### 4. Open app settings
```yaml
name: "App settings"
steps:
  - action: deeplink
    scheme: "android-app"
    host: "com.android.settings"
```

### 5. Screenshot
```yaml
name: "Take screenshot"
steps:
  - action: shot
    name: "playbook-test"
```

## Architecture

### What exists (verified 2026-10-03)
- `/root/android_ctl.sh` — all shell commands via ADB
- `/root/playbook_run.sh` — playbook executor (list/validate/run/--dry-run), verified live
- `/root/playbooks/*.yaml` — 4 example playbooks, all validated, 3 executed live
- ADB connected to SM-S721B (Android 17 / SDK 37 since 2026-11-18, no root), reached via
  `/root/adb_main.sh`. Both tools above read `${ADB:-adb}`, so they follow the
  shell's `$ADB`: the phone by default, the AI PONT TV only if you
  `export ADB=/root/adb_tv.sh`. Verified 2026-10-05 — previously `$ADB` was
  pinned to the TV and these two tools silently drove the wrong device.
- Kotlin/JVM toolchain (kotlinc 2.4.20, Gradle 9.8.0)
- Screencap + pull works
- `am start -a VIEW` opens URLs
- `cmd notification post` works

### What needs building
1. **Launcher host binding** — pick the launcher package that will own the GUI + tool-call buttons and wire the `digivas://playbook` contract to `playbook_run.sh` (see question in MEMORY.md — package name TBD by user)
2. **Playbook parser upgrade** — YAML → steps is currently a bash subset parser; upgrade to Kotlin + SnakeYAML if playbooks outgrow it
3. **Live screen view** — screencap stream (optional)

### Proposed structure
```
/root/playbooks/
├── new-google-doc.yaml
├── open-url.yaml
├── test-notification.yaml
└── app-settings.yaml

/root/playbook/
├── src/main/kotlin/dev/digivas/playbook/
│   ├── Playbook.kt          # data class
│   ├── PlaybookParser.kt    # YAML → Playbook
│   ├── PlaybookExecutor.kt   # Playbook → adb commands
│   └── PlaybookCli.kt       # CLI entry point
├── build.gradle.kts
└── settings.gradle.kts
```

## Execution Flow

```
1. User says: "playbook run new-google-doc"
2. PlaybookCli loads /root/playbooks/new-google-doc.yaml
3. PlaybookParser validates YAML → Playbook object
4. PlaybookExecutor iterates steps:
   For each step:
     a. Look up action handler
     b. Execute via adb shell (android_ctl.sh)
     c. Log result
     d. If step fails, stop (or continue if step.optional=true)
5. Report success/failure
```

## Error Handling

- **Step fails**: Stop execution, log error, report which step failed
- **ADB disconnected**: Try to reconnect (autoconnect.sh), then retry
- **Invalid YAML**: Validate before execution, report syntax errors
- **Unknown action**: Reject at validation time

## Future: Android APK Trigger

An Android app that can be triggered to run playbooks:

```kotlin
// In AndroidManifest.xml
<intent-filter>
    <action android:name="android.intent.action.VIEW" />
    <category android:name="android.intent.category.DEFAULT" />
    <data android:scheme="digivas" android:host="playbook" />
</intent-filter>

// In MainActivity.kt
override fun onCreate(savedInstanceState: Bundle?) {
    super.onCreate(savedInstanceState)
    val playbook = intent.data?.getQueryParameter("name")
    if (playbook != null) {
        // Send command to proot via ADB or local socket
        Runtime.getRuntime().exec("adb shell am start -a digivas.PLAYBOOK --es name $playbook")
    }
}
```

Trigger via: `adb shell am start -a android.intent.action.VIEW -d "digivas://playbook?name=new-google-doc"`

## Future: Live Screen View

Screencap + pull works. Could stream:
```
while true; do
  adb shell screencap -p /data/local/tmp/screen.png
  adb pull /data/local/tmp/screen.png /tmp/screen.png
  # Display in proot (needs image viewer or web server)
  sleep 1
done
```

## RethinkDNS research (2026-10-03, for re-init understanding)

- Installed `com.celzero.bravedns` v0.5.7 (arm64, 31MB, `rethink-69-arm64-v8a.apk`).
  Launcher alias: `.ui.activity.LauncherAliasAppLock`.
- Onboarding: Skip → main screen. START begins VPN (system consent dialog must be
  tapped by hand or automation). State after start: PROTECTED, RDNS Plus 71 lists,
  655/656 apps, per-app firewall rows.
- VPN tunnel addressing: gw 10.111.222.1/24 + fd66:f83a:c650::1/120, router .2, DNS .3.
- SOCKS5/HTTP-CONNECT proxy rows exist; forwarding to Termux Tor 127.0.0.1:9050
  was configured but 9050 was closed from proot side (Tor not installed in Termux).
- Hard constraint found in App Logs (Error level): `dial tcp [2606:...]:443:
  network is unreachable` — IPv6 egress is dead on this WiFi (flight mode), so
  anything IPv6-only fails regardless of settings. Prefer IPv4.
- Re-init procedure: force-stop → start launcher alias → tap START → accept VPN
  consent → verify PROTECTED + RDNS Plus lists. ADB port rotates on wireless
  debugging restarts (seen 37975 → 40977 → 34529); always re-resolve via
  `adb mdns services` + `adb connect`, never assume the port.
- ShizuWall verdict (same session): per-app firewall only, no DNS/hosts import —
  RethinkDNS is the correct housing for the 3551-host blocklist.

## termuxrunner's local HTTP trigger API (VERIFIED 2026-11-29)

The long-standing note "termuxrunner exposes no *run this* intent — only widget/QS/event"
(MEMORY-CORE F-052) is **true about intents and incomplete about transports**. The app
also runs a **NanoHTTPD server on `127.0.0.1:8322`** with a bearer-token trigger API.

| fact | evidence |
|---|---|
| listener `[::]:8322`, uid **10490** | device-side `/proc/net/tcp6` line `...:2082 ... 10490 ... 2208246` (proot cannot read `/proc/net/tcp` — Permission denied) |
| uid 10490 = `io.github.swiftstagrime.termuxrunner` | `pm list packages -U` → `package:io.github.swiftstagrime.termuxrunner uid:10490` |
| version | v1.8.2, versionCode **182**, minSdk 24 / targetSdk 37 |
| server engine | `NanoHTTPD`, `Not found`, `Content-Length` strings in `classes2.dex` |
| observed response | `HTTP/1.1 404 Not Found`, `Content-Type: application/json`, `Connection: close`, `Content-Length: 22`, body `{"error": "Not found"}` — no `Server` header |
| routes | `/trigger/script/{code}` and `/trigger/automation/{code}` |
| auth | `Authorization: Bearer <token>` |

The app **shows the exact curl command, token included, in its own UI**
(`defpackage/ld4.java` builds the strings):

```
curl -H "Authorization: Bearer <token>" http://127.0.0.1:8322/trigger/script/{code}
curl -H "Authorization: Bearer <token>" http://127.0.0.1:8322/trigger/automation/{code}
```

**Not an escalation path, and worth saying plainly.** The bearer token lives in
app-private prefs (uid 10490, unreadable from shell); it is obtainable only by a human
reading the app's screen. And it grants *less* than what the lab already has — the proot
drives `adb shell` (uid 2000) directly, which strictly dominates "run a registered
script". So the correct conclusion is documentary: the "device script execution blocked"
story from 2026-10 (`INBOX-2026-10.md:5629`) should read **"no intent, but an
authenticated local HTTP trigger exists"**, not "dead end".

Distinct from `:8323`, which is `com.termux` (uid **10386**) serving
`DevLabWebhookRunner/1.0 Python/3.10.21`. Two adjacent ports, two different owners —
attributing them by uid is the only reliable method here.

Artifacts: `/root/artifacts/termuxrunner-re/termuxrunner.apk` + `x/` (dex) + `out2/` (jadx).

## Rules

1. **Shell first, screen second** — prefer `am start`, `pm`, `settings` over taps
2. **Verify before executing** — check ADB connection, validate playbook
3. **Log everything** — every step, every command, every result
4. **Fail fast** — if a step fails, stop and report
5. **Idempotent when possible** — playbooks should be safe to re-run
6. **No root required** — everything works with uid 2000 (adb shell)
