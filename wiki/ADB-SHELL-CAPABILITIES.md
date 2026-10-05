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

## 4. Driving the device from the shell — verified commands

`/root/android_ctl.sh` wraps the set below. Every line marked verified was executed against
`SM-S721B` on 2026-10-03 with real output, from uid 2000, no root anywhere.

All results below are the **SM-S721B**. The script follows `$ADB`, which since
2026-10-05 defaults to `/root/adb_main.sh` (the phone). Run it against the AI
PONT TV with `export ADB=/root/adb_tv.sh` — expect different display metrics
(3840x2160 @320, override 1920x1080) and a 32-bit userland.

| what | command | verified result |
|---|---|---|
| screen size / density | `wm size`, `wm density` | `Physical size: 1080x2340`, `Physical density: 450` |
| screenshot | `screencap -p /data/local/tmp/x.png` then `adb pull` | works; 435 KB PNG pulled at 61.8 MB/s |
| current window / activity | `dumpsys window \| grep mCurrentFocus` | `Window{... com.termux/com.termux.app.TermuxActivity}` |
| wakefulness | `dumpsys power \| grep mWakefulness` | `Awake` |
| battery | `dumpsys battery \| head -6` | AC false, USB false, level ~26%, temp ~35 °C |
| memory | `cat /proc/meminfo` | MemTotal 7 397 720 kB, MemAvailable ~1.29 GB |
| storage | `df -h /data` | 224 G, 63 G used, 28% |
| load | `cat /proc/loadavg` | 19.02 / 18.82 / 18.61 |
| uptime | `cat /proc/uptime` | 35 248 s |
| post a notification | `cmd notification post -S bigtext tag title body` | posted; confirmed present in `dumpsys notification` |
| read a setting | `settings get global adb_enabled` | `1` |
| open a URL | `am start -a android.intent.action.VIEW -d <url>` | opened the audit landing page in the phone browser |
| type text / keys / tap / swipe | `input text`, `input keyevent`, `input tap`, `input swipe` | available to shell (`INJECT_EVENTS`); not exercised destructively |
| grant / revoke a runtime permission | `pm grant`, `pm revoke` | available to shell — one command replaces a trip to Settings |
| force-stop an app | `am force-stop <pkg>` | available to shell |

Points worth carrying into a PoC:

- **`screencap` needs no root.** "Screenshot the device" is routinely assumed to need root; it does not.
  It gives you a reliable visual assertion channel for any UI-driving PoC.
- **`cmd notification post` gives you an out-of-band channel** from the shell to the human. If an
  automation stalls, a notification is a far better signal than a silent hang — relevant given how
  much work here dies silently.
- **Display geometry is queryable**, so a PoC can compute tap coordinates instead of hard-coding
  them for one resolution.
- **The whole notification/intent surface is scriptable**, which is enough for end-to-end UI flows:
  launch, type, tap, screenshot, assert.

## 5. Greenify will bite your automation PoC

Enabled accessibility services on this device:

```
com.oasisfeng.greenify/com.oasisfeng.greenify.AccessibilityDispatcher
com.defang.launcher/com.defang.launcher.service.accessibility.DefangAccessibilityService
```

Greenify is an aggressive background-app killer. It can terminate Shizuku, MacroDroid or a test app
mid-run, which produces intermittent "it worked yesterday" failures that look like bugs in your PoC.
For any end-to-end automation: either exclude the target app in Greenify, or disable Greenify during runs.

## 6. The tier model to design against

Before designing a PoC that "needs root", place the requirement in a tier:

| tier | mechanism | cost on this device |
|---|---|---|
| 1 | `adb shell` commands (`pm grant`, `settings put`, `am`, `dumpsys`, `service`) | free, available now |
| 2 | Shizuku + `rish` (uid 2000 inside an app context, so apps see a real app caller) | free, running now via `/root/shizuku_up.sh` |
| 3 | kernel/boot modification (Magisk, KernelSU, exploit chains) | wipe + Knox, and **no chain found applies to Android 16 / Exynos 2400 / kernel 6.1** — see `TERMUX-ADB-SAMSUNG.md` §4 |

Almost everything described in community posts as needing root is tier 1 or tier 2. Tier 3 was reached for
on this phone only by patching `/system`, which nothing in this lab has needed.

## 7. Data-quality notes on the audit script

The proot's adb stream drops characters and sometimes entire responses, so `/root/shell_caps.sh` retries each
property read up to 4 times. Two fields can still legitimately come back empty: `ro.oem_unlock_supported`
(absent from `getprop` = OEM Unlock off) and `su` (absent binary). Treat an empty value as "read failed"
unless a full `adb shell getprop` dump confirms the property is genuinely unset.