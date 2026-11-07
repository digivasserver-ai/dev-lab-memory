# GEMINI OVERLAY + OPENCLAW — Reverse-Engineering Report (static **+ runtime-validated**)

**Date:** 2026-11-05 (static) · **2026-11-06 (runtime validation on the live phone)** · **Device:** SM-S721B (`r12s`, Android 17 / SDK 37) · **Host:** aarch64 openSUSE proot

Evidence tags used throughout: **VERIFIED** = re-run on this device / read out of the
artifact with the named tool · **RECORDED** = second-hand from a doc · **DEFECT** = a
known-bad thing we hit · an empty or killed probe is **INCONCLUSIVE**, never "absent".

> **§7b is the runtime-validation log** — the live-phone half of this report. Where the
> runtime contradicted the static reading, the static text was corrected in place and
> marked (e.g. the floaty window type, the Launcher3 slot handler, the `req`/`res`
> envelope strings, the `connect.challenge` nonce handshake).

---

## 0. Scope and method

Three APK families were pulled from the device and analysed offline:

| target | package | version | build | APK set pulled | size |
|---|---|---|---|---|---|
| A — Gemini shell | `com.google.android.apps.bard` | 1.0.995038376 (345) | compileSdk 37 | base + 3 splits | 4.9 MB base |
| B — Velvet / Robin | `com.google.android.googlequicksearchbox` | 17.70.11.ve.arm64 (301827586) | system app | base + 4 splits | 249.4 MB base |
| C — OpenClaw node | `ai.openclaw.app` | 2026.8.2 (2026080201) | compileSdk 37 | base only | 34.9 MB |

Tools used (all pre-existing in the lab, nothing downloaded):
`/root/re_apk.sh` (offline triage) · `aapt2 dump badging` · `/root/axml.py` (manifest parser) ·
`apksigner --print-certs` · **jadx 1.5.6** (`/root/bin/jadx`) · **apktool 3.0.3** ·
`/root/re_velvet_scan.py` (raw-dex string scan) · python-driven ADB probes.

Working copies: `/root/re_apk/{openclaw,gemini,velvet}/` ·
jadx trees: `/root/re_src/openclaw/sources/` (9 770 `.java`) and
`/tmp/re_apk.base.apk.jadx/sources/` (Gemini shell, 7 765 files) ·
triage reports: `/root/re_apk/openclaw_triage.md`, `/root/re_apk/gemini_triage.md`.

**DEFECT (tooling):** the first OpenClaw jadx run was killed by a server restart at ~98 %.
The tree is usable (9 770 files) but a few classes are only partially decompiled —
notably `defpackage/jg6.l()` ("Method dump skipped"), which is why the secure-prefs
factory had to be resolved from `te2.java` instead of from the lambda body.
**DEFECT (tooling):** `re_apk.sh --out <dir>` is broken — its argument parser appends the
output path as another APK to triage. Redirect stdout instead.

---

## 1. Device ground truth (VERIFIED 2026-11-05)

```
cmd role get-role-holders android.app.role.ASSISTANT
  -> com.google.android.googlequicksearchbox          # Velvet owns the ASSISTANT role

settings get secure assistant
  -> com.google.android.googlequicksearchbox/com.google.android.voiceinteraction.GsaVoiceInteractionService

cmd package query-activities -a android.intent.action.ASSIST
  -> 6 activities; Velvet's GoogleAppImplicitActionAssistGatewayInternal isDefault=true

appops get com.google.android.googlequicksearchbox SYSTEM_ALERT_WINDOW
  -> SYSTEM_ALERT_WINDOW: allow; time=+11d5h27m41s856ms ago

dumpsys package com.google.android.googlequicksearchbox
  -> versionName=17.70.11.ve.arm64
  -> flags=[ SYSTEM HAS_CODE ALLOW_CLEAR_USER_DATA UPDATED_SYSTEM_APP ... LARGE_HEAP ]
  -> holds android.permission.SYSTEM_ALERT_WINDOW
```

**Interpretation.** The "Gemini digital assistant overlay" on this phone is **not** the
`com.google.android.apps.bard` app. It is the **Robin** surface inside Velvet
(`com.google.android.googlequicksearchbox`), which is a pre-installed **system** app with
the ASSISTANT role, the `BIND_VOICE_INTERACTION` service, and an **allowed**
`SYSTEM_ALERT_WINDOW` app-op (it is allowed to draw over other apps).

---

## 2. Target A — the Gemini *shell* app (`com.google.android.apps.bard`)

**VERIFIED.** It is a thin launcher/webview wrapper, not the assistant.

* **9 app classes only.** The base APK is 4.9 MB / 3 dex; the app's own package is
  `com.google.android.apps.bard.shellapp` + `…bard.widget`. Everything else is
  Play-Core / Glance / Phenotype / GMS boilerplate.
* **3 permissions only:** `WAKE_LOCK`, `ACCESS_NETWORK_STATE`, `GET_PACKAGE_SIZE`.
* **It opens a URL, not a native assistant.**
  `BardEntryPointActivity.java:449` → `https://bard.google.com/android?source=bardshell`
  (`RobinWidgetEntryPointActivity.java:291` adds `&feature=<x>`; the Visual-Interpreter
  shortcut uses `&feature=accessibility_vi`).
* **Deep-link gate** (`BardEntryPointActivity.java:345`): the host must be exactly
  `gemini.google.com`, the query must contain `redirect=home`, and the URI must contain
  **neither `@` nor `\`** — i.e. it deliberately refuses userinfo-style and backslash
  tricks before routing the URI onward.
* **Only “real” Gemini experience entry points:**
  `RobinWidgetEntryPointActivity` (launcher widget) and `RobinToolBarAppWidgetReceiver`
  (`APPWIDGET_UPDATE`, `LOCALE_CHANGED`).
* **Disabled-by-default surfaces:** `RememberThisShareTargetActivity` (enabled=false),
  `VisualInterpreterShortcutActivity` (enabled=false), `InAppReviewActivity` (exported,
  action `…bard.action.SHOW_IN_APP_REVIEW`), `LicenseMenuActivity` (exported),
  `PlayCoreDialogWrapperActivity`.
* Error path points users to `https://gemini.google.com/` and
  `https://support.google.com/gemini/?p=gemini_app_requirements`.

**Conclusion.** Target A is a 5 MB stub whose whole job is to hand the user to a
web-delivered Gemini. It has essentially no attack surface of its own and **no
overlay**. Everything interesting about “the Gemini overlay” is in Target B.

---

## 3. Target B — Velvet / **Robin** (the real Gemini overlay stack)

**VERIFIED** from the Velvet manifest (`/root/re_velvet_manifest.py`) and raw dex strings.
Internal codename for the Gemini assistant surface is **Robin**.

### 3.1 The three processes

| process | role |
|---|---|
| `:interactor` | `GsaVoiceInteractionService` (exported, `BIND_VOICE_INTERACTION`, action `android.service.voice.VoiceInteractionService`) + `NgaVoiceInteractionSessionService` |
| `:search` | the bulk: Robin UI, conversation mode, input activities, services |
| `:assistant` / `:googleapp` | `RobinKitAppFunctionService`, `RobinKitGrpcService`, `DrawerOverlayService` |

### 3.2 The overlay mechanism — three distinct things

1. **`com.google.android.apps.gsa.nowoverlayservice.DrawerOverlayService`**
   (exported, process `:googleapp`) declares the action
   **`com.android.launcher3.WINDOW_OVERLAY`** — the modern **Launcher3 overlay
   slot** protocol (the launcher hosts a third-party overlay window, historically the
   Google search bar). Velvet is a *provider* of that slot.
   **CORRECTION (runtime-verified 2026-11-06):** this service's filter carries the
   action but **no `android.intent.category.DEFAULT`**, so it is *not* matched by an
   implicit intent — `cmd package query-services -a com.android.launcher3.WINDOW_OVERLAY`
   returns **“No services found”**. It is reachable only by an explicit component intent.
2. **The real slot handler is `com.google.android.apps.search.googleapp.launcher.minusone.activity.MinusOneActivity`**
   (the “minus one” = the search/assistant slot). Runtime query:
   `cmd package query-activities -a com.android.launcher3.WINDOW_OVERLAY` →
   **1 activity**, `exported=true`, `isDefault=true`,
   `permission=android.permission.SYSTEM_APPLICATION_OVERLAY`, process `:googleapp`.
   (`FragmentHostAppEmbeddingOverlayActivity` also declares the action but is
   `exported=false`, so it is the in-app host side only.)
3. **`…surfaces.voice.robin.ui.floaty.activity.FloatyActivity`** (exported=**false**,
   process `:search`) is Robin’s **floating overlay** — the “floaty” panel that
   floats above the current app while the assistant works. Its helper services
   (`LiveTranslationService`) and the `RobinRouterArgs$Floaty$*` args in
   `com.google.android.apps.search.assistant.surfaces.voice.robin` confirm the design.
   **CORRECTION (runtime-verified 2026-11-06):** it is **not** a
   `TYPE_APPLICATION_OVERLAY` window. It is a **transparent `BASE_APPLICATION`
   activity window** (`ty=BASE_APPLICATION fmt=TRANSPARENT`, requested `1080×2340`)
   that draws the small floating panel inside a full-screen transparent surface and
   takes over the system bars (`mSystemUiControllingWindow`).

### 3.3 Other Robin surfaces worth knowing

| component | exported | note |
|---|---|---|
| `robin.main.MainActivity` | false | Robin’s main UI |
| `robin.launcher.RobinEntryPointActivity` | true, **enabled=false** | currently off |
| `robin.ui.conversationmode.service.ConversationService` / `LiveService` | false | live conversation |
| `robin.ui.conversationmode.screenshare.impl.ScreenShareService` + `ScreenshareStartupActivity` | false | screen sharing into Gemini |
| `robin.execution.features.deviceactions.screenshot.ScreenshotActionReceiver` | false | screenshot → Gemini actions (EDIT/DELETE) |
| `robin.robinkit.appfunctions.RobinKitAppFunctionService` | true, `BIND_APP_FUNCTION_SERVICE` | Android **AppFunctions** surface for agents |
| `robin.robinkit.service.RobinKitGrpcService` | true, **no permission** | gRPC service, `:assistant` process |
| `robin.ivy.agsa.crossprocess.IvyBridgeService` | true, **no permission** | cross-process bridge |
| `robin.car.ui.dashboard.DashboardService`, `robin.car.ui.voiceplate.VoicePlateService` | true | Car/Auto surfaces, guarded by `com.google.android.projection.gearhead.permission.START_PROJECTED_ACTIVITY` |
| `robin.wear.WdlTriggerListener` | true | Wear trigger listener |
| `robin.ui.settings.search.SettingsSearchIndexablesProvider` | true, `READ_SEARCH_INDEXABLES` | searchable settings |
| `gsa.assistant.settings.search.AssistantSettingsProvider` | true, `READ_SEARCH_INDEXABLES` | searchable assistant settings |
| `gsa.assistant.handoff.AssistantHandoffActivity` / `BrowserReturnActivity` | true | browser↔assistant handoff |
| `deeplinks…gateway.impl.GeminiGatewayActivity` | true (alias) | Samsung `com.samsung.android.intent.action.AI_ASSIST` gateway |
| `deeplinks…gateway.impl.MainAssistantDeeplinkAnimated` | true (alias) | action `…googlequicksearchbox.action.ANDROID_SETTINGS_GEMINI` |
| `robin.push.SyncNotificationDismissReceiver` | false | notification sync |

### 3.4 Strings that pin the backend down

`robinfrontend-pa.sandbox.googleapis.com` (the sandbox frontend host),
`https://gemini.google.com/app/`, and the device-feature gate
`com.google.android.feature.GEMINI_INTELLIGENCE_EXPERIENCE`. The overlay permission flow
is the stock one: `canDrawOverlays` +
`android.settings.action.MANAGE_OVERLAY_PERMISSION`.

### 3.5 Threat notes (VERIFIED manifest facts)

* `SYSTEM_ALERT_WINDOW` is **allowed** → Velvet can render on top of any app. That is
  the overlay itself; it is also the classic tap-jacking / overlay-phishing primitive.
* `RobinKitGrpcService` and `IvyBridgeService` are exported **without a permission**.
  Their internal validation is not visible in the manifest — treat them as an
  unverified-but-unprotected surface.
* The assistant can **read and act on notifications** (Robin notification entrypoints),
  **take screenshots** and **screen-share** — i.e. it can read the content of any app the
  user shows it.
* Velvet is a **system app signed by Google**; `UPDATED_SYSTEM_APP`, so its behaviour can
  change by OTA without Play Store review. It is also the component that owns the
  `ASSISTANT` role, so it is the highest-privilege voice surface on the device.
* Runtime fact: Velvet runs as **uid 10285** with
  `seinfo=default:privapp:targetSdkVersion=37:partition=product` — a **privileged**
  system app (`privapp`), split across `:search`, `:interactor`, `:assistant`,
  `:googleapp` processes, with `android.ext.iam` app-functions framework on the
  class path (`/system_ext/framework/com.android.extensions.appfunctions.jar`).

---

## 4. Target C — OpenClaw node (`ai.openclaw.app`)

### 4.1 Identity (VERIFIED)

`versionName=2026.8.2`, `versionCode=2026080201`, `compileSdkVersion=37`,
label **“OpenClaw Node”**, native libs for arm64-v8a / armeabi-v7a / x86 / x86_64.
Signer: `CN=OpenClaw Upload, O=OpenClaw`
APK SHA-256 `80dbc62315ea216dd6e8a7060735a866ddc464a48ed50fef29ff0550468b9a63`.

### 4.2 Permission surface (VERIFIED from `aapt2 dump badging`)

SMS (`SEND_SMS`, `READ_SMS`) · call log · contacts R/W · calendar R/W · camera ·
`RECORD_AUDIO` · `ACCESS_BACKGROUND_LOCATION` + fine/coarse · `READ_MEDIA_IMAGES` ·
`ACTIVITY_RECOGNITION` · `NEARBY_WIFI_DEVICES` · `WAKE_LOCK` ·
`FOREGROUND_SERVICE{,_MICROPHONE,_LOCATION,_CONNECTED_DEVICE}` · `POST_NOTIFICATIONS`.

This is a **very** broad surface: it is a device-agent (“node”) that can read messages,
call history, contacts and calendars, and can talk to the network at will.

### 4.3 Component surface (VERIFIED from the manifest)

| component | exported | enabled | note |
|---|---|---|---|
| `MainActivity` | **true** | true | actions `MAIN`, `ASSIST`, `SEND`, `SEND_MULTIPLE` → OpenClaw registers as an **ASSIST handler** and a **share target** |
| `OpenClawAccessibilityService` | true (platform-mandated) | **false** | `BIND_ACCESSIBILITY_SERVICE`; user must enable it manually |
| `AccessibilityDevActivity` | **true** | **false** | dev entry, currently off |
| `WearProxyListenerService` | **true** | true | actions `com.google.android.gms.wearable.MESSAGE_RECEIVED` / `CHANNEL_EVENT` — **no manifest permission guard** |
| `BluetoothValidationActivity` | true | true | requires `android.permission.BLUETOOTH_PRIVILEGED` (signature) → unreachable for normal apps |
| `ProfileInstallReceiver` | true | true | requires `android.permission.DUMP` (signature) |
| `NodeForegroundService` | false | true | long-running node service |
| `DeviceNotificationListenerService` | false | true | `BIND_NOTIFICATION_LISTENER_SERVICE` — **not** exported |
| `ConversationReplyReceiver` / `ConversationNotificationLaunchActivity` | false | true | notification quick-reply plumbing |
| `FileProvider` / `MultiInstanceInvalidationService` / Room / GMS | false | — | standard |

The **only** realistically reachable exported surface is `MainActivity` (deep links /
share / ASSIST) and `WearProxyListenerService` (unguarded wearable actions — worth a
follow-up check of whether it validates the caller).

### 4.4 What the app is (from its own strings)

An Android **node** for the OpenClaw agent platform. It connects to an **OpenClaw
Gateway** (desktop/CLI host) and exposes device capabilities to it: chat, voice,
camera, notifications, location, SMS/contacts/calendar actions, plus a home-screen
assistant and Wear proxying. The app’s own diagnostic text (`df9.java:60`) documents
the whole connection contract:

> public routes require `wss://` or Tailscale Serve; `ws://` is allowed for localhost,
> `.local` hosts, the Android emulator, and private LAN IPs

and the operator commands:

```
openclaw devices list
openclaw qr --json          # generate the pairing QR / setup code
openclaw nodes status
openclaw devices approve <requestId>
openclaw nodes approve
```

Pairing flow: app connects → gateway shows a *pending device* → the operator approves it
on the gateway host.

---

## 5. OpenClaw gateway protocol (VERIFIED from decompiled source)

### 5.1 Transport

`defpackage/i43.java` (class `OpenClawGateway`, `this.u = "OpenClawGateway"`).

```
ws(s)://<host>:<port><contextPath>
```

* Scheme: `wss` when the endpoint has TLS enabled, otherwise `ws` (`i43.java:203-210`).
* **The path is the context path and defaults to empty ⇒ the gateway lives at the
  **root** `/`**, there is no `/ws` suffix (`h47.c()` strips/normalises the path;
  `h03.j` = contextPath, default `""`).
* Host/port are rendered by `g53.f(port, host)` → `host:port`.
* Endpoint model `h03` = `GatewayEndpoint(stableId, name, host, port, lanHost,
  tailnetDns, gatewayPort, tlsEnabled, tlsFingerprintSha256, contextPath)`.
* Default port **18789**; for `*.ts.net` (Tailscale) with TLS the default is **443**
  (`nx2.java:40`).

**VERIFIED ON THE WIRE (2026-11-06).** A mock gateway (`/root/re_val_ws_mock.py`) was
listening on the phone’s own loopback and the real app connected to it. Captured
upgrade request:

```
GET / HTTP/1.1
Host: 127.0.0.1:18789
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Extensions: permessage-deflate
User-Agent: okhttp/5.5.0
```

→ the **path really is `/`** (no `/ws`), the client is **OkHttp 5.5.0**, and it
requests `permessage-deflate`. The app connects from inside the device: the proot
shares Android’s loopback, so a gateway bound to `127.0.0.1:18789` in the proot is
reachable by the app without any `adb reverse`.

**The gateway speaks first (VERIFIED 2026-11-06).** After the 101 the app sends
**no frame at all** and closes the socket after ~2 s, retrying in a ~2 s loop. The
reason is in the code: the server must first emit a **challenge event**. Full
round trip, captured live:

```
server → client : {"type":"event","event":"connect.challenge",
                   "payload":{"nonce":"<hex>","ts":1700000000000}}
client → server : {"type":"req","id":"<uuid>","method":"connect","params":{…}}
server → client : {"type":"res","id":"<same uuid>","ok":true,"payload":{…}}
client → server : {"type":"req","method":"sessions.describe",…}   ← 15 more RPCs
```

Evidence: `i43.java:556` (`kp3.e(str3, "connect.challenge")`) reads the payload keys
**`nonce`** and **`ts`**; `defpackage/u33.java` is literally
`ConnectChallenge(nonce=…, issuedAtMs=…)`. Frame envelopes are kotlinx-serialised:
`GatewayRequestFrame(type,id,method,params,traceparent)`,
`GatewayResponseFrame(type,id,ok,payload,error)`,
`GatewayEventFrame(type,event,payload,seq,stateVersion)`.

> **Envelope `type` strings are SHORT — `req`, `res`, `event`** (confirmed on the wire
> and in `j33.java:18` → `"req"`, `p33.java:18` → `"res"`, `p03.java:18` → `"event"`).
> A gateway that replies `{"type":"response"}` is **silently ignored**: the client
> keeps retrying `connect` until its 12 s timeout. This was the one thing that made
> our mock look broken.

**What the client does with the nonce:** it signs it. The `connect` frame carries
`device.nonce` (= the server’s nonce), `device.signature` (64-byte base64url) and
`device.signedAt` — proof-of-possession with the device key. The nonce, the signature
and `signedAt` change on every attempt; `device.id` and `device.publicKey` do not.

### 5.2 The `connect` frame — **captured live** (VERIFIED 2026-11-06)

Static map (`i43.java:1160-1360`) → then the **real frame off the wire**. Verbatim
capture (mock gateway → `/root/re_val_overlay/ws_mock_final.log`):

```json
{
  "type": "req",
  "id": "a1437517-fbbf-4733-bff9-75f94b7c5a74",
  "method": "connect",
  "params": {
    "minProtocol": 3,
    "maxProtocol": 4,
    "client": {
      "id": "openclaw-android",
      "displayName": "Digivas.server's S24 FE",
      "version": "2026.8.2",
      "platform": "android",
      "mode": "ui",
      "instanceId": "23cef479-8927-4d67-842d-e563a8c343e7",
      "deviceFamily": "Android",
      "modelIdentifier": "samsung SM-S721B"
    },
    "caps": ["agent-kind", "inline-widgets", "usage-refreshing"],
    "role": "operator",
    "scopes": ["operator.admin", "operator.approvals", "operator.questions",
               "operator.read", "operator.talk.secrets", "operator.write"],
    "auth": { "token": "VALTOKEN123" },
    "device": {
      "id": "eb63c81c3f16542463234c5cb0b86dbcc7e822f1456df4…",
      "publicKey": "P_KeLUqSLO2v_xAD9rCWIY0JkAvY-VDPU0uchGodYYY",
      "signature": "immSvsFzInDhJmCWsmdY9mAn6jJBqWFV4aeOAB9aA0gRFZx…",
      "signedAt": 1793951568282,
      "nonce": "9392854ee9effcdbe602fbf548f4c9e0"
    },
    "locale": "en-ZA",
    "userAgent": "OpenClawAndroid/2026.8.2 (Android 17; SDK 37)"
  }
}
```

Field notes (all now runtime-confirmed):

| key | value | note |
|---|---|---|
| `type` | **`req`** | **not** `"request"` — `j33.java:18` defaults to `"req"` |
| `id` | UUID | per-request id; the server echoes it in the `res` |
| `method` | `connect` | |
| `params.minProtocol` / `maxProtocol` | **3 / 4** | protocol version negotiation |
| `client.id` | `openclaw-android` | |
| `client.displayName` | `Settings.Global.device_name` | “Digivas.server’s S24 FE” |
| `client.version` | `2026.8.2` | |
| `client.mode` | `ui` **or** `node` | two distinct connect variants (below) |
| `client.instanceId` | per-install UUID | stable across reconnects |
| `client.deviceFamily` / `modelIdentifier` | `Android` / `samsung SM-S721B` | `Build.MODEL` |
| `caps` | `agent-kind`, `inline-widgets`, `usage-refreshing` | |
| `role` | `operator` / `node` | |
| `scopes` | the six `operator.*` scopes | **omitted entirely** when `role = node` |
| `commands` / `permissions` | present **only** in the node variant | node advertises its commands + granted permissions |
| `auth` | `{ "token": … }` | only the token was sent; `bootstrapToken`/`password` are optional |
| `device.id` | 32-byte hex | **stable device identity** (identical across reconnects) |
| `device.publicKey` | 32-byte base64url | Ed25519-style public key |
| `device.signature` | 64-byte base64url | **signed over the challenge nonce** → proof of possession |
| `device.signedAt` | epoch ms | |
| `device.nonce` | echoes the server’s challenge nonce | **the nonce is replayed into the frame** |
| `locale` | `en-ZA` | device locale |
| `userAgent` | `OpenClawAndroid/2026.8.2 (Android 17; SDK 37)` | |

**Two variants observed on the wire:**

* **operator / UI mode** (984 B) — `role:"operator"`, `client.mode:"ui"`, all six
  `operator.*` scopes (including `operator.admin` and `operator.talk.secrets`),
  `caps` present, **no** `commands`/`permissions`.
* **node mode** (1586 B) — `role:"node"`, `client.mode:"node"`, **no scopes**, and it
  additionally advertises **`commands`** + **`permissions`**. (Field-level capture only;
  the raw log line was overwritten by the next mock restart.)

`i43.f(role, scopes)` is therefore confirmed:
* `role = node` → **no operator scopes** (`bd2.X`).
* `role = operator` → filtered to
  `operator.admin`, `operator.approvals`, `operator.questions`, `operator.read`,
  `operator.talk.secrets`, `operator.write`.

**Post-connect burst (VERIFIED).** Once the server answered `connect` with
`{"type":"res","id":…,"ok":true,"payload":{}}` the app immediately fired 15 distinct
RPCs (in ~1 s), which is the real shape of the session bootstrap:

```
sessions.describe {"key":"agent:main:node-eb63c81c3f16…"}
sessions.subscribe
node.list            question.list
sessions.observer.visibility {"visible":false}
chat.history         {"sessionKey":"agent:main:node-eb63c81c3f16…","agentId":"main"}
config.get           sessions.branches.list
users.prefs.get      {"keys":["ui.accent"]}
health               voicewake.get
chat.metadata        {"agentId":"main"}
exec.approval.list   sessions.list {"includeGlobal":true,…,"limit":50}
```

Note the **session key embeds the device id** (`agent:main:node-eb63c81c3f16…`) — the
same 64-hex identity that appears in `device.id`.

**Timeout:** with the challenge sent but no `res`, the client closed the socket after
**~12 s** — exactly the `12000L` timeout in `i43.java:1339`.

### 5.3 Setup code / QR payload

`defpackage/nx2.java` (decoder) + `defpackage/h53.java` (`GatewaySetupCode`):

```
oc-pair://<base64url(JSON)>
```

* Prefix `oc-pair://` is stripped (`nx2.java:57`); bare base64url also accepted.
* base64url → standard base64 (`-`→`+`, `_`→`/`, pad with `=`).
* Decoded JSON keys: **`url`**, **`bootstrapToken`**, **`token`**, **`password`**.
* `url` is required (empty ⇒ invalid). It may be a full `http(s)://host:port` or a bare
  host; port defaults to `18789` (443 for `*.ts.net` + TLS).

This is exactly what `openclaw qr --json` / `openclaw qr` produces. **That is the
missing piece for the phone: the app needs a URL plus a token, and the QR payload
carries both.**

### 5.4 Authentication model

Error strings taken from the app (`df9.java`, `f53.java`):

| code | meaning |
|---|---|
| `AUTH_TOKEN_NOT_CONFIGURED` | no token set up on the gateway side |
| `AUTH_TOKEN_MISSING` | client sent none |
| `AUTH_TOKEN_MISMATCH` | token wrong |
| `AUTH_PASSWORD_MISSING` | password required but absent |
| `AUTH_BOOTSTRAP_TOKEN_INVALID` | one-time bootstrap token rejected/expired |
| `AUTH_DEVICE_TOKEN_MISMATCH` | a *paired device* token mismatch |

`GatewayConnectAuth(token, bootstrapToken, password)` (`xz4.java`).
Bootstrap token is a **one-shot** credential (`vx2.java` marks `bootstrapToken` as
single-use), exchanged by the gateway for a long-lived device token.

### 5.5 TLS model — TOFU fingerprint pinning (exact algorithm)

`GatewayEndpoint.tlsFingerprintSha256` + a UI prompt (“Trust this gateway?”) =
**trust-on-first-use certificate pinning**. The fingerprint is persisted per endpoint
under `gateway.tls.<stableId>`. A changed certificate therefore requires the user to
re-trust — good design, but it also means the **first connection is the vulnerable one**
and a hostile LAN can still win the TOFU race.

**Exact algorithm (VERIFIED from source, `defpackage/i63.java` + `defpackage/g63.java`):**

* `i63.i(byte[])` = `MessageDigest.getInstance("SHA-256").digest(bytes)` rendered as
  **lowercase hex, no separators** (`String.format("%02x", …)`).
* `g63.checkServerTrusted()` hashes **`cert[0].getEncoded()`** — the **DER bytes of the
  leaf certificate** (not the public key). So the pin is the classic
  `openssl x509 -fingerprint -sha256` value **without the colons and lower-cased**:
  `openssl x509 -outform DER | sha256sum` == the app’s format exactly.
* No pin stored → the default trust manager runs and the observed fingerprint is
  **recorded** (TOFU). Pin stored but different → `CertificateException("gateway TLS
  fingerprint mismatch")`. Pin stored but empty → `"invalid gateway TLS fingerprint"`.
* **`HostnameVerifier` is disabled**: `defpackage/f63.java` is
  `verify(...) { return true; }`. Pinning therefore *replaces* CA validation — a
  trusted fingerprint is accepted for **any hostname**, and a self-signed certificate
  is accepted once pinned. Worth remembering when reading a “secure” badge.
* Transport policy (`nx2.c/d`, `ff9`): non-loopback/public hosts produce
  *“Secure connection is required for this host.”*; `ws://` to a private LAN is allowed
  with *“Use only on a trusted private network.”*

**Runtime proof that the pin is real and enforced (VERIFIED 2026-11-06).** With a
self-signed certificate and the mock answering the `connect.challenge`:

| test | mock certificate | result |
|---|---|---|
| 1 | cert **A** (`06eb3ff8abd9…`), **not yet pinned** | client aborts the handshake — `SSLV3_ALERT_CERTIFICATE_UNKNOWN` — and falls back to plain `ws://`; the app then shows the **“Trust this gateway?”** dialog |
| 2 | cert **A**, fingerprint **pasted** by the user | `TLS handshake ok` → challenge → `connect` → 15 follow-up RPCs. **The lowercase-hex, no-colon SHA-256 of the DER leaf was accepted exactly as `openssl x509 -outform DER \| sha256sum` prints it** |
| 3 | cert **B** (`2c2d94199f2c…`), a *different* self-signed cert | **every** handshake fails with `SSLV3_ALERT_CERTIFICATE_UNKNOWN` and the app does **not** fall back to plain `ws://` — the pinned fingerprint is enforced |

Raw logs: `/root/re_val_overlay/ws_mock_pinned_certA.log`,
`ws_mock_wrong_cert_rejected.log`, `ws_mock_final.log`.

⇒ The TOFU pin is **not** advisory: once pinned, a swapped certificate is refused at
the TLS layer, and because `f63` disables hostname verification the accepted
certificate is trusted for **any** hostname the user typed.
* **Runtime confirmation (2026-11-06):** the app really does show a
  **“Trust this gateway?”** dialog with a **“SHA-256 fingerprint”** field
  (“The gateway certificate could not be read automatically. Paste the SHA-256
  fingerprint…”) plus **Cancel / Trust**, and it appears as soon as a TLS gateway
  cannot be validated automatically.

### 5.6 RPC method namespace (`defpackage/k13.java`)

The wire protocol is an explicit method enum — **394 distinct method names** (counted from
`k13.java`: 394 unique `lowercase.dot` literals). Highlights:

```
connect                      last-heartbeat / set-heartbeats / wake
sessions.create|send|abort|patch|describe|delete|reset|compact|fork|rewind
sessions.subscribe|sessions.messages.subscribe|unsubscribe
sessions.groups.*            sessions.compaction.*|sessions.branches.*
node.pair.list|approve|reject|remove
device.pair.list|approve|reject|remove      device.token.rotate|revoke
device.pair.setupCode                        gateway.identity.get
gateway.restart.preflight|request            gateway.suspend.prepare|status|resume
node.invoke|node.invoke.progress|node.invoke.result
```

Frame types are Kotlin-serializable classes with stable names (found in dex strings):
`openclaw.app.gateway.GatewayRequestFrame`, `GatewayResponseFrame`,
`GatewayEventFrame`, `GatewayProtocolError`, `GatewayNodeInvokeRequest`,
`PersistedDeviceAuthMetadata`, `PersistedGatewayRegistry`,
`openclaw.app.gateway.DeviceIdentity`.

### 5.7 Local storage of credentials (VERIFIED)

Two SharedPreferences files (the `openclaw.node.secure` one is a real
`EncryptedSharedPreferences` — obfuscated androidx.security crypto, `te2.java`/`se2.java`,
AES keyset in the Android Keystore, **AAD = the file name `openclaw.node.secure`**):

| store | key | content | protection |
|---|---|---|---|
| `openclaw.node` (plain) | `node.instanceId`, `node.displayName` | identity | plain |
| `openclaw.node` (plain) | `gateway.manual.{enabled,host,port,tls}` | manual endpoint | plain |
| `openclaw.node` (plain) | `gateway.registry` | discovered endpoints | plain |
| `openclaw.node` (plain) | `gateway.customHeaders.<id>` | **custom HTTP headers — may carry secrets** | plain |
| `openclaw.node` (plain) | `gateway.tls.<id>` | TLS fingerprint | plain (public value) |
| `openclaw.node` (plain) | `notifications.forwarding.*` | forwarding config | plain |
| **`openclaw.node.secure` (encrypted)** | **`gateway.credentials.<id>`** | `GatewayCredentials(token, bootstrapToken, password)` as JSON | **Keystore-encrypted** |

`GatewayCredentials` = `xx2.java` (kotlinx-serialized: `token`, `bootstrapToken`,
`password`).

**Observation (VERIFIED):** the *token* is encrypted at rest, but the **custom-headers**
blob and the endpoint registry live in plain preferences. If a user puts an
`Authorization:` header in “custom headers”, it is stored in cleartext inside the app’s
private data dir. Minor hygiene issue, not a remote vulnerability.

### 5.8 Local data model (VERIFIED, SQLDelight)

Tables: `cached_sessions`, `cached_messages`, `cached_gateway_owners`,
`composer_send_admissions`, `outbox_commands`, `outbox_attachments`,
`outbox_attachment_chunks`, `client_state_metadata`, `gateway_removals`.
All keyed by `gatewayId` / `agentId` / `sessionKey` — i.e. **the app caches full
conversation transcripts locally** (role + `textPartsJson` + timestamps). No encryption
mention for this DB was found in the strings — treat it as plaintext-at-rest unless
proved otherwise.

---

## 6. Side by side

| | **Gemini shell** (`apps.bard`) | **Velvet / Robin** (`googlequicksearchbox`) | **OpenClaw node** (`ai.openclaw.app`) |
|---|---|---|---|
| size (base) | 4.9 MB | 249 MB | 34.9 MB |
| kind | web-launcher stub | the real assistant + overlay | device agent for OpenClaw |
| own code | 9 classes | 14 dex / ~116 MB | obfuscated, 9 770 jadx files |
| overlay | none | `FloatyActivity` + Launcher3 `WINDOW_OVERLAY` slot | none (assistant activity) |
| privileges | 3 benign perms | system app, ASSISTANT role, `SYSTEM_ALERT_WINDOW` allowed, notif listener, screenshot/screen-share | SMS/call-log/contacts/calendar/camera/mic/background-location |
| network | none of its own (web app does the work) | `robinfrontend-pa.sandbox.googleapis.com` | **WebSocket to an OpenClaw Gateway** (`ws(s)://host:18789/<contextPath>`) |
| auth | Google account | Google account | token / bootstrap token / password + device-token pairing + TOFU TLS pinning |
| data at rest | — | — | credentials **Keystore-encrypted** (`openclaw.node.secure`); transcripts cached plaintext in SQLDelight |
| attack surface | negligible | exported `RobinKitGrpcService` / `IvyBridgeService` without permission; overlay = tap-jacking primitive | exported `MainActivity` (ASSIST/SEND deep links); exported `WearProxyListenerService` with no permission guard |

---

## 7. How to actually use them (actionable)

### OpenClaw → gateway

1. On the **gateway host** (desktop/CLI):
   ```bash
   openclaw qr --json          # or: openclaw qr  → prints/scans an oc-pair:// code
   openclaw devices list       # see the pending node
   openclaw devices approve <requestId>
   ```
2. In the app: **Setup gateway** → paste the `oc-pair://…` code, or fill
   **host** + **port 18789** + **token** manually.
   Code defaults baked into the app: host `127.0.0.1`, port `18789`
   (dex literals `127.0.0.1` ×1, `18789` ×1). The **Manual setup** screen has:
   *Gateway URL* · *port* · *Token* (“Paste a shared Gateway token or operator-issued
   token”) · *Password* (optional) · *Connection security* (**Unencrypted** /
   **Secure (TLS)**) · **Test connection**.
   The gateway must first send a `connect.challenge` nonce (see §5.1) — a silent
   server gets closed on.
3. **There is currently no listener on `127.0.0.1:18789` on this phone** — “Test
   connection” fails by design until a gateway runs (e.g. inside the Termux proot) or a
   reachable host/token is supplied. A mock gateway that speaks the protocol is
   `/root/re_val_ws_mock.py` (see §7b); it now reproduces a full session:
   ```bash
   /root/bin/python3 /root/re_val_ws_mock.py --port 18789 --challenge --reply ok
   ```
4. Localhost from the phone means the phone itself; to reach a desktop gateway use the
   LAN IP (plain `ws://` allowed on private IPs) or Tailscale (`*.ts.net` ⇒ `wss://`, 443).
5. **Writing a gateway from scratch?** Minimum viable sequence (all VERIFIED on the
   wire):
   1. accept the WebSocket upgrade at **`/`**;
   2. send `{"type":"event","event":"connect.challenge","payload":{"nonce":"<hex>","ts":<ms>}}`;
   3. expect `{"type":"req","method":"connect",…}` — verify `params.device.signature`
      against `params.device.nonce` + the device public key;
   4. answer `{"type":"res","id":"<same id>","ok":true,"payload":{…}}` — the type string
      must be **`res`**;
   5. expect the 15 bootstrap RPCs of §5.2 and answer each with its own `res`.

### Gemini overlay

* Trigger: long-press Home / assistant gesture → Velvet’s `GsaVoiceInteractionService`
  (`settings secure assistant` confirms the binding).
* The floating overlay is Robin’s `FloatyActivity`; it needs the
  `SYSTEM_ALERT_WINDOW` app-op (already `allow` on this device).
* Samsung’s `com.samsung.android.intent.action.AI_ASSIST` intent routes into
  Velvet’s `GeminiGatewayActivity` alias.

---

## 7b. Runtime validation log (VERIFIED 2026-11-06)

Everything above was static. This section is what the **live phone** actually did.

Tools built for the validation (all in the lab, no new downloads):
`/root/re_val_overlay.py` + `.sh` (overlay capture) · `/root/re_val_ws_mock.py`
(minimal RFC6455 mock gateway, optional TLS) · `/root/re_val_ui.py`
(uiautomator helpers) · `/root/openclaw_drive.py` (drives the app’s setup screen) ·
`/root/re_val_tls/` (self-signed cert + key). Raw evidence in
`/root/re_val_overlay/` (dumps + screenshots) and `/root/re_val_ws_mock.log`.

| # | claim | verdict | evidence |
|---|---|---|---|
| V1 | ASSIST opens **Velvet**, not the Bard shell | **VERIFIED** | `input keyevent KEYCODE_ASSIST` → `topResumedActivity=…com.google.android.googlequicksearchbox/…robin.ui.floaty.activity.FloatyActivity` |
| V2 | The overlay is **Robin’s FloatyActivity** | **VERIFIED** | same record + `mCurrentFocus`/`mFocusedWindow` = FloatyActivity; SurfaceFlinger layer `…FloatyActivity#22088`; screenshot shows the **“Ask Gemini”** pill + **“Share screen with Live”** chip drawn over Termux |
| V3 | The floaty is a floating surface, not a full-screen app | **VERIFIED (mechanism refined)** | window `ty=BASE_APPLICATION fmt=TRANSPARENT`, requested `1080×2340`, `mSystemUiControllingWindow=FloatyActivity` → a transparent full-screen surface drawing a small panel; **not** `TYPE_APPLICATION_OVERLAY` |
| V4 | Velvet may draw over other apps | **VERIFIED** | `appops get com.google.android.googlequicksearchbox SYSTEM_ALERT_WINDOW` → `allow` |
| V5 | The Launcher3 overlay slot is Velvet’s | **VERIFIED (handler corrected)** | `cmd package query-activities -a com.android.launcher3.WINDOW_OVERLAY` → 1 activity: **`…launcher.minusone.activity.MinusOneActivity`**, permission `android.permission.SYSTEM_APPLICATION_OVERLAY`. The service variant (`DrawerOverlayService`) has **no DEFAULT category** → `query-services` → “No services found” |
| V6 | Gateway lives at the **root path** | **VERIFIED** | captured upgrade request `GET / HTTP/1.1`, `Host: 127.0.0.1:18789`, `User-Agent: okhttp/5.5.0`, `Sec-WebSocket-Extensions: permessage-deflate` |
| V7 | A gateway on the phone’s own loopback is reachable | **VERIFIED** | mock bound to `127.0.0.1:18789` in the proot was hit by the app (proot shares Android’s loopback; no `adb reverse` needed) |
| V8 | The **gateway speaks first** (nonce challenge) | **VERIFIED** | app sent **no frame** and closed after ~2 s, retrying every ~2 s, while the mock stayed silent; code: `i43.java:556` `connect.challenge` + `u33.java` `ConnectChallenge(nonce, issuedAtMs)` |
| V9 | TOFU fingerprint UI exists | **VERIFIED** | dialog “Trust this gateway?” / “SHA-256 fingerprint” / Cancel / Trust captured on screen + in the uiautomator tree |
| V10 | Fingerprint = SHA-256 of the DER leaf cert, lowercase hex | **VERIFIED — source *and* runtime** | `i63.i()` + `g63.checkServerTrusted()`; the app **accepted** the pasted lowercase-hex/no-colon value and completed the TLS session, and **refused** a second certificate with a different fingerprint (see §5.5) |
| V11 | The app’s setup form shape | **VERIFIED** | Gateway URL / port / Token / Password / Connection security (**Unencrypted \| Secure (TLS)**) / **Test connection**; the URL field was **prefilled `129.0.0.1`** — *not* the code default `127.0.0.1` (the dex contains no `129.0.0.1` literal, so this is persisted `gateway.manual.host` state, i.e. a human typo, not a shipped default) |
| V12 | The `connect` request frame contents | **VERIFIED — captured live** | full frame in §5.2 (984 B operator/UI variant, 1586 B node variant): `minProtocol 3 / maxProtocol 4`, client id `openclaw-android`, `role`+`scopes`, `auth.token`, signed `device` block, `locale en-ZA` |
| V13 | Envelope type strings | **VERIFIED** | client sends `"type":"req"`; server must answer `"res"`. `"response"` is ignored → the client retries `connect` until its 12 s timeout |
| V14 | The client signs the challenge nonce | **VERIFIED** | `device.nonce` == the nonce the server sent, `device.signature` = 64-byte base64url, `device.signedAt` = ms epoch — all three change per attempt while `device.id`/`publicKey` stay constant |
| V15 | Post-connect session bootstrap | **VERIFIED** | 15 distinct RPCs within ~1 s of a successful `connect` (`sessions.describe`, `node.list`, `chat.history`, `config.get`, `health`, `exec.approval.list`, `sessions.list`, …) — full list in §5.2 |
| V16 | The TOFU pin is enforced, not advisory | **VERIFIED** | pinned cert A → handshake ok; different self-signed cert B → **every** handshake refused with `SSLV3_ALERT_CERTIFICATE_UNKNOWN` and no plain-`ws://` fallback |

**State left on the phone (2026-11-06).** The OpenClaw app now holds one **test
endpoint**: host `127.0.0.1`, port `18789`, token `VALTOKEN123`, TLS on, pinned to the
throwaway test certificate `06eb3ff8abd9…`. No mock gateway is left listening (the
listeners were stopped after the run), so the app’s connect attempts simply fail —
harmless. It is a dead entry the owner can delete in the app’s gateway list. The pin
is stored **per endpoint id** (`gateway.tls.<stableId>`), so a *real* gateway added
later via a setup code gets its own fingerprint and is unaffected. The screen timeout
was raised from 30 s to 30 min during the first run and **restored to `30000` ms**
immediately afterwards; it reads `600000` ms now, and **no script in this lab sets
that value** — the owner changed it.

**Traps hit during validation (worth keeping):**
* `uiautomator dump` **fails silently** while an overlay/animation is up — the *old*
  file stays on the device and you read a **stale hierarchy** (we got Gmail’s UI and
  nearly believed it). Delete the file first, check the dump’s own output, retry.
* The app is **suspended** by Android 17 when the screen is off; `am start` then shows
  `SuspendedAppDcActivity` and the process never comes up. Wake the screen first.
* `pkill -f ws_mock.py` **matches its own shell command line** and kills the caller.
  Kill by PID from `ps -eo pid,args`.
* The phone’s screen timeout was temporarily raised from 30 s to 30 min for the run and
  **restored to 30000 ms** afterwards (it reads `600000` ms now — not a value any of
  our scripts sets; the owner changed it).
* The device has a **PIN lock** (`locksettings get-disabled` → false): UI automation
  stops dead once it locks. (The final run succeeded once the owner had unlocked it.)
* **A mock that replies `{"type":"response"}` is silently ignored.** The envelope types
  are `req` / `res` / `event`. Symptom: the app retries `connect` every couple of
  seconds forever and looks like it “doesn’t see the server”.
* **Truncating the mock log on restart destroys evidence.** The node-mode connect was
  captured field-by-field but its verbatim JSON was lost when the mock was restarted
  for the TLS test — the operator/UI variant survived in
  `ws_mock_final.log` only because that copy was taken *before* the next restart.
  Copy the log to `/root/re_val_overlay/` **before** restarting the mock.
* `bounds` in a uiautomator dump is `"[x1,y1][x2,y2]"` — naive `.replace("[", ",")` +
  `.split(",")` yields empty strings and crashes; use a regex.

## 7c. Real OpenClaw gateway — end-to-end pairing (VERIFIED 2026-11-06)

**This closes the owner's question: yes, a real link exists.** The phone app
(`ai.openclaw.app`) is **paired and approved** as `node, operator` on a real
OpenClaw gateway running in this proot — not only against the mock.

### 7c.1 The real gateway in this lab

| item | value |
|---|---|
| install | npm `openclaw@2026.11.1`, Node 24.21.0, 643 MB in `/root/openclaw-gw` |
| state | isolated `HOME=/root/openclaw-gw/home` (keeps it out of the user's own `~/.openclaw`) |
| listen | `127.0.0.1:18789` (loopback only) — the proot and the app share the Android loopback, so no `adb reverse` is needed |
| auth | `--auth token --token <shared token>` (plain `ws://`, no TLS) |
| boot | **240 s** with a lean env (was **45 min** with the full plugin/sidecar path) |

**PROOT PATCH (lab-local, 10 dist files):** the gateway refused to start with
`GatewayLockNamespaceError: cannot verify Gateway ownership from this process
(different PID namespace)` because proot-distro has no `/proc/self/ns/pid`, so
`readGatewayLockProcessNamespace()` returns null and the lock is classified
"unknown". The patched files return a stable synthetic namespace instead.

**Lean boot env** (`/root/openclaw-gw/gw_supervise.sh`): `OPENCLAW_DISABLE_BUNDLED_PLUGINS=1`,
`OPENCLAW_SKIP_CHANNELS/CRON/BROWSER_CONTROL_SERVER/CANVAS_HOST/PROVIDERS/STARTUP_MODEL_PREWARM/GMAIL_WATCHER=1`,
`OPENCLAW_DISABLE_BONJOUR=1`, `OPENCLAW_NO_AUTO_UPDATE=1`,
`NODE_OPTIONS=--max-old-space-size=768` (this proot has ~2 GB free and the
gateway is the heaviest node process in the lab).

### 7c.2 Three failure modes that each caused a restart loop (RECORDED, now documented)

1. **The gateway renames its process title.** It shows as `openclaw` while
   booting and `openclaw-gateway` once running. A kill driven by
   `ps … | grep "openclaw.mjs gateway"` therefore **silently missed**, leaving
   the *old* token in force while the log said "gateway restarted".
   Use `ps -eo pid,comm | awk '$2 ~ /^openclaw/ {print $1}'`.
2. **A supervisor holds its variables in memory** (bash reads the script once).
   Editing the supervisor's token and killing only the gateway keeps the old
   token — restart the *supervisor* itself.
3. **A listening socket is not proof of health.** A stale child worker can hold
   port 18789 while the main process is gone, so the supervisor must check the
   process *and* the port, with a boot grace period (~3 min) before it decides
   a live-but-silent instance is dead.
4. **A dead instance's lock file outlives a proot restart** (VERIFIED 2026-11-07).
   The state dir is on disk, so `$HOME/.openclaw/tmp/openclaw-0/*.lock` survives
   and still names the old pid. Because the PROOT PATCH makes the lock's
   `processNamespace` **synthetic and therefore stable across restarts**, the new
   instance accepts that lock as a live owner and logs
   `waiting for Gateway state ownership held by another OpenClaw process, up to 300 s`
   — repeating forever, one restart at a time. Observed: two lock files both
   `{"pid":327,...}`, pid 327 gone, port never opened in 7 min. Fix: remove a
   lock **only** when its pid is dead or its `comm` does not start with
   `openclaw` (a live OpenClaw owner must still be respected). This is now
   `clear_stale_lock()` in `gw_supervise.sh`, run before every start.

Also: **the whole proot restarts** (several times in one session), which wipes
every detached child — the supervisor, the gateway and all 13 supervised lab
services. After a proot restart: re-start `/root/loop_watchdog.sh --daemon`
(status should read `13/13 up`) and the gateway supervisor.

### 7c.3 The pairing flow that works (VERIFIED)

1. **Setup code** — `openclaw qr --json --no-ascii --token <T> --url http://127.0.0.1:18789`
   returns `setupCode` = base64url of
   `{"url":"ws://127.0.0.1:18789","bootstrapToken":"…","expiresAtMs":…}`.
   Note: in `auth=token` mode the payload always carries a **one-shot
   `bootstrapToken`**, never the shared token itself — matching §5.3.
2. **Manual setup** — the app's *Manual setup* form (host `127.0.0.1`, port
   `18789`, token) + **Test connection** is the path that works. The gateway
   token must equal the phone's token **exactly**; the first three attempts
   were rejected by the real server with `reason=token_mismatch`.
3. **Paired** — the app then shows
   *"Gateway paired — Your phone is paired with Home Gateway. Continue to finish node access."*
4. **Approve node access** — the app shows *"Approve node access"* and the
   command `openclaw nodes approve <requestId>`; run it on the gateway host.
5. **Verified on the gateway side** — `openclaw nodes list` →
   **`Pending: 0 · Paired: 1`**, node `Digivas.server's S24 FE`,
   device id `eb63c81c3f16542463234c5cb0b86dbcc7c747b43c9a4bd44307e822f1456df4`,
   roles **`node, operator`**, scopes `operator.admin`, `operator.approvals`,
   `operator.questions`, `operator.read`, `operator.talk.secrets`,
   `operator.write`.
6. **Live traffic** — the real server then serves the app's RPC set:
   `node.list`, `device.pair.list`, `sessions.subscribe`, `question.list`,
   `chat.history`, `sessions.branches.list`, `node.event`, `progressCard.get`,
   `config.get` — the same namespace the mock had to serve.

### 7c.4 What the real server confirms about the static RE (VERIFIED)

The real gateway's own `ws` log independently confirms the decompiled model:

* it reports the phone **twice**, once per role:
  `client=Digivas.server's S24 FE ui v2026.8.2 role=operator scopes=6 … device=yes`
  and `… node v2026.8.2 role=node scopes=0 … device=yes` — the app really opens
  **two connections, one operator and one node**, exactly as the two captured
  `connect`-frame variants predicted (§5.2);
* its error vocabulary is the one the app renders verbatim:
  `unauthorized: gateway token mismatch (provide gateway auth token)`,
  `AUTH_TOKEN_MISMATCH`, "Next step: retry_with_device_token";
* the app's *"Saved authentication is invalid. Re-authenticate or reset this
  gateway connection."* is what the client shows when the server invalidates a
  stored credential — the gateway log at that moment reads
  `cause=unauthorized phase=auth_credentials_received`;
* it enforces the **same transport contract** the mock had to satisfy:
  `GET /` on the root path (not `/ws`), `Host: 127.0.0.1:18789`,
  `User-Agent: okhttp/5.5.0`, and the **gateway speaks first** with
  `connect.challenge`.

### 7c.5 Chat turns — VERIFIED 2026-11-07

**Chat works.** A real agent turn completed end-to-end through the gateway:
`openclaw agent --message "Reply with exactly: LINK OK" --json` →
`"status": "ok"`, `"summary": "completed"`, `payloads[0].text = "LINK OK"`,
`executionTrace.winnerProvider = "nvidia-api"`,
`winnerModel = "nvidia/nemotron-3.5-bolt-e4b"`, `attempts[0].result = "success"`,
20.5 s. A second turn through the wrapper returned `"TERMINAL CHAT OK"`, and a
third answered a lab question correctly (*"aarch64 openSUSE Tumbleweed proot
inside a Samsung SM-S721B … the gateway is local at ws://127.0.0.1:18789"*).

### 7c.6 Three bugs that each looked like "no model" (VERIFIED 2026-11-07)

1. **Double provider prefix.** `models.providers.<id>.models[].id` is the model
   id sent upstream, while the *reference* is `<providerId>/<modelId>`. NVIDIA's
   own id already starts with `nvidia/`, so a provider keyed `nvidia` produced
   `nvidia/nvidia/nemotron-3.5-bolt-e4b` — visible in the gateway's own startup
   line `[gateway] agent model: nvidia/nvidia/…` — and every call targeted a
   model that does not exist. Fix: key the provider `nvidia-api` and keep the
   model id verbatim → `nvidia-api/nvidia/nemotron-3.5-bolt-e4b`.
2. **Phantom `authInheritance`.** `agents.defaults.authInheritance.agentId` was
   `"main"` while the only configured agent is `dev`. The gateway logged
   `user profile resolution failed`, `request handler failed: Error: Gateway
   requester profile changed`, `chat.metadata … UNAVAILABLE` and finally
   `Auth profile read requested an uncaptured shared owner` (thrown from
   `dist/store-*.mjs` when `sharedContext` is null). Removing the stale key fixed
   the profile resolution; the agent turn then ran.
3. **A 10 s handshake ceiling.** `dist/call-*.mjs` sets
   `defaultTimeoutMs = … > 1e4 ? … : 1e4`, i.e. **10 000 ms** unless
   `OPENCLAW_HANDSHAKE_TIMEOUT_MS` is set. This proot needs 10–22 s per RPC
   (`config.get` 10 s, `chat.history` 22 s), so every CLI command died with
   `gateway timeout after 10000ms` **while the gateway was healthy and
   `nodes list` worked**. `/root/oc` now exports
   `OPENCLAW_HANDSHAKE_TIMEOUT_MS=180000`.

### 7c.7 What is local and what is not

- **Local:** the gateway (`ws://127.0.0.1:18789`, loopback only), the WebSocket
  protocol, pairing, session store and chat history
  (`~/.openclaw/state/openclaw.sqlite`), the agent workspace
  (`~/.openclaw/workspace-dev/AGENTS.md|USER.md|SOUL.md`), and every tool call.
- **Remote:** only model inference — provider `nvidia-api` →
  `https://integrate.api.nvidia.com/v1`, model `nvidia/nemotron-3.5-bolt-e4b`.
  There is no OpenClaw cloud service in this path; with no network the gateway
  still answers but the model call fails.

### 7c.8 Operator surface (VERIFIED 2026-11-07)

| command | what it does |
|---|---|
| `/root/oc-chat` | interactive chat; `/new` fresh session, `/model` show/set, `/session`, `/status`, `/exit` |
| `/root/oc-chat "msg"` | one-shot turn (prints only the reply) |
| `/root/oc <args>` | the OpenClaw CLI with the right `HOME`, token and handshake timeout |
| `/root/loop_watchdog.sh --status` | 14/14 services, including `openclaw gateway` |

**Supervision trap (VERIFIED, cost ~30 min):** after adding a service to
`loop_watchdog.sh`, a **running** daemon keeps the old in-memory `SVC_TABLE` — so
`--status` (a fresh process) reports the new service while the daemon never acts
on it, and a killed gateway stays dead indefinitely. Restart the daemon after
editing the table. Verified end-to-end afterwards: kill -9 of gateway and
supervisor → daemon logged `openclaw gateway DOWN … - restarting` and
`restarted OK (pid 24604)` within 13 s.

### 7c.9 Dead ends on the model side (VERIFIED 2026-11-07)

- Provider `nvidia-api`, model `nvidia/nemotron-3.5-bolt-e4b`: **works**.
- Most other NVIDIA catalog models return `404 … Not found for account`;
  `deepseek-ai/deepseek-v4.1-flash` times out.
- OpenRouter: key authenticated (424 models) but capped at **$0.00/month** →
  `403 Key limit exceeded (monthly limit)`, resets 2026-12-01.
- `OPENCODE_API_KEY` → `403 error code: 1010`.
- OpenClaw `2026.11.1` (`4ffdd20`) with the PROOT PATCH in 10 dist files for the
  missing `/proc/self/ns/pid`.

### 7c.10 Phone-app chat — VERIFIED 2026-11-07 (no fix needed)

The `ai.openclaw.app` client chats to this gateway directly. Evidence from the
gateway log and the agent transcript for the boot at 12:46:

- the app holds **one** WebSocket (`conn=1fe265d9…`) and sends through it:
  `chat.metadata`, `chat.history`, `chat.send` — all `✓` (2–7 s each);
- `chat.send` run ids carry the prefix **`android-notification-reply-…`**, i.e.
  the app also drives turns from a notification's reply action, not only from
  its own UI;
- the transcript proves both directions: user *"Open openclaw chat"* (13:02:59)
  → assistant reply (13:03:23); user *"What's your purpose the ?"* (13:04:12) →
  assistant reply (13:04:28 — *"My purpose, as C-3PO …"*);
- **app and terminal share one conversation**: both use session
  `93fcda25-8310-4fee-ade4-80aa865ae8b0` / `agent:dev:main`, stored in
  `…/agents/dev/agent/openclaw-agent.sqlite` (`transcript_events`,
  `event_json` per row). So a `/root/oc-chat` turn continues what the phone
  started, and vice versa — use `/new` in `oc-chat` to fork a separate key.

Reading the conversation offline (no phone interaction) is a read-only sqlite
query on `openclaw-agent.sqlite` → `transcript_events` ordered by `created_at`
### 7c.11 Speed anatomy (VERIFIED 2026-11-07)

The model itself is fast (~0.8 s), but OpenClaw gateway preparation takes ~11 s.

| Stage | Latency (approx) |
|---|---|
| session-resource-loader | 3.0 s |
| model-dispatch | 2.3 s |
| bootstrap-context | 1.3 s |
| agent-session | 1.1 s |
| system-prompt | 0.6 s |
| core-plugin-tools | 0.6 s |
| workspace-sandbox | 0.6 s |
| Others (tools, history, prompt) | < 0.5 s |

Optimization target: reducing `session-resource-loader` and `model-dispatch` overhead.

### 7c.12 Lab memory wiring (VERIFIED 2026-11-07)

The agent's workspace is wired to the long-term memory repo via a symlink:
`./lab` $\rightarrow$ `/root/dev-lab-memory`

**The 2026-11-07 Defect:**
The agent previously reported "10 services" because the `MASTER_MAP.md` and `AGENTS.md` files were hard-coded with stale numbers. This caused the agent to hallucinate/parrot incorrect state. This was fixed by making the service count and names **derived** from the live `loop_watchdog.sh` SVC_TABLE in `master_map.sh`.
(epoch **ms**), with `message_role` = user/assistant/toolResult.

## 8. Open items (not verified / next probes)

1. **INCONCLUSIVE** — whether `WearProxyListenerService` (OpenClaw) validates the caller
   of its exported wearable actions. Needs a runtime probe, not a manifest read.
2. **INCONCLUSIVE** — whether Velvet’s SQLDelight-equivalent caches are plaintext;
   Velvet was only string-scanned, not decompiled (249 MB / 14 dex was too expensive
   for this pass).
3. **INCONCLUSIVE** — internal validation of Velvet’s exported `RobinKitGrpcService`
   and `IvyBridgeService`.
4. **TODO** — dynamic instrumentation (Frida) is still **not installed** on this proot
   (see `wiki/ANDROID-RE-REFERENCES.md`), so all of the above is static + manifest +
   black-box runtime evidence — no in-process instrumentation.
5. **TODO** — OpenClaw `j43`/`jg6` partial decompile: re-run jadx on the two classes
   that jadx could not dump (`jg6.l()`), if a stricter run is wanted.
6. **DONE (2026-11-06)** — the real `connect` **request frame** was captured, together
   with the nonce signature, the post-connect RPC burst and the TOFU-pin enforcement
   tests (§5.2, §5.5, §7b). Recipe for a repeat:
   ```bash
   /root/bin/python3 /root/re_val_ws_mock.py --port 18789 --challenge --reply ok \
       --tls-cert /root/re_val_tls/cert.pem --tls-key /root/re_val_tls/key.pem
   # in the app: Manual setup -> 127.0.0.1 / 18789 / token -> Test connection
   # TLS variant: paste the fingerprint when the dialog appears
   #   06eb3ff8abd92198f9e951dacae02c6ea2afc1e6c8a501168451bac0aab2328e
   ```
7. **PARTLY DONE (2026-11-06)** — the **node-mode** `connect` frame (1586 B
   variant, `role:"node"`, adds `commands` + `permissions`) was captured
   field-by-field, but its raw line was lost when the mock log was truncated
   for the TLS test. The **real** gateway now confirms the node role exists
   (it logs the phone as `role=node scopes=0 device=yes` and pairs it as a
   node — §7c.3/§7c.4); what is still missing is the *verbatim* node-mode
   JSON, which only the mock can echo. Copy the log before restarting the mock.
8. **DONE (2026-11-06)** — the real gateway answers with its **real** `res`
   payloads (`chat.history bytes=2399`, `node.list bytes=2225`,
   `device.pair.list bytes=2947`, `config.get bytes=5212`), so the app clearly
   accepts the server's genuine protocol payloads and proceeds to pairing
   (§7c.3). The mock's generic `{"ok":true,"payload":{}}` was sufficient for
   the protocol walk, but the real payloads are what the app's screens are
   actually built for.

## 9. File map

| path | what |
|---|---|
| `/root/re_apk/openclaw/base.apk` | OpenClaw APK under analysis |
| `/root/re_apk/gemini/base.apk` + 3 splits | Gemini shell APK set |
| `/root/re_apk/velvet/base.apk` + 4 splits | Velvet APK set (249 MB) |
| `/root/re_apk/openclaw_triage.md` | OpenClaw triage (980 lines) |
| `/root/re_apk/gemini_triage.md` | Gemini triage (1 406 lines) |
| `/root/re_src/openclaw/sources/defpackage/` | jadx output — key files: `i43.java` (WS client), `nx2.java` (setup-code decoder), `k13.java` (method enum), `lg6.java` (settings/credentials store), `te2.java`/`se2.java` (encrypted prefs), `h03.java` (endpoint model), `df9.java` (embedded diagnostics) |
| `/tmp/re_apk.base.apk.jadx/sources/` | Gemini shell jadx output |
| `/root/re_velvet_manifest.py`, `/root/re_velvet_scan.py` | Velvet manifest/strings scanners |
| `/root/re_who_overlay.py`, `/root/re_both_probe.py`, `/root/re_both_pull.py` | device-side probes |
| `/root/re_val_overlay.py` / `.sh` | runtime overlay capture (activity + window + SurfaceFlinger + screenshot) |
| `/root/re_val_ws_mock.py` | mock OpenClaw gateway (RFC6455, optional TLS, `--challenge` to issue the nonce) |
| `/root/re_val_ui.py`, `/root/openclaw_drive.py` | uiautomator helpers + app-driving script for the setup screen |
| `/root/re_val_tls/` | self-signed cert/key + its SHA-256 fingerprint used for the trust-dialog test (cert A = pinned, cert B = the wrong-cert rejection test) |
| `/root/re_val_overlay/ws_mock_final.log` | **the successful session**: upgrade request → challenge → `connect` → 15 follow-up RPCs |
| `/root/re_val_overlay/ws_mock_pinned_certA.log` | TLS with the **pinned** certificate → handshake ok |
| `/root/re_val_overlay/ws_mock_wrong_cert_rejected.log` | TLS with a **different** certificate → every handshake refused (`certificate unknown`) |
| `/root/re_val_overlay/` | raw evidence (dumps + PNGs) from the validation run |
| `/root/openclaw-gw/` | **the REAL gateway** — npm `openclaw@2026.11.1` install (PROOT PATCH in 10 dist files), isolated `HOME=/root/openclaw-gw/home`, supervisor `gw_supervise.sh` (§7c) |
| `/root/openclaw-gw/gw_supervise.sh` | keeps the real gateway alive; lean-boot env + the three process-title/token traps documented in §7c.2 |
| `/root/pair_real_gateway.py` | drives the phone app to the live gateway: Manual setup → fill host/port/token → Test connection → print the gateway's diagnostic |
| `/root/test_real_connection.py` | earlier, simpler "tap Test connection and report" driver |
| `/tmp/openclaw-gw.log` | the real gateway's live log (ws auth lines, RPC traffic, `node.list`/`device.pair.list` responses) |

### 7c.11 Speed anatomy (VERIFIED 2026-11-07)

The model itself is fast (~0.8 s), but OpenClaw gateway preparation takes ~11 s.

| Stage | Latency (approx) |
|---|---|
| session-resource-loader | 3.0 s |
| model-dispatch | 2.3 s |
| bootstrap-context | 1.3 s |
| agent-session | 1.1 s |
| system-prompt | 0.6 s |
| core-plugin-tools | 0.6 s |
| workspace-sandbox | 0.6 s |
| Others (tools, history, prompt) | < 0.5 s |

Optimization target: reducing `session-resource-loader` and `model-dispatch` overhead.

### 7c.12 Lab memory wiring (VERIFIED 2026-11-07)

The agent's workspace is wired to the long-term memory repo via a symlink:
`./lab` $\rightarrow$ `/root/dev-lab-memory`

**The 2026-11-07 Defect:**
The agent previously reported "10 services" because the `MASTER_MAP.md` and `AGENTS.md` files were hard-coded with stale numbers. This caused the agent to hallucinate/parrot incorrect state. This was fixed by making the service count and names **derived** from the live `loop_watchdog.sh` SVC_TABLE in `master_map.sh`.
