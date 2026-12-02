# SM-S721B TUNING — measured benchmark + memory profile for the lab phone

**VERIFIED 2026-11-11** on `SM-S721B` (Galaxy S24 FE), SoC `s5e9945` (Exynos 2400).
Every number here came out of `/root/devlab_bench/run_bench.sh` on this handset.
Where a value could not be measured, this page says so instead of guessing.

## 1. The result that matters: the 2 GB zram cap is not in effect

```
cat /sys/block/zram0/disksize        -> 6442450944          (6.00 GiB)
cat /sys/block/zram0/mem_limit       -> Permission denied   (root only)
zram0/mm_stat field 4 (mem_limit)    -> 0                   = UNLIMITED
grep SwapTotal /proc/meminfo         -> 6291452 kB          (6.00 GiB)
```

`mem_limit = 0` means unlimited. Whatever the tuning app reported, the kernel never
received a cap. VERIFIED from three independent sources: `mm_stat` field 4, `SwapTotal`,
and `disksize`. Re-checked again after a device reboot — unchanged.

### And `mem_limit` is the wrong knob for saving RAM

`mem_limit` caps how much RAM zram may occupy for *compressed* pages. At the measured
**3.34x-3.69x** ratio, a fully-used 6 GiB swap compresses into `6 / 3.34 ≈ 1.80 GiB` of
RAM — already under a 2 GiB budget. Measured peak `mem_used_max` has been **898 MiB and
1059 MiB** on two samples.

So a 2 GiB `mem_limit` is a safety rail *above* the natural ceiling and will essentially
never bind. **To actually spend less RAM on zram you lower `disksize`, not `mem_limit`.**

## 2. The CPU is capped at 46% of its hardware maximum (VERIFIED)

```
cat /sys/devices/system/cpu/cpufreq/policy9/scaling_max_freq  -> 1440000
cat /sys/devices/system/cpu/cpufreq/policy9/cpuinfo_max_freq  -> 3110000
cat .../policy9/scaling_available_frequencies
  672000 768000 ... 1440000 ... 2976000 3110000
```

**All four clusters report `scaling_max_freq = 1440000`**, including the A520 cluster
whose own hardware maximum is 1 959 000. One uniform cap across clusters of different
capability is a *policy* cap, not a thermal one.

- Sampled every 0.5 s across a full 10-thread run: cpu9 **never left 1440000**.
- Screen was ON (`mWakefulness=Awake`, `mScreenOn=true`), so this is **not** the usual
  screen-off clamp.
- The obvious suspect is Samsung Device care → Processing speed
  (`settings global restricted_device_performance = 1,1`). **It is not controlled by that
  key alone:** setting it to `0,0`, waiting 3 s and re-reading still showed `1440000` on
  every policy. The key was then reverted to `1,1`. The cap is enforced by a Samsung
  service, so lifting it needs the UI (Device care → Battery → Processing speed →
  High/Maximum), not a settings write.

**Consequence for every number below:** 476 Mops/s at 1.44 GHz is ≈3.0 cycles per
dependent multiply-add, which I then attributed to the Cortex-X3's multiply latency. **REFUTED 2026-12-02:** the MIDR on this device reads `0x410fd821` for cpu9 = part `0xd82`, and the kernel's own table (`arch/arm64/include/asm/cputype.h`) gives `ARM_CPU_PART_CORTEX_X3 0xD4E` and `ARM_CPU_PART_CORTEX_X4 0xD82`. So the prime core is a **Cortex-X4** (ARMv9.2 — the Features line carries `sve2 svei8mm svebf16 bf16 i8mm dgh wfxt`, which X3/A715 do not have). A latency measurement was weaker evidence than the register. The silicon is
fine; the clock is restricted. Roughly **2.2x of single-core throughput is sitting
unused** — but raising it means more heat and battery drain on a phone that is already
being force-stopped and rebooted, so it is documented, not enabled.

## 3. Hardware, as measured

| property | value |
|---|---|
| SoC | `s5e9945` Exynos 2400, 10 cores |
| cluster 0 | 4x Cortex-A520 (0xd80), hw max 1.959 GHz, cap = **timestamped, see note** |
| cluster 1 | 3x Cortex-A720 (0xd81), hw max 2.592 GHz, cap = **timestamped, see note** |
| cluster 2 | 2x Cortex-A720 (0xd81), hw max 2.900 GHz, cap = **timestamped, see note** |
| cluster 3 | 1x **Cortex-X4** (part 0xd82), hw max 3.110 GHz, cap = **timestamped, see note** |
| governor | `energy_aware` (all clusters) |
| MemTotal | 7 397 720 kB (7.06 GiB usable) |
| zram | **12.00 GiB** `disksize` (was recorded as 6 GiB — stale), `lzo [lzo-rle] lz4 zstd`, 4.32 GiB orig -> 1.09 GiB compressed (4.27x), 1.16 GiB resident; 4.44 GiB currently swapped |
| build reports | Android **17** (MEMORY-CORE says 16 — live `ro.build.version.release` wins) |

## 4. CPU throughput (VERIFIED)

| metric | best-of-3 run | earlier single pass |
|---|---|---|
| single-thread integer (X3) | **476 Mops/s** | 505 Mops/s |
| single-thread FP (mul+add) | **715 MFLOPS** | 764 MFLOPS |
| integer across 10 threads | **2 958 Mops/s** | 3 567 Mops/s |
| scaling 1 -> 10 | **6.21x** | 7.07x |

That ~6% spread is contention, not silicon: the same binary, same pinning, minutes apart.
The 6.21x-7.07x scaling (never 10x) is the A520 cluster — four small cores add far less
than four big ones, so any tuning assuming "10 cores = 10x" is wrong on this chip.

## 5. Memory bandwidth (VERIFIED, pinned to the X3, best of 3 passes)

| working set | read GB/s | write GB/s | copy GB/s |
|---|---|---|---|
| 4 KiB | 44.99 | 44.63 | 44.89 |
| 16 KiB | 45.02 | 45.46 | 44.75 |
| 64 KiB | 45.08 | 45.62 | 44.00 |
| 256 KiB | 44.17 | 45.80 | 37.76 |
| 1 MiB | 44.73 | 44.67 | 34.65 |
| 4 MiB | 44.88 | 35.86 | 24.44 |
| 16 MiB | 40.91 | 28.34 | 17.00 |
| 64 MiB | 41.06 | 27.31 | 14.51 |

Cache-resident throughput saturates near **45 GB/s**; DRAM streaming lands around
**41 GB/s read**, and copy falls to **14.5 GB/s** at 64 MiB because a copy is a read plus
a write competing for the same bus.

## 6. Memory latency — the real hierarchy (VERIFIED, best of 3)

Dependent-load pointer chase over a **Fisher-Yates permutation**, so every load depends on
the previous one and the hardware prefetcher cannot help.

| working set | latency | tier |
|---|---|---|
| 4 KiB | 2.83 ns | L1 |
| 16 KiB | 2.81 ns | L1 |
| 64 KiB | 2.82 ns | L1 |
| 256 KiB | 6.46 ns | L2 |
| 1 MiB | 9.88 ns | L2 |
| 4 MiB | 27.24 ns | L3 |
| 16 MiB | 100.06 ns | DRAM |
| 64 MiB | 166.80 ns | DRAM |

**The spatial knee is ~16 MiB** — above that working set you pay full DRAM latency
(100-167 ns). That is the number that decides whether a working set is cache-friendly here.

## 7. The cost of anonymous memory (VERIFIED)

Dirty N MiB of fresh `mmap`, measuring fault + allocation throughput:

| dirty MiB | sec | GB/s | ns/page | MemAvailable before |
|---|---|---|---|---|
| 256 | 0.116 | 2.31 | 1 773 | 2 040 MiB |
| 512 | - | - | - | 2 018 MiB (**refused: OOM risk**) |

The test **refuses to run** when `MiB > MemAvailable - 1536`, because forcing an OOM would
kill the 17 supervised services and invalidate the measurement. That refusal is a feature:
it is why the table sometimes has a missing row instead of a bogus one.

## 8. Swap activity is a real drain, not a steady state (VERIFIED)

| sample | swapin pages/s | swapout pages/s | major faults/s |
|---|---|---|---|
| pass 1 (post-boot, cold services) | 404.8 | 0.0 | 452.5 |
| pass 2 (stack up, services restarted) | **1 709.8** | **194.2** | **1 737.0** |

Read-back far exceeding write-out is a **drain**: pages written to zram earlier are being
faulted back while little new is evicted. Both samples followed heavy service churn. Treat
these as busy-system numbers, not idle baselines — a warm idle sample is still needed
before acting on `swappiness`.

> **Trap:** proot's `/proc/vmstat` is a **fake static file** bind-mounted by proot-distro
> (`sysdata/vmstat:/proc/vmstat`), exactly like `/proc/uptime`. It permanently reports
> `pswpin 0 pswpout 0` while the device reported `pswpin 1236016` at the same moment.
> **Every swap counter must be read over adb, never from inside proot.** Same for
> `/proc/uptime`, `/proc/stat`, `/proc/loadavg`.

## 9. Codec ratios on real lab bytes (VERIFIED, userspace)

8 MiB of `/root/.local/share/opencode/opencode.db`:

| codec | ratio | encode MB/s |
|---|---|---|
| zstd -1 | 3.991x | 25.4 |
| zstd -3 | 4.569x | 25.2 |
| gzip -1 | 3.549x | 25.2 |
| xz -1 | 4.919x | 17.2 |

**Honest limitation:** only `zstd` has a userspace binary in this proot. **lzo, lzo-rle and
lz4 are not measurable here at all** — no `lz4`/`lzop` binary and no python binding. The
authoritative lzo-rle figure is therefore the kernel's own counter, which measures real
swapped pages rather than a file:

| sample | orig | compressed | ratio |
|---|---|---|---|
| early | 2.43 GiB | 675 MiB | **3.69x** |
| mid | 2.40 GiB | 683 MiB | **3.59x** |
| later (more churn) | 3.29 GiB | 1 008 MiB | **3.34x** |

The ratio drifts with workload, so treat **3.34x-3.69x** as the honest range. It is a
different workload from the codec table (anon pages vs a SQLite file), so that comparison
is directional, not exact. Both still point the same way: zstd beats gzip and beats the
measured lzo-rle.

## 10. Recommendations

`/root/devlab_bench/tune_s721b.sh --check` prints this live and marks each knob
OK / DIFF / **UNREADABLE** (a root-gated knob is never reported as "default").

| knob | recommend | why |
|---|---|---|
| `zram0.disksize` | keep 6 GiB | 6 GiB / 3.34 = 1.80 GiB of RAM worst case, inside a 2 GiB budget |
| `zram0.mem_limit` | 2 GiB | rail above the 898-1059 MiB observed peak; it will not bind in normal use |
| `zram0.comp_algorithm` | `zstd` (test) | 3.991x vs the measured lzo-rle 3.34-3.69x on real bytes; CPU has ~2x unused headroom |
| `vm.swappiness` | 100 | zram is RAM-speed; 60 over-protects file cache. **Gate:** re-check `pgmajfault` first — the busy sample was already 1 737/s |
| `vm.page-cluster` | 0 | zram has no seek cost; the default 8-page readahead decompresses 8 pages per fault |
| `vm.watermark_scale_factor` | 50 | default 10 = ~7 MB reserve on 7.06 GiB, thin for 17 services + 6 GiB zram; 50 = ~37 MB |
| `vm.vfs_cache_pressure` | keep 100 | no measurement justifies moving it |
| `vm.dirty_ratio`, `dirty_background_ratio` | keep 0 | measured 0; that is the OEM f2fs configuration |
| CPU frequency cap | owner's call | 2.2x single-core sits unused; lifting it costs heat and battery on an already unstable phone |

## 11. What cannot be done from here (honest limits)

**There is no root on this phone.** `su: inaccessible or not found`; `/system/bin/su` and
`/system/xbin/su` do not exist. Consequently:

- `/proc/sys/vm/swappiness`, `page-cluster`, `watermark_scale_factor`,
  `vfs_cache_pressure`, `min_free_kbytes`, `overcommit_memory` and
  `/sys/block/zram0/mem_limit` return **Permission denied for BOTH proot uid 0 and adb
  uid 2000** on this Samsung kernel. Only `dirty_ratio` and `dirty_background_ratio` are
  world-readable.
- **Thermal and battery sensors are unreadable**: `/sys/class/thermal/*` and
  `/sys/class/power_supply/battery/*` return nothing for the shell uid. There is **no
  thermal data** in this profile — a real gap, not an oversight. (The frequency cap is
  visible through `cpufreq`, which is a different subsystem.)
- `apply_root_s721b.sh` therefore **cannot run today**. It is staged and self-checking.
  Its guard tests *capability*, not `id -u`, because uid 0 inside proot has no privilege:
  an earlier `id -u`-only guard "succeeded" and wrote nothing.

## 12. Tools

| path | what |
|---|---|
| `/root/devlab_bench/bench_mem.c` | C benchmark: `bw\|lat <MiB>`, `anon <MiB>`, `cpu1`, `cpumax` |
| `/root/devlab_bench/run_bench.sh` | `--quick`/`--full`, `--reps N`; JSON + Markdown to `results/`, atomic |
| `/root/devlab_bench/tune_s721b.sh` | `--check`, `--json`, `--apply`, `--emit` — read-only inspector |
| `/root/devlab_bench/apply_root_s721b.sh` | the root half: backs up, applies, reads back, verifies |

Sources are mirrored to `tools/devlab_bench/` in this repo. Build:

```
gcc -O3 -mcpu=native -o /root/devlab_bench/bench_mem \
    /root/devlab_bench/bench_mem.c -lpthread
```

## 13. Benchmark mistakes already paid for (do not repeat)

1. **`-O2` deletes timed loops.** The first build reported `write_gbs: 2567` and
   `ns: 0.03`. Every timed loop now ends with a read into a `volatile` sink plus
   `asm volatile("" ::: "memory")`.
2. **`taskset` is inherited by pthreads.** `taskset -c 9 ./bench_mem cpumax` silently ran
   all 10 threads on one core and reported "10 threads = 540 Mops", identical to
   single-thread. The all-core test is never pinned.
3. **A small coprime stride is prefetcher-friendly.** The first latency builder used a
   stride-3 walk and reported **5 ns for a 64 MiB working set** — physically impossible.
   Fisher-Yates fixed it.
4. **A single sample measures contention.** Same binary and pinning, minutes apart:
   505 vs 476 Mops/s single-thread, 47 vs 33 GB/s at 4 KiB. Bandwidth now takes the MAX
   over N passes, latency the MIN, CPU the MAX — noise is directional per metric.
5. **`pgrep -f <pat>` matches the shell that contains `<pat>`.** Counting services that way
   reported services alive while `loop_watchdog.sh --status` said 0/17. Only the watchdog's
   own check is authoritative.
6. **A killed or empty probe is INCONCLUSIVE, never zero.** `adb_main.sh` failing with
   `no r12s transport found within 8s` says nothing about the device.

7. **proot's `/proc/uptime` is a static fake - re-confirmed.** While the device reported
   `2280 s` of uptime over adb, the proot read `124.08 1164.47`. Every local `uptime`,
   `ps etime` and boot-time calculation inside the container is therefore void; ask the
   device.

## 14. RAM Plus / zram: the 2 GB setting never reaches the kernel (VERIFIED 2026-11-11 22:20Z)

| what | value | how |
|---|---|---|
| Samsung setting | `persist.sys.zram.ram_expand_size = 2048` (MB) | `getprop` over adb |
| zram block devices | **zram0 only** | `ls -d /sys/block/zram*` |
| zram0 disksize | `6442450944` = **6 GiB** | `cat /sys/block/zram0/disksize` |
| mem_limit (mm_stat field 4) | **0** = unlimited | `cat /sys/block/zram0/mm_stat` |
| SwapTotal | `6291452 kB` = 6 GiB | `/proc/meminfo` over adb |
| mm_stat | orig 3048144896, compr 897682950, mem_used 958967808, mem_used_max 1301278720 | ratio **3.40x** |

So the 2 GB value is *stored* (that is what Device care shows) but the kernel still has a
6 GiB swap disk with no `mem_limit`, and changing it costs a full
`reboot,rampluschanged` reboot each time.

Two things that make this less alarming than it looks:

- The RAM cost is **not** 6 GiB. zram only occupies RAM for pages actually written:
  `mem_used` is 958 MB now (peak 1.24 GiB), i.e. ~0.94 GiB of the 7.06 GiB `MemTotal`.
- Shrinking the *disk* would not free that RAM anyway; only `mem_limit` (a root-writable
  sysfs file) can cap it, and `su` is absent on this handset.

**Recommendation: stop changing RAM Plus.** It reboots the phone every time and the value
it writes is not honoured by the kernel on this build. The knob that would do what the
owner wants is `/sys/block/zram0/mem_limit`, which needs root - see
`apply_root_s721b.sh` for the staged version.

Trap: **`/proc/swaps` is Permission denied** for the shell uid on this handset. Read
`SwapTotal` from `/proc/meminfo` instead, or `dumpsys meminfo`.

## Correction 2026-11-22 — CPU caps are DYNAMIC; SU bridge cannot lift them

- `scaling_max_freq` is not a fixed policy constant: cpu0/4/7 read **1959000 / 2592000 /
  2900000** at 20:24Z, while an earlier same-day sample had cpu7 at **2304000** — the
  governor moves the caps with thermal/load state, so any static "capped at X MHz"
  reading is a snapshot, not a policy constant.
- A write attempt through the Shizuku+ SU bridge (`echo 3110000 >
  /sys/devices/system/cpu/cpu7/cpufreq/scaling_max_freq`, uid 2000) **silently no-ops** —
  rish swallows stderr, caps unchanged on direct re-read. Lifting caps still requires the
  Device care UI or real root. See wiki/SHIZUKU-SU-BRIDGE.md for the full audit.
