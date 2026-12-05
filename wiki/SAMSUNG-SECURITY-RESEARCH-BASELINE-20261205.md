# Samsung Mobile security research baseline — SE data, lockscreen and remembered leads

**Date:** 2026-12-05  
**Device:** Samsung SM-S721B / `r12s` / Galaxy S24 FE  
**Status:** **BASELINE SUPERSEDED IN PART by `SAMSUNG-PNW-POWER-SAVE-POC-20261205.md`: a zero-permission SystemUI power-saving PoC now works. There is still no SE-data-exfiltration PoC and nothing has been submitted.**  
**Method:** existing memory-repo evidence plus bounded read-only live ADB probes and a local decompile of the current SecureElement system APK. No APDU was sent, no secure-element channel was opened, no credential was accessed, and no device setting was changed.

## 1. Program shift — VERIFIED against Samsung's official pages

Samsung's current Mobile Security Rewards Program is the correct target for this hardware; the previously discussed Google target was not eligible on a Samsung handset.

Official requirements that govern this work:

- The Galaxy **S24 FE is listed under current models for monthly security updates** on Samsung's official scope page. The device class is therefore active/eligible, subject to Samsung's final assessment.
- Reports must affect an eligible device on its **latest available Android version and firmware**.
- **Critical** includes **“Unauthorized Access to Data secured by the SE”** and arbitrary code execution in the TEE or SE.
- **High** includes **Bypass of Lockscreen**, bypass of defence in depth or exploitation of mitigation technology in the Bootloader/TEE/SE, and targeted downgrade of SE security implementation.
- A **working PoC demonstrating concrete security impact is mandatory**. Static-code-only reports and crash-only reports are ineligible. Artificially calling internal APIs without proving reachability through a real attack path is also ineligible.
- Generic third-party/AOSP issues affecting other Android devices and covered by another bounty are excluded. A Samsung-specific defect or Samsung-specific reachable impact is needed for this program.
- Excessive preconditions, physical connections with hacking tools, excessive user interaction, working-as-intended behaviour, public/duplicate issues and scenarios mitigated by enforcing a secure lock are excluded or downgraded. Persistent Developer Mode dependence is a downgrade factor.
- Submission requires the ticketing system for reward eligibility, exact build information, practical impact, detailed reproduction, working PoC, disclosure plans and `submission_template_v10.yaml` zipped with the artifacts. Reproduction scripts must contain only necessary, non-destructive, in-scope actions.
- Use only test accounts/data we own; mask unavoidable evidence. Keep a candidate confidential while coordinating with Samsung.

Official sources read 2026-12-05:

- https://security.samsungmobile.com/rewardsProgram.smsb
- https://security.samsungmobile.com/securityReporting.smsb
- https://security.samsungmobile.com/securityReportingProcess.smsb
- https://security.samsungmobile.com/securityReportingRiskClassification.smsb
- https://security.samsungmobile.com/workScope.smsb
- https://security.samsungmobile.com/securityUpdate.smsb
- https://security.samsungmobile.com/securityPostDetail.smsb/296

The official template is saved as `/root/artifacts/secure-element-research/submission_template_v10.yaml`, SHA-256 `7ba9b58713a2fc196df48cc8a328c34d2f67492fd934526baba562d254e739c2`.

## 2. Current firmware gate

**VERIFIED live, 2026-12-05 02:46Z:**

| field | current value |
|---|---|
| model / device | SM-S721B / `r12s` |
| Android / SDK | 17 / 37 |
| build fingerprint | `samsung/r12sxxx/r12s:17/CP2A.260605.016/S721BXXSGEZK1:user/release-keys` |
| build display / PDA | `CP2A.260605.016.S721BXXSGEZK1` / `S721BXXSGEZK1` |
| CSC | `XFA` |
| Android and vendor security patch | **2026-11-05** |
| kernel | `6.1.162-android14-11`, aarch64, built 2026-11-09 |
| build type / debuggable | `user` / `ro.debuggable=0` |

Samsung's bulletin currently displays **SMR-NOV-2026**, updated through 2026-12-04, which matches the device's patch month. This is strong evidence of a current SMR but **does not independently prove the latest PDA for XFA**. Samsung's FOTA URL for `XFA/SM-S721B` returned HTTP 403, so the exact “latest available firmware” comparison remains **INCONCLUSIVE**. Do not claim the firmware gate is closed until an authoritative model/CSC version check succeeds.

Older memory documents naming build `S721BXXSGEZK1` and patch 2026-10-05 are stale snapshots, not the current build.

## 3. SE attack surface and defences — current live evidence

### 3.1 Hardware and service inventory

**VERIFIED:**

- NFC features: `nfc`, `nfc.any`, `nfc.ese`, `nfc.hce`, `nfc.hcef`, `nfc.uicc` and Samsung NFC authentication features.
- `android.hardware.secure_element.ISecureElement/eSE1` is registered; `android.se.omapi.ISecureElementService` is present.
- OMAPI terminals: **eSE1, SIM1 and SIM2**. All were connected at the snapshot; no open channels were listed.
- The HAL process is named `android.hardware.secure_element-service.thales`. That name is evidence of the service implementation name only; it does **not** establish the exact SE chip, OS, firmware or certification.
- NFC firmware properties expose `nfc.fw.ver=S07.04.41.11` and RF/SW register versions. These are metadata, not secret SE data.
- `ro.strongbox.manufacturer=Samsung`, `ro.strongbox.model=s5e9945`; `android.hardware.strongbox_keystore=300` and `android.hardware.hardware_keystore=300` are declared.
- KeyMint StrongBox and SharedSecret endpoints, Gatekeeper, Keystore2 and a Samsung `ISehFkeymaster` endpoint are present.

**Do not conflate separate boundaries:** eSE1, UICC/SIM, StrongBox KeyMint, the TEE/KnoxVault and ordinary Android Keystore are different surfaces. Whether eSE1 and StrongBox share silicon or firmware is **UNVERIFIED**. There is no evidence of Titan M2 on this Samsung device.

### 3.2 Defence matrix

| layer | measured defence | assessment | important limit |
|---|---|---|---|
| Boot and system integrity | verified boot green; `flash.locked=1`; vbmeta locked; warranty bit 0; dm-verity enforcing; production user build | **Strong outer boundary** against persistent system/boot tampering | Does not prove SE applet, HAL or runtime protocol safety. Anti-rollback and SE-firmware secure boot were not measured. |
| Unix / process isolation | `/dev/sec-nfc` is `nfc:nfc` mode `0660`; NFC runs as `nfc`, OMAPI as `secure_element`, HAL/KeyMint largely as `system`, Keystore as `keystore`; ADB is uid 2000 | **Strong against naive shell/app access** | Exact HAL SELinux policy and native memory safety were not audited. |
| SELinux | **Enforcing**; caller is `u:r:shell:s0` | **Strong baseline MAC** | A policy bypass was not tested. |
| OMAPI caller/AID rules | eSE1 uses ARA; five certificate/AID rules are cached; SIM1/SIM2 default to DENIED | **Strong allow-list design** | No dynamic unknown-caller test has been performed. |
| OMAPI production fail-safe | current APK has `mFullAccess=false` when non-debuggable; no matching rule creates DENIED for access/APDU/NFC events | **Strong fail-closed code path, statically verified on current APK** | Static review alone is not a vulnerability PoC or proof that every runtime path is safe. |
| Per-command checks | APDU validation, caller-PID binding, per-transmit access check; MANAGE CHANNEL denied; SELECT by DF name restricted unless privileged | **Strong command-level mediation** | The five allowed rules have no APDU filter, so applet-level authentication becomes decisive after an allowed channel. |
| Privileged escape path | `SECURE_ELEMENT_PRIVILEGED_OPERATION` is `signature|privileged`; reset also enforces it | **Strong privilege gate** | Any confused-deputy path to a privileged package would need separate proof. |
| StrongBox / KeyMint | StrongBox feature 300 and separate endpoints advertised | **Present, not strength-certified here** | No key creation, attestation, non-exportability or KeyMint fuzz test was performed. StrongBox presence is not proof that eSE applets are safe. |
| Debug/logging | NFC snoop log `FILTERED`; persistent NFC debug false; vendor debug false | **Reduced information exposure at snapshot** | Log contents were not audited for APDU or identifier leakage. |
| Kernel memory boundary | `/proc/kcore`, `/dev/mem`, `/dev/kmem` absent; kallsyms denied; KASLR, CFI, BTI, PAC, hardened usercopy, stack protector, VMAP stack, init-on-alloc | **Strong against generic kernel-memory reads** | MTE is compiled in; runtime activation is not established by the config flag. |
| Address-space boundary | 39-bit VA, 4 KB pages, `CONFIG_ARM64_SW_TTBR0_PAN=y` | **Strong hardware/userspace separation** | Does not block a vulnerable privileged HAL from making an authorized SE request. |

### 3.3 The OMAPI `ALLOWED` dump is not an allow-all finding

The live dump shows `mInitialChannelAccess=ALLOWED`, which could be misread as “every app can use eSE1.” The current Samsung SecureElement APK disproves that interpretation:

- `AccessControlEnforcer.java:221-234` falls back to initial full access **only if `mFullAccess` is true**.
- `AccessControlEnforcer.java:275-291` returns DENIED when no certificate/AID rule matches.
- `AccessControlEnforcer.java:456-480` sets `mFullAccess=false` on a non-debuggable production build.
- `Terminal.java:1041-1045,1108-1110` gives privileged access only when PackageManager confirms `SECURE_ELEMENT_PRIVILEGED_OPERATION`.
- `Channel.java:120-137,215-223` binds the caller PID and mediates commands before transmission.

The live `ro.debuggable=0` selects the fail-closed branch. The five cached allowed rules are certificate/AID-specific; an empty `mPackageName` in the dump is not evidence of a wildcard caller.

Current APK evidence:

- pulled read-only from `/system/app/SecureElement/SecureElement.apk` on build `S721BXXSGEZK1`;
- saved outside git at `/root/artifacts/secure-element-research/SM-S721B_S721BXXSGEZK1_SecureElement.apk`;
- SHA-256 `7a4a88f785b4a454cb3da30dd7d13ef7cb7c54d583b3f4ebdda96a98be7f02be`;
- decompile completed successfully with jadx; intermediate output under `/tmp/opencode/se-defence-20261205/` is disposable.

### 3.4 RF exposure — meaningful surface, not a vulnerability

At the snapshot:

- NFC is ON; host routing is true; reader mode is false; observe mode is false; always-on state is off.
- Secure NFC is false. This does **not** by itself prove a lockscreen bypass.
- Six registered off-host services route to **eSE1**. Their registration flags say `Requires Device Unlock: false` and `Requires Device ScreenOn: false`.
- One embedded NDEF NFCEE service and one service with `Current off-host SE:null` also have those flags false.
- Categories include digital keys, wallet/transit/corporate ID and Android digital car key.

Therefore an RF-reachable registration surface can exist without Android-level unlock/screen-on routing requirements. **That is not unauthorized data access:** the selected applet can still require a secure channel, issuer provisioning, user authentication or correct APDU state. RF proximity and required equipment also affect Samsung's attack-vector/reward assessment.

### 3.5 Current overall verdict

- The outer Android, production OMAPI and process-isolation defences are **real and strong against generic shell/unprivileged-app attacks**.
- The SE's internal strength is **UNMEASURED**. Exact SE chip/OS, applet inventory, GlobalPlatform secure-channel enforcement, anti-rollback, certification, fault-injection and side-channel resistance are unknown.
- No evidence currently shows unauthorized reading of payment keys, authentication secrets, identity data or any other SE-protected datum.
- The useful research boundary is **post-authorization applet/APDU behaviour and Samsung-specific HAL/deputy paths**, not the already-refuted “initial ALLOWED means allow all” theory.

## 4. Memory-repo review of the owner's remembered leads

| remembered lead | what the memory repo actually contains | verdict now |
|---|---|---|
| **Battery charging notification had user privileges** | The original `NOTIFICATION-ACCESS-AND-CHARGING-20261202.md` documented the SystemUI charging channel. Follow-up found `LowBatteryWarningInteractionRepository` exported with null permission and proved `PNW.turnOnPsm` changes `low_power` from 0 to 1 from a zero-permission app with keyguard showing. | **WORKING PoC — see `SAMSUNG-PNW-POWER-SAVE-POC-20261205.md`.** This is a SystemUI power-warning access-control issue, not root, data exfiltration, or a lockscreen bypass. |
| **Auto Blocker / Rampart code detected** | Extensive verified RE: 23 packed previous-UI fields, 45 distinct persisted keys, writer `arrayListZ.set(bVar.d,str)`, pristine-smali checks, live key exists==1 enforcement rule. Live main switch and feature switches were 0/absent: configured but not enforced. | **Good Samsung-specific research surface, but no bypass shown.** A stored bit, writable shell setting or disabled feature is not itself a vulnerability. |
| **“Tiling” bug that gives notification** | No notification tiling vulnerability is recorded. The only “tiling” hit is V3/Merkle digest tiling, unrelated to Android notifications. | **UNIDENTIFIED.** Need the exact tile/app/package, action and resulting access before this can be assessed. |
| **“Tailing a certain loop” gives access** | The recorded `pybridge`/`endpoint_sync`/`autoconnect` loop restores the phone's ADB endpoint; it provides the already-authorized uid-2000 shell path. No privilege gain or lockscreen bypass was recorded. | **No security-impact evidence.** A reconnect loop is not an exploit. Exact log/loop and newly gained object/permission are required. |
| **Python listeners can really unlock the phone** | The repo records five enabled notification listeners on 2026-12-02 and their read access. It contains no Python listener unlock PoC, no keyguard-dismissal proof and no demonstration of bypassing an enabled PIN/pattern/password/biometric. | **UNPROVEN.** ADB-authorized input or reading a notification is not a lockscreen bypass. Locate the actual script/session/reproduction before considering this High-severity candidate. |

Relevant memory sources:

- `wiki/NOTIFICATION-ACCESS-AND-CHARGING-20261202.md`
- `wiki/DECIPHERING-PACKED-SETTINGS.md`
- `wiki/RAMPART-JADX-WRITER-20261202.md`
- `wiki/AUTO-BLOCKER-POLL-RESULT-20261130.md`
- `wiki/SESSION-CALM-COMET-20261202.md` (notification and pybridge sections)
- `wiki/NFC-DEVICE-CAPABILITY-20261129.md`
- `wiki/BINARY-LAYER-IN-SILICON-MAP-20261202.md`
- `wiki/AARCH64-ANDROID-KERNEL-MAP.md`
- `wiki/AARCH64-ADDRESS-SPLIT-VERIFIED-20261202.md`

## 5. Known patched SE/TEE classes — duplicate/known-issue gate

Samsung's official 2026 bulletin already records, among others:

- `SVE-2026-0255` — improper access control in **SamsungSEAgentService**, sensitive-information access, patched before SMR Jul-2026 Release 1.
- `SVE-2026-3314` — KnoxVault trustlet heap overflow, patched before SMR Sep-2026 Release 1.
- `SVE-2026-0828` — Keymaster trustlet out-of-bounds write, patched before SMR Sep-2026 Release 1.
- `SVE-2026-1141` — fabricKeymaster trustlet TOCTOU, patched before SMR Jul-2026 Release 1.
- `SVE-2026-4711` and `SVE-2026-5527` — `libsecuibc.so` stack overflow and dump-data authorization issue, patched before SMR Nov-2026 Release 1.

Treat these as known/patched classes on the current November build, not as ready-made submissions. A regression or distinct root cause needs fresh evidence and a duplicate check.

## 6. Strict next-step gates

1. **Choose one candidate per report.** Do not combine SE, Rampart, notifications and lockscreen claims into one submission.
2. **Preserve or locate the exact artifact first:** script, APK/class, notification/tile name, loop/log path, AID/service or previous session and the exact unauthorized result.
3. **Use a real attacker path:** preferably an unprivileged app or RF-only interaction. No root, bootloader unlock, persistent Developer Mode, pre-authorized ADB capability or artificial `dlopen` invocation unless the report proves that same path is reachable in the real model.
4. **Prove the security impact, not just reachability:**
   - SE target = actual unauthorized SE-secured data, not ATR, firmware versions, public AIDs, routing tables, certificates, errors or a channel that merely opens.
   - Lockscreen target = crossing an actually enabled secure lock without the designated factor, not input through an already-authorized ADB session and not an unsecured phone.
   - Rampart target = a real enforced protection bypass with user impact, not changing a previous-UI bit or observing that Auto Blocker is off.
   - Notification target = unauthorized sensitive action/data, not a public SystemUI notification or a pregrant that is working as intended.
5. **Use lab-owned synthetic credentials/data only.** Do not inspect real payment, identity, car-key or customer credentials and do not make a payment.
6. **Reproduce on the current build**, then close the exact XFA latest-firmware check before submission.
7. **Complete the template and minimal PoC ZIP** only after the above gates pass; submit through Samsung's ticketing system and keep the candidate confidential.

**Immediate research state:** the power-warning receiver is a working PoC candidate (`SAMSUNG-PNW-POWER-SAVE-POC-20261205.md`). SE defence mapping remains useful but has no exfiltration PoC; the other recalled claims still require exact artifacts. Nothing has been submitted.
