# aShellYou (DP-Hridayan) — ADB client app, assessed for the CONTROL-CENTER plan

Read 2026-10-06 from `https://github.com/DP-Hridayan/aShellYou.wiki.git` (wiki repo, HEAD
`6a1431d9`). **Source: the project's own wiki pages only** — Home, Shizuku-Setup,
Wireless-Debugging-Setup, OTG-ADB-Setup-Guide, USB-Debugging-Setup, FAQs. I did not read
the app source, so every claim about *behaviour* below is RECORDED from their docs, not
VERIFIED by me. Wiki `git clone` was killed by signal 36 twice; the pages were read over
`raw.githubusercontent.com/wiki/...` instead, and the GitHub trees API 404s on a wiki repo
(they are stored outside the main repo's tree).

## What it is
An Android app that is an **ADB command client**: it lets a phone run `adb` commands against
a device, over four transports.

| transport | how the command is authorised | relevant to us |
|---|---|---|
| **Root** | full system access, e.g. Magisk | not our path — no root here |
| **Shizuku** | uid 2000(shell) without root | **our path** — same route as `rish` |
| **Wireless debugging** | Android 11+ pair-over-Wi-Fi (code or QR) | **our path** — we already pair this way |
| **OTG** | host device is USB host, target is the phone | would make us the *host*, not the target |

Two facts from the docs that matter for us:

- **Wireless debugging needs `NotificationListenerService`.** Their own guide: "Notification
  access is **mandatory** to enter the pairing code", because the 6-digit pairing code arrives
  as a notification and their app reads it from there. So this transport costs a notification
  listener grant — a standing permission on the user's device.
- **Shizuku and Root are each independently sufficient** ("Shizuku access is not mandatory …
  if you have root access or if you use Wireless Debugging"). Shizuku still has to be **restarted
  after every device reboot**, which matches our own recorded constraint exactly.

## Why it is relevant: it is the CONTROL-CENTER transport problem, already solved by someone else
`wiki/CONTROL-CENTER.md` records the hard constraint on the planned single-app consolidation:
the app is **its own uid**, so it cannot read `/root`, and every absorbed capability has to
route through `rish`/Shizuku or `endpoint_sync.py:8399`. aShellYou is a working, public proof
that a **non-root, own-uid Android app can drive a real ADB channel** — and it ships that as a
user-facing feature set, which is exactly the piece our design was treating as the hard part.

Concretely, it offers two things we currently build by hand:

1. **A terminal that speaks to the device it runs on.** Our `endpoint_sync.py:8399` +
   `shell-gui.html` is a homegrown HTTP version of the same idea. Theirs does it over real ADB
   transports instead, which means it also reaches a *second* device.
2. **Target-device selection (host vs own device).** Our lab has exactly this split and has
   been managing it by hand with `adb_main.sh` / `adb_tv.sh` (main = SM-S721B, TV = Changhong
   DVB99OB). A single UI that switches target device is a direct answer to the "several apps
   open at once" complaint behind CONTROL-CENTER.

## Honest limits of this assessment
- **Never read the source.** Whether it shells out to a bundled adb, uses libadb, or wraps
  rish, I do not know. Any claim about its internals would be a guess.
- **"safe to use provided that you know what you are doing"** is their own answer to "is it
  safe", and their FAQ notes commands can cause data loss. Fine for a user's deliberate
  command; worth remembering if CONTROL-CENTER ever auto-runs something.
- **The OTG direction inverts our role.** Today the phone under test is the *target*. OTG
  would make it the *host* driving another device. Do not assume the current scripts port.
- **Not a drop-in.** It is a general ADB client, not our lab's instrumentation: no Mega map,
  no memory repo, no `adb_main.sh` targets, no scan loop.

## What I did NOT conclude
I did not evaluate build feasibility (no Gradle run, no APK), licence, maintenance state, or
whether adopting it beats writing the consolidation ourselves. This file is an inventory of
what the project documents plus one observation about our own plan — a starting point, not a
recommendation to adopt or fork.

Reproduce: read the six pages listed at the top, e.g.
`curl -s https://raw.githubusercontent.com/wiki/DP-Hridayan/aShellYou/Shizuku-Setup.md`.
