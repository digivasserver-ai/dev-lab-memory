# Android↔Proot architectural seam map

VERIFIED read-only probe batch 2026-12-02 09:5xZ (adb transports emulator-5554 USB + 192.168.1.68:44913 wireless). Identity = ro.product.device (r12s), never the transport name.

## 1. The seam's two sides (VERIFIED)

| dimension | proot side (this terminal) | Android device side (via adb) |
|---|---|---|
| arch / kernel | aarch64, Linux 6.17.0-PRoot-Distro | SM-S721B / r12s, Android 17 / SDK 37, Exynos 2400 erd9945 |
| uid context | proot uid 0 (unprivileged inside proot) | adb shell uid=2000(shell), SELinux u:r:shell:s0 |
| ADB transports seen | n/a (proot is the ADB client host) | emulator-5554 (USB) + 192.168.1.68:44913 (wireless, rotating) |
| device serial | — | R5CY63RDARF (matches adb_main.sh SERIAL) |
| adb binary | /usr/bin/adb, 37.0.0p1-android-tools, aarch64 ELF | adbd running, sys.usb.config=mtp,adb, adb_enabled=1 |

## 2. What crosses the seam cleanly (adb → device, VERIFIED)

- `adb shell dumpsys battery` → level 90, health 2, temperature ~40°C, status 3 (snapshot; AC online, voltage 4389 mV). Broadcast logcat showed level 91 / status 2 (charging) at 09:57 — minor intra-batch drift, not a contradiction.
- `adb shell pm list packages -3` → 253 third-party packages (current count; recorded baseline was 246 @ 2026-11-30 → +7 drift, expected as packages are added).
- `adb shell settings get global nfc_on` → `null`. Consistent with RECORDED knowledge (wiki/NFC-DEVICE-CAPABILITY-20261129.md): `settings get global nfc_on` is null; dumpsys nfc is authoritative. NFC was enabled via `cmd nfc enable-nfc`.
- `adb shell getprop ro.build.version.release` → `17`.
- `adb shell id` → `uid=2000(shell)` + full group list, identical on both transports.

Both transports return identical `ro.product.device=r12s`, `ro.product.model=SM-S721B`, `ro.build.version.sdk=37`. `emulator-5554` is the **phone on USB**, not an emulator — confirmed via matching serial R5CY63RDARF and identical property set.

## 3. What the seam blocks on the proot side (VERIFIED denial)

- `/proc/net/tcp` → Permission denied (cat). This is why proot-side `ss`/`lsof` return empty, not zero; network attribution must go device-side via `pm list packages -U` + adb.
- `/dev/bus/usb/` → Permission denied (ls), even as uid 0. termux-usb is a dead end (`app_process: Operation not permitted`). USB host role is invisible from the proot.
- `/proc/uptime` → `124.08 1164.47` — proot-internal uptime, NOT device uptime. Frozen/static proot value (byte-identical across sleeps per wiki/PROCESS-VISIBILITY-IN-PROOT.md); real device uptime ≥ ~6h from process starttime.
- `/proc/stat` → frozen static file in proot (claimed; consistent with /proc/uptime behavior).
- Process visibility: proot scan sees 115 procs, all uid u0_a10386 (Termux), zero from uid 0/1000/2000/9999 — `hidepid=invisible` + per-app mount namespace make the device process list structurally invisible.
- termux-api IPC blocked: `termux-clipboard-get` dies at `exec /system/bin/app_process: Operation not permitted`.

## 4. The resolver layer (RECORDED, not re-probed)

- `/root/adb_main.sh` matches transports on `product:r12s`, SERIAL=R5CY63RDARF, 8s budget, `trap '' 36`, three strategies (connected transport → mDNS → last posted endpoint in /root/adb_endpoint.txt). Never hardcodes the rotating wireless IP:port.
- `/root/adb_tv.sh` targets `192.168.1.12:5555` (Changhong TV, serial G99GLO0CHOD00138042) — the TV, NOT the phone; never the default ADB target. (192.168.1.12 is the TV per wiki/PYBRIDGE-ADB-WORKAROUND.md correction.)

## 5. Drift vs recorded baselines (INCONCLUSIVE → needs a refresh if relied on)

| item | recorded | current probe | status |
|---|---|---|---|
| 3rd-party packages | 246 (@2026-11-30) | 253 | drifted +7; re-run /root/list_apps.sh if an exact inventory is needed |
| battery level | 51% (@2026-11-30) | 90 | drifted; expected (charging via AC) |
| battery temp | 44.8°C health=overheat (@2026-11-30) | ~40°C | drifted; expected over time |

## 6. Seam rule (derived)

The proot can **query** device truth through adb (dumpsys, pm, settings, getprop, input, screencap) but cannot **introspect** the device natively — no /proc/net/tcp, no /dev/bus/usb, no real process list, no real uptime, no termux-api. Anything the seam map asserts about device runtime state must cite an adb crossing or a dumpsys, never a proot-side /proc read.

Open: no new opens. This is a read-only map; no devscope gate needed.