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

## Update 2026-12-18 (later): the button now calls up a FLOATING TERMINAL, and it works

Owner: "the buttons function is to call up a float of terminal". Rebuilt as one
version, **v12 / 1.4.0-float**, installed over the old one (single app, not a second copy).
App renamed **Digivas Coder Board**.

### What changed

- `ShellFloatService` hosts a real floating terminal: an overlay panel with a header
  (title, `⇥` Tab, `⌃C`, `–` minimize, `×` close), a `TerminalView` and a `ShellSession`.
  Tap `>_` = show/hide, long-press = hide button. Header drags the panel.
- The `>_` button is half size (**28dp**, was 56dp) and half opacity (**0.46**, was 0.92).
- The service runs in its own process (**`:float`**) - see defect 1.
- Launcher alias renamed "Digivas Coder Board · shell".

### Three defects found by running it (each was "it looks alive but does nothing")

1. **`spawnRc=-2` = already running.** `PtyNative` allows ONE PTY per process, and
   MainActivity's terminal already held it, so the float could never spawn
   (VERIFIED: `PSFloat: session started spawnRc=-2`). Fixed by `android:process=":float"`.
2. **The bundled shell has no `-l`.** `ShellSession` passed `-l` to every session;
   the lab's own shell treats it as a script path:
   `pureshell: -l: No such file or directory`, exit 127. Proved with
   `run-as ... sh -c "echo ls | files/root/bin/sh -l"` (fails) vs the same without
   `-l` (lists the directory). Fixed in the SDK: `-l` only for the system shell.
   This was breaking the MAIN terminal too, not just the float.
3. **`updateViewLayout` did not change the window flags.** The panel kept its
   creation-time `NOT_FOCUSABLE`, so keystrokes never reached it
   (VERIFIED `fl=28` in `dumpsys window`). Fixed by removing and re-adding the view
   with the focusable params; now `fl=1000020` and `mCurrentFocus=Window{... u0
   com.digivas.deepsync.pureshell}` (the overlay, not an activity).

### End-to-end proof (VERIFIED)

After install and `am start ... --ez float_debug true` (a debug-only shortcut, gated
on `FLAG_DEBUGGABLE`), typed through the overlay with `input text`:

```
$ echo FLOAT_OK
FLOAT_OK
$ id
uid=10660(u0_a660) ... context=u:r:untrusted_app_34:s0
```

Read back from the PTY stream with `run-as ... cat files/pty_raw.log`.

### Honest limits

- The overlay takes input focus while open, so the app underneath does not.
- The re-attach approach is a workaround for defect 3, not a clean flag update.
- No boot-time foreground-service start (Android 12+ forbids it); the dashboard re-arms it.
- Blue Line's list itself was not clicked; the alias is registered and the app resolves.

### Fourth defect: the soft keyboard's composing text was dropped (2026-12-18)

Owner: "it dosnt take input". The IME was attached correctly - VERIFIED
`mServedView=dev.lab.pureshell.TerminalView`, `mServedInputConnection=TerminalView$onCreateInputConnection$1`,
`mInputShown=true` - so the window and focus were fine. The gap was in the input
connection: modern IMEs (Gboard, KeliBoard) send each keystroke as
`setComposingText`, and only call `commitText` on space/enter. `BaseInputConnection`
with `fullEditor=false` discards composing text, so the characters sat in an
invisible buffer and the terminal looked dead.

Fixed in `TerminalView.onCreateInputConnection`: `setComposingText` now forwards the
delta (and erases + retypes when the IME rewrites the word), `finishComposingText`
resets it, `sendKeyEvent` is routed to the view's own key handler, and
`deleteSurroundingTextInCodePoints` maps to DEL. Same connection serves the main
terminal, so this fix applies to both.

VERIFIED after install: the connection is the served one and adb-injected keys land in
the float (`echo IME_PATH_TEST` -> `IME_PATH_TEST` in `pty_raw.log`).
HONEST LIMIT: the soft keyboard's own commit path needs a human tap to exercise;
it is fixed by construction (the composing stream now reaches the same listener that
the verified adb path uses) but was not driven by a robot finger.

## Shell capability upgrade (2026-12-18, VERIFIED)

The bundled shell (`app/src/main/c/shell.c`) gained the script builtins a real shell
needs: `test` / `[` (file -e -f -d -s -r -w -x, string -z -n = != < >, integer
-eq -ne -lt -le -gt -ge, `!`, `( )`, `-a` / `-o`), `read [-r] [NAME...]`,
`shift [N]`, `true`, `false`, `wait`, `exec`, `eval`, `export NAME=value`.

Evidence:
- Host build runs every new builtin; conformance harness scores **18/25 before
  and after** the change - no regression (the 7 failures are pre-existing
  mksh-semantics mismatches, identical on the old binary).
- The aarch64 Android build ran on-device (`/data/local/tmp/sh_new`):
  `test -d /system`, `[ 5 -ge 5 ]`, `true`, `eval`, `shift` all correct.
- After install, the app's OWN extracted shell (`run-as ... files/root/bin/sh`,
  59,176 B) printed GATE_OK / EVAL_OK / TRUE_OK and `1 b` for
  `set a b; shift; echo $# $1`.
- `tools/verify_measurements.sh` passes (`GATE_RC=0`): source 2381 lines /
  84,011 bytes, arm64 `sh` 59,176 bytes entry 0x2f48, sha256 `8857e7a0…`.

HONEST LIMITS: the rebuild used the NDK r29 sysroot with the native aarch64
clang 21 because the pinned clang 22 host toolchain cannot run on an aarch64
machine - it is NOT bit-reproducible against the 2026-12-14 binaries, and the
provenance file says so. `read` in a pipeline sees a subshell (POSIX behaviour).
Commits: pureshell `21887b0` (float/IME) and `637d481` (capabilities), both
verified on the remote with `ls-remote`.
