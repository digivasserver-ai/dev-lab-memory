# PureShell batch 2 — the unterminated-quote fix (2026-12-19, VERIFIED)

Owner: "hi cwn you pick up the pureshell project". Pickup state: repo clean and pushed
(HEAD `08b87a3`, this morning's batch-0/1 + PE-loader + landing-fix commits), all gates
green, r12s reachable (wireless transport), installed app v1.4.0-float. Two owner messages
arrived garbled ("a$ev:fvwc" and a "google product ticker / backtick" fragment); neither was
assigned meaning — the backtick fragment got the grounded answer that backtick command
substitution is Thompson-shell syntax (1971), not a Google/reverse-engineered concept, and
the rest was left for a resend.

## What batch 2 is

The one red in the conformance harness since batch 0 — `echo 'unterminated` EXECUTED with
rc 0 (quote silently completed at EOF) where dash/bash fail loudly with rc 2 and execute
nothing. Roadmap Phase 3 ("fix unintended behavioural differences"). Commit `25a4901` on
`digivasserver-ai/pureshell` main.

## The fix (shell.c, +34 lines net)

- `tokenize()` gained a `uq` out-param: the quote scans stop at NUL, so on an unterminated
  quote the word/outer loops drain to EOF **naturally** — no control-flow surgery, the
  partial token set is returned and the quote char (' " or `) is reported.
- `execute_line()` and `run_statement()` turn `uq != 0` into the loud error:
  `pureshell: syntax error: unterminated <single|double|backtick> quote` on stderr,
  `g_last_status = 2`, statement NOT executed. `collect_statement()` ignores `uq` (that
  pass only answers the balance/heredoc question; the error fires downstream).
- Reference parity verified before coding: dash 0.5.13.6 → "Syntax error: Unterminated
  quoted string" rc 2; bash → "unexpected EOF while looking for matching" rc 2; neither
  executes. The fix matches both.
- Known edge, verified and documented (run.sh note 4b, batch-3 candidate): an unterminated
  quote nested inside `$(...)` — the paren matcher IS quote-aware, so the construct is
  never executed and `expand_word` emits the quote-stripped raw text with status 0
  (`echo $(echo 'oops)` → stdout `$(echo oops)`, RC=0; dash: rc 2, nothing). Top-level
  quotes do not diverge.

## Evidence (all VERIFIED 2026-12-19)

- Harness: **32/32** (30 → 32: syntax-error re-encoded to the fixed behavior +
  syntax-error-dq + syntax-error-bq). Differential vs dash **27/27** (parity case added).
  Both suites also run against the **committed arm64 binary itself** — it executes under
  proot via the Android linker (a useful discovery: the "Android PIE can't run on host"
  assumption is false here).
- **Fingerprint proof extended to all four ABIs** (batch 1 proved arm64 only): the
  pre-batch-2 source rebuilt with the recorded toolchain (wrapper clang 21.1.8 via the NDK
  r29 path, LLD 21.1.8, sysroot 29.0.14206865, android23, `-O2` + prefix-maps +
  `--build-id=none`) reproduces ALL FOUR committed batch-1 binaries byte-identically
  (2bd1cb79 / 8b4ef56a / 7a3dd216 / c5408d8f, cmp clean). That meets
  docs/REPRODUCIBILITY.md **Phase 2's rebuild criterion for the bundled shell** — same
  author, same machine; the independent third-party rebuild is still outstanding.
  libptyjni.so rebuilt by the same script and byte-identical (ptyjni.c untouched).
- Batch-2 binaries (source 2,541 lines / 91,187 B): arm64 `441cf907…` 61,920 B entry
  0x3198 · armv7 `4c5c0c3a…` 65,308 · x86 `c9d2692b…` 60,508 · x86_64 `a5596860…` 65,344.
- **On-device 11/11 PASS** on r12s (SM-S721B, Android 17): the committed arm64 binary,
  sha256 verified ON-DEVICE before running, 11-case suite under /system/bin/sh — three
  quote forms fail loudly + RC=2 + nothing executed; closed quotes/escapes unaffected;
  error status propagates and the shell continues; batch-1 INT-trap + KILL-rejection
  regressions intact; `-c` one-shot status propagation rc=2. Probes cleaned in the same
  shell invocation (residue verified absent). devscope state-class authorised first.
- Gates moved WITH the artifacts (fa5b20d lesson): verify_measurements EXPECTED_* + sha256
  + APK inventory, verify_reproducible per-ABI sizes, 7 docs, provenance record, and the
  debug APK rebuilt in the same commit (inventory 60508/61920/61920/65308/65344). Both
  gates rc=0 after the commit. Pushed `08b87a3..25a4901`, ls-remote verified; CI in
  progress at write time (prior commit: success).

## My errors this session, caught and corrected (the durable part)

1. `run.sh` with a RELATIVE binary path scored 0/32 — the harness `cd`s into a mktemp dir
   first. Absolute path: 32/32. A harness run from the wrong cwd is a dead probe, not a
   failing shell.
2. My cmp loop used directory name `arm64` (the real dir is `arm64-v8a`) and printed
   "DIFFERS" — the sha256 lines on the same output proved identity. Hash is the authority;
   a broken comparison path is not evidence of difference.
3. run.sh note 4b was first written with the WRONG mechanism ("paren matcher is not
   quote-aware") from inference before testing. The test refuted it: the matcher IS
   quote-aware; the observed behavior is literal emission + RC=0. Corrected before commit.
   Same rule as always: write the verified behavior or don't write it.
4. Assumed the committed Android PIE could not execute under proot; direct test refuted it
   (`echo hi` → `hi` via the Android linker). The differential suite's default PS path was
   right all along.

## Queue (from the docs, ungated unless noted)

1. PE loader "not yet" (E2E-NATIVE-ARM64-PE-ON-DEVICE-20261219.md): inside the Android app
   process (JNI/execmem SELinux boundary) and PE import tables.
2. Nested `$(...)` unterminated-quote edge (batch-3 candidate; run.sh note 4b).
3. Reproducibility Phase 2 residual: independent third-party rebuild (cannot be done on
   ourselves); non-shell components (APK as a whole not claimed).
4. Owner-gated: Windows shell-port toolchain experiment (mingw-w64, failure list = port
   plan); hosted release APK rebuild (still batch-1 binaries, 858,827 B); Maven GA version
   decision (1.3.0); first external embedder LOI.

Companion docs: PURESHELL-BATCH0-1-20261219.md, E2E-NATIVE-ARM64-PE-ON-DEVICE-20261219.md,
PURESHELL-SESSION-20261214.md (gates/workflow), PURESHELL-FLOATING-CALLUP-20261218.md.
Repo record: provenance/PROVENANCE-SHELL.md batch-2 section + commit `25a4901`.
