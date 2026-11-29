# PureShell prototype session — 2026-11-29 (IN PROGRESS, not a working shell)

Owner asked: "start there ... don't stop till I say stop", then "come back when you
have a working prototype". This doc records what was actually done; **the prototype
is NOT working yet** — no interactive prompt has been verified. Do not claim success.

## Defects found and fixed (all VERIFIED by build/install/screen probes)

1. **JNI buffer type mismatch (root cause of "no output")** — `ptyjni.c`
   `nativeRead` declared `jintArray` while Kotlin passes `ByteArray` and the body
   called `GetByteArrayElements`. Fixed to `jbyteArray` (the header already had it).
   Proof: after rebuild, `[parent master alive]` (a parent-side write to the PTY
   master) **rendered on PureShell's screen** → read → `TerminalEmulator.feed` →
   `TerminalView.onDraw` path is functional.
2. **Android 17 linker64 has no `--library-path`** — `linker64` usage is
   `linker64 [--list] PROGRAM [ARGS...]`; the old argv was rejected with
   `error: expected absolute path: "--library-path"`. Fixed: spawn `linker64 <prog>
   <args>` and rely on `LD_LIBRARY_PATH` already set by `Bootstrap.childEnv`.
3. **Build toolchain** — Termux clang needed `-B/data/data/com.termux/files/usr/lib`
   for `crtbegin_so.o`/builtins; `clang` from PATH is now pinned to the Termux
   binary; `android/log.h` diagnostics were removed (no liblog on the link path).
   The owner's downloaded NDK sysroot is headers-only (no clang/liblog binaries).
4. **Kotlin crash on startup** — tombstone_04: `Toast.makeText(...).show()` in
   `MainActivity.onExit` triggered Samsung `Toast.isSpeg()` → binder `Bad file
   descriptor` → `JNI DETECTED ERROR ... NewStringUTF called with pending exception`
   → SIGABRT. Fixed: removed Toast; status text only.
5. **Child signal mask** — child inherited a blocked signal set including 36;
   added `sigprocmask(SIG_UNBLOCK, {36})` + `signal(36, SIG_IGN)` before exec.
6. **Diagnostic pollution removed** — a `dlopen("liblog.so")` after fork printed
   `libbinder ProcessState can not be used after ...` into the PTY; removed.

## Where it stands (VERIFIED)
- APK builds cleanly (`bash tools/build_apk.sh`, rc=0) and installs (`adb install -r`, Success).
- App launches: `pidof dev.lab.pureshell` returns two PIDs (app + child) in some runs.
- Terminal renderer works (parent marker rendered).
- **No interactive prompt has been seen.** A deterministic input test
  (`input text 'echo PURESHELL_OK > /sdcard/Download/pureshell_marker.txt'` +
  ENTER, with `dumpsys window` confirming PureShell focus) produced **NO_MARKER**
  and the app died. This is INCONCLUSIVE as to the exact remaining cause, not proof
  the shell cannot work.
- Several probes were invalid: screenshots landed on Termux/HORUS/browser because
  other apps took focus; `kill -STOP/-CONT` on the app killed it (my mistake — do
  not repeat). Use `mCurrentFocus` and marker files, not screenshots.
- Device itself is HEALTHY: identity `r12s`, boot reason `shutdown,userrequested`,
  uptime ~15 h. The "restarting" observed by the owner was the app process
  crash-loop, **not** a device reboot.

## ROOT CAUSE OF `spawnRc=-1` — HARD SELinux WALL (VERIFIED 2026-11-29)
The app writes `last_exit.txt` on `onExit`: **`code=-1 sig=0 spawnRc=-1`**. In
`ptyjni.c` `-1` is the `forkpty()` failure path. Device-side proof:
- `run-as dev.lab.pureshell sh -c 'exec 9<>/dev/ptmx'` → `open_rc=0` (ptmx opens),
  but `ls /dev/pts/0` → **`Permission denied`**.
- `cat /proc/mounts | grep devpts` → `devpts /dev/pts devpts rw,seclabel,relatime,mode=600,ptmxmode=000`.
- App context = `u:r:untrusted_app:s0:c194,...`; bionic `forkpty()` must
  `grantpt`/`unlockpt` a `/dev/pts/N` node, which this domain cannot access.
`forkpty()` therefore always fails. This is **not** a fixable code bug: no root
(known wall), no devscope action changes a kernel mount mode or sepolicy. Do not
re-litigate: the "no proot, no ptrace, forkpty in an own-uid app" design cannot
produce a PTY on this handset.

## Wall re-verification (owner asked "re-verify first", 2026-11-29)
- Live app process context is `u:r:untrusted_app_34:s0:c194,c257,c512,c768`
  (NOT `runas_app` — the earlier `run-as` evidence was from a different domain;
  the conclusion is unchanged because the live domain fails identically).
- `last_exit.txt` under the live domain: `code=-1 sig=0 spawnRc=-1`.
- **Control probe that kills the Shizuku/rish idea:** `adb shell` (uid 2000,
  `u:r:shell:s0`) ALSO gets `Permission denied` on `/dev/pts/0`. So a shell-uid
  helper (Shizuku server, rish, Dhizuku) cannot allocate a pts slave either —
  this is a **device-wide devpts restriction** (`mode=600, ptmxmode=000`), not an
  app-domain policy. Shizuku server was also not running / no binder service at
  probe time, but even starting it would not change the devpts wall.
- Conclusion: no in-phone privilege tier available here can create a PTY via
  `/dev/ptmx`+`/dev/pts`; a genuine interactive terminal needs either a kernel
  change (root/boot) or a backend that does not use Linux PTYs at all.

## Termux-backend pivot: REFUTED (VERIFIED 2026-11-29, read source)
Read `/root/termux-ai/terminal-emulator/src/main/jni/termux.c` lines 36-81:
Termux's `create_subprocess()` does the **same** thing as PureShell —
`open("/dev/ptmx")`, `grantpt()`, `unlockpt()`, `ptsname_r()`, then
`open(devname, O_RDWR)` in the forked child. It does NOT use a socketpair PTY
proxy. Since `/dev/pts/N` is `Permission denied` for `u:r:untrusted_app` here
(devpts `mode=600`), the Termux backend would fail identically. **Vendoring the
Termux terminal-emulator module cannot give this app a shell on this device.**
The renderer is still reusable, but the backend wall stands.

## Remaining work (next session)
1. PureShell on this handset = **terminal UI only** unless a backend avoids
   devpts entirely. A `pipe()`-based shell has no job control / no TTY and is
   not a real terminal; record as limited, not as a fix.
2. A genuine shell needs either (a) Termux's own app domain (privileged app
   sepolicy that permits devpts) or (b) an own-UID helper with an appropriate
   domain / AccessibilityService — both are **new design, owner gate**, not a
   patch to this app.
3. Do not repeat screenshots/marker tests without a viable backend first.
4. Debug instrumentation added during the hunt (`last_exit.txt` write in
   MainActivity, `spawnRc`, status rc=, signal unblock) is diagnostic only;
   keep or remove deliberately, but do not call it a working shell.

## Files touched
- `/root/pureshell/app/src/main/c/ptyjni.c` (backups `.bak-*`)
- `/root/pureshell/tools/build_pty.sh`
- `/root/pureshell/app/src/main/java/dev/lab/pureshell/{MainActivity.kt,ShellSession.kt,PtyNative.kt}`
- APK: `/root/pureshell/app/build/outputs/apk/debug/app-debug.apk`
