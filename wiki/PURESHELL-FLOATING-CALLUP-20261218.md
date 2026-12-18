# PureShell floating "call up shell" button — prototype applied (2026-12-18)

Status: **VERIFIED on-device** (build, install, permission, overlay window, tap-to-open).
Source project: `/root/pureshell` (branch `main`). Installed package: `com.digivas.deepsync.pureshell`.

## What was added

1. **Stationary floating button** (`ShellFloatService.kt`, package `dev.lab.pureshell`):
   a fixed `>_` window at 16dp left / 180dp top, `TYPE_APPLICATION_OVERLAY`,
   foreground service id 4101 with `foregroundServiceType="specialUse"`.
   Tap opens `MainActivity` (the PureShell terminal); long-press stops the service.
2. **Blue Line-style call-up entry**: `ShellCallUpAlias` (target `.MainActivity`,
   label "Call up shell", MAIN/LAUNCHER) so `net.nhiroki.bluelineconsole` and other
   launcher/search apps can resolve the terminal directly.
3. **Dashboard control** ("Floating shell button: ON/OFF") in `DashboardActivity.kt`
   plus re-arm on dashboard launch when the persisted `float_button_on` pref is true.
   The app never self-grants the overlay permission: the toggle opens
   `ACTION_MANAGE_OVERLAY_PERMISSION`; in this lab the permission was granted through
   the devscope gate (`pm grant` + `appops set ... SYSTEM_ALERT_WINDOW allow`).

Manifest: `SYSTEM_ALERT_WINDOW`, `FOREGROUND_SERVICE_SPECIAL_USE`, service + alias.
Backups of edited files: `*.bak-20261218-floatbefore`.

## Evidence (commands and results)

- `bash tools/build_apk.sh` → `BUILD_RC=0`; APK `/root/pureshell/app/build/outputs/apk/debug/app-debug.apk`,
  1,085,628 B, SHA-256 `74fd59a8e85ce5f01adcd559cb07e4f64b6e0d50b2a2ffeb8e61c5d4c95ab7bf`,
  `aapt dump badging` → `versionCode=11`, `versionName=1.3.0-rc1` (was v10 on the device).
- `adb push` + `pm install -r` → `Success`; `dumpsys package` read back v11.
- `/root/android_ctl.sh grant ... SYSTEM_ALERT_WINDOW`; `appops get` → `SYSTEM_ALERT_WINDOW: allow`.
- `dumpsys activity services com.digivas.deepsync.pureshell` →
  `ServiceRecord{.../dev.lab.pureshell.ShellFloatService}`, `isForeground=true`,
  `foregroundId=4101 types=0x40000000`.
- `dumpsys window windows | grep -i -A3 appop=SYSTEM_ALERT_WINDOW` →
  `mAttrs={(48,540)(168x168) gr=TOP START CENTER ... ty=APPLICATION_OVERLAY ... appop=SYSTEM_ALERT_WINDOW}` —
  the button is stationary at 16dp/180dp (density 480 → 48px/540px, 56dp → 168px).
- Overlay tap proof: `input tap 132 624` while the dashboard was in front produced
  `ActivityTaskManager: START ... cmp=.../dev.lab.pureshell.MainActivity ... from uid 10659
  (com.digivas.deepsync.pureshell)` in `logcat` — the overlay view, not an app button,
  launched the terminal.
- `pm dump com.digivas.deepsync.pureshell | grep ShellCallUpAlias` → the alias is registered.
  `net.nhiroki.bluelineconsole` and `com.termux.window` are both installed on r12s.

## Honest limits

- The button is stationary by design; dragging is deliberately not implemented.
- Android 12+ forbids starting a foreground service from `BOOT_COMPLETED`; the button
  re-arms when the dashboard is next opened, not automatically at boot.
- The overlay permission was granted in this lab with shell/appops; on a stock device
  the user must tap the system permission screen (the dashboard opens it).
- Blue Line's own index was not clicked from inside Blue Line in this pass — only the
  alias registration and the app's presence were verified.
- No screenshot or UI dump was committed (evidence files stay outside git).

Companion docs: `PURESHELL-WORKING-20261213.md`, `PURESHELL-SESSION-20261214.md`,
`TERMUX-ADDONS-AND-PLAY-CHANNEL-20261204.md` (Termux:Float package id `com.termux.window`),
`DESKTOP-LAYER-AND-APPLIST-LOGIC-20261218.md` (Blue Line Console home candidate).
