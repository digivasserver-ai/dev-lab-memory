# USB-C → HDMI produced no video: the dock never asked for a display (2026-10-31)

**Scene.** A USB-C "hub/dock" with an HDMI port was plugged into the main phone
(r12s / SM-S721B, Android 16) with an **Acer 21.5" monitor** on the HDMI end. The
phone charged nothing, showed nothing, and gave no error. This is the record of
pinning that down to a cause, and of the probing technique that did it.

**Outcome: the phone is healthy and the cable is healthy. The dock never
negotiates DisplayPort Alt Mode, so its HDMI port is either a non-video path
(USB-video bridge) or dead. Replace the adapter.** No phone-side change, setting,
or reboot would have helped — this is a **DEFECT** in the accessory, not a
configuration problem.

## Evidence (all re-runnable, all live on the phone)

| # | what was checked | command / result | tag |
|---|---|---|---|
| 1 | phone capability | SM-S721B, Exynos-class; Samsung's own adapter doc covers the S-line and third-party compatibility sites list the S24 FE as DP-Alt-Mode + 4K60 | RECORDED (no device-side proof of capability — see caveat) |
| 2 | the dock enumerates | `ls -d /sys/bus/usb/devices/*-1` → `1-1 2-1 2-1.1`; `2-1` is a **hub**, `2-1.1` its child. `dumpsys usb` host_manager: Realtek (`0bda`/`8153` = **RTL8153**) USB Ethernet, LAN enumerates cleanly | VERIFIED 2026-10-31 |
| 3 | DisplayPort Alt Mode | `/sys/class/typec/port0/port0.0` **does not exist** — a DP-capable Type-C port registers that alt-mode directory | VERIFIED 2026-10-31 |
| 4 | kernel DP connector | `card1-DP-1/status = unknown`, `enabled = disabled`, `dpms = Off`, `modes` empty, `edid` empty → **no link, no EDID handshake with the Acer** | VERIFIED 2026-10-31 |
| 5 | framework view | `dumpsys display` → `mHdmiPlugged=false`; only the built-in screen plus a **virtual** 1920x1080 `Overlay #1` (DeX/SmartView hosting display) exist | VERIFIED 2026-10-31 |
| 6 | DeX state | `Current DexModeObserver state of DeXMode : false` | VERIFIED 2026-10-31 |
| 7 | power | battery: `AC powered: false`, `USB powered: false`, max charging current 0, `current now ≈ -0.7 A` — the dock **draws from the phone and gives nothing back** | VERIFIED 2026-10-31 |
| 8 | hotplug behaviour | `hdmi_sniff.sh` sampled 2×/s across user-driven unplug/replug cycles. Devices went 2 → 1 → 2, then **full unplug (`IsHostConnected:false`) at 04:31:22**, replug at 04:31:26, unplugged and left out from 04:32:47. **On every insert: `dp=unknown/disabled`, `altmode=N`** — the DP connector never moved | VERIFIED 2026-10-31 |

Row 8 is the decisive one: the phone **does** detect the dock physically (the
host flag flips, devices enumerate), so the port and cable are fine — and the
video request still never happens. Three insert events, zero movement.

## Traps this cost time (avoid them next time)

- **`ls -lR /sys/class/typec/` tells you nothing.** It does not follow symlinks,
  so you get the two `port0` / `port0-partner` symlink lines and stop. Use
  `ls -la /sys/class/typec/port0/ /sys/class/typec/port0-partner/`.
- **`for d in /sys/bus/usb/devices/*/` silently skips every device.** mksh's glob
  with a trailing slash does not match a *symlink to* a directory, and every USB
  device is a symlink there — you only enumerate `usb1` / `usb2`. Use
  `ls -d /sys/bus/usb/devices/*-1`.
- **`cat` on `/sys/class/typec/**` is Permission denied** for the adb shell uid
  (SELinux, not file mode). The Type-C state therefore cannot be read directly:
  infer it from **directory presence** (`port0.0` = alt mode negotiated) and from
  DRM.
- **`dmesg` is Permission denied for shell** — kernel-side display events are
  visible only through sysfs deltas (`card1-DP-1/*`), never through dmesg.
- **A virtual display is not a sink.** The phone owns a 1920x1080 `overlay:`
  display with `FLAG_EXTERNAL_DEX_HOSTING` while casting / DeX-hosting. Reading
  "external display present" as success is wrong; `mHdmiPlugged` and
  `card1-DP-1/status` are the reliable flags.
- **Filtering logcat on "usb" is a trap**: it matches TerminalView key events and
  the SIOP thermal line's `USB:350`, which is a **temperature**, not a
  connection. 21 524 captured lines contained no DP / DeX / typec event at all.
- **`settings get system/dex_mode`-style keys do not exist** on One UI; the wrong
  namespace prints `Invalid namespace` and is easily misread as "not set".
- An **offline** `dumpsys tv_input` on the lab TV was **inconclusive** — and the
  TV was the wrong target anyway, the phone was never connected to it. That probe
  was a red herring; the transport flapping (`device offline` → reconnect) nearly
  cost more time than it earned.

## Tools built for this (in /root, every one starts with `trap '' 36`)

| script | what it does |
|---|---|
| `hdmi_probe.sh` | one-shot triage: transport, USB state, typec, DRM, props, logcat, battery |
| `hdmi_probe2.sh` | round 2: partner attrs, USB bus, packages, settings, SF/display greps |
| `hdmi_probe3.sh` | round 3: names the bus devices, reads the port and DRM connector properly |
| `hdmi_watch.sh [s]` | prints the **first** change in DP / altmode / hdmiplugged / usbpowered (90 s default) |
| `hdmi_sniff.sh [s]` | the strong one: 2×/s sysfs + host + µA sampling **while streamed logcat runs**, plus a before/after diff of the USB manager event log |

Re-run the whole diagnosis with:

```bash
bash /root/hdmi_probe3.sh && bash /root/hdmi_sniff.sh 120
```

## The fix

1. Buy a **small** C→HDMI dongle whose box says **"Samsung DeX"** / **DP Alt
   Mode** — Samsung's own, or a third-party that lists DeX compatibility.
   Multi-port docks are the failure zone: the RTL8153 in this one proves it is a
   data-first hub whose HDMI path is not a DP-Alt-Mode passthrough.
2. Or skip the cable entirely — **SmartView / wireless cast**; the lab TV and the
   phone are already on the same network.
3. When a working adapter is in, the phone raises a **"Samsung DeX"** prompt and
   the monitor becomes the screen. Nothing needs enabling first.

## Caveat

"S24 FE supports C→HDMI output" is **RECORDED**, not verified from a primary
spec source (web search was 402-unavailable in this lab; it came from
third-party compatibility sites and Samsung's S-line adapter documentation).
The diagnosis does not depend on it: the dock is proven never to request video,
so no amount of phone capability was being exercised.
