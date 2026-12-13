# PureShell provenance (2026-12-13)

Purpose: state exactly what is ours, what is borrowed, and what a "clean-room" claim
would require. Written because a licensing pitch is only as good as its paper, and the
current answer is **not clean-room**.

## 1. What is ours (written in this lab)

- the Android app layer, Kotlin: `MainActivity`, `TerminalView`, `TerminalEmulator`
  (ANSI/VT parser), `ShellSession` (pty owner + reader loop), `Bootstrap`, `KeyEncoder`,
  `PtyNative`, and the `deepsync` dashboard/service/API classes.
- the native pty bridge, C: `ptyjni.c` (openpty + fork + exec, fd I/O, window size).
- Measured size: ~2 716 lines of Kotlin + C (`wc -l`, 2026-12-13).

No code was copied from Termux into our sources; the *pattern* (exec `linker64` with an
app-private ELF as its argument) is documented Android behaviour, not borrowed code.

## 2. What is borrowed (third-party, shipped in the APK)

| component | source | licence |
|---|---|---|
| `busybox` + `libbusybox.so.1.38.0` | Termux install `/data/data/com.termux/files/usr` | GPL (BusyBox) |
| `libandroid-selinux.so` | Termux install | Termux's own; must be enumerated before distribution |
| `libpcre2-8.so` | Termux install | PCRE2 (BSD-style) |
| Android SDK/JDK toolchain | Google/Oracle | their terms |

**Consequence: the APK distributes GPL code in its assets.** A "system shell" mode can
avoid *loading* it at runtime, but it does not make the artifact GPL-free. Those are two
different claims and must never be merged.

## 3. What is NOT true today

- not clean-room: we did not reimplement the userland, we bundled BusyBox.
- no CLA, no contributor agreement, no SPDX headers, no provenance log, no legal opinion.
- no conformance scoreboard (POSIX shell tests, shellspec, bats, fuzz), no SBOM, no
  signed reproducible releases, no CVE process.

## 4. What can be claimed honestly, per mode

- bundled mode: "our terminal and pty layer, running BusyBox as the userland".
- system mode (implemented 2026-12-13): "no bundled GPL code in the execution path -
  Android's own mksh (MirOS) and toybox applets are exec'd directly, with no
  LD_LIBRARY_PATH into the bundled libraries". The artifact still contains them.

## 5. What a clean-room / permissive claim would require

1. a userland that is not BusyBox - either the platform's mksh+toybox (permissive but
   thin) or a hand-written applet set;
2. a clean-room declaration + provenance log (what was read, by whom, when);
3. contributor licensing (CLA or DCO) and SPDX headers per file;
4. a conformance scoreboard against BusyBox and toybox, published;
5. SBOM, signed reproducible builds, security contact, CVE process;
6. a legal review before any dual-licensing or support-contract claim.

Until (1)-(6) exist, the honest sentence is the one in §4, not the one in a pitch.

## 6. Evidence

- `wc -l` over `app/src/main/**/*.kt` and `ptyjni.c`
- `unzip -l app-debug.apk | grep lib/arm64` shows the bundled libraries
- `sha256sum` of each bundled asset vs its Termux source file
- **system-mode capture (VERIFIED 2026-12-13)** at
  `/root/artifacts/pureshell-provenance/system-mode-evidence.txt`: child cmdline
  `/system/bin/sh -l`, `Name: sh`, fds 0/1/2 all `/dev/pts/2`, the GPL-library grep
  **empty**, and the pty output showing mksh's prompt `:/ $`. An earlier "silent"
  reading of the same mode was a timing artifact, recorded here so it is not repeated.
