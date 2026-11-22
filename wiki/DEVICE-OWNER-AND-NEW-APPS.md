# Device Owner + the new apps (verified 2026-11-22)

Owner ask: "I want you to explore the added functions that the new apps installed allow us to
perform." This is the answer, evidence-tagged. Everything below is `VERIFIED` with the exact
probe output; anything not probed is marked `UNVERIFIED` or `RECORDED`.

## 1. Privilege state on the phone (VERIFIED)

```
$ adb shell dpm list-owners
User 0: admin=moe.shizuku.privileged.api/af.shizuku.manager.admin.DhizukuAdminReceiver,DeviceOwner

$ adb shell dumpsys device_policy   (head)
Device Owner:
  admin=ComponentInfo{moe.shizuku.privileged.api/af.shizuku.manager.admin.DhizukuAdminReceiver}
  package=moe.shizuku.privileged.api
  isOrganizationOwnedDevice=true
  User ID: 0

Enabled Device Admins (User 0, provisioningState: 0):
  com.rosan.dhizuku/.server.DhizukuDAReceiver:
    uid=10618  testOnlyAdmin=false
    policies: wipe-data, reset-password, limit-password, watch-login, force-lock,
              set-global-proxy, expire-password, encrypted-storage, disable-camera,
              disable-keyguard-features
  defaultEnabledRestrictionsAlreadySet={}
```

- `dpm list-policy-exempt-apps` → "no policy exempt apps"
- `pm list packages -d | grep -iE "cleanbar|macrion|dhizuku|shizuku"` → none disabled

**Reading:** the lab's device-side power moved from "shell-uid ADB" to "shell-uid ADB **plus a
Device Owner held by a third-party APK**". That is a real escalation of device authority, but it
is authority *the app* holds, not authority our shell gained (see §3).

## 2. Who holds what (VERIFIED)

| app | uid | what it actually holds | effect |
|---|---|---|---|
| Shizuku `moe.shizuku.privileged.api` | 10616 | **Device Owner**; `WRITE_SECURE_SETTINGS: granted=true`; `QUERY_ALL_PACKAGES`; `PACKAGE_USAGE_STATS`; `moe.shizuku.manager.permission.API_V23` | grants **shell-level command execution to any Shizuku-aware app**; can write secure settings; owns wireless-debug re-pairing (`af.shizuku.manager.adb.AdbPairingAccessibilityService` is registered) |
| Dhizuku `com.rosan.dhizuku` | 10618 | device admin, `wipe-data`-class policy set | **delegates device-admin rights to other apps** without those apps becoming admins themselves |
| CleanBar `com.cleanbar.hider` | 10617 | `moe.shizuku.manager.permission.API_V23: granted=true`; requests `WRITE_SECURE_SETTINGS` (**not granted** — signature-level, unrelated to Shizuku) | hides the status bar through Shizuku → kiosk/fullscreen surfaces |
| SmartAutoClicker `io.github.vibhor1102.macrion` (0.7.1, installed 2026-11-22 06:04) | 10610 | accessibility service `SmartAutoClickerService` enabled + `SYSTEM_ALERT_WINDOW` | scripted image-recognition click automation with a floating-bubble overlay |
| RemotePhone `com.remotephone` (2.0.0, installed 2026-11-22 06:11) | — | `FOREGROUND_SERVICE_MEDIA_PROJECTION: granted=true`; `.RemoteAccessibilityService` registered | remote screen control; currently Samsung-suspended (see §5) |
| alogcat | — | APK in `/sdcard/Download`, **not installed** | would give on-device logcat viewing |
| MacroDroid | — | APK in `/sdcard/Download`, **not installed** | macro/trigger automation |

Shizuku's process runs as `shell` (uid 2000) — `ps -A` shows
`shell ... shizuku_plus_server` — plus the app process `u0_a616`.

## 3. What the Device Owner unlocks — and what it does NOT (VERIFIED with negative results)

The `cmd device_policy` (dpm) surface on this build is only:
`help · is-operation-safe · set-operation-safe · list-owners · list-policy-exempt-apps ·
set-active-admin · set-device-owner · set-profile-owner · remove-active-admin ·
clear-freeze-period-record · force-network-logs · force-security-logs ·
mark-profile-owner-on-organization-owned-device`.

So the interesting DevicePolicyManager calls are **not reachable from our adb shell**:

- `force-security-logs` → `IllegalStateException: logging is not available`
- `force-network-logs` → `IllegalStateException: logging is not available`

Both probes are VERIFIED failures. Meaning: **network/security logging is OFF and cannot be
switched on from adb** — enabling it needs the DO app itself to call
`setNetworkLoggingEnabled(true)`. The per-uid traffic rake for Kazang (uid 10430) therefore
stays **UNVERIFIED/unavailable today**. Do not promise it in a plan.

Negative results that matter (all VERIFIED as absent, not just "not tried"):

- silent install/uninstall **as the DO** from our shell — no verb exists on this build
  (`pm install` as shell already worked before today, so this is **no delta**)
- lock-task / kiosk allow-list (`dpm setLockTaskPackages` absent from the CLI)
- app hiding / freezing via the DO (`setHiddenPackage` absent from the CLI)
- extra permission grant power — `pm grant` as shell already worked, so **no delta**

**Conclusion:** from the proot side, the DO adds nothing directly. The real new power is
**app-mediated**: any app holding `moe.shizuku.manager.permission.API_V23` (or delegated by
Dhizuku) can now perform shell/DO-class actions, and we can drive it through what it exposes.

## 4. New functions the lab can actually use

1. **Force-enable accessibility services without touching the UI.** `settings put secure
   enabled_accessibility_services ...` (moot today: macrion + Shizuku's `AICorePlusService` are
   already enabled, and `dumpsys accessibility` confirms macrion's service is bound).
2. **Kiosk / fullscreen for POS-style flows** — CleanBar hides the status bar through Shizuku.
   Useful when the phone is the point-of-sale screen on DeX (displayId 6) and no stray status
   bar should be visible.
3. **Scripted UI automation of the Kazang/Flash apps** — macrion SmartAutoClicker (image
   detection + click sequences). This is the fallback path when the Kazang app forces a
   re-login mid-flow and the MCP/API path is unavailable. Preference order stays
   **API → device-control MCP → macrion**.
4. **Secure-settings writes through an app** rather than `adb shell settings` — relevant if a
   flow must run while the phone is detached from the desktop.
5. **Dhizuku delegation** — a freezer/limiter app (Hail / Ice Box / FreezeYou class, **not
   installed**) could suspend other apps' background behaviour. This is an option, not a fact;
   it needs an owner go before anything is installed.

## 5. Risks that matter for Rule 13 / PII

- **`com.remotephone` is a remote-screen + accessibility + network app on the SAME phone that
  holds the live Kazang session and the linked WhatsApp Business account.** MediaProjection
  plus an accessibility service means it can read exactly the screens we must never leak
  (customer conversations, wallet balances). It is currently **suspended**
  (`suspendingPackage=com.samsung.android.lool`, "App paused by Maximum power saving",
  `stopped=true`, `notLaunched=false`) — Samsung's power-saving is what is containing it, not
  any lab control. Its accessibility service still appears in `dumpsys accessibility`, so
  suspension is **not** proof it is inert. Recorded as a documented risk for the owner to
  decide on; the lab took no action (no uninstall, no disable, no permission change).
- **Device-side privilege now depends on a third-party APK.** If Shizuku is uninstalled or
  loses DO, CleanBar/macrion/Shizuku-API flows stop. Keep the APK; do not remove Shizuku.
- Dhizuku's receiver declares `wipe-data`. Dhizuku needs that policy set to implement
  uninstall/freeze for delegated apps, but it also means any app that later earns admin
  through Dhizuku sits next to a wipe. Mitigation: DO stays with Shizuku; hand out Dhizuku
  access only deliberately.

## 6. Standing facts

- **Root is NOT active** (VERIFIED 2026-11-22 17:5xZ, after the Magisk APK appeared):
  `adb shell su -c id -u` → `/system/bin/sh: su: inaccessible or not found`; `magisk -c` → none.
  Three managers are installed — `com.topjohnwu.magisk`, `me.weishu.kernelsu`, `me.bmax.apatch` —
  but none is granting. `ro.boot.verifiedbootstate=green`, `ro.boot.veritymode=enforcing`,
  `isAB=false`, `isSAR=true`, `ramdisk=true`. The `/sdcard/Download/magisk_log_*.log` dropped at
  17:38 is only Magisk's **device-info dump**, not an install log — it proves the app ran its
  diagnostics, nothing more. Do not read that file as evidence of root.
- Kazang session is LIVE but the wallet is **R0.00** (`/root/bin/kazang_balance_snapshot.sh` →
  balance 0.00), so no vend can be exercised end-to-end until funds land. Redeem-direction
  measurement remains blocked on a real customer redemption.
- Mirror parity at time of writing: `origin/master..master` = 0 **and**
  `gitlab/master..master` = 0 (VERIFIED 2026-11-22 16:58Z; a `git rev-list --count` pair, per
  F-016b, not the MASTER_MAP prose line which is written mid-scan).

## 7. Reproduce

```bash
/root/adb_main.sh shell 'dpm list-owners'
/root/adb_main.sh shell 'dumpsys device_policy' | head -60
/root/adb_main.sh shell 'cmd device_policy force-network-logs'   # logging is not available
/root/adb_main.sh shell 'dumpsys package moe.shizuku.privileged.api | sed -n "/requested permissions/,/^$/p"'
/root/adb_main.sh shell 'dumpsys package com.cleanbar.hider | awk "/install permissions:/,0" | head -12'
/root/adb_main.sh shell 'dumpsys accessibility | grep -iE "remotephone|macrion"'
/root/adb_main.sh shell 'ps -A | grep -iE "shizuku|macrion"'
```