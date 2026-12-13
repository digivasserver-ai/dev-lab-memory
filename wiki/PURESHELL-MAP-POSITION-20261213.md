# PureShell map position (2026-12-13)

Purpose: define what would make the PureShell shell notable, and what it is not.

## 1. Narrow claim

The defensible claim is deliberately small:

> The smallest permissively-licensed shell that runs on Android's real kernel inside the app sandbox, embeddable in a proprietary APK.

This is checkable: ~192 lines of C, Apache-2.0 header and `LICENSE`, custom ELF in the app sandbox, no proot/ptrace/chroot/machine emulation, GPL BusyBox assets removed.

It is **not** "a better BusyBox", "POSIX-complete", or "production shell".

## 2. What the shell actually is (VERIFIED, updated 2026-12-13 19:30Z)

> **Superseded numbers:** this section originally described the pre-rewrite shell
> (~192 lines, 5/18 conformance). The parser rewrite (`47f56f0`), kernel tooling
> builtins (`a14e0fe`) and gate (`49ba700`) moved it to the state below.

- `app/src/main/c/shell.c` is 1,173 lines / 38,178 bytes.
- Implements quoting, `$VAR`/`$?` expansion, `$((…))` arithmetic, `$(…)`/backtick
  substitution, assignments, `;`/`&&`/`||` sequencing, pipelines, redirection,
  and `uname`/`ps`/`kill`/`sysctl` builtins on top of fork/execvp/waitpid.
- No job control, no globbing — not a full POSIX shell, and not claimed as one.
- Built binary is a 32,136-byte aarch64 ELF via Android clang/LLD, entry `0x1d20`.
- Harness score: **18/18** (`conformance/run.py`); host `/bin/sh` baseline also 18/18.
- On-device 2026-12-13: pipeline, arithmetic, command substitution and quoted
  variable expansion verified through the real PTY input path.
- App is `com.digivas.deepsync.pureshell`, versionCode 10, versionName `1.2.0-deepsync`.
- No GPL userland is bundled in the current build.
- Apache License 2.0 present in `/root/pureshell/LICENSE`.

## 3. Why smallness is an asset

The shell cannot win on features against dash (~30k lines), mksh (~30k), Bash (~500k), or BusyBox ash (~40k). It should not try.

Where being small wins:

- legal review: a proprietary APK can embed Apache-2.0 code where GPL BusyBox is unacceptable;
- security review: the shell component is ~192 lines and auditable in an afternoon; the PTY/JNI plumbing and ANSI/VT parser are separate audit surfaces of comparable size.
- reverse-engineering/provenance: the artifact facts are checkable (192 lines, no third-party headers, built locally), while the author declaration that no shell source was consulted remains pending in `/root/pureshell/provenance/PROVENANCE-SHELL.md`;
- Android-native operation: app sandbox, real kernel, real PTY, no emulated machine.

The shell is a component, not the product. The product-shaped claim is PureShell as an embeddable Android shell layer; the shell is the evidence that makes the claim checkable.

## 4. Highest-value next work

Ordered by payoff:

1. **Conformance scoreboard.** Run a real POSIX shell test suite (`posixtestsuite`, `modernish`, and `shellspec` for script-level behaviour where applicable) and publish pass rate + failure list. `bats` is not itself a POSIX-shell conformance suite. This converts "I wrote a shell" into "I measured a shell".
2. **The writeup.** “I wrote a POSIX-ish shell in 192 lines: what fork/exec/waitpid buys you and what I left out.” This is the distribution artifact for HN / LWN / r/androiddev.
3. **One embedder.** A letter of intent from an MDM/kiosk/embedded-Android vendor that cannot ship GPL BusyBox in a proprietary APK is the funding-relevant proof. This is not solo-replaceable.
4. **Security posture.** Sanitizer-clean build, fuzz the line parser, security contact, CVE process. This backs the "auditable in an afternoon" argument.
5. **More features.** Build for correctness/usability, not differentiation. Job control, `.profile`, `-l`, expansion and more builtins are table stakes, not the story.

## 5. Claim hygiene

Safe now:

- "small Apache-2.0 Android-embeddable shell"
- "192-line fork/exec/waitpid loop"
- "runs in the app sandbox on the real Android kernel"
- "custom ELF, no bundled GPL userland in current runtime" — with the explicit condition that no GPL libraries are bundled in the current build (verified by `unzip -l`) and none are mapped in system mode (verified by `/proc/PID/maps`). Bundled mode loads whatever is bundled; re-check whenever the userland changes.

Not safe now:

- "POSIX-compliant"
- "better BusyBox"
- "production-ready shell"
- "secure because small" — only "auditable in an afternoon" is supported until sanitizer/fuzz evidence exists.

## 6. Open interaction items

Status as of 2026-12-13 evening (on-device unless noted):

- Ctrl-C — **tested**: foreground `sleep 30` child died, shell survived (soft-keyboard
  Ctrl latch + on-screen Ctrl-C added; bug was ignored SIGINT inherited across exec).
- Ctrl-D — **tested**: mid-line executes the buffered line; at an empty prompt exits.
- PTY resize — **tested**: size callback fired on rotation (43×43 → 18×65).
- UTF-8 wide characters — decoder + wcwidth implemented and host-tested; **not yet
  device-verified visually**. This is the one interaction item still open.

## 7. Evidence commands

Each command below maps to the claim it backs.

```sh
# Pins / source size — §2, §3 (192-line claim, project pin)
git -C /root/pureshell rev-parse HEAD
git -C /root/pureshell status --short                     # expect empty
wc -l /root/pureshell/app/src/main/c/shell.c              # expect 192

# Licensing — packaging — §5 (no GPL libraries bundled)
cd /root/pureshell
unzip -l app/build/outputs/apk/debug/app-debug.apk | grep -Ei 'busybox|pcre|selinux'   # expect empty
unzip -l app/build/outputs/apk/debug/app-debug.apk | grep 'lib/'                       # expect only libptyjni.so
head -3 LICENSE                                                                        # Apache License, Version 2.0
grep -c "Version 2.0" LICENSE                                                          # expect 2

# Licensing — runtime, system mode — §5 (zero GPL libraries mapped; PTY fds)
PID=$(pgrep -f 'files/root/bin/sh' | head -1)
ls -l /proc/$PID/fd/{0,1,2}                                # all -> same /dev/pts/N
cat /proc/$PID/maps | grep -Ei 'busybox|pcre|selinux'      # expect empty

# Binary identity — §2, §5 (custom AArch64 ELF, not BusyBox)
cd /data/data/com.digivas.deepsync.pureshell/files
readelf -h root/bin/sh                                     # AArch64, ELF
grep -ci busybox root/bin/sh                               # expect 0

# Interactive correctness — §2 (multi-command session, clean exit, no zombies)
cat last_exit.txt                                          # code=0 sig=0 after intentional exit
ps -A -o STAT | grep -c ' Z '                              # expect 0
```

Notes:
- Evidence pins must come from `/root/pureshell`, not `/root/dev-lab-memory`; the latter is the notes repo.
- `pty_raw.log` is a debug tee and is intentionally not load-bearing here.
- API auth matrix (401/401/200) belongs to the DeepSync API report, not this shell-position note.
