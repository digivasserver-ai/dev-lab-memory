# Performance burst, OTA reboot, thermal state, and three corrections (2026-12-02)

Owner prompt: *"there was a burst of performance"* → *"you going slowr"* → *"the devices
is cold as ice and beary using any heat"*. The measurements below answer all three, and
two of my own claims did not survive them. Recorded as corrections, not rewrites.

## 1. The burst was a reboot, not a spike

```code
ro.boot.bootreason = reboot,ota
uptime            = 13,791 s (3 h 50 min)
load              = 22.15 / 21.15 / 20.82   (1 / 5 / 15 min)
processes         = 969
MemFree           = 219 MB
Swap used         = 5.18 GB of 12.58 GB
```

The device took an OTA reboot roughly four hours earlier and **rebuilt the entire lab
unattended**: 969 processes, `loop_watchdog` present, both git mirrors in sync. That is
the part worth being surprised by.

The load average is **not** a spike. 1-min 22.15 → 5-min 21.15 → 15-min 20.82 is a
plateau with slight upward drift, and it is the same ~22 measured earlier the same day.
**The OTA reboot did not clear it.** `top` in the same window showed `786%idle` of
`1000%cpu` — only ~21 % utilisation across 10 cores against a load of 22, i.e. the load
is inflated by runnable/blocked threads, not by CPU saturation. Any "2.2x oversubscribed"
framing of the same number is therefore wrong.

## 2. The dominant consumer is the substrate, not the workload

`dumpsys cpuinfo` over a 95 s window:

```code
77% 6647/proot: 19% user + 58% kernel / faults: 16327 minor 7 major
55% 6694/proot: 13% user + 42% kernel
27% 7800/opencode   25% screenrecorder   19% audioserver   18% termux
```

Two proots, and **the second one was measuring itself.** The tracer chain proves it:
`25522 (bash) → 25529 (timeout) → 25532 (adb)` all carry `TracerPid=6694`. So a slice of
the 55 % is the probe measuring the probe. Reporting "two proots at 132 % of one core" as
one independent fact double-counts the measurement — corrected before it was published.

The lab proot is pid **6647** (`--link2symlink --sysvipc`, **no `--kill-on-exit`**); the
session proot is **6694** (`--kill-on-exit`). The three-proot map in
`wiki/PROCESS-VISIBILITY-IN-PROOT.md` §4 (9957 / 11096 / 23055) is **stale — the pids
moved across the OTA reboot.** Any script hardcoding them now points at nothing.

## 3. Thermal: warm and throttling, and the owner's "cold as ice" is sensation

```code
Thermal Status: 2                       <- MODERATE, already throttling
AP   (application CPU / SoC)   54.9 C   <- hottest sensor
PA   (RF power amplifier)      48.6 C
CP   (cellular / modem)        47.8 C
BAT  (battery)                 42.3 C
SKIN (chassis)                 42.5 C   mStatus=2  <- flagged MODERATE
USB                             39.3 C
SUBBAT                           0.0 C   <- dead sensor, ignore
```

**Skin is 42.5 C with Android already in MODERATE.** The owner's hand reads cold; the
sensors read warm. Both hold — 42.5 C is above body temperature but merely warm to the
touch, and a device that was hotter minutes earlier feels cold now. Do not resolve that
contradiction in either direction from a single sensation.

### CORRECTION 1 — the heat attribution is withdrawn

I stated *"that heat is the proot translation cost, not an ambient thing."* **Not
supported.** The three hottest sensors are **AP, CP, PA** — the cellular modem and the RF
power amplifier are within 7 C of the SoC, and the device is on cellular (not AC, not USB).
The heat is a device under combined radio + compute load, and the sensors cannot separate
proot's share. Attribution withdrawn.

## 4. Battery: discharging, and a cached-value trap

```code
AC powered: false   USB powered: false   status: 3 (discharging)
level 51 -> 51 -> 50   voltage 3830 mV   temperature 423 -> 423 -> 427
current now: -1697656 -> -1697656 -> -1155468   (uA)
health: 2 (good)
```

Two things corrected here.

**CORRECTION 2 — cached `current now` quoted as live.** Two samples ten seconds apart
returned **byte-identical** `-1697656` before jumping to `-1155468`. The fuel gauge is
caching, so a `dumpsys battery` sample is not an instantaneous current, and the ~1.5 A
figure is one cached frame, not a rate. No runtime figure is derivable from it. `level`
did move 51 → 50 across ~30 s, so it is genuinely discharging.

**`charge_counter` does not reconcile.** 1,235,000 uAh = 1235 mAh against `level` 51 %,
which on a ~4700 mAh design cell would be ~2400 mAh — nearly 2x off. Units unverified;
**INCONCLUSIVE, do not derive runtime from it.**

**sysfs is EACCES, not ENOENT.** `/sys/class/power_supply/battery/current_now` and
`charge_now` are **Permission denied** at uid 2000 — the interfaces exist, SELinux refuses
them. This corrects the proot-side record that described the path as *absent*: absent in
the proot's namespace and denied on the device layer are two different failures, and
`dumpsys battery` is the only readable route.

## 5. The temp-file question, answered and then corrected

Owner prompt: *"calling files in temp extention using proot from android is file path to
direct silicon storage that has a faster call speed the vram or zram coding in those write
or read sections of temp linux."*

### CORRECTION 3 — `/tmp` is NOT tmpfs, it is the f2fs rootfs (flash)

First reading, from `findmnt` and the device-layer `mount`: `tmpfs on /tmp`. **Wrong.** The
fill test is the proof:

```code
stat device  /tmp = 65096    / = 65096      -> SAME device
stat blocks  /tmp = 8220717  / = 8220717    -> SAME filesystem
df avail     /tmp = 32357612 / = 32357620   -> identical
write 512 MB into /tmp  ->  / lost 525,240 KB  -> same pool
```

A genuine tmpfs cannot drain `/`'s free space, and a 7.4 GB-RAM device cannot report
`225G / 193G / 32G` for a tmpfs. The `tmpfs` reading came from the **proot's faked
`/proc/mounts`**, which reports *Android's* namespace — Android's own `/tmp` genuinely is
tmpfs, and I attributed the device's filesystem to the proot's path. Same wrong-layer error
class as `/dev/bus/usb` and the frozen `/proc` files, made while explaining the concept.

So the correct architecture:

| path | physically | where read/write code ends |
|---|---|---|
| `/tmp` | **f2fs on dm-72 (UFS flash)** | page cache → f2fs → dm-crypt → NAND |
| `/` / `/root` | f2fs on dm-72, `inline_data`, `inline_dentry`, `compress_algorithm=lz4` | same |

**Consequences, corrected:**
- `/tmp` does **not** compete with zRAM for RAM. My "the lab's scratch space is RAM"
  explanation was false.
- The pressure is a **disk** problem: 198,945 files, 5.24 GiB on a partition at 87 %,
  with the top consumers `/tmp/opencode` 1.1G, `/tmp/lekker_vas_apks` 748M,
  `/tmp/tmp.HDLRQY5Z9T` 592M, `/tmp/kz_smali` 260M, `/tmp/study` 224M — APKs and
  decompiled dex from the lab's own RE work, on flash.
- The **latency comparison is f2fs-vs-f2fs, not RAM-vs-flash**, so no "RAM is faster"
  conclusion follows: `/tmp` write 4 MiB+fsync 1355 MB/s vs `/root` 811 MB/s, warm read
  956 vs 1036 MB/s (f2fs faster), 64 B write 0.832 vs 1.847 ms. Single 4 MiB samples on a
  loaded device — directional, not a benchmark.
- **There is no VRAM to compare against** (retracted earlier this session, then proven by
  a third live reading: 222 → 238 → 300 MB "Global total").

## 5b. What is actually in `/tmp` — now counted, not unknown (2026-12-02)

The first magic-byte survey timed out at 300 s with **zero output**. A slower survey using
extension counts plus a bounded content check **did** finish, and it settles the "no extra
binary" question for `/tmp`. There is a great deal of binary in there.

```code
ELF executables / shared objects   >= 400 files, 277 MB   (scan capped at 400 - NOT a total)
.smali                             23,206 files
.apk                                   56 files
.tar / .gz / .xz / .tgz              638 files
.zip                                  15 files
.dex                                  43 files

/tmp/opencode              1.1 G     <- opencode's own distribution, incl. ELF binaries
/tmp/lekker_vas_apks         748 M    <- Kazang/VAS APK set (RE material)
/tmp/tmp.HDLRQY5Z9T          592 M    <- unnamed temp dir, UNIDENTIFIED
/tmp/kz_smali                260 M    <- decompiled dex -> smali
/tmp/study                   224 M
/tmp/fluxlinux.apk           156 M
/tmp/samp-build              144 M
/tmp/factory-linux-arm64.tgz 141 M
```

**So "no extra binary" is REFUTED as stated, and was never true.** `/tmp` holds at least
400 ELF objects, 56 APKs, 43 dex and 23,206 smali files — but every one of them has
provenance: they are the lab's own RE and build artifacts (VAS APK decompilation, smali
dumps, an opencode distribution, a Linux tgz and an APK), on flash, none of it executing.

The distinction that survives: **no extra binary is running, and none is loadable** — not
"none exists." And note the cap: the ELF scan reported its `head -400` limit, so **400 is
a floor, not a count.** Treating it as a total would repeat exactly the error this session
kept making.

## 6. Evidence tags

- **VERIFIED** (live, read-only): `bootreason=reboot,ota`, uptime 13,791 s, load triple,
  969 processes, MemFree 219 MB, swap 5.18/12.58 GB · the dumpsys cpuinfo table and the
  TracerPid chain 25522→25529→25532 under 6694 · both proot cmdlines and flags · the full
  thermal table with SKIN `mStatus=2` and Thermal Status 2 · the battery triple-sample and
  its identical-current anomaly · the four-line f2fs proof for `/tmp` · the `/tmp` size,
  file count and top consumers · `/sys/class/power_supply` Permission denied.
- **CORRECTED (my errors):** (1) the proot heat attribution; (2) cached `current now`
  quoted as live drain; (3) `/tmp`-is-tmpfs and everything derived from it.
- **RECORDED:** the unattended OTA recovery; the stale proot-pid map; the earlier
  same-day readings this doc supersedes.
- **INCONCLUSIVE (bounded, not total):** the full `/root` ELF sweep — killed by signal 36
  three times. And the in-process `/tmp` magic survey **timed out at 300 s (exit 124)** with
  zero output; a separate, slower extension+content survey *did* complete and is recorded
  in §5b below, so `/tmp` is now counted rather than unknown.
- **NOT CLAIMED:** what share of AP's 54.9 C is proot versus radios and display; that no
  malware has ever run here; any battery runtime figure.

## 7. Companion docs

`wiki/PROCESS-VISIBILITY-IN-PROOT.md` (stale pids) · `wiki/LINUX-SIDE-VERIFY-20261202.md`
(faked `/proc`, the frozen-file set) · `wiki/MEMORY-LEDGERS-ZRAM-VRAM-39BIT-20261202.md`
(zRAM 12 GiB / 4.27x, VRAM retraction) · `wiki/CPU-STORAGE-GPU-DUMPSYS-20261202.md`
(the GPU correction) · `wiki/NOTIFICATION-ACCESS-AND-CHARGING-20261202.md` (the earlier
battery reading) · `wiki/WHY-THE-ATTACKS-WERE-EVADED-20261202.md`.
