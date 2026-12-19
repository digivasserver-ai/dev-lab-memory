# Lab look-around — device + fleet snapshot (2026-12-19 ~06:00Z, read-only)

Owner asked "take a look around". One batched read-only pass: `/root/bin/lab_v`, then two
batched `adb shell` probes over the resolved wireless transport (`/root/adb_main.sh --target`)
and a local git read. Nothing changed on the device or in the lab.

## 1. Lab vitals (VERIFIED — `/root/bin/lab_v`, 2026-12-19 05:59Z)

| surface | state |
|---|---|
| services | **44/44 up** (loop_watchdog --status) |
| memory v3 | OK — cycle **19037**, strategy **rosette** |
| mirrors | OK — both at HEAD (`memory_sync.sh` check, not a tracking-ref read) |
| library base | OK — 127.0.0.1:8794 up |
| gitops | 101 repos, 15 dirty, 3 unpushed — **inventory is 8h00m old** |
| memory head | `e42bf8ef6` "audit github_sync" |

Recent wiki docs landed earlier today (read, not re-tested): `PURESHELL-BATCH0-1-20261219.md`
(commits `ae359fa`, `d9b0209`), `STARTUP-APPLICATIONS-ANSWER-BANK-20261219.md`,
`CONNECTIVITY-FLAP-VHOSTS-VPN-20261219.md` (Wi-Fi network-agent re-creation 00:11:34Z).

## 2. Device identity (VERIFIED — `adb shell getprop`)

- `ro.product.device` = **r12s** (SM-S721B), Android **17 / SDK 37**
- build **S721BXXSGEZK1** — same OTA build recorded 2026-12-05 (`DEVICE-OTA-MID-SESSION-20261205.md`)
- fingerprint `samsung/r12sxxx/r12s:17/CP2A.260605.016/S721BXXSGEZK1:user/release-keys`
- kernel `6.1.162-android14-11`
- `ro.boot.bootreason` = **shutdown,userrequested** (last boot was a user-requested shutdown)
- uptime **42 839.92 s = 11 h 54 m** — so boot was ~18:10 local yesterday (device clock UTC+2)

## 3. Load, memory, swap (VERIFIED — one batched `adb shell`, one sample)

- loadavg **19.41 / 19.87 / 20.68**, runnable 5 / 5775 threads
- MemTotal 7 397 716 kB · MemFree 242 696 kB (~237 MB) · **MemAvailable 1 709 408 kB (~1.63 GiB)**
- SwapTotal 12 582 908 kB · SwapFree 6 092 820 kB → **~6.19 GiB swapped out** (was 4.44 GiB on 2026-12-02)
- zram: `disksize` 12 884 901 888 (12 GiB) · orig 6 644 494 336 → compr 2 114 950 367 = **3.14x** ·
  mem_used_total 2 199 154 688 (2.05 GiB) · peak 3 395 366 912 (3.16 GiB)
  - vs 2026-12-02 record (4.27x, 1.16 GiB resident, 1.65 GiB peak): swap footprint roughly +40%,
    compression ratio lower. **One sample — not a trend** (the zram ratio already drifted before).

## 4. CPU caps — still partial and unequal (VERIFIED — sysfs, same probe)

| cluster | scaling_max | cpuinfo_max | ratio | cur |
|---|---|---|---|---|
| cpu0 | 1 728 000 | 1 959 000 | 88% | 400 000 |
| cpu4 | 2 304 000 | 2 592 000 | 89% | 2 304 000 |
| cpu7 | 2 592 000 | 2 900 000 | 89% | 672 000 |
| cpu9 | 2 592 000 | 3 110 000 | 83% | 672 000 |

Neither pinned at 1.44 GHz nor at full max — consistent with the oscillating-cap finding
(`METRICS-COLLECTOR-AND-CAP-OSCILLATION-20261205.md`). **A timestamped sample, not a state.**

## 5. Battery + thermals (VERIFIED — `dumpsys battery` / `dumpsys thermalservice`)

- level **56%**, status 3 **DISCHARGING**, health 2 GOOD, battery temp **41.9 °C**, AC/USB/wireless all false
- device's own battery-change log (local clock UTC+2): **73% at 07:15 → 56% at 08:00 = 17 pts in 45 min**,
  `current_avg` between about −640 mA and −1 499 mA — heavy awake drain
- Thermal Status **2 (MODERATE)**; AP 49.0–51.2 °C, CP 43.6–45.4, PA 43.8, SKIN 42.0 (mStatus=2), BAT 39.2–41.9

## 6. Foreground + top RSS (VERIFIED — `dumpsys window`, `ps -A -o PID,USER,RSS,NAME`)

- **Awake**; `mCurrentFocus` = **SmartCapture** window; `mFocusedApp` = com.termux/.app.TermuxActivity
- top RSS: **smartcapture 654 952 kB (pid 10086, u0_a242) — #1 consumer** · system_server 211 756 ·
  systemui 146 436 · opencode 133 816 (29913) · com.termux 88 164 · scpm 84 036 · gms 76 176 ·
  opencode 70 320 (29709) · media provider 67 396 · shizuku_plus_server 65 268 (shell) ·
  sdk.ocr 60 532 · externalstorage 57 760
- `/data` (dm-72): **191G / 224G used, 33G avail, 86%**

## 7. Mirror-ref caveat (RECORDED — local read only, not a parity verdict)

A local `for-each-ref` read at 05:59Z had `master` 3671b83e9, `origin/master` 2 behind,
`gitlab/master` 1 behind — **stale tracking refs**, not divergence (the mapper commits every 30 min;
`lab_v` reported mirrors OK against the remotes). A parity claim needs a fetch/API read; none made.

## Open / INCONCLUSIVE

- Whether the ~22%/h drain is normal for this workload — would need a series (the metrics collector's CSV)
  with the screen on/off distinguished.
- Whether the swap growth (4.44 → 6.19 GiB) is a trend or a diurnal swing — needs repeated samples.
- gitops inventory (15 dirty, 3 unpushed) is 8h old — `bin/gitprofile_check` re-run would refresh it.
- Who/what started SmartCapture (pid 10086) — NOT investigated beyond the focus window.
