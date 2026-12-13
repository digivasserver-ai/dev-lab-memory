# PureShell one-pager + embedder email (2026-12-13)

> **UPDATE 2026-12-13 19:30Z — this page predates the parser rewrite. Do not send as-is.**
> The shell is now 1,173 lines (not 192) and scores 18/18 on the 18-case harness (not 5/18);
> Ctrl-C, Ctrl-D and resize are device-tested, and the only open interaction item is UTF-8
> wide-character visual verification. Use `PURESHELL-EMBEDDER-EMAIL-20261213.md` (corrected)
> and the current repo README for anything outbound. The body below is kept as the
> earlier-state record.

Corrected from the owner's draft. The only wording change: the bundled-shell row now says
what the evidence proves (not stock BusyBox) instead of a provenance claim (is our code).

## One-pager (corrected)

PureShell - a permissively-licensed, PTY-backed POSIX shell and sandboxed execution layer for Android.

Every claim tagged [verified] / [tested] / [untested] / [claim]. Artifacts at the end.

### The gap
Android has one dominant terminal environment, Termux, and it is GPLv3-only. Any product that
embeds it - MDM agent, kiosk, POS, field service - inherits a copyleft obligation over its own
source: a routine veto at vendor legal review.

The verified, narrower form: Termux, the dominant Android terminal, is GPLv3-only; we have found
no Apache-2.0/MIT alternative with an embeddable API [claim: our search, not a survey].

### What PureShell is
A small sandbox-bounded shell layer with two execution modes and a control API:
- PTY plumbing (C/JNI): `/dev/ptmx`, fork/exec a shell on the slave, byte shuttle.
- Terminal layer (Kotlin): ANSI/VT parser, cell grid, IME and key encoding.
- Two modes: system -> `/system/bin/sh` (mksh); bundled -> a 192-line shell in this project.
- Control API: loopback HTTP, mandatory bearer token, auth before dispatch, fixed 5-script set.

It is not an emulator, container, VM or proot environment [verified: native aarch64, real kernel,
no ptrace/proot/chroot]. It runs as `untrusted_app_34`, unprivileged, no package manager.

### What is proven
| claim | evidence | tag |
|---|---|---|
| Packaged APK contains no GPL libraries | `unzip -l`: only `lib/arm64-v8a/libptyjni.so` | verified |
| System mode maps zero GPL libraries | `/proc/PID/maps` capture | verified |
| System mode is interactive | fds 0/1/2 on same pts, live prompt | verified |
| Bundled shell is not stock BusyBox | 192 lines C, `grep -ci busybox` = 0, Apache-2.0 LICENSE | verified |
| Interactive correctness (bundled) | multi-command session; `code=0 sig=0`; zero zombies | tested |
| API auth | 401 / 401 / 200 / lowercase-bearer 200; auth before handlers | tested |
| Reproducible state | memory git `03857b278` (tag `v1.2.0-rc1`); project git `d544ffe` (tag `v1.2.0-rc2` in `/root/pureshell`; `v1.2.0-rc1` = `0bbca94`); tests at `06beb12` (pre-rewrite `4b426a9`); history rewritten 2026-12-13 to remove `.kotlin/` blobs; tarball sha256 `713ec4e8…` | verified |

Condition stated plainly: bundled mode is GPL-free because nothing GPL is bundled today. The
mode loads whatever is bundled, so any userland change must re-run the `unzip -l` and maps checks.
A maintained invariant, not a one-time result.

### What is not proven
- Ctrl-C, Ctrl-D, resize, UTF-8 wide chars - [untested]; all closeable by raw byte injection.
- Provenance declaration for the bundled shell - [signed 2026-12-13, AI-assisted under
  direction, scoped to `shell.c`]. Full text in `provenance/PROVENANCE-SHELL.md`.
- `/shizuku` endpoint - [verified broken]: runs `/root/shizuku_up.sh`, absent on-device, rc=127.
- Absence of competitors - [claim].

### What we need
From an embedder: one written sentence - "we cannot ship Termux because of GPLv3; we would
evaluate an Apache-2.0 alternative with an authenticated control surface." No commitment.
That statement is the evidence of dependence, the criterion currently unmet.

### Honest summary
Strong on licensing, packaging, security posture, reproducibility - every claim checkable at a
pinned commit. Weak on one thing: nobody depends on it yet. More code does not fix that.

---

## Cold email (2 paragraphs)

Subject: Apache-2.0 Android shell layer with an authenticated control API (no GPL)

Hi <name>,

If your product embeds a terminal on Android, Termux is the usual choice - and it is GPLv3,
which puts a copyleft obligation on your own code. We built PureShell: a small Apache-2.0 shell
layer for Android (PTY-backed, bound to the ordinary app sandbox, no root, no proot) with a
loopback HTTP control API behind a mandatory bearer token. The shipped APK contains no GPL
libraries (verified by `unzip -l`), and the system-shell mode maps none at runtime.

We are looking for one written sentence from an embedder, nothing more: "we cannot ship Termux
because of GPLv3; we would evaluate an Apache-2.0 alternative with an authenticated control
surface." Everything is checkable at memory git `03857b278` (tag `v1.2.0-rc1`) and project git `d544ffe` (tag `v1.2.0-rc2`) - including our open items (the bundled
shell's provenance declaration is signed (AI-assisted, scoped to `shell.c`), and four interaction cases are untested; both are
documented, not hidden). Could your team state that sentence?

## Pin verification note (evidence appendix)

`git rev-parse <tag>` returns the annotated **tag object**, not the commit - it printed
the pre-rewrite tag object for pureshell where the commit was `f73480e` (now `e499b5c` after the 2026-12-13 history rewrite). Use `git rev-parse <tag>^{commit}`.
The memory pin `03857b278` is an ancestor of the memory HEAD by design: the repo auto-commits
on a timer and the pin is a fixed snapshot, not a moving HEAD.
