# App registry — in-scope programs, ID'd

**Lab folder:** `/sdcard/DevLab-Apps/` (id **DEVLIB-APPS-01**) · **Audit data (committed, durable):** `wiki/android/app_audit_20261009.json` — 184 third-party stanzas with permissions, installer, install/update times, versionName and targetSdk. Regenerate with `/root/devspace/scripts/audit_apps.py` (needs a fresh `dumpsys package` → `/tmp/opencode/pkgdump.txt`; the old `/tmp/opencode` copy was cleaned)
**Status: VERIFIED 2026-10-09** — every version below read from the live device
(`dumpsys package` parsed by `/root/devspace/scripts/audit_apps.py`), not from memory.

This is the catalogue the folder refers to. An app is **in scope** when its function is
one this lab drives, depends on, or audits. Everything else is out of scope by default —
that is what makes the registry useful as a deletion shortlist.

## Scope definition

1. **Termux base + add-ons** — the proot's host, and every add-on that talks to it.
2. **On-device shells / automation** — other terminals, runners, widgets, quick tiles.
3. **Root / privilege managers** — Magisk, APatch, KernelSU, Shizuku.
4. **Install paths for vetted tools** — the F-Droid clients.
5. **Utilities the lab's scripts actually call** — file managers, network, VPN, editors.

Not in scope: social, media, games, banking, shopping, fonts, keyboard variations, and
anything whose function the lab neither calls nor audits.

## Registry

| ID | package | version | function | transport | permission notes |
|---|---|---|---|---|---|
| LAB-A01 | `com.termux` | 0.118.3 | Termux terminal; **hosts the proot** | direct — the proot runs *inside* it | 0 granted |
| LAB-A02 | `com.termux.api` | 0.53.0 | Termux:API — device sensors/clipboard/notifications to shell | `termux-*` commands | 0 granted, **sideloaded**, targetSdk 28 |
| LAB-A03 | `com.termux.boot` | 0.11.0 | Run scripts at boot | BOOT_COMPLETED receiver | 0 granted |
| LAB-A04 | `com.termux.gui` | 0.1.6 | Termux:GUI — native windows from shell | `termux-gui` | 0 granted, F-Droid |
| LAB-A05 | `com.termux.nix` | 0.118.0_v0.3.7_nix | Nix packages inside Termux | shell | 0 granted |
| LAB-A06 | `com.termux.styling` | 0.32.1 | Terminal colour schemes | shell | 0 granted |
| LAB-A07 | `com.termux.tasker` | 0.9.0 | Tasker plugin; holds `RUN_COMMAND` | Tasker intent | 0 granted — **Tasker host not installed → inert** |
| LAB-A08 | `in.hridayan.ashell` | v7.4.0 | aShellYou — on-device ADB shell (Wi-Fi self-pair + Shizuku) | app UI, SEND intent | 13 granted |
| LAB-A09 | `moe.shizuku.privileged.api` | 13.6.0.r1086 | Shizuku — elevated app-context calls (`rish`) | Shizuku binder | 5 granted |
| LAB-A10 | `com.topjohnwu.magisk` | 31.0 | Magisk root manager | app UI | 7 granted — **presence ≠ active root** |
| LAB-A11 | `me.bmax.apatch` | 9a63e0f | APatch root manager | app UI | 2 granted, sideloaded via Files |
| LAB-A12 | `com.rifsxd.ksunext` | vv3.4.0 | KernelSU-Next root manager | app UI | 1 granted, sideloaded |
| LAB-A13 | `org.fdroid.fdroid` | 1.23.2 | F-Droid client — vetted install path | repo | 24 granted, targetSdk 30 |
| LAB-A14 | `com.machiav3lli.fdroid` | 1.3.2 | Droid-ify — F-Droid client (Material You) | repo | 15 granted — **self-updates** (`installer=itself`) |
| LAB-A15 | `com.tailscale.ipn` | 1.102.4-t3caf7d9 | Tailscale VPN — phone→proot path (`tun0` 100.76.192.70) | VPN service | 10 granted |
| LAB-A16 | `com.doubleangels.nextdnsmanagement` | 5.5.25 | NextDNS profile control | app UI | 7 granted |
| LAB-A17 | `org.kde.kdeconnect_tp` | 1.35.17 | KDE Connect — file/clipboard/notification bridge | LAN | 14 granted |
| LAB-A18 | `org.toshi` | 30.13.0 | Toshi — app inspector (activities/services/permissions/manifest) | app UI | 16 granted — **the on-device RE viewer** |
| LAB-A19 | `io.github.swiftstagrime.termuxrunner` | 1.8.2 | Widget/QS-tile/event-triggered Termux runs; holds `RUN_COMMAND` | widget / QS tile / receiver | 9 granted — **only external holder reachable, but no "run this" intent** |
| LAB-A20 | `dev.lab.pureshell` | 0.1.0 | PureShell — Android build lab, runs Linux binaries without proot | shell | 0 granted, **sideloaded** |
| LAB-A21 | `com.asdoi.quicktiles` | 1.8 | Quick-tiles for shell commands | QS tile | 4 granted |
| LAB-A22 | `com.foxdebug.acode` | 1.13.2 | Acode — code editor on device | app UI | 7 granted, targetSdk 28 |
| LAB-A23 | `com.gazlaws.codeboard` | 6.0.3 | CodeBoard — dev keyboard | IME | 1 granted |
| LAB-A24 | `org.torproject.android` | 17.9.6-RC-1 | Tor Browser — network egress test | app UI | 11 granted |
| LAB-A25 | `me.zhanghai.android.files` | 1.7.5 | Material Files — file manager with SAF | app UI | 8 granted |
| LAB-A26 | `de.hohnepeople.keepadb` | 1.8.38 | KeepADB — hold wireless debugging alive | service | 12 granted, F-Droid |
| LAB-A27 | `com.oasisfeng.greenify` | 5.1.1 | Greenify — background hibernation | accessibility | 12 granted — **accessibility service is ON; kills background apps mid-run** |
| LAB-A28 | `com.catchingnow.icebox` | 3.30.13 | Freeze apps without uninstalling | app UI | 13 granted |
| LAB-A29 | `com.giantturtle.quickfreeze` | 1.14 | Freeze apps, Device Admin path | app UI | 7 granted |
| LAB-A30 | `com.github.android` | 1.279.0 | GitHub client — repo access | app UI | 10 granted |
| LAB-A31 | `org.mian.gitnex` | 15.0.0 | GitNex — GitLab client | app UI | 9 granted |
| LAB-A32 | `com.microsoft.launcher` | 6.2604 | **current HOME/launcher** | HOME intent | 29 granted incl. CONTACTS |
| LAB-A33 | `com.microsoft.emmx` | 153.0.4234 | **current default browser** | VIEW+http | 36 granted |
| LAB-A35 | `com.arslan.shizuwall` | 4.7.2 (56) | **ShizuWall — per-app firewall (no root)**: shell-uid `SystemDaemon` on 127.0.0.1:18522 via LADB/Shizuku; started+verified 2026-12-15. See `wiki/SHIZUWALL-DAEMON-AND-LADB.md`. | Shizuku API + LADB daemon | 13 granted incl. INTERNET, QUERY_ALL_PACKAGES, FOREGROUND_SERVICE_SPECIAL_USE, USE_BIOMETRIC, moe.shizuku.manager.permission.API_V23 |
| LAB-A34 | `com.sysreadout.app` | 0.2.4 | **Launcher with system monitor** — pinned apps, CRT terminal readout, 52 status rows, Shizuku-dependent system monitoring, gestures, presets. See `wiki/SysReadout-Launcher.md` for details. | HOME intent | 29 granted incl. QUERY_ALL_PACKAGES, READ_PHONE_STATE, ACCESS_NETWORK_STATE, CHANGE_WIFI_STATE, ACCESS_FINE_LOCATION, ACCESS_COARSE_LOCATION, BLUETOOTH_CONNECT, READ_PHYSICAL_ACTIVITY, SET_ALARM, REQUEST_DELETE_PACKAGES, EXPAND_STATUS_BAR, SET_WALLPAPER, INTERNET, USAGE_ACCESS, NOTIFICATION_ACCESS, ACCESSIBILITY (lock service), LOCATION, PHYSICAL_ACTIVITY, BLUETOOTH (Android ≤ 11) |

### Removed from scope — 10 packages uninstalled 2026-10-09 (user-approved)
| ID | package | why removed | recovered? |
|---|---|---|---|
| LAB-X01 | `alsultan.shell` | demanded the **Pro version** to open a second session, and had shown `Unauthorized Access!` while `MANAGE_EXTERNAL_STORAGE` was denied — a paywall plus an authorization-looking error on one path | re-download + re-run (Galaxy Store) |
| LAB-X02 | `com.panruyiapp.android.phone.system.update.check.samsung` | **impersonates a Samsung system component** — classic fake-"system update" pattern | **do not reinstall** |
| LAB-X03 | `yhaxhr.birgvn.bmwbne` | versionName literally `v3.4.0-spoofed`; opaque name; sideloaded; same versionCode as KernelSU-Next | the spoofed KSU APK is still in "Resources for Dev" |
| LAB-X04 | `com.lenovo.anyshare.gps` | ShareIt clone (real one is `com.lenovo.anyshare`) with CONTACTS+LOCATION+CAMERA, 33 granted | **function lost** — see gap table below |
| LAB-X05 | `com.networkapps.casttv.screenmirroring` | screen-mirroring junk, no lab function | **function lost** — see gap table below |
| LAB-X06 | `onevoucher.flash.com.a1voucher` | flash/voucher pattern app | Play Store — **do not reinstall** |
| LAB-X07 | `com.dking.crocapp` | flash/voucher pattern app | F-Droid — **do not reinstall** |
| LAB-X08 | `com.flashbyte` | flash/voucher pattern app | F-Droid — **do not reinstall** |
| LAB-X09 | `com.monotype.android.font.CodersCrux` | force-stopped font installer, 0 permissions, sideloaded | **font recoverable**: `/sdcard/Download/coders_crux.zip` → `Coder's Crux.ttf` (26,300 B, verified by `unzip -l`) |
| LAB-X10 | `com.oasisfeng.greenify` | accessibility service that killed background apps mid-run — the likeliest cause of unexplained test failures | **function covered**: LAB-A28 IceBox + LAB-A29 QuickFreeze both installed |

All ten verified uninstalled: `pm uninstall` returned `Success` for each, third-party count
fell 185 → 175, total 664 → 654, and a re-query for all ten package names returns nothing.

## Function gaps opened by the removals — and what covers them

Raised by the user after the deletions ("could be useful in lab as function"). This is the
check that should have preceded them: an app is not just a risk, it is also a **function**,
and deleting it opens a gap unless something else already covers it.

| function that was lost | was provided by | lab utility | covered now by | verdict |
|---|---|---|---|---|
| Local file transfer between devices | LAB-X04 Anyshare | **HIGH** | `org.kde.kdeconnect_tp` (LAB-A17) + `me.zhanghai.android.files` (LAB-A25) + adb push/pull | **covered**, and by a vetted app rather than a clone |
| Screen mirroring / casting | LAB-X05 CastTV | **MEDIUM-HIGH** | `screencap`/`burst`/`screen_record.sh` for stills+recordings; **live video is not covered** | **real gap** — directly affects `wiki/TV-LINK-FLOATING-CONTROLLER.md` |
| Background app hibernation | LAB-X10 Greenify | LOW (it *caused* failures) | LAB-A28 IceBox + LAB-A29 QuickFreeze | **covered — and the problem is gone** |
| Coding font in terminal | LAB-X09 CodersCrux | LOW-MEDIUM | `/sdcard/Download/coders_crux.zip` still holds the `.ttf`; install via Settings or `adb push` | **recoverable**, no app needed |
| Voucher/flash functions | X06/X07/X08 | none | — | no gap |

**The one gap worth acting on is live screen mirroring.** Every still-frame path works
(`android_ctl.sh shot|burst|record`, `screen_record.sh`, `screen_buffer.sh`), but pushing
the phone's screen *live* to the TV was the CastTV function and nothing replaces it. That
matters for the TV-link controller concept, whose open decision was always stills vs live
video. If live video is wanted, the answer is a cast protocol (Miracast/Chromecast), not
another store app — and that is a build, not an install.

Rule this establishes: **evaluate the function before the risk.** Deleting on evidence
alone is how a lab quietly loses a capability it needed.

## How to read the permission notes

`granted=N` counts permissions granted at the time of the audit. Two entries matter more
than the rest:

- **`presence ≠ active root`** (LAB-A10/11/12/19) — three root managers plus a runner.
  The list says nothing about which one is actually in charge; that is a boot-state
  question. Never infer privilege from a package.
- **Greenify's accessibility service is ON** (LAB-A27) — it terminates background apps,
  and has done so mid-run before. This is the most common reason a device-side test
  fails for no visible reason.

## Limitations

- **`com.termux.widget` is NOT installed** — the classic widget entry point is absent;
  `LAB-A19` is the substitute and it holds the permission but exposes no run intent.
- **Functions are assigned from package identity + permission profile + lab docs**, not
  from reading each app's UI. Where the function is not certain it is stated as such.
- This registry lists what is installed, not what is *safe*. The toxic entries are in
  the removal proposal below, not here.

## Removal proposal (needs approval)

Recorded so the decision is greppable rather than a chat message. Any uninstall happens
only after explicit approval, one list at a time.

| package | evidence | recommendation |
|---|---|---|
| `com.panruyiapp.android.phone.system.update.check.samsung` | **impersonates a Samsung system component**; installed 2026-09-27 from Galaxy Store; 8 permissions; v1.0.6 | **DELETE** — classic fake-"system update" pattern |
| `yhaxhr.birgvn.bmwbne` | versionName literally `v3.4.0-spoofed`; opaque name; sideloaded via Files 2026-10-03; same versionCode as `com.rifsxd.ksunext` (33294) | **DELETE** — spoofed root tool, untrusted |
| `com.lenovo.anyshare.gps` | clone of ShareIt (`com.lenovo.anyshare` is the real one) with CONTACTS+LOCATION+CAMERA; 33 granted | **DELETE** — repackaged file-sharer harvesting contacts |
| `com.networkapps.casttv.screenmirroring` | screen-mirroring junk from Galaxy Store; no lab function | DELETE |
| `onevoucher.flash.com.a1voucher`, `com.dking.crocapp`, `com.flashbyte` | flash/voucher pattern apps; no lab function | DELETE after confirmation |
| `com.monotype.android.font.CodersCrux` | force-stopped font, sideloaded, 0 permissions | DELETE (harmless, unused) |
| `com.espruino.gadgetbridge.banglejs` | SMS+CALLS+CONTACTS — but this is Gadgetbridge's documented behaviour | **KEEP** unless no Bangle watch is paired |

Everything else is either first-party (Samsung/Google/Microsoft), a named F-Droid/Play
app whose function is known, or banking/crypto the user plainly uses.
