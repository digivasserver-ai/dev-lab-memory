# TV-link floating controller — concept + feasibility (recorded 2026-10-08)

**Recorded from the user, verbatim intent:** *"a android Smart TV to phone controll link via abd
bluetooth wirless link comunication… idea is to have a app that links to android TV and you
controll the tv screenscape style has a nifty second screen approatch like a floating window
and can minimize into a small icon thats movable for hideing and when tapped it opens like in
samsungs window floading minimizing functions."*

This file exists so the idea survives the session it was said in — same rule as
`wiki/CONTROL-CENTER.md`. It is a **concept**, not a build order. Nothing here has been built.

## The concept, restated

One phone app that is a remote surface for the lab's Android TV:
- **link** the phone to the TV (user said "adb / bluetooth / wireless link" — see the transport
  reality below, this needs splitting),
- **see** the TV screen on the phone ("tv screenscape style… second screen approach"),
- **drive** it (the phone becomes the input device),
- and the whole controller lives in a **floating overlay**: movable, minimisable to a small
  draggable icon that expands on tap — the Samsung floating/pop-up window pattern.

## What this lab already has, mapped onto the concept

| concept piece | what already exists here | status |
|---|---|---|
| remote screen capture | `android_ctl.sh shot` / `burst` → `screencap -p` + `pull` | mechanism VERIFIED on the phone 2026-10-08 (`focus`, `key`, `stop` all worked live) |
| remote input | `android_ctl.sh text/key/tap/swipe/hold` | VERIFIED live on the phone 2026-10-08 |
| a TV target | `adb_tv.sh` → fixed `192.168.1.12:5555`, AI PONT Changhong DVB99OB, Android 14 | **NOT REACHABLE 2026-10-08** (`device … not found`) — TV off or off-network. INCONCLUSIVE, not absent |
| an own-uid app driving real ADB | `wiki/ASHELLYOU.md` (aShellYou): Shizuku / wireless-debugging / OTG / root | RECORDED from their wiki, source not read |
| app-side live state UI | `/root/apksrc` card launcher (programmatic UI, 5s poll, tap→Termux) | VERIFIED working on device |
| consolidation decision | `wiki/CONTROL-CENTER.md`: **one app**, `apksrc` is "a seed to grow, not a rival" | user decision 2026-10-04 |

## Transport reality — the one place the concept needs correcting

**Bluetooth is not an ADB transport.** ADB runs over USB or TCP (wireless debugging); there is
no Bluetooth ADB profile. So "via abd bluetooth wirless link" has to split into:

- **control channel = Wi-Fi ADB** (wireless debugging, pair-over-LAN). This is the only thing
  that can carry `input`, `screencap`, `shell`. For the TV that is a fixed `192.168.1.12:5555`.
- **Bluetooth = optional extras only**: device discovery/announce ("the TV is here"), or a
  TV-remote-style HID path. Useful, but it cannot be the ADB channel.

And the app cannot just "be" an ADB host: an app has its own uid. Two working routes, per
`wiki/ASHELLYOU.md`:

| route | cost |
|---|---|
| **Shizuku** (uid 2000, no root) | must be **restarted after every device reboot** (our own recorded constraint) |
| **the app does its own wireless-debugging pairing** | needs a `NotificationListenerService`, because the 6-digit pairing code arrives as a **notification**. That is a standing permission and a Play-policy-sensitive one |

## The three decisions that determine whether this is easy or hard

1. **Screen fidelity — stills or live video?** `screencap -p` gives one frame per ~1–2s over
   ADB (that is what `burst` exists for). A second screen you actually *control* needs a video
   stream: push a server binary to the TV and receive h.264 over the ADB socket (the scrcpy
   shape). **This is the single biggest fork in the project** — stills are close to free with
   what exists, live video is the real work.
2. **Transport route:** Shizuku (simple, reboot-fragile) or the app's own pairing (smooth UX,
   costs a notification listener).
3. **Which app:** a new one, or the CONTROL-CENTER app growing a second screen? The 2026-10-04
   decision says one app — but that decision was about consolidating *lab* surfaces, and this
   is a *device-remote* surface. Worth re-deciding rather than inheriting.

## Also worth knowing before promising it

- The phone side needs `SYSTEM_ALERT_WINDOW` + a foreground service for the floating overlay,
  and the overlay must survive the app being backgrounded (the whole point of the concept).
- The TV must have wireless debugging enabled and be paired; `adb_tv.sh`'s fixed port means no
  pairing dance *if* it is left enabled, but that is a standing exposure on the lab network.
- Any of this is device-side work: the proot's ADB host is for *our* testing, not the runtime.

## Open questions for the user
1. still-frame control (cheap, reuses `burst`) or live video (scrcpy-shaped)?
2. Shizuku or the app's own pairing?
3. new app or CONTROL-CENTER growth?
