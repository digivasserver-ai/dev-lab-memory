# PureShell map position (2026-12-13)

Purpose: define what would make the PureShell shell notable, and what it is not.

## 1. Narrow claim

The defensible claim is deliberately small:

> The smallest permissively-licensed shell that runs on Android's real kernel inside the app sandbox, embeddable in a proprietary APK.

This is checkable: ~192 lines of C, Apache-2.0 header and `LICENSE`, custom ELF in the app sandbox, no proot/ptrace/chroot/machine emulation, GPL BusyBox assets removed.

It is **not** "a better BusyBox", "POSIX-complete", or "production shell".

## 2. What the shell actually is (VERIFIED)

- `app/src/main/c/shell.c` is ~192 lines.
- Implements a fork/execvp/waitpid loop with `cd`, `pwd`, and `exit`.
- No real grammar, job control, expansion, `.profile`, `-l` semantics, or full POSIX shell behaviour.
- Built binary is an aarch64 ELF via Android clang/LLD, around 10 KB.
- Runtime proof: PTY commands returned output (`echo ALIVE_OK`, `id -u`, `pwd`, `FINAL_TEST`).
- App is `com.digivas.deepsync.pureshell`, versionCode 10, versionName `1.2.0-deepsync`.
- GPL BusyBox binary/libraries removed from current assets and app data.
- Apache License 2.0 present in `/root/pureshell/LICENSE`.

## 3. Why smallness is an asset

The shell cannot win on features against dash (~30k lines), mksh (~30k), Bash (~500k), or BusyBox ash (~40k). It should not try.

Where being small wins:

- legal review: a proprietary APK can embed Apache-2.0 code where GPL BusyBox is unacceptable;
- security review: ~192 lines is auditable in an afternoon;
- reverse-engineering/provenance: the dependency surface is tiny and checkable;
- Android-native operation: app sandbox, real kernel, real PTY, no emulated machine.

The shell is a component, not the product. The product-shaped claim is PureShell as an embeddable Android shell layer; the shell is the evidence that makes the claim checkable.

## 4. Highest-value next work

Ordered by payoff:

1. **Conformance scoreboard.** Run a real POSIX shell test suite (`posixtestsuite`, `shellspec`, `bats`, `modernish` where applicable) and publish pass rate + failure list. This converts "I wrote a shell" into "I measured a shell".
2. **The writeup.** “I wrote a POSIX-ish shell in 192 lines: what fork/exec/waitpid buys you and what I left out.” This is the distribution artifact for HN / LWN / r/androiddev.
3. **One embedder.** A letter of intent from an MDM/kiosk/embedded-Android vendor that cannot ship GPL BusyBox in a proprietary APK is the funding-relevant proof. This is not solo-replaceable.
4. **Security posture.** Sanitizer-clean build, fuzz the line parser, security contact, CVE process. This backs the "auditable in an afternoon" argument.
5. **More features.** Build for correctness/usability, not differentiation. Job control, `.profile`, `-l`, expansion and more builtins are table stakes, not the story.

## 5. Claim hygiene

Safe now:

- "small Apache-2.0 Android-embeddable shell"
- "192-line fork/exec/waitpid loop"
- "runs in the app sandbox on the real Android kernel"
- "custom ELF, no bundled GPL userland in current runtime"

Not safe now:

- "POSIX-compliant"
- "better BusyBox"
- "production-ready shell"
- "secure because small" — only "auditable in an afternoon" is supported until sanitizer/fuzz evidence exists.

## 6. Open interaction items

The four remaining interaction checks are not blockers to publication, but must stay marked UNVERIFIED until tested:

- Ctrl-C behaviour
- Ctrl-D / EOF
- PTY resize
- UTF-8 wide characters

These are closeable by raw byte injection and state readback.

## 7. Evidence commands

```
wc -l /root/pureshell/app/src/main/c/shell.c
grep -n "Apache License" /root/pureshell/LICENSE
adb shell run-as com.digivas.deepsync.pureshell ls -l files/root/bin/sh
adb shell run-as com.digivas.deepsync.pureshell cat files/pty_raw.log
git -C /root/dev-lab-memory show --stat HEAD
```
