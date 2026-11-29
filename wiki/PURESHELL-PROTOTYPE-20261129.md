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

## Remaining work (next session)
1. Build with `EXIT code=$code sig=$sig spawnRc=$rc` status (source already edited,
   verify the APK timestamp is newer than MainActivity.kt before relying on it).
2. Launch once, then read the status via `uiautomator dump` (one call, ~8 s) or a
   marker file the app writes on `onExit`, to get the exact exit code/signal and
   spawn return without focus races.
3. If `spawnRc <= 0`: fix the native spawn return (forkpty failure vs stale state).
   If child exits with signal 36: the unblock fix did not take — inspect the
   inherited mask in the real child. If exit 127: loader/library resolution
   (`libbusybox.so.1.38.0`, `libandroid-selinux.so`, `libm.so` from `LD_LIBRARY_PATH`).
4. Only after a live prompt is verified should the Termux terminal-emulator module
   (`/root/termux-ai/terminal-emulator`) be vendored in as the "mirrored base point".

## Files touched
- `/root/pureshell/app/src/main/c/ptyjni.c` (backups `.bak-*`)
- `/root/pureshell/tools/build_pty.sh`
- `/root/pureshell/app/src/main/java/dev/lab/pureshell/{MainActivity.kt,ShellSession.kt,PtyNative.kt}`
- APK: `/root/pureshell/app/build/outputs/apk/debug/app-debug.apk`
