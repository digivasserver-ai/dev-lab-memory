# One UI containers, user limits, and what a bank app can actually see

Device: SM-S721B (Galaxy S24 FE), `ro.product.device=r12s`, serial `R5CY63RDARF`.
All rows **VERIFIED 2026-11-23** in one session over wireless ADB via `/root/adb_main.sh`.

Provenance: the owner was trying `dpm set-profile-owner --user 0 --name Mainland
com.oasisfeng.island/.IslandDeviceAdminReceiver` to build a clean space for banking apps,
and wanted to know why it errored plus how to switch spaces cheaply.

## 1. The work profile already exists — the command was wrong, not the device

| fact | evidence | status |
|---|---|---|
| Island **is** already profile owner of user 10 | `dumpsys device_policy` → `Profile Owner (User 10): admin=ComponentInfo{com.oasisfeng.island/...IslandDeviceAdminReceiver} package=com.oasisfeng.island isOrganizationOwnedDevice=false`; Island `versionName=6.4.2` | VERIFIED 2026-11-23 |
| User 10 is a real managed profile, running | `cmd user list -v` → `id=10, type=profile.MANAGED, flags=INITIALIZED\|MANAGED_PROFILE\|PROFILE (parentId=0) (running) (profile-owner)` | VERIFIED 2026-11-23 |
| `--name` does not exist on this build | `dpm help` → `set-profile-owner [ --user <USER_ID> \| current ] [ --provisioning-context <PROVISIONING_CONTEXT>] <COMPONENT>`; passing `--name` throws `java.lang.IllegalArgumentException: Unknown option: --name` from `DevicePolicyManagerServiceShellCommand.parseArgs` | VERIFIED 2026-11-23 |
| `--user 0` can never take a profile owner | user 0 is `type=full.SYSTEM, flags=ADMIN\|FULL\|INITIALIZED\|MAIN\|PRIMARY\|SYSTEM`; profile owner applies only to `profile.MANAGED` | VERIFIED 2026-11-23 |
| Correct verb for a future re-provision | `dpm set-profile-owner --user 10 com.oasisfeng.island/com.oasisfeng.island.IslandDeviceAdminReceiver` | form read from `dpm help`; not re-run (admin already set) |
| The label "Mainland" is unreachable | name is fixed at provisioning; `--name` unsupported, and no rename verb exists in `dpm help` / `cmd user`. Label stays ` Island ` | VERIFIED 2026-11-23 |
| `pm grant com.oasisfeng.island android.permission.GET_APP_OPS_STATS` **succeeds silently** | `prot=signature\|privileged\|development` — the `development` bit is what lets adb grant it; `pm grant` prints nothing on success. Confirmed `granted=true` twice (one per Island install, u0 and u10). **An empty result is not a failure here** | VERIFIED 2026-11-23 |

## 2. True multi-user is closed on this firmware

| attempt | result |
|---|---|
| `pm get-max-users` | `Maximum supported switchable users: 1` |
| `pm create-user Mainland` | `Error: android.os.ServiceSpecificException: Cannot add more users of type android.os.usertype.full.SECONDARY. Maximum number of that type already exists. (code 6)` rc=1 |
| `setprop fw.max_users 4` | `Failed to set property` (SELinux property context; needs root, and there is no root — see §4) |

Consequence: the "quarantine the lab into its own Android user" design is **not implementable**
on One UI. The only second spaces available are the Island managed profile (already owned by
Island) and **Secure Folder** (`com.samsung.knox.securefolder` present, plus
`com.samsung.android.knox.containercore` / `.sandbox`), which is Knox's own container and does
not consume the AOSP user quota.

## 3. Isolation primitives: what works and what is a mirage

| primitive | verdict | evidence |
|---|---|---|
| `cmd package install-existing --user <id> <pkg>` | **The only proven way to change what another user can enumerate.** Clones the already-installed APK set into the target user (splits included), no reinstall, no file paths needed | `install-existing --user 10 com.opera.minipay` → `Package com.opera.minipay installed for user: 10`; gone from u10 after `pm uninstall --user 10` and u0 untouched. Data does **not** migrate: the cloned copy starts at first-run |
| `pm disable-user --user 0 <pkg>` as an app-list scrub | **Does not hide.** Useless for this purpose | `com.firsttouchgames.dls7`: `pm list packages` count stayed `1` after `new state: disabled-user`, and `-u` also `1`; per-user state read back `enabled=1` after `pm enable` |
| `am stop-user 10` (script quiet mode from the lab) | **Refused** | `Switch failed: -4 (Can't stop user 10 - one of its related users can't be stopped)` |
| Quiet-mode deep link | **None** | `cmd package query-activities -a android.settings.WORK_PROFILE_SETTINGS` and `-a android.app.action.SHOW_WORK_PROFILE_SETTINGS` → both `No activities found` |
| One-tap toggle the owner found | Island's own pause control (UI/tile). It is the only path; adb cannot reach it. Today it pauses a profile containing **no apps** — `pm list packages -3 --user 10` → `package:com.oasisfeng.island` only, `suspended=false` | VERIFIED 2026-11-23 |
| Notification button → shell command | Available: `termux-notification --button1-action '<cmd>'` is fed to `dash -c`; `$PATH` and `~/.profile` are **not** sourced, so wrap in `bash -l -c '…'` or set PATH in the script. Binary reachable from proot at `/data/data/com.termux/files/usr/bin/termux-notification` | VERIFIED 2026-11-23 via `--help-actions` |

## 4. What the banks are keyed on (and why GoTyme is not an island problem)

Device integrity state: `ro.boot.verifiedbootstate=green`, `ro.boot.flash.locked=1`,
`ro.boot.veritymode=enforcing`, `ro.build.type=user`, `command -v su` → empty, no
`frida`/`magiskd`/`zygisk`/`lsposed` process in `ps -A`.

So `com.topjohnwu.magisk`, `me.weishu.kernelsu`, `me.bmax.apatch` are **inert sample APKs** —
they cannot patch boot on a locked bootloader. A bank app on this device is passing on genuine
device integrity, not on container luck.

Cross-profile leaks that **no** container fixes, because they are device-global:
`settings get global adb_enabled` → `1`; `de.hohnepeople.keepadb` installed (keeps ADB alive
across screen-off); `u0_a386 tailscaled` running (always-on VPN); `moe.shizuku.privileged.api`
+ `com.rosan.dhizuku` (adb-privileged daemons). `settings get secure
development_settings_enabled` → `null`.

Residual risk that *is* container-fixable: those tooling APKs share user 0 with the money apps
(`za.co.ombank.app.prd u=0`, `money.kasi.android u=0`, `za.co.gotyme u=0`, PayPal, Coinbase,
`com.wallet.crypto.trustapp`, `com.solflare.mobile`, `co.bitx.android.wallet`,
`com.stripe.android.dashboard`), so a scanner that greps the package list by name sees them,
plus `com.oasisfeng.island` itself — Island must live in the parent user too.

## 5. GoTyme uninstall incident — a live business-route outage

- `za.co.gotyme` 1.15.0 / versionCode 284 is recorded in `PACKAGE-INVENTORY.md:295` and in
  `wiki/android/INSTALLED-APPS-20261009/installed_apps_3p.txt:184`.
- Present in `pm list packages -3 --user 0` at ~08:35Z on 2026-11-23 (191 third-party packages).
- **Absent** by 11:39Z the same day: `pm list packages -u` in users 0 and 10 → nothing;
  `ls -d /data/app/*/*gotyme*` → nothing; `/sdcard/Download` → no APK;
  `dumpsys activity exit-info za.co.gotyme` → no records; only `seq=1036, package=za.co.gotyme`
  remains in package settings.
- Cause not attributable to this session: the only package operations run here were
  `disable-user`/`enable` on `dls7` (both restored) and `install-existing`/`uninstall` on
  `com.opera.minipay` in **user 10** (restored). `pm create-user` and `setprop` both failed and
  were no-ops.
- **Impact:** `SALES-REP-FIELD-GUIDE.md:211` and `:334` ("GOtyme cash out into 1Voucher with
  Flash") and `SA-FUNDING-ROUTES-VERIFIED.md:44` ("company bank account (have, GoTyme)") depend
  on this app being usable on-device. Uninstall destroys GoTyme's device binding, so restore is
  reinstall-from-Play **plus re-enrolment** (OTP/ID), not a tap.
- Recovery started in-session: `am start -a android.intent.action.VIEW -d
  'market://details?id=za.co.gotyme'` resolved to `com.android.internal.app.ResolverActivity`
  (chooser, Play vs Galaxy Store) — needs a human choice, then the re-enrolment flow.

## 6. Reproduction (one process each, signal-36 safe)

```bash
/root/adb_main.sh shell "dumpsys device_policy | sed -n '/Profile Owner/,/isOrganization/p'
  cmd user list -v; pm list packages -3 --user 10; pm get-max-users
  dpm help | grep -A2 set-profile-owner
  dumpsys package com.oasisfeng.island | grep -i app_ops_stats
  getprop ro.boot.verifiedbootstate; getprop ro.boot.flash.locked; command -v su"
```

Related: `wiki/ANDROID-INSTALLED-APPS.md` (inventory drift caveat),
`wiki/PACKAGE-INVENTORY.md`, `wiki/SCOPE-AND-EVIDENCE-GATES.md`,
`wiki/android/INSTALLED-APPS-20261009/`, `wiki/VAS-APP-PRODUCT-MAP.md`.
