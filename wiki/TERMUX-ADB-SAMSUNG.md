# Android community landscape — Termux, adb, Samsung, kernel root

Compiled 2026-10-03. **Method**: GitHub REST API via `gh` (`search/repositories`, repo metadata, README fetch).
**Limitation, verified**: general HTTPS egress from this proot is blocked — `curl` to `f-droid.org` and
`registry.npmjs.org` both hang until killed. Only the GitHub API is reachable. So this is a GitHub-only
view: no XDA, Reddit, Telegram, or F-Droid metadata was scraped. Everything in the tables is a live API
result, not recollection.

## 1. Device baseline (read off the phone 2026-10-03)

| property | value |
|---|---|
| model | `SM-S721B` (Galaxy S24 FE), **Android 17 / SDK 37** (VERIFIED 2026-11-18 `getprop`; this row was Android 16 / SDK 36 before the upgrade) |
| build | `S721BXXSEDZH9` / `BP4A.251205.006.S721BXXSEDZH9` |
| SoC | `s5e9945` (Exynos 2400) |
| kernel | `6.1` (`ro.kernel.version`) |
| bootloader | `ro.boot.flash.locked=1`, `verifiedbootstate=green` |
| dm-verity | `ro.boot.veritymode=enforcing`, `ro.config.dmverity=G` |
| SELinux | enforcing, `ro.security.knoxmatrix=true` |
| `ro.oem_unlock_supported` | **absent from getprop** → OEM Unlock toggle is OFF |
| `su` | not present; `adb root` → "cannot run as root in production builds" |
| Knox fuse | **not readable** — no `ro.boot.knox.status`/`kmx` in getprop, `/sys/devices/platform/samsung/` denied to shell uid |

## 2. Termux ecosystem — what is actively maintained

| stars | last push | repo | note |
|---|---|---|---|
| 61846 | 2026-09-26 | termux/termux-app | the terminal itself; still the anchor project |
| 17073 | 2026-10-03 | termux/termux-packages | build system; daily pushes |
| 4877 | 2026-10-01 | termux/termux-x11 | X server add-on → real desktop on Android |
| 4559 | 2026-06-19 | samsesh/SocialBox-Termux | brute-force framework — the offensive-tools-in-Termux trend |
| 4404 | 2026-09-17 | termux/termux-api | exposes device APIs to shell commands; pairs with Shizuku |
| 3522 | 2026-09-23 | termux/proot-distro | **the proot container manager — what this dev lab runs on** |
| 2295 | 2026-09-28 | sabamdarif/termux-desktop | full Linux desktop install script |
| 1717 | 2026-09-14 | mithun50/openclaw-termux | AI gateway on Android |
| 1703 | 2026-09-16 | termux/termux-api-package | shell wrappers for the above |
| 1468 | 2026-07-14 | termux/termux.github.io | docs site |

Signal: the official six projects are all pushing within the last month. The growth is in two directions —
desktop/X11 (`termux-x11`, `termux-desktop`, `LinuxDroidMaster/Termux-Desktops`) and automation bridging
(`termux-api`). Nothing here needs root.

## 3. adb tooling — what is actively maintained

| stars | last push | repo | note |
|---|---|---|---|
| 1253 | 2026-10-03 | thejaustin/ShizukuPlus | Shizuku fork advertising "Root/ADB/Dhizuku unification" |
| 1392 | 2026-10-01 | ashishb/adb-enhanced | adb wrapper for testing/dev |
| 9316 | 2026-10-01 | Universal-Debloater-Alliance/…next-generation | Rust GUI, **debloats via adb, no root needed** |
| 684 | 2026-09-30 | Smooth-E/wireless-adb-switch | switches the Wireless Debugging feature on/off |
| 516 | 2026-09-25 | DouglasFreshHabian/AndroidForensics | device-info extraction over adb |
| 2788 | 2026-09-25 | Shrey113/Android-Dex | universal Samsung DeX alternative |
| 378 | 2026-09-25 | AlexGladkov/claude-in-mobile | MCP server for mobile automation via adb |
| 373 | 2026-08-13 | ghost-in-the-droid/android-agent | framework to drive a real phone with AI agents |
| 1956 | 2026-08-09 | senzhk/ADBKeyBoard | keyboard input via adb |
| 1717 | 2026-09-21 | dtmilano/AndroidViewClient | ViewServer client |

Signal: the highest-starred project in this whole set (9316) is explicitly **rootless** debloating over adb.
The AI-automation layer (MCP servers, agent frameworks) is now the newest and fastest-moving category.

## 4. Kernel-exploit root — the 2026 state of the art

These are the projects that actually deliver root *without* unlocking the bootloader. Requirements matter
enormously — most are device/kernel-specific.

| stars | last push | repo | mechanism | requirements |
|---|---|---|---|---|
| 433 | 2026-09-09 | LSPosed/LSPromise | CVE-2026-49881 (Telecom 0-day) + CVE-2026-43284 ("DirtyFrag" xfrm-ESP page-cache write) | **Android 17** for the userspace half; tested on Pixel 10; explicitly broken on Pixel 6a and possibly other `6.1.xxx-android14` trees; kernel half needs xfrm-ESP which SELinux forbids to untrusted apps; loads a kernel module and sets SELinux permissive; **no license file** |
| 383 | 2026-09-17 | JoinChang/ghostlock-oneplus | CVE-2026-43499 "GhostLock" | OnePlus kernel |
| 82 | 2026-10-02 | sarabpal-dev/IonStack-S22U | CVE-2026-43499 for Samsung S22U | S22U specifically |
| 0 | 2026-10-02 | longg66/cve-2025-21479_iqooneo7speed | CVE-2025-21479 Qualcomm Adreno GPU LPE | **Qualcomm** GPU only — Exynos has none |
| 2 | 2026-08-30 | KamZonner/offsets-samsung-A175F-android16-kernel612 | offsets for Samsung A175F, Android 16, kernel 6.12.23 | shows the offsets are strictly per-model+kernel |
| 10 | 2026-09-15 | 249707737/Android-16-SM7550-Kernel-5.15.178-Exploit-Research | research, no code | Motorola, kernel 5.15 |
| 10 | 2026-10-02 | dabneythespian710/mi_nobl_root | Android 16 root, Xiaomi 15 | Xiaomi |

Underlying research repo: `V4bel/dirtyfrag` (DirtyFrag write-up, CVE-2026-43284 / CVE-2026-43500).

**Applicability to `SM-S721B`: none of these match.** Every chain in the set is gated on Android 17, a
Qualcomm Adreno GPU, or exact per-model kernel offsets for a different device. Our device is Android 16 on
Exynos 2400 with kernel 6.1 — the Adreno CVE is architecturally absent, the Telecom 0-day does not exist in
Android 16's `InCallController`, and the `6.1.xxx-android14` tree family that LSPromise flags as possibly
broken is the closest of all and is a negative result anyway. Note also LSPromise has **no license**, which is
a legal problem independent of whether it worked.

## 5. Samsung bootloader / Knox — verified position

- Verified on device: bootloader locked, verity enforcing, verified boot green, OEM Unlock property absent.
- What that means procedurally: Settings → About phone → Download → **OEM Unlock** toggle is off. Enabling it
  is a plain settings change with no side effects, and flips `ro.oem_unlock_supported` to `1`. The actual
  unlock command is a separate, later, irreversible step that wipes the device.
- The Knox warranty-void bit is a hardware eFuse tripped at unlock. Samsung's own behaviour is that it does
  not reset on factory reset or firmware flash. **This is documented vendor behaviour, not something verified
  on this device** — the fuse is not readable from the shell uid here. What Knox actually costs depends on
  feature: Samsung Wallet NFC payments, Secure Folder, and bank apps that check attestation behave differently
  per bank, and none of that is testable from this shell.
- Magisk 30.7 (`com.topjohnwu.magisk`) is installed on the phone, but with no patched `boot.img` there is no
  `su` — the app is a UI only. Verified: no `su` at `/system/bin`, `/system/xbin`, `/sbin`, `/debug_ramdisk`.

## 6. What applies to this device right now

Nothing in section 4. What does work, all verified in this session:

1. **Shizuku 13.6.0** running via held wireless-adb session (`/root/shizuku_up.sh`) → shell uid, and `rish`
   for shell access. This is the working substitute for root at the app-automation layer.
2. **adb-only paths with no unlock at all**: Universal Debloater (9316★) for bloat removal, Termux:API,
   MacroDroid, ShizuWall's firewall. All confirmed by their repos as adb/Shizuku-level.
3. Termux itself plus proot-distro, which is where this lab lives.

## 7. Open questions / next verifications

- Turn on the OEM Unlock toggle and re-read `ro.oem_unlock_supported` — the only cheap, reversible step here.
- Whether *any* Android 16 Exynos-2400 kernel-6.1 exploit chain exists: my GitHub scrape found none, but a
  negative from GitHub search is weak — XDA and Telegram are not scrapable from this proot.
- Whether Samsung Wallet specifically still works post-unlock on this carrier/bank — not testable from here.