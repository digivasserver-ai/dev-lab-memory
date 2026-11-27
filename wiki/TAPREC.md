# taprec — record real Android touches, replay them exactly

**Built 2026-11-27.** Source `/root/taprec/taprec.py`, also `/root/bin/taprec`.
Flows stored `/root/taprec/flows/<name>.json`. Stdlib only. signal-36 protected.

```sh
taprec record NAME [--max S] [--device /dev/input/eventN]
taprec play NAME [--speed F] [--loop N] [--dry-run] [--force]
taprec list | show NAME | delete NAME | selftest
```

## Why this rather than image matching

A recorded flow is **timing + coordinates + foreground package**. No template
screenshots, no per-tap UI dump. On this device `uiautomator dump` measures
**7.8 s**, so per-tap semantic attribution is not viable; the UI-dump cost is
why this is event-driven instead.

**Coordinates are 1:1 pixels.** `sec_touchscreen` (`/dev/input/event6`) reports
`ABS_MT_POSITION_X max=1079, Y max=2339` against `wm size` 1080x2340. No
scaling, which is why a recorded tap replays exactly.

## VERIFIED 2026-11-27

| claim | evidence |
|---|---|
| parser correct on a synthetic `getevent -lt` stream | `taprec selftest` PASS — tap 120 ms @350,800; swipe 100,400→900,1600 @t=2.00 s |
| `getevent` readable as shell | shell uid 2000 in group `input`(1004); `getevent -lp` lists `sec_touchscreen`, `sec_touchpad`, `gpio_keys` |
| real taps captured from `/dev/input/event6` | raw kernel timestamps + hex `0003 0035/0036/0039`, `0001 014a` |
| replay works | `input tap 540 1200` fired; foreground changed `com.android.settings` → `com.termux` |
| **package guard works** | refuses when foreground package != recorded; `--force` overrides |
| `focus()` reads correctly | returns `mCurrentFocus`, falls back to `mFocusedApp` |

## VERIFIED NEGATIVE — do not retry

- **`sendevent` (write to evdev) is DENIED**: `sendevent /dev/input/event6 …` → `Permission denied`.
  Reading is allowed, writing is blocked by SELinux (`u:r:shell:s0`). There is
  **no way to synthesise a real touch from adb shell** on this build.
- Consequently `input tap` cannot trigger `taprec record`: `input` injects
  through Android's InputManager, not the raw evdev node `getevent` reads.
- **End-to-end recording is therefore NOT verified** — it requires a real finger
  on `sec_touchscreen`. Everything up to and including the parser boundary is
  verified; the device→parser edge is not, and cannot be from here.

## Two traps found and fixed

1. `mCurrentFocus=null` is emitted **first**, and `mFocusedApp` after it. The
   real focused window is in a later `mCurrentFocus=Window{…}` line. Never
   `head -N` the `dumpsys window` output; a naive parse returns
   `com.android.systemui` instead of the real app.
2. `adb_main.sh` re-resolves the transport **per call** (8 s budget). `taprec`
   resolves once and then calls `adb -s <serial>`, which is what keeps replay
   timing honest.

## Semantic self-healing — why it is not implemented

The obvious upgrade is "record selectors, re-find the node on replay". It was
rejected on measured cost: 7.8 s per UI dump. A half-second `wait-for-text`
*before* a step, or a `taprec verify TEXT` step, is the cheap version.

## Safety posture

`play` **fails closed**: unknown or mismatched foreground package ⇒ refuse,
unless `--force`. Intended specifically so a recorded payment/order flow cannot
be replayed into a different screen. Replay speed `--speed` never shortens
per-gesture `ms`. Kill switch for callers: don't call `play`. Nothing in
`taprec` writes to the device outside `input tap`/`input swipe`.

### The focus bug is a hardening-relevant finding, not just a bug

The first `focus()` version truncated `dumpsys window` with `head -2`. Android
emits `mCurrentFocus=null` **first**, then `mFocusedApp=<other app>`, and only
then `mCurrentFocus=Window{… <real app>}`. It therefore returned
`com.android.systemui` when `com.android.settings` was focused, defeating the
package guard. Fixed; re-verified live.

But correcting `focus()` is **not sufficient**, and this is the part worth
carrying elsewhere:

- `input tap` injects **raw coordinates**. Android does not promise they reach
  the focused app.
- A second app holding `android.permission.SYSTEM_ALERT_WINDOW` can layer a
  window on top (clickjacking / overlay redirection). `focus()` can report app A
  while the tap lands on app B.
- On this device **macrion** (`io.github.vibhor1102.macrion`, SmartAutoClicker)
  has `SYSTEM_ALERT_WINDOW: allow` — and it is the same kind of app you would
  run alongside `taprec`. `com.android.systemui` holds it too. Currently no
  `TYPE_APPLICATION_OVERLAY` window is on screen (checked), but the permission
  exists.
- `mDisableSecureWindows=false`, so `FLAG_SECURE` **is** honoured; nothing here
  disables it.

**Hardening applied:** `taprec play` now also checks `overlays()` and refuses
when any `TYPE_APPLICATION_OVERLAY`, `TYPE_ACCESSIBILITY_OVERLAY`,
`TYPE_SYSTEM_ALERT` or `TYPE_SYSTEM_OVERLAY` window is present. Focus check +
overlay check, both fail-closed; `--force` overrides.

**Further hardening that is NOT applied:** verify the tap target by taking a
fresh UI dump before injecting (costs 7.8 s); dispatch gestures through the
accessibility API instead of raw coordinates; and never auto-replay a payment
flow.

## DeX / second-screen note

This phone is currently in **DeX touchpad mode**: `com.android.systemui/
.dextouchpad.activity.TouchpadActivity` is focused and a `sec_touchpad`
(`/dev/input/event7`, same 1079x2339 range) plus a **BT keyboard + mouse** are
present. `taprec` targets `sec_touchscreen` (event6) only, so automation and
human input on a second surface do not collide at the evdev level. See
`wiki/USB-C-HDMI-NO-VIDEO.md` (a dock does **not** negotiate DP Alt Mode on
this handset, so no physical second output) and the DeX `displayId 6` /
CleanBar kiosk note in `wiki/DEVICE-OWNER-AND-NEW-APPS.md`.
