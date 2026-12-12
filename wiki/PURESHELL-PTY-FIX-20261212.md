# PureShell PTY fix - the binder abort and the silent exit 1

Built 2026-12-12. Project: `/root/pureshell` (installed as `com.digivas.deepsync.pureshell`,
versionName 1.0.2-deepsync, versionCode 3). Device: SM-S721B (r12s), Android 17 / SDK 37.

## Reported symptom
The app's terminal showed `shell: 46 x 43  ·  no proot, no ptrace` and the process then died with
`Abort message: 'libbinder ProcessState can not be used after fork'` (SIGABRT, SI_QUEUE),
VERIFIED in the crash buffer at 2026-12-12 22:29 for `com.digivas.deepsync.pureshell`.

## Root cause (two defects in one function)
`app/src/main/c/ptyjni.c :: Java_dev_lab_pureshell_PtyNative_nativeSpawn`

1. **JNI calls in the forked child.** `GetArrayLength`, `GetObjectArrayElement` and
   `GetStringUTFChars` were called *after* `forkpty()`, in the child. A forked child of a
   multithreaded ART process may make only async-signal-safe calls until `execve`.
2. **The `master < 0` check ran in the child.** bionic's `forkpty` closes the master in the
   child and sets `*master = -1`; the code checked `if (master < 0) return -1;` *before*
   branching on `pid == 0`. So the child returned to Kotlin instead of exec'ing - the forked
   ART copy kept running and aborted in libbinder. **This one check explains the abort.** The
   same bug made `spawnRc` read -1 (recorded as `code=-1 sig=0 spawnRc=-1` since 2026-12-02).

FIXED: all JNI work (strings, argv, envp) happens before `fork`; the child branch can only
`execve` or `_exit`; the master check moved to the parent (VERIFIED: 0 aborts on a cleared
crash buffer, child process alive afterwards).

## Second defect - the shell could not link
`libbusybox.so.1.38.0` NEEDED `libandroid-selinux.so`, which NEEDED `libpcre2-8.so`.
Neither exists on the device (they are Termux libraries). The linker error only went to the
pty, invisible over adb. VERIFIED by running the same busybox from the app uid:
`CANNOT LINK EXECUTABLE ... library "libandroid-selinux.so" not found`.
FIXED: both libs copied from `/data/data/com.termux/files/usr/lib` into `app/src/main/assets/lib/`
and extracted by `Bootstrap.prepare()`; the `.extracted` stamp check now also tests for them,
because on an upgrade the files dir already holds the stamp and the libs would never appear.

## Third defect - forkpty is all-or-nothing
After the JNI fix the child still exited 1 with no trace. bionic's `forkpty` calls
`login_tty()` in the child and `_exit(1)`s on failure with no errno visible to the caller.
REPLACED with explicit `openpty()` + `fork()`: the child closes the master, does `setsid()`
and `ioctl(TIOCSCTTY)` **best-effort** (a shell needs stdio ON a tty, not the ioctl), dup2s the
slave over 0/1/2, and execs. Failure codes are encoded in the return value when they cannot
be logged: `-(1000+errno)` fork failed, `-(2000+errno)` openpty failed, `-3`/`-4` pre-fork.

## Verified end state
- child pid alive, `PPID` = app pid, `TTY 136:2` (devpts), state `S<s+` (session leader, foreground)
- prompt rendered: `u0_a624@localhost:/$ `; the emulator answered DSR with `ESC[1;22R`
  (VERIFIED in `files/pty_dbg.log`)
- no binder abort; no `last_exit.txt` (the session has not exited)
- NOT verified: interactive typing. Termux's floating window owns input focus on this device,
  so injected text never reaches the app. That is a UI condition, not a shell defect.

## Debug channels added (keep or strip later)
- `PURESHELL_TRACE=<filesDir>/trace.log` env var: the native child appends step markers
  (async-signal-safe open/write).
- `files/pty_raw.log`: every byte the app reads from the pty (pre-existing) - this is how the
  shell's own output became readable over adb.
- `files/pty_dbg.log`: what the app SENT (terminal replies) and why the reader loop ended.

## Transferable lessons
- In a forked child: no JNI, no malloc, no getenv-by-default logic - and never return to the
  caller from the child branch. A `pid == 0` branch must end in exec or _exit.
- bionic's `forkpty` sets `*master = -1` in the child. Never test the master fd before the
  child branch.
- A failure message written to a pty is invisible to adb: mirror it to a file or logcat.
- A NEEDED library missing from the device only shows up at exec time, on stderr.
