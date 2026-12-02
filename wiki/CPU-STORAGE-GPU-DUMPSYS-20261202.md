# CPU / storage / GPU — live dumpsys (2026-12-02)

Owner token: *"dumpsly on cpu and atorage and gpu"*. `dumpsys cpuinfo`,
`dumpsys diskstats` and `dumpsys gpu`, read live on `r12s` (uid 2000). Read-only;
nothing changed. Companion to `DEVICE-ARCHITECTURE-AARCH64-20261202.md`.

## 1. CPU — the load is saturated, and the lab's own proot is the top consumer

```
Load: 22.22 / 23.18 / 22.4                 (1 / 5 / 15 minute)
CPU usage from 48031ms to 41384ms ago:
  81% 25653/proot: 22% user + 59% kernel / faults: 493 minor 13 major
  21% 1113/audioserver
  19% 25536/com.samsung.android.app.smartcapture:screenrecorder
  17% 1058/android.hardware.audio.service
  16% 1479/system_server
  11% 2337/com.android.systemui
  10% 1326/media.swcodec
  10% 27836/opencode
 9.1% 25736/proot
 7.5% 6427/pulseaudio
   6% 24104/bash: faults 8901 minor 2 major
 3.7% 29888/openclaw: faults 808 minor 1676 major
 1.5% 6821/ollama: faults 662 minor 1174 major
```

Two things matter here, and the second is the one the lab has been feeling:

- **Load average ~22 on 10 cores.** That is 2.2x oversubscribed. The device is not
  idle; it is saturated. With every cluster capped at 1.632-1.728 GHz (see
  `DEVICE-ARCHITECTURE-AARCH64-20261202.md` §4), each core is doing more than twice the
  work at roughly half its hardware rate.
- **`proot` (pid 25653) is the single largest consumer at 81%, and 59 of that 81
  percentage points are kernel time.** Proot's syscall translation is the cost. The lab's
  whole compute model — a Linux userspace reinterpreting syscalls over ptrace on a
  capped phone — is itself the dominant load on the phone. The two proot entries together
  are ~90% of one core's worth of capacity.

Secondary but notable: `bash` shows 8,901 minor faults (memory churn), and `openclaw` and
`ollama` both show **over 1,000 major faults** — meaning they are hitting disk for pages,
i.e. the zram is not holding their working set. A screen recording
(`smartcapture:screenrecorder`) was running during the sample, which is consistent with
the earlier Gemini-Live / screen-record pipelines.

## 2. Storage — 14% free, and app *data* is the consumer

```
Latency:               3ms [512B Data Write]
Recent Disk Write Speed: 24464 kB/s
Data-Free:    34,924,608K / 235,223,020K  = 14% free   (~34.9 GB free of 224 GB)
System-Free:           0K /   7,624,756K  =  0% free
Metadata-Free: 27,188K / 63,488K          = 42% free
File-based Encryption: true
```

| category | size |
|---|---|
| **App Data Size** | **125,858,061,018 (125.8 GB)** |
| App Size | 48,039,550,464 (48.0 GB) |
| App Cache Size | 6,951,312,896 (6.95 GB) |
| System Size | 34,009,534,464 (34.0 GB) |
| Other Size | 9,918,480,384 (9.9 GB) |
| Photos | 1,050,148,864 (1.05 GB) |
| Videos | 1,378,168,832 (1.38 GB) |
| Audio | 36,720,640 (36.7 MB) |

**App *data* (125.8 GB) is 2.6x the size of the apps themselves (48 GB).** Whatever is
filling this device, it is not installed APKs — it is per-app data and cache. 6.95 GB of
that is cache, which is reclaimable in principle without losing anything. The `/system`
partition at 0% free matches the STORAGE_MAP scan (100% used) and is expected for a
read-only system partition.

Mount state: single emulated volume `emulated;0` on `/storage/emulated/0`,
`type=EMULATED`, `state=MOUNTED`, `mSubSystem=fuse`, `mountUserId=0`, PRIMARY and
VISIBLE_FOR_WRITE. So the shared storage is FUSE — not a raw block mount — which
consistent with `wiki/METADATA-TIER.md` recording that the external USB volumes cannot be
a tier.

One incidental observation from the same dump's package list: `com.digivas.connect.debug`
is present. So the Digivas Connect rebrand **is installed on this device** in its debug
form, which sharpens the GitHub audit's finding — the flagship card links to a repo that
does not exist, but the artifact itself runs. (The full package list is not reproduced
here; it is several hundred identifiers and nothing in it is evidence beyond this point.)

## 3. GPU — partially characterized, still not named

This is the first real GPU reading the lab has, and it closes part of the long-standing
`GPU UNCHARACTERIZED / INCONCLUSIVE` note.

```
Stable Game Driver: unsupported
Pre-release Game Driver: unsupported
Memory snapshot for GPU 0:
  Global total: 249585664                     (~238 MB)
  Proc 9990 (launcher)  total: 58286080        (~55.6 MB)  <- largest
  Proc 1120 (surfaceflinger) total: 39731200
  Proc 1479 (system_server)    total: 33693696
  Proc 25536 (screenrecorder)  total: 24576000
  Proc 1120, 4302, 10688, 10762, 9454, 13726, 25485, 32377 ... (12 processes total)
driverPackageName = system
driverVersionName = (empty)
driverVersionCode = 0
glLoadingCount = 0
glLoadingFailureCount = 0
```

What is now known:
- the device exposes **GPU 0**, and `dumpsys gpu` reports a **~238 MB "Global total"**
  that is **driver-internal accounting, NOT a VRAM capacity** — see the CORRECTION
  below; quoting it as VRAM was a mistake this doc made first;
- the GL/Vulkan driver is the **system driver** (`driverPackageName = system`), version
  name empty, code 0;
- **neither a Stable nor a Pre-release Game Driver is supported** — there is no updatable
  driver, so this GPU cannot be upgraded or swapped for a development driver;
- `glLoadingCount = 0` and `glLoadingFailureCount = 0` — no GL driver loads or failures
  recorded in the current boot.

What is **still** unknown, and it is the part the lab wanted: **the GPU's identity.**
Nothing here names the make or model — no `Xclipse`, no vendor string. Reading the
part number would need the device tree's GPU node or the kernel's DRM driver name, both
of which need root or a sysfs path that uid 2000 cannot read. So the finding is:
*characterized (driver posture, no game driver) but UNNAMED and with NO SEPARATE VRAM
LEDGER.* The honest verdict moves from `UNCHARACTERIZED` to `UNNAMED`.

Note the launcher (`com.sec.android.app.launcher`) is the single largest GPU memory
consumer at 55.6 MB — more than surfaceflinger. That is worth remembering before any
"the launcher is cheap" assumption.

## Evidence tags

- **VERIFIED** (2026-12-02, live read-only): the load averages; per-process CPU table
  including proot at 81% (59% kernel); diskstats latency/write-speed/free-space table;
  every category size; the mount/volume state; GPU 0's memory total and all 12 per-process
  figures; both game-driver postures; the driver identity fields; `com.digivas.connect.debug`
  present in the package list.
- **UNVERIFIED:** the GPU's make and model — no readable interface exposed it.
- **INFERENCE, flagged as such:** that the 125.8 GB of app data is data-and-cache rather
  than apps — supported by 48 GB of App Size and 6.95 GB of named Cache Size, but the
  split between the two inside the 125.8 GB figure is unknown.
- **NOT CHECKED:** which app owns the 125.8 GB (a per-app data dump would need a
  different probe, and `diskstats` gives only the aggregate sizes); whether the high load
  was sustained or was the screen-recording window only — one sample of a 6.6-second
  measurement cannot distinguish **a sustained load from a spike**, and per
  `SM-S721B-TUNING.md` §5 a single sample measures contention.
- **CORRECTION to my own draft:** the first version of this doc ended with a
  "root-cause note" claiming that the owner's token *"dumpsly on cpu and atorage and
  gpu"* replaced the earlier *"the data on the binary layer in the silicon"* line, and
  that *"batery charge notificatiom"* was the battery question. That is **not supported
  by any evidence** — those are separate owner tokens with no confirmed lineage, and I
  asserted a narrative without probing for it. Removed. The tokens are treated as
  independent requests, which is all that can be established.
## CORRECTION (2026-12-02, later the same day) — "~238 MB of global GPU memory" is RETRACTED

The original §3 above read the `dumpsys gpu` "Global total: 249585664 (~238 MB)" as the
GPU's memory and called the GPU "partially characterized" on the strength of it. **That
reading is wrong and this section corrects itself.**

`wiki/MEMORY-LEDGERS-ZRAM-VRAM-39BIT-20261202.md` (same day, measured live) establishes:

1. **The number moves across reads.** It was 249,585,664 B on one reading and ~222 MB on
   another a few minutes later. A capacity does not move.
2. **Its per-process list is not a memory map.** It counts `magisk`, `shizuku` and
   `permissioncontroller` — processes with `createdGlesContext=0`, i.e. no GL context at
   all. It is driver bookkeeping, not allocation.
3. **There is no dedicated VRAM on this device.** The authoritative figure is
   SurfaceFlinger's **"Total imported by gralloc: 146211.00 KiB" = 143 MiB**, drawn from
   **system RAM**. The GPU has no separate memory ledger; `dumpsys gpu`'s total is not one.

So the correct statement is: **the GPU is UNNAMED (no make/model exposed at uid 2000) and
has NO dedicated VRAM — its graphics memory is gralloc allocations out of system RAM.**
The ~238 MB figure is retained here only as evidence of what the driver reports, never as
a capacity.

Confirmed the same day: `/dev/dri/card0`, `card1`, `renderD128`, `renderD129` exist
(major 226); Vulkan 1.3 with 44 clean loads; both Game Drivers unsupported; devfreq nodes
`mif`, `int`, `intcam`, `disp`.

**NOT CLAIMED:** the GPU's make or model. Still UNVERIFIED — no readable interface
exposes a vendor string, and it is not guessed.
