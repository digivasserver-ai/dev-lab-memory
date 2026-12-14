# PureShell works — focus session 2026-12-13 (VERIFIED live)

Owner: "need to pureshell foucse". Re-probed from source + live device, one
batched ADB shell per step, gate via `devscope.py r12s --class state` (rc=0)
for the single input broadcast.

## Verdict: there IS a working interactive shell on this phone

`com.digivas.deepsync.pureshell` **1.2.0-deepsync** (versionCode 10, minSdk 26,
targetSdk 36) is installed and running: parent + child `linker64 …/files/root/bin/sh -l`,
child session leader, foreground process group, controlling tty **136:2 (devpts)**.

Proof, end to end (2026-12-13, this session):
- Marker test via the app's exported DEBUG_INPUT receiver
  (`am broadcast -p com.digivas.deepsync.pureshell -a …DEBUG_INPUT --es line "echo PURESHELL_OK > /sdcard/Download/pureshell_marker.txt"`)
  → `/sdcard/Download/pureshell_marker.txt` contains `PURESHELL_OK`.
- `files/pty_raw.log` (264 B) contains a real interactive session: `$` prompts,
  `ls`, the pipe/arithmetic/uname/HELLO WORLD tests, and the marker echo.
- `files/trace.log`: `child setsid_errno=0 tiocsctty_errno=0` ×3 — the native
  child's setsid + TIOCSCTTY succeed in the app domain.
- `files/last_exit.txt` absent in this package: deleted at session start
  (`MainActivity.startSession`) and not rewritten because the session is still
  running. Consistent, not missing.

## Why Nov-29 said "impossible" — wrong-layer probe (now explained)

`PURESHELL-PROTOTYPE-20261129.md` concluded forkpty/openpty cannot work because
shell (uid 2000) and `run-as` probes got `Permission denied` on `/dev/pts/N`
(devpts `mode=600,ptmxmode=000`). But `mode=600` means the **owner** can open it —
and the app process *is* the owner (uid u0_a450). The app's own `openpty()` works;
external probes in other uids/domains were never representative. Same failure
class as `enabled=0`-as-disabled and the frozen proot `/proc` files: a probe in
the wrong layer read as a property of the thing.

Current native path (`ptyjni.c`): `openpty()` + `fork()`, best-effort
`TIOCSCTTY`, async-signal-safe child, encoded errors `-(2000+errno)` /
`-(1000+errno)`. Bundled mode execs `linker64 <app>/bin/sh -l`; system mode
(directExec `/system/bin/sh`) exists in source behind `shell_mode` pref —
no such pref is set on the device, so the live session is **bundled BusyBox**.

## Two packages installed — the stale one caused the confusion

- `com.digivas.deepsync.pureshell` 1.2.0-deepsync — **current, working, running**.
- `dev.lab.pureshell` 0.1.0 (the Nov-29 prototype) — still installed, not the
  running process. Its `files/last_exit.txt` (`code=-1 sig=0 spawnRc=-1`,
  mtime 2026-12-13 15:06) describes *its own* failed spawns. Probing it with
  `run-as dev.lab.pureshell` produced the "contradiction" of 2026-12-02.
  Removal is an owner decision (destructive); not done here.

## DEFECT found: exported DEBUG_INPUT receiver has no permission guard

`MainActivity` registers `com.digivas.deepsync.pureshell.DEBUG_INPUT` with
`RECEIVER_EXPORTED` and no signature/permission check: **any app on the device
can broadcast a line and have it typed into this terminal**. That is how the
marker test worked — and it is also an injection surface into a shell owned by
the phone owner. Fix (owner/source decision): signature permission or
`RECEIVER_NOT_EXPORTED` + explicit intra-app path. Not changed here (source fix
needs a rebuild; recorded, not silently patched).

Also noted, not reproduced: `deepsync_prefs.xml` holds an `api_token` entry
(value withheld from this doc).

## Evidence

- VERIFIED: marker file content; `pty_raw.log` session transcript; trace.log
  errno 0 ×3; child `Ss+`, tty 136:2, SID/PGRP own pid, TracerPid 0;
  package versions for both installs; gate `authorised r12s rc=0` before the
  one broadcast.
- INCONCLUSIVE from shell uid: child `/proc/<pid>/{maps,fd,syscall,cwd}` all
  Permission denied (hidepid) — the app-domain view above comes from the app's
  own files via `run-as`, which is the representative layer.
- Supersedes the root-cause claim in `PURESHELL-PROTOTYPE-20261129.md`;
  `PURESHELL-STATE-AND-C5-PRISTINE-20261202.md` Part 1's contradiction is
  resolved by the two-package explanation.

## FOLLOW-UP 2026-12-13 — DEBUG_INPUT receiver fix VERIFIED on device

- Stale `dev.lab.pureshell` uninstalled (gated destructive, `pm uninstall` →
  Success; `pm path` empty; current app pids unchanged at the time).
- Source fix (`MainActivity.kt`): SDK 33+ registration changed
  `RECEIVER_EXPORTED` → `RECEIVER_NOT_EXPORTED` with an in-code comment (defect,
  date, fix, API<33 residual). No internal sender exists (grep: receiver only).
- Build `tools/build_apk.sh` rc=0 → gated `adb install -r` Success →
  MainActivity relaunched, new child `Ss+` on tty 136:2, trace errno 0.
- **Negative test PASS:** the same shell-uid DEBUG_INPUT broadcast that injected
  the marker pre-fix now produces **no marker file** and `pty_raw.log` size
  unchanged (266 B before/after). Sender still sees `Broadcast completed:
  result=0` — delivery is silently withheld; the observable consequence
  (no injection) is the evidence.
- **Positive control PASS:** UI-typed `echo UI_OK` into the focused terminal
  executed and appears in `pty_raw.log` — owner's input path unaffected.
- Residual: API<33 branch remains exported-by-default (no flag exists there);
  proper old-API fix would be a manifest receiver + signature permission.
  Device is SDK 37, so the surface is closed here.
- The broadcast debug path documented earlier in this file is now same-app
  only on SDK 33+; external `am broadcast` injection no longer works by design.
- Published: commit `f0a7e8b` ("fix: guard DEBUG_INPUT receiver with
  RECEIVER_NOT_EXPORTED (SDK 33+)") pushed to public
  `digivasserver-ai/pureshell` `main` (verified via `git ls-remote` =
  `f0a7e8bb05bfa…`, local tree clean). Security-fix commit only; no launch
  post/outreach (counsel-packet hold line unchanged).

## Capability test 2026-12-13 (scripted session, VERIFIED)

`captest.sh` pushed to `/data/local/tmp`, copied by the app into its private
`files/root/`, run interactively in the bundled shell. Output in `pty_raw.log`:

- Identity: `uid=10654(u0_a654) context=u:r:untrusted_app_34:s0:…`, groups incl. inet.
- `uname -srm` → `Linux 6.1.162-android14-11 aarch64` — the **real** kernel
  (contrast: the proot's faked `6.17.0-PRoot-Distro`; PureShell processes are
  genuine Android app processes, syscall answers are the device's).
- `pwd`/`HOME` = `/data/user/0/com.digivas.deepsync.pureshell/files`
  (explains `~/captest.sh` failing: HOME is `files/`, not `files/root/`).
- TTY: `test -t 0/1` both yes; `stty size` → `33 115` (real PTY winsize).
- Language: pipes (`abc→ABC`), arithmetic (`41+1=42`), for-loop, functions,
  background job + `wait` (`BG_RC=0`), redirection round-trip,
  builtins `echo/cd/jobs/trap/umask` all present.
- Externals resolve on PATH: `/system/bin/{sort,find,grep,awk,sed}`;
  `df -h /data` → 224G, 78% (matches device).
- Scoped-storage boundary (expected, not a defect): `sh` on a shell-pushed
  file in `/sdcard/Download` → Permission denied (app can create/read its own
  files there, not others'); app-private paths work.

## Interactive round 2 (2026-12-13, VERIFIED unless noted)

- **Ctrl-C: PASS.** Foreground `sleep 30` interrupted via keycombination
  (CTRL_LEFT + KEYCODE_C=31): log shows `^C` + fresh prompt, the sleep is gone
  from `ps`, and typed-ahead input buffered during the sleep was flushed by
  the line discipline (correct tty semantics — echoes typed during the sleep
  did **not** execute). Probe error caught live: keycode 29 is Ctrl-A (`^A`
  in log), not Ctrl-C.
- **Ctrl-Z / interactive job control: INCONCLUSIVE-to-absent.** `^Z` byte
  delivered (visible in log) but no Stopped notification and no Stopped
  listing from the following `jobs`/`fg`. Scripted job control partially
  works: `jobs` lists `[1] + Running sleep 60`, a second `jobs` after `wait`
  is empty — but `kill %1` in script did **not** terminate the job (`wait`
  blocked the full 60 s, `WAIT_RC=0`). Mechanism unexplained; behaviour recorded.
- **`clear`: PASS.** Emits `ESC[2J ESC[H` (visible in `pty_raw.log`), following
  output renders at the cleared screen.
- **History / arrow keys: FAIL (limitation).** DPAD_UP correctly sends
  `ESC[A` (KeyEncoder is xterm-faithful), but the bundled ash has no line
  editing/history: the shell errors `[A: No such file or directory`. Up-arrow
  at a prompt breaks the line instead of recalling history. Fix would need a
  histedit-enabled shell build or a system-mode shell with editing.
- **Focus caveat (testing + possible UX issue):** injected `input text` only
  landed reliably when the view gained focus via fresh `onCreate`
  (`requestFocus()` in `startSession`). When the existing activity was merely
  brought to front, window focus was PureShell's yet injected keys did not
  reach the shell, and a synthetic tap at screen centre did not restore it in
  our tests. Mechanism INCONCLUSIVE (view focus vs window focus vs IME state);
  the app's own soft keyboard on a real tap is the owner's normal path.
- Tooling caveat (not a terminal defect): `android_ctl.sh text` re-parses
  through the device shell, so `&`/`;`/`%s` in typed text get mangled —
  script files in app-private storage are the reliable test vehicle.

## Fix applied 2026-12-13 — system mode (mksh) resolves history + job control

Owner directive "fix" after round 2. Applied via the app's own supported path:
`shell_mode=system` in `deepsync_prefs.xml` (the same pref the Settings toggle
writes; edited in-device while the app was stopped, existing entries preserved),
then a fresh launch. The live session is now `/system/bin/sh` (mksh, directExec)
instead of the bundled BusyBox. VERIFIED in `pty_raw.log` (mksh PS1 prompt style):

- **History: FIXED.** `echo HIST1`, DPAD_UP recalled the line (redraw visible),
  ENTER re-executed it (`HIST1` twice).
- **Ctrl-Z: FIXED.** `^Z` → `[1] + Stopped sleep 30`.
- **`jobs`/`fg`: FIXED.** `[1] + Stopped` listed; `fg` resumed the sleep;
  Ctrl-C then terminated it with mksh's `130|` exit-status prompt.
- Ctrl-C behaviour from round 2 carries over (same line discipline).

Not changed (deliberate): the source default remains `bundled`
(`MainActivity`/`SettingsActivity` default) — bundled mode carries the lab's
custom shell builtins, so making system the shipping default is an owner
product call, not made here. Revert on device: Settings toggle off, or gated
force-stop + remove the `shell_mode` entry. Bundled-mode limitations above
(no histedit, weak scripted `kill %1`) remain true of bundled mode itself.

## Privilege attempt 2026-12-13 — rish/Shizuku bridge: blocked from app domain

Goal: escape `untrusted_app` (uid u0_a654) to shell uid 2000 inside PureShell.

- **Shizuku+ server is alive:** `shizuku_plus_server` running as shell
  (ppid 1); stock `moe.shizuku.privileged.api` package installed.
  **rish works from shell/run-as contexts:** `/data/local/tmp/rish -c id` →
  prints `Waiting for Shizuku authorization...` then `uid=2000(shell)`.
  With `RISH_APPLICATION_ID=com.digivas.deepsync.pureshell` set explicitly it
  reaches the server and waits on owner authorization (25 s timeout, rc=124)
  — that prompt is an owner tap on the phone, still pending.
- **Installed into the app:** `files/rishdir/{rish, rish_shizuku.dex (400)}`
  + `files/priv.sh` wrapper (`RISH_APPLICATION_ID` set explicitly, script run
  via `sh` because app-private dirs are noexec for `untrusted_app`).
- **From inside PureShell it fails silently:** `sh ~/priv.sh -c id` (and a
  direct `app_process … ShizukuShellLoader` preset) return to prompt with
  **no output, no loader process, no Waiting line** — traced with `sh -x`:
  wrapper exports and execs, then nothing. No AVC denials in the logcat
  window. Mechanism INCONCLUSIVE (binder attach refused for the
  `untrusted_app_34` child domain is the leading hypothesis; Termux/run-as
  domains reach the same server fine). The app's own `runShizuku()` button
  execs `/root/shizuku_up.sh` — a proot path that cannot exist in app context;
  dead as written.
- **Proper remaining route:** in-app Shizuku API (provider + permission flow +
  `Shizuku.newProcess`) — app-process binder with owner-granted package
  authorization. Blocker: the app deliberately has **zero dependencies**
  (AAPT2 daemon cannot run in this proot; `app/build.gradle.kts:49-57`), and
  no rikka artifacts are in the local Gradle cache. Needs a deliberate
  dependency decision + network fetch + rebuild. Not attempted unilaterally.
- Net: PureShell remains app-uid today; shell-uid is one Shizuku-API
  integration (owner-approved build change) away, with the authorization tap
  still owed by the owner either way.

### RESOLVED 2026-12-14 — own-code Shizuku client works from the app process

Owner directive "try but use own code". No rish, no API dependency: a minimal
binder client written from the protocol decompiled out of the installed
Shizuku+ APK (`zj.d` client, server `onTransact`, `he.b` RemoteProcess):

- `PrivClient.kt` (new, pure `android.os.Binder/Parcel`): broadcast
  `rikka.shizuku.intent.action.REQUEST_BINDER` (flags 32, extras bundle with
  delivery binder + callingPackage/callingUid) → delivery callback code 1
  (strongBinder + package string) → attach transact **17**
  (`attach-api-version=13`, `attach-package-name`) → callback code 2 bundle
  (`permission-granted`, uid, version, secontext) → if needed permission
  transact **14** (result via callback code 3) → `newProcess` transact **7**
  (`cmd[]/env[]/cwd`) → RemoteProcess fds (codes 1/2/3), `waitFor` (4).
- **Priv** button (MainActivity key row) runs `sh -c id` through it.
- **VERIFIED on device twice:** `priv_test.log` shows delivery →
  `attach reply granted=true uid=2000 version=13 secontext=u:r:shell:s0` →
  `remote process created` → `result exit=0 out=uid=2000(shell) …` (status
  line screenshot corroborates). Package was **already granted** server-side,
  so the code-14 dialog path is written but **unexercised** — first denial/
  fresh-install case will be its test.
- **Published:** commit `53c0c00` ("feat: own-code Shizuku client
  (PrivClient) with Priv test button", +230 lines) pushed to public
  `digivasserver-ai/pureshell` `main`, verified via `ls-remote`.
- Limits/next: one-shot command runner only — not yet an interactive priv
  shell session (RemoteProcess streams are pipes: no tty, no winsize, no job
  control; a priv session mode would be pipe-based and labelled as such).
  Improvements sourced from the decompiled client, not web search this night
  (websearch HTTP 402; library base transport error — both INCONCLUSIVE).
