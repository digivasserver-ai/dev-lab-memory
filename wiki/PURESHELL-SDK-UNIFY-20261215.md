# PureShell SDK unification (2026-12-15, VERIFIED build/gate/publish-local)

Executed the review's defect plan (P0×3 + P1×2) in `/root/pureshell`, commit
`7d05095`, pushed to `main` (CI runs 49600304392 Verify incl. arm leg +
49600304438 Pages queued at write time).

## What landed

- **Single source of truth (Option A, narrowed):** `:app` now depends on
  `:pureshell-sdk`; the five duplicated copies (Bootstrap/ShellSession/
  TerminalEmulator/KeyEncoder/PtyNative) and `app/src/main/prebuilt/` are
  deleted. `TerminalEmulator`/`KeyEncoder`/`ShellSession` promoted internal→
  public SDK API (deliberate widening, recorded in `pureshell-sdk/api.txt`);
  `Bootstrap`/`PtyNative` stay internal with no public-signature leaks
  (verified by grep; ShellSession public surface exposes only
  TerminalEmulator + primitives). `PrivSession`/`PrivClient` remain demo-only
  in `:app`. App's SHA-256 Bootstrap fingerprint and ShellSession
  InterruptedException fix ported into the SDK copies — the stale-binary bug
  (SDK `Bootstrap.kt:28` extract-once stamp) is closed in the canonical copy.
- **`.so` canonicalized:** SDK arm64 `libptyjni.so` was stale (11,832 B,
  Dec 13) vs app's (12,208 B, Dec 14, matches gate inventory); app's copy is
  now the SDK's (sha256 `8dbf3a44…`). Other ABIs were identical. Build tools
  (`build_pty.sh`, `build_abi_variants.sh`) repointed to SDK prebuilt dir.
  Native C sources stay in `app/src/main/c` (source home ≠ artifact home).
- **Gate (`verify_measurements.sh`) extended:** stale `46,776`/`0x1fd8`
  banned in current docs; key docs must state current binary size 53,688 B;
  **SHA-256 pins** for all 4 `libptyjni.so` + arm64 `sh`
  (`42d7d09c…ac1`); bootstrap-fingerprint check reads the SDK copy;
  public-surface freeze allowlists the three promoted types. Prior stale
  prose fixed in README + 7 docs.
- **Default mode:** `ShellMode` default SYSTEM→BUNDLED in
  run/runStreaming/runScript; KDoc corrected (bundled supports compound/
  functions/heredoc/case; no job control/trap≠EXIT/read). HTTP API removed
  from SDK pitch in README/why-pureshell/competitive (demo-app surface only).
- **Version:** publication `1.2.0-rc4` → **`1.3.0-rc1`** (additive API
  widening); app versionName `1.3.0-rc1`; sample consumes published rc1.
- **Publishing wired:** named `sonatype` repo (s01 staging) so
  `publishReleasePublicationToSonatypeRepository` exists; conditional GPG
  signing via `-Psigning.keyId/password/secretKeyRingFile` project properties
  (plugin auto-reads them — explicit assignments don't compile, fixed);
  javadoc jar added (placeholder until Dokka). CI publish job passes absolute
  `$RUNNER_TEMP/secring.gpg`.
- **CI arm leg:** `verify-arm` on `ubuntu-24.04-arm` builds APK + gate +
  conformance vs bundled shell + differential 24/24 natively.

## Evidence (commands run 2026-12-15)

- `bash tools/build_apk.sh` → BUILD OK attempt 1, gate `MEASUREMENTS
  VERIFIED` incl. all 5 hash pins; APK 9 native artifacts.
- `gradle :pureshell-sdk:publishReleasePublicationToMavenLocal` → BUILD
  SUCCESSFUL; AAR+POM+sources+javadoc in mavenLocal (`1.3.0-rc1`).
- `gradle :sample:assembleDebug` on published coordinate → SUCCESSFUL.
- Sonatype publish `--dry-run` → task graph resolves (SKIPPED = dry-run).
- `conformance/run.py <bundled sh>` 18/18; `differential.py` 24/24.

## Honest residuals

- **Not on Maven Central yet:** no OSSRH/GPG secrets in lab; upload needs
  owner-provided CI secrets (`OSSRH_*`, `SIGNING_*`) on a `v*` tag.
- **APK production signing key is owner material** — not generated/faked.
  `debug.keystore` remains tracked for the disclosed demo APK only; hosted
  `docs/apks/pureshell-v1.2.0-rc4.apk` still lags the rc1 bump (rebuild for
  front-door currency).
- **On-device runtime of the unified build not re-verified this session**
  (build+gate+sample proven; no install performed). CI arm leg result
  pending at write time.
- `app/src/main/c` remains the native source home while prebuilts live in
  the SDK — moving C sources into the SDK is a follow-up, not done here.
