# PureShell batch 3 — the unterminated command-substitution fix (2026-12-19, VERIFIED)

Owner: "move it fwd." — continuing the queue in order, this is the batch-3 candidate
documented in `PURESHELL-BATCH2-20261219.md` / run.sh note 4b: an unterminated top-level
`$(...)` — whether the paren is genuinely unclosed or a quote inside the span swallowed it —
was emitted as literal text with RC=0 where dash fails loudly with rc 2 and executes nothing.
Commit `f2da18c` on `digivasserver-ai/pureshell` main (after the PE-line `d847968` earlier
the same day — see `E2E-NATIVE-ARM64-PE-ON-DEVICE-20261219.md` for that boundary story).

## The fix (shell.c)

- `find_matching_paren()` gained an `eof_q` out-param: when the scan ends at EOF **inside a
  quoted span**, that quote char is reported. The tokenizer's cmdsub branch then attributes
  the ROOT CAUSE as dash does: a swallowed quote → "unterminated single/double/backtick
  quote"; a bare unclosed paren (or the `$((` variant — dash words that one "Missing '))'",
  behaviour matches) → "unterminated command substitution".
- `syntax_unterminated_quote()` renamed `syntax_unterminated()`; the `(` sentinel produces
  the substitution message. `execute_line()`/`run_statement()` unchanged in shape.
- Reference parity verified BEFORE coding: dash 0.5.13.6 — "end of file unexpected
  (expecting \")\")" (unclosed paren), "Missing '))'" (arith), "Unterminated quoted string"
  (swallowed quote); all rc 2, nothing executed.

## Evidence (all VERIFIED 2026-12-19)

- Host conformance **34/34** (32 → 34: `cmdsub-nested-quote` + `cmdsub-unclosed-paren`);
  differential vs dash **29/29** (both new cases). Regressions exercised: proper cmdsub,
  nested cmdsub, arithmetic, backticks, continuation-after-error — all unaffected.
- Fingerprint spot-check: pre-batch-3 source (shell.c untouched by the PE line, at `d847968`)
  rebuilt with the recorded toolchain reproduces the committed batch-2 arm64 byte-identically
  (`441cf907…`, cmp clean) — toolchain identity re-confirmed for this batch; the full
  four-ABI proof stands from batch 2 (same toolchain, same flags).
- Batch-3 binaries (source 2,563 lines / 92,534 B): arm64 `5178c6e8…` 62,328 B entry 0x3200 ·
  armv7 `cf017ba5…` 65,516 · x86 `bd26e0d5…` 60,576 · x86_64 `eaea37c8…` 65,744. All four
  `libptyjni.so` rebuilt byte-identical (deterministic).
- **On-device 14/14 PASS** on r12s (SM-S721B, Android 17): sha256 verified ON-DEVICE before
  running; suite covers the batch-2 quote trio + status-continuation, the two new cmdsub
  errors, cmdsub-ok + nested-ok regressions, INT-trap + KILL-rejection regressions, `-c`
  status. App reinstalled (`pm install -r`) so the installed build carries the batch-3 shell
  + the PE probe surface; version unchanged (12/1.4.0-float). Probes cleaned, residue
  verified absent. Gates + docs + provenance + APK inventory moved together (as always).

## The verification error this batch caught in itself (the durable part)

An earlier draft of run.sh note 4c (and the provenance record) claimed the narrower
`$(`-inside-double-quotes variant was "already equivalent" via the batch-2 path. That claim
had been tested against the WRONG INPUT: `echo "$(echo 'oops)` (an *unterminated* dq word —
which batch 2 does cover, correctly) while quoting `echo "$(echo 'oops)"` (a *closed* dq word
wrapping the unterminated cmdsub — which does NOT go through that path). The on-device suite,
encoding the quoted input's exact string, caught it at 14/15: PS emits the raw text + RC=0;
dash errors rc 2 and executes nothing (both verified on the exact strings).

Corrections made before commit: note 4c rewritten with the two-variant split; provenance
record carries the error; compliance/REPRODUCIBILITY docs aligned. The divergent variant is
now the documented **batch-4 candidate** (fix needs the tokenizer to descend into the dq
word's cmdsub span, or an expand_word error channel) and is deliberately NOT a harness case
— a pinned divergence inside a PASS/FAIL suite reads as conformance.

Same-session operational note: the first corrected-suite re-run failed 0/14 because the
previous run's cleanup (`rm -rf` of the probe dir) had deleted the binary along with the
suite, and only the suite was re-pushed — the re-run must push both and clean atomically
after. A cleanup that outruns the re-run plan is a dead probe, same family as the
relative-path harness run in batch 2.

## Queue after this

1. **Batch-4 candidate**: the closed-dq-wrapping-unterminated-cmdsub variant (above).
2. **PE loader import tables** — the other half of the PE "not yet"; needs a DESIGN FORK
   first (stub-DLL direction vs the Wine-as-ELF direction in
   `PURESHELL-WINE-ELF-PATH-20261219.md`) — owner call, not a quick batch.
3. Reproducibility Phase-2 residual: independent third-party rebuild (cannot be done on
   ourselves). Owner-gated items unchanged: Windows port toolchain, hosted release APK
   rebuild, Maven GA, first external embedder LOI.

Companion docs: `PURESHELL-BATCH2-20261219.md`, `PURESHELL-BATCH0-1-20261219.md`,
`E2E-NATIVE-ARM64-PE-ON-DEVICE-20261219.md`. Repo record: provenance/PROVENANCE-SHELL.md
batch-3 section + commit `f2da18c`.
