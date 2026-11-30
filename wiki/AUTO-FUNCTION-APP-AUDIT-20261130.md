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
