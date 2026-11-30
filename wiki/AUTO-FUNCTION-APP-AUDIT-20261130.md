# Audit: the "whole lot of apps with auto functions" installed 2026-11-29 → 11-30

Owner note: "i install a whole lot of app with auto functions". This maps what the newly
installed set can actually DO, rather than what it claims to be. All probes read-only.

## Inventory (VERIFIED 2026-11-30 13:4xZ, `pm list packages -3 --user 0`)

- third-party **194 → 246** since the 2026-11-29 snapshot = **52 new packages, 0 removed**
  (totals now 734 / 488 system / 246 third-party / 10 disabled).
- of the 6 added since the 06:42 refresh: `com.cutestudio.fileshare`,
  `com.damonsx2.playstation2`, `com.digibites.accubattery`, `com.gps.survey.cam`,
  `com.x8zs.sandbox`, `xyz.easypro.httpcustom`.
- the full 52-package list is in `/tmp/opencode/new_true.txt` (regenerate with the
  snapshot-diff recipe below).

## The automation surface, cross-checked against the 52 (not against all 246)

| capability | enabled state | who (of the 52) |
|---|---|---|
| accessibility services | `settings get secure enabled_accessibility_services` | **unchanged since 2026-11-29**: TalkBack SelectToSpeak + Shizuku `AICorePlusService`. **None of the 52** |
| notification listeners | 7 enabled | **none of the 52**. The 4 non-Samsung ones are all pre-existing: `com.termux.api`, `com.edgepro.controlcenter`, `ai.openclaw.app` (DeviceNotificationListenerService), `dev.digivas.unihub` (HubListener), `com.sysreadout.app` (monitor) |
| battery-unrestricted (autostart) | 109 whitelisted | **1 of the 52**: `com.digibites.accubattery` |
| device admin / owner | Shizuku = Device Owner, Dhizuku admin | unchanged; no new admin from the 52 |

**So the honest reading is reassuring, not alarming:** none of the 52 new apps holds an
accessibility service, a notification-listener slot, or a battery-autostart exemption
(one battery-monitor does, which is its normal function). The automation that exists on
this phone is the pre-existing, already-registered kind — Shizuku's accessibility
automation and the notification listeners in the app registry.

## The one real exposure found while doing this — and it is NOT one of the 52

`dev.dworks.apps.anexplorer` ("Documents", installed 2026-11-30 01:29) runs a **web server
on `[::]:8080`** (manifest actions `START_WEBSERVER`/`STOP_WEBSERVER`), and that bind is
**wildcard, not loopback**:

| probe | result |
|---|---|
| `/proc/net/tcp6` (device side) | `00000000...:1F90` LISTEN, **uid 10456** = `dev.dworks.apps.anexplorer` |
| connect from loopback v4/v6 | accepted |
| **connect from the LAN (`192.168.1.62:8080`)** | **accepted** — `Empty reply from server`, i.e. the socket answered |
| owner | uid 10456 → `pm list packages -U` → `dev.dworks.apps.anexplorer`, a file manager |

So an app installed yesterday is exposing the phone's file space to the whole LAN. It is
also the reason the owner's `127.0.0.1:8080` spec could not be built: the port is taken,
and in this lab **"127.0.0.1" does not mean private** — a socket bound in the proot on
`127.0.0.1:18099` was reached from the Android side (the proot and the phone share one
loopback, now VERIFIED by direct test rather than inferred).

**Not stopped by me** — that is a devscope-gated device action and needs your say-so.
Options: stop the web server, uninstall the app, or document-and-accept.

## A trap corrected in the making (recorded because it nearly shipped)

The first autostart intersection was run against the **whole 246** third-party list
instead of the 52 new ones, which produced a plausible-looking "20 new apps
battery-unrestricted" that included Termux, Shizuku and Samsung Notes. Recomputed against
`new_true.txt`, the true answer is **1**. Same family as DEFECT-58/59 and the `list_apps.sh`
stale-copy: an intersection is only as good as the set you actually joined.

## 2026-11-30 (later) — provenance: the 52 apps came from a folder of MOD/PRO APKs

Owner ask: locate the "VM app that downloads a version of Android". Found:
`/sdcard/Download/APKVISION/VPhoneGaGa-v3-8-5-Mod-apkvision.apk` — **983,209,538
bytes**, package `com.vphonegaga.titan`, label `VPhoneGaGa`, v3.8.5 / vc 4130,
targetSdk 31, **NOT installed** (`pm list packages -3` has no vphone/vmos entry). It is a
virtual-Android engine: it bundles its own Android system to run inside the host, i.e.
Android inside Android — the owner's "virtualisation from here, off here", one layer down.
Declared: INTERNET, READ/WRITE_EXTERNAL_STORAGE, READ_PHONE_STATE,
READ_PRIVILEGED_PHONE_STATE, QUERY_ALL_PACKAGES.

**The finding that matters more than the VM:** the same folder,
`/sdcard/Download/APKVISION/` (~1.58 GB), is a set of **modded / pro / premium builds**,
and its filenames map directly onto the "new" packages:

| on the card | installed package |
|---|---|
| `accubattery-2.1.8-pro-apkvision.apk` | `com.digibites.accubattery` |
| `DamonSX2-Premium-v114-full-apkvision.apk` | `com.damonsx2.playstation2` |
| `http-custom-v5-11-29-rc90-mod-apkvision.apk` | `xyz.easypro.httpcustom` |
| `share-v1-5-8-mod-apkvision.apk` | `com.cutestudio.fileshare` |
| `conota-v1-2-38-mod-apkvision.apk` | (present in the folder) |

**Consequence for the audit above:** the capability table earlier in this doc measured the
*declared* surface, which came back clean. That clean result is now worth less, not more —
a modded APK's declared permissions are the mod's declaration, and its behaviour is
unverifiable from the outside without deeper RE. So the honest status of the 52 apps is:
*no privileged automation surface declared (VERIFIED)* and *code provenance unverifiable
(DEFECT, and a materially higher-risk reason to treat them as untrusted data)*. This does
not change any verdict; it changes the confidence in "clean" from "verified clean" to
"verified clean on the declared surface".

Nothing was installed or uninstalled; the VPhoneGaGa APK is on the card only.
