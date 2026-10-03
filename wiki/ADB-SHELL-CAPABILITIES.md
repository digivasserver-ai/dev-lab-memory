# adb shell capabilities — what uid 2000 can do without root

Written 2026-10-03 after the user asked what `adb shell` really has available. **Everything below is
verified against this device or fetched live from the GitHub API on 2026-10-03** — nothing is recalled.

Re-run the audit any time with `/root/shell_caps.sh` (read-only, changes nothing on the phone).
Its output is the ground truth; this doc is the reasoning behind it.

## 1. The file that answers the question

`platform_frameworks_base/packages/Shell/AndroidManifest.xml` is the manifest of `com.android.shell` —
**the package every `adb shell` command runs as**. Line 115 in current master is
`android.permission.REQUEST_OBSERVE_COMPANION_DEVICE_PRESENCE`, an ordinary runtime permission.

The significant number is the total: **551 `uses-permission` entries**. AOSP gives the shell identity a
permission surface far beyond what most people assume, including:

| permission | what it unlocks without root |
|---|---|
| `INSTALL_PACKAGES` / `DELETE_PACKAGES` / `EMERGENCY_INSTALL_PACKAGES` | install and remove apps from the shell |
| `GRANT_RUNTIME_PERMISSIONS` | grant any runtime permission to any app |
| `INSTALL_GRANT_RUNTIME_PERMISSIONS` | grant *all* runtime permissions at install time (`adb install -g`) |
| `WRITE_SECURE_SETTINGS` | write `settings put secure/global` — the automation backbone |
| `DUMP` | `dumpsys` on almost anything, including other apps |
| `SET_PREFERRED_APPLICATIONS` | change default browser/assistant/home |
| `PACKAGE_VERIFICATION_AGENT` | participate in install verification |
| `INJECT_EVENTS` | synthesise input |
| `MANAGE_EXTERNAL_STORAGE` | unrestricted storage access |
| `LOCAL_MAC_ADDRESS` | read the real MAC, bypassing randomised addressing |
| `HIDE_OVERLAY_WINDOWS`, `RESET_APP_ERRORS`, `SET_WALLPAPER_HINTS`, `REQUEST_IGNORE_BATTERY_OPTIMIZATIONS`, `USE_FULL_SCREEN_INTENT` | overlay/tap-blocking control, app-error resets, wallpaper hints, battery-optimisation exemption |

Caveat: this is AOSP `master`, an upper bound. Samsung trims and adds entries, so verify per device with
`dumpsys package com.android.shell` (section 4 of the audit output).

## 2. What this device actually holds (verified)

- Identity: `uid=2000(shell) gid=2000(shell)` groups `input, log, adb, sdcard_rw, sdcard_r, ext_data_rw,
  ext_obb_rw, net_bt_admin, net_bt, inet, net_bw_stats, readproc, uhid, readtracefs`, context `u:r:shell:s0`.
- 438 registered binder services, 1363 system properties, **162 third-party packages** installed.
- `su`: absent. `adb root`: "adbd cannot run as root in production builds". `ro.boot.flash.locked=1`,
  `verifiedbootstate=green`, `veritymode=enforcing`. **No root, no unlock, no Knox trip required for
  anything in this document.**

## 3. Hidden APIs without root

`LSPosed/AndroidHiddenApiBypass` — 2528 stars, Apache-2.0, last push 2026-09-28, **not archived**. Read its
README rather than assuming: it ships as a **library** `org.lsposed.hiddenapibypass:hiddenapibypass` on
Maven Central (pure Java, no native code) that you depend on from *your own* app, plus a faster/safer but
"unreliable" variant called LSPass. It is not primarily a Magisk module, so it does **not** need root for the
library route — it needs root only if you install its Xposed/LSPosed module form.

Two implementation routes for a PoC that needs non-SDK interfaces:

1. **Library in your own app** — add the Maven dependency, call `HiddenApiBypass.setHiddenApiExemptions`
   (or `Property.of()` for LSPass). No device modification at all. This is the right default.
2. **Device-wide policy via adb** — `settings put global hidden_api_policy 1` relaxes enforcement for all
   apps. On this device the setting currently reads `null`, i.e. unset/default enforcement.

Watch item: AOSP's Android 16 security notes reference a "core platform api restriction"
(`android-security-16.0.0_r4`), and the README notes LSPass can be blocked as easily as meta-reflection if
that restriction is enabled. Treat non-SDK access as version-fragile and re-test on every Android bump.

## 4. Greenify will bite your automation PoC

Enabled accessibility services on this device:

```
com.oasisfeng.greenify/com.oasisfeng.greenify.AccessibilityDispatcher
com.defang.launcher/com.defang.launcher.service.accessibility.DefangAccessibilityService
```

Greenify is an aggressive background-app killer. It can terminate Shizuku, MacroDroid or a test app
mid-run, which produces intermittent "it worked yesterday" failures that look like bugs in your PoC.
For any end-to-end automation: either exclude the target app in Greenify, or disable Greenify during runs.

## 5. The tier model to design against

Before designing a PoC that "needs root", place the requirement in a tier:

| tier | mechanism | cost on this device |
|---|---|---|
| 1 | `adb shell` commands (`pm grant`, `settings put`, `am`, `dumpsys`, `service`) | free, available now |
| 2 | Shizuku + `rish` (uid 2000 inside an app context, so apps see a real app caller) | free, running now via `/root/shizuku_up.sh` |
| 3 | kernel/boot modification (Magisk, KernelSU, exploit chains) | wipe + Knox, and **no chain found applies to Android 16 / Exynos 2400 / kernel 6.1** — see `TERMUX-ADB-SAMSUNG.md` §4 |

Almost everything described in community posts as needing root is tier 1 or tier 2. Tier 3 was reached for
on this phone only by patching `/system`, which nothing in this lab has needed.

## 6. Data-quality notes on the audit script

The proot's adb stream drops characters and sometimes entire responses, so `/root/shell_caps.sh` retries each
property read up to 4 times. Two fields can still legitimately come back empty: `ro.oem_unlock_supported`
(absent from `getprop` = OEM Unlock off) and `su` (absent binary). Treat an empty value as "read failed"
unless a full `adb shell getprop` dump confirms the property is genuinely unset.