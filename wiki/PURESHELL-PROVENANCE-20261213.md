# PureShell provenance (2026-12-13, corrected)

Purpose: state exactly what is ours, what is borrowed, and what a "clean-room" claim
would require. The current answer is **not clean-room**, and this document is written so
a hostile reviewer can check each claim.

Source pin: git `3db1eb676` at report time (`git -C /root/dev-lab-memory rev-parse --short HEAD`).
The clean-room state described below applies to the project source tree at
`/root/pureshell`; the memory commit pin identifies this report, not the app build.

## 1. What is ours (written in this lab)

- Android app layer, Kotlin: `MainActivity`, `TerminalView`, `TerminalEmulator`
  (ANSI/VT display parser), `ShellSession` (PTY owner + reader loop), `Bootstrap`,
  `KeyEncoder`, `PtyNative`, and the DeepSync dashboard/service/API classes.
- Native PTY bridge, C: `ptyjni.c` (openpty + fork + exec, fd I/O, window size).
- Custom minimal shell, C: `shell.c` — Apache-2.0 header present; fork/execvp/waitpid
  loop with `cd`, `pwd`, and `exit` builtins. Built binary is ~10 KB aarch64 ELF.
- `LICENSE` file: Apache License 2.0.

No source code was copied from Termux into our sources. The *pattern* (exec `linker64`
with an app-private ELF as its argument) is documented Android behaviour, not copied code.

## 2. What is borrowed (third-party)

Current runtime state after the GPL-removal work:

| component | status | licence implication |
|---|---|---|
| BusyBox binary + `libbusybox.so.1.38.0` | removed from app assets and app data | no longer shipped by the current APK |
| `libandroid-selinux.so`, `libpcre2-8.so` | removed from app assets | no longer shipped by the current APK |
| Android SDK/JDK/NDK toolchain | build-time only | Google/Oracle/Google terms |
| `/system/bin/sh` (mksh) | system mode only, exec'd directly | MirOS licence, platform-provided |
| Android toybox applets | system mode only, via `/system/bin` | platform-provided |

VERIFIED on-device after reinstall: `/data/data/com.digivas.deepsync.pureshell/files/root/bin/`
contains only `sh` (our ~10 KB ELF). The GPL libraries are absent. This is a stronger
claim than the earlier "system mode does not load GPL libraries": the current bundled
mode no longer ships them at all.

## 3. The 192-line argument

The current `shell.c` is ~192 lines. That size cannot contain BusyBox's ash source
(on the order of tens of thousands of lines). The only remaining derivative paths are:
a reimplementation written after consulting some shell's source (derivative in spirit,
not in bytes), a reimplementation of another small tutorial shell, or original work.
The first two are author-only facts; the pending author declaration below is what closes
them. This is an indicator, not proof — but the size gap is the reason the indicator is
worth recording.

## 4. What is NOT true today

- not clean-room until the author declaration is signed.
- no CLA/DCO, no legal opinion.
- no conformance scoreboard (POSIX shell tests, shellspec, bats, fuzz).
- no SBOM, signed reproducible releases, security contact, or CVE process.

## 5. What can be claimed honestly, per mode

- bundled mode: "our terminal and PTY layer, running our own small Apache-2.0 shell".
- system mode: "Android's own mksh + toybox, exec'd directly through the same PTY path."
- The PTY plumbing is shell-agnostic: one `TerminalEmulator`, two possible userlands.
- Zero GPL libraries are mapped in either current runtime path. Re-check if the userland
  changes; this statement is mode-scoped and version-scoped, not permanent.

## 6. Evidence

- `gradle --no-daemon assembleDebug` → `BUILD SUCCESSFUL`.
- `adb install -r -d app-debug.apk` → `Success`.
- Process tree after launch: app PID → `linker64 .../files/root/bin/sh -l`.
- PTY output captured by `pty_raw.log` (debug tee in `ShellSession.readLoop`):
  `echo ALIVE_OK → ALIVE_OK`, `id -u → 10628`, `pwd → /`, `echo FINAL_TEST → FINAL_TEST`.
- On-device file check: `files/root/bin/sh` is a 10,224-byte ELF64 aarch64 executable;
  no busybox binary or GPL `.so` files remain in `root/bin` or `root/lib`.

## 7. Pending (author-only)

- [ ] Author declaration: what sources, if any, were consulted while writing `shell.c`.
- [ ] DCO/CLA and SPDX headers across all Kotlin/C files.
- [ ] Conformance scoreboard and fuzz results.
- [ ] SBOM, signed reproducible builds, security contact, CVE process.

## 8. Note on /shizuku

`/shizuku` is intentionally retained as a documented legacy route; removing it is a
product decision, not a provenance correction. It is not part of the current shell
execution path.

## 9. Author declaration (signed 2026-12-13)

- Declarant: the maintainer operating as digivasserver-ai (Digivas Connect).
  A legal human name was not supplied in-session; amend this line in one edit when provided.
- Substance: directed creation; implementation produced with AI assistance under direction.
- No shell source consulted as reference during implementation; no code copied.
- Scope: `shell.c` only — not the PTY/JNI layer or Kotlin terminal.
- Full text: `/root/pureshell/provenance/PROVENANCE-SHELL.md` (commit `0bbca94`, tag `v1.2.0-rc1`; pre-rewrite `2716398`).
- Grant consequence noted: NLnet path treated as closed for this AI-assisted component;
  retarget to STF or frame grant around packaging/conformance/tooling.
