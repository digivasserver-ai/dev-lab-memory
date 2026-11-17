# Contributed work — third-party projects

Ledger of work contributed back to projects outside the lab, and recognition
given. Each row carries the lab evidence tag; owner-reported external actions
are RECORDED (I cannot verify or perform them from the proot — they need the
owner's own account/session).

## aShellYou — `DP-Hridayan/aShellYou` (GPL-3.0)

| item | detail | status |
|---|---|---|
| **5-star rating given to the project** | Owner reports a 5-star rating was given for aShellYou. I cannot post or verify an external rating from here (needs the owner's account on the hosting platform — a user gate). Recorded as stated by the owner. | RECORDED (owner, 2026-11-17) |
| **Build proven on aarch64 proot (contributed artifact)** | `:app:assembleGithubDebug` built successfully on this phone's proot. APK `/root/aShellYou/app/build/outputs/apk/github/debug/app-github-debug.apk`, 140,654,574 bytes, SHA-256 `8dd305bf1319c6f81f7878e8fcd91477a42d10e837aa437ffd8c694483ad42a9`. Package `in.hridayan.ashell.debug`, v8.0.0-beta01 (vc63), label "aShell You", compileSdk/targetSdk 37, V2 signed `CN=Android Debug`. | VERIFIED 2026-11-17 |
| **Five environment patches (reusable contribution)** | Full runbook `wiki/ASHELLYOU-PROOT-BUILD.md`: foojay daemon-toolchain file, gradlew exec bit, scrcpy submodule, aarch64 aidl shim (AGP 9.5.1 has no aidl override), heap reduction. These are a concrete, transferable contribution for anyone building this app on ARM/proot. | VERIFIED 2026-11-17 |

### Evidence
- `BUILD SUCCESSFUL in 12m 36s`, rc=0; log `/tmp/ashell_build.log`.
- `unzip -t` clean; `apksigner verify --print-certs` → V2 signer `CN=Android Debug`.
- APK binary is deliberately **not committed** to the memory repo (evidence gate
  blocks APKs/binary magic bytes, and it is 135 MB); it is referenced by path and
  SHA-256 above. Build spec is in `PLAYBOOK.md` §"aShellYou TEST BUILD in-proot".

### Not done (user gates / out of scope)
- No PR, issue, or rating was posted to the upstream GitHub project — that needs
  the owner's GitHub session. The rating above is recorded from the owner's
  report only.
- Nothing installed on the phone (ADB authorization still revoked as of this
  session).
