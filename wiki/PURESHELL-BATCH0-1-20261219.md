# PureShell batch 0+1: trustworthy measurement + signal traps (2026-12-19, VERIFIED)

Repo: `/root/pureshell`. Commits: **`ae359fa`** (batch 0, harness) and **`d9b0209`** (batch 1,
traps + rebuild), stacked on the `fef9669` milestone — intact, never rewritten.

## Batch 0 — the harness was lying (commit ae359fa)

Of 7 conformance "failures", **5 were expectation artifacts** (phantom leading newline on
empty-output cases; hard-coded `RC=0`), **1 a design limit** (exit-code marker cannot run
after the shell exits), and **1 a genuine shell defect**. Corrected harness: **24/25**;
baseline 18/25 preserved (`conformance/BASELINE-20261219.txt` + git history). The genuine
defect, dash-controlled: an unterminated quote at EOF is silently completed and the command
EXECUTES with rc=0 (dash: rc=2, stderr syntax error, nothing runs). Encoded as the POSIX
convention; stays red by design until shell.c quote handling is fixed. **Lesson: when most
failures share an expectation-format signature, run the control before believing any red —
the measurement was the defect.**

## Batch 1 — traps beyond EXIT (commit d9b0209)

Deferred model: the handler only sets a flag; actions run at statement boundaries inside
`execute_line()`, at the top of `shell_loop()`, and before the exit trap. Supported: HUP INT
QUIT TERM USR1 USR2 PIPE ALRM + EXIT/0 (unchanged path). `trap '' SIG` ignores (children
inherit, per POSIX); `trap - SIG` restores the shell's startup disposition — SIGINT back to
IGNORED (differs from dash's SIG_DFL; ours preserves the Ctrl-C design); bare `trap` lists.
KILL/STOP (kernel) and ILL ABRT BUS FPE SEGV TRAP (error signals) fail loudly, status 2.
`$?`: action sees the triggering status; afterwards RESTORED to pre-trap value (bash
convention — dash exposes the trap's status; documented deviation; restoration also keeps
`&&`/`||` sequencing on the original status — proven by the CHAIN-OK discriminator test).
Child isolation verified: child self-kill rc=130 even under `trap '' INT` (the rc3 latch fix
holds); handlers don't leak through exec. Waits: `wait_status`/`capture_command` already
retried EINTR; `sh_wait` hardened. Results: conformance **29/30** (sole red = the quote
defect), differential **26/26 MATCH** vs dash (2 new trap cases), 8-gate verification battery
(registration, execution, reset-to-IGN, EXIT compat, child isolation, $? preservation,
deferred execution foreground + command-substitution, regression).

## The fingerprint method (reusable)

Rebuild the OLD source with candidate flag sets → compare FULL 64-char sha + `cmp` against
the committed binary. Result: wrapper clang 21.1.8 + NDK r29 sysroot + `--target=android23`
+ `-O2 -ffile-prefix-map=<root>=. -fmacro-prefix-map=<root>=. -Wl,--build-id=none` reproduces
the Dec-18 arm64 binary **byte-identically** (`8857e7a0…ab91744` both sides). This upgrades
"traceable" to "reproduction of the PREVIOUS binary PROVEN" — while claiming NO reproducibility
for the new build (owner-mandated distinction: reproducing the old ≠ validating the new).

## Pre-existing defect found and fixed

`tools/verify_reproducible.sh` check 1 was **RED since Dec 18**: hard-coded Dec-14 sizes
(53688/57172/53132/56792) vs the committed Dec-18 binaries (59176/61780/57748/62376). The
Dec-18 rebuild updated `verify_measurements` + docs but missed this gate. The gate's own
comment states the rule: *rebuilding a prebuilt means updating the pins in the same commit* —
batch 1 now complies for every pin (sizes, shas, entry point, source measurements, 6 docs).

## Own bugs caught by verification, not assumption (the pattern)

(1) the empty-output joiner broke `echo-empty` (23/25 first run) — fixed before commit;
(2) `EXPECTED_ENTRY="0x2f48"` sed pattern quoted a value the file has unquoted — gate 1 held
the commit until fixed; (3) G6/G7 first-run "failures" were my test-quoting (`$$` expanding
in the child, single-quote args), not the shell — the corrected discriminators (trap-'false'
status test, double-quoted parent pid) proved the mechanism. Every red and every green got
one independent check before being believed.

## State and remaining gaps

Binaries (old → new): arm64 59,176→**61,536** (+2,360, entry 0x3150, sha `2bd1cb79…28196`) ·
armv7 61,780→**64,796** (+3,016, `8b4ef56a…547a9`) · x86 57,748→**60,028** (+2,280,
`7a3dd216…67fa`) · x86_64 62,376→**64,896** (+2,520, `c5408d8f…4338`); bare `bin/sh` =
arm64 copy (cmp-verified). Full hashes in `provenance/PROVENANCE-SHELL.md`.
Gaps: quote defect (red by design) · job control (NOT started, per constraint) · heredoc
quote approximation · ~~debug APK still contains pre-batch-1 binaries~~ (local debug APK
rebuilt 2026-12-19 for gate consistency, 1,355,041 B; the HOSTED release APK remains
pre-batch-1 — release rebuild is a separate owner-gated step).

## Postscript (2026-12-19, later same day): review-response closure + an anomaly correction

**Landing-page review (external, 6/10) — closed across three commits:** `f42b9a3` (README
evidence visibility + SECURITY.md command-permissions / service-lifecycle sections),
`fa5b20d` (APK inventory table → batch-1 sizes — fixes CI's "APK native inventory mismatch",
red since `d9b0209`; the local gate stayed green through it because the STALE local APK was
being compared against the stale table — false green; lesson: **table and artifact must move
together**), `414b0ea` (the Jekyll landing `docs/index.md` — the surface the reviewer
actually saw, since pages.yml builds docs/: dynamic badges replace the static v1.2.0-rc4
pins and the hard-coded build-passing shield; Verification-status section; release-status
note; APK size 830 → 859 KB, measured 858,827 B). Verified: CI `completed/success` at
`414b0ea`; live page serves the new markers; local gates green against the fresh APK.
F-086 candidate verdicts: queue wiki §F-086 (one rework-required, one leave-local, one
do-not-contribute).

**Correction — the "unexplained anomaly" was my typo, not hostile bytes.** During the
landing edits, a literal-string count returned 0 against the README's implementation line,
and my report recorded it as an unexplained anomaly ("bytes that od showed as clean ASCII").
Owner-side forensics (session-DB diff) identified the cause; independently re-verified here:
my literal said `digivaserver-ai` (single s, 62 chars) where the org is `digivasserver-ai`
(double s, 63 chars) — first differing index **33** (`e` vs `s`); wrong-spelling count in
README@693bb95 = **0**, right = **2**. `count == 0` was CORRECT; the od displayed the double
s all along (eyeballed, misread); the line-based fallback succeeded only because it matched
`pureshell:1.3.0-rc1` and never touched the org literal. **Lesson adopted: compare
len(a) vs len(b) and the first differing index before calling bytes hostile. The od was the
proof.**
**CLOSED post-report (2026-12-19):** on-device execution — the committed arm64 batch-1 binary ran
a 10-case trap suite on r12s/Android 17: **10/10 PASS** (including the production latch test,
child self-kill rc=130), probe files cleaned up, recorded as a follow-up provenance bullet (batch-1
record itself untouched); and **push to remote done** — `main` at the provenance commit, verified
via `ls-remote`. devscope authorised the state-class device action before the push/test.