# PureShell SDK unification (2026-12-15, VERIFIED build/gate/publish-local)

Executed the review's defect plan (P0×3 + P1×2) in `/root/pureshell`, commits
`7d05095` (unify) + `80d3e57`/`002e463`/`4030031`/`3ecc891` (ARM CI iterations)
+ `65e0248` (doc-currency + rc1 APK), all pushed to `main`. **CI fully green:
run 49613544106** (Verify Measurements ✓, Verify Bundled Shell arm64 ✓,
pages-deploy ✓). Two earlier ARM-leg failures diagnosed and fixed en route:
arm image preinstalls no Android SDK (install step added, then rescoped away);
AGP aapt2 linux artifact is x86_64-only; committed Android ELF needs
`/system/bin/linker64` (ENOENT on Ubuntu) — so the ARM leg compiles `shell.c`
with host `cc` and runs conformance+differential on the glibc build (18/18 +
24/24 locally verified first); the Android ELF itself stays lab/device-verified.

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
  `debug.keystore` remains tracked for the disclosed demo APK only. Hosted
  APK rebuilt as `docs/apks/pureshell-v1.3.0-rc1.apk` (858,827 B, signed
  CN=PureShell Debug, verified) and README now points at it (859 KB); gate
  derives EXPECTED_VERSION from the SDK publication version and asserts
  SECURITY.md `1.3.x (current)` + README APK filenames match.
- **On-device runtime of the unified build not re-verified this session**
  (build+gate+sample+CI proven; no install performed).
- `app/src/main/c` remains the native source home while prebuilts live in
  the SDK — moving C sources into the SDK is a follow-up, not done here.
