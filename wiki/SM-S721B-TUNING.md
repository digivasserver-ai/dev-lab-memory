# SM-S721B TUNING — measured benchmark + memory profile for the lab phone

**VERIFIED 2026-11-11** on `SM-S721B` (Galaxy S24 FE), SoC `s5e9945` (Exynos 2400).
Every number here was produced by `/root/devlab_bench/run_bench.sh` on this handset,
not copied from a spec sheet. Where a value could not be measured it says so instead
of guessing.

## The result that matters

The **2 GB zram cap is not in effect.** Measured after the change and after a reboot:

```
$ cat /sys/block/zram0/disksize     -> 6442450944        (6.00 GiB)
$ cat /sys/block/zram0/mem_limit    -> Permission denied (root only)
$ awk mm_stat                       -> ... 0 ...          (field 4 = mem_limit = 0)
$ grep SwapTotal /proc/meminfo      -> 6291452 kB         (6.00 GiB)
```

`mem_limit = 0` means **unlimited**. Whatever the tuning app reported, the kernel
never received the cap. VERIFIED from three independent places: `mm_stat` field 4,
`SwapTotal`, and `disksize`.

### And `mem_limit` is not the knob that saves RAM anyway

`mem_limit` caps how much RAM zram may occupy for *compressed* pages. At the measured
**3.59x** ratio, a full 6 GiB of swap compresses into `6 / 3.59 ≈ 1.67 GiB` of RAM —
which already sits under a 2 GiB budget. Measured peak `mem_used_max` is **898 MiB**.

So a 2 GiB `mem_limit` is a safety rail above the natural ceiling, not a constraint.
**To actually spend less RAM on zram you lower `disksize`, not `mem_limit`.**

## Hardware, as measured

| property | value |
|---|---|
| SoC | `s5e9945` Exynos 2400, 10 cores |
| cluster 0 | 4x Cortex-A520 @ 1.959 GHz |
| cluster 1 | 3x Cortex-A720 @ 2.592 GHz |
| cluster 2 | 2x Cortex-A720 @ 2.900 GHz |
| cluster 3 | 1x Cortex-X3 @ 3.110 GHz |
| governor | `energy_aware` (all clusters) |
| MemTotal | 7 397 720 kB (7.06 GiB usable) |
| zram | 6.00 GiB disksize, lzo-rle active, backing `/dev/block/loop57` |
| build reports | Android **17** (note: MEMORY-CORE says 16 — the live `ro.build.version.release` wins) |

## CPU throughput (VERIFIED)

| metric | value |
|---|---|
| single-thread integer (X3, cpu9) | **505 Mops/s** |
| single-thread FP (mul+add) | **764 MFLOPS** |
| integer across 10 threads | **3 567 Mops/s** |
| scaling 1 -> 10 | **7.07x** |

The 7.07x (not 10x) is the A520 cluster: four small cores add far less than four big
ones. Any tuning that assumes "10 cores = 10x" is wrong on this chip.

## Memory bandwidth (VERIFIED, pinned to the X3)

| working set | read GB/s | write GB/s | copy GB/s |
|---|---|---|---|
| 4 KiB | 46.84 | 48.07 | 47.65 |
| 16 KiB | 46.75 | 46.97 | 46.63 |
| 64 KiB | 46.39 | 48.25 | 46.94 |
| 256 KiB | 46.16 | 48.08 | 39.20 |
| 1 MiB | 46.23 | 45.07 | 33.37 |
| 4 MiB | 47.52 | 40.28 | 23.91 |
| 16 MiB | 40.02 | 22.61 | 14.11 |
| 64 MiB | 36.69 | 26.35 | 10.54 |

Cache-resident bandwidth saturates around 46-48 GB/s; real DRAM streaming lands near
**37 GB/s read**, and copy halves it (**10.5 GB/s** at 64 MiB) because a copy is a read
plus a write competing for the same bus.

## Memory latency — the real hierarchy (VERIFIED)

Dependent-load pointer chase over a **Fisher-Yates permutation**, so every load depends
on the previous one and the hardware prefetcher cannot help.

| working set | latency | tier |
|---|---|---|
| 4 KiB | 2.68 ns | L1 |
| 16 KiB | 2.66 ns | L1 |
| 64 KiB | 2.78 ns | L1 |
| 256 KiB | 6.16 ns | L2 |
| 1 MiB | 9.34 ns | L2 |
| 4 MiB | 26.57 ns | L3 |
| 16 MiB | 136.54 ns | DRAM |
| 64 MiB | 166.33 ns | DRAM |

**The spatial knee is ~16 MiB** — above that working set you are paying full DRAM
latency (~150-166 ns). That is the number that decides whether a workload is
cache-friendly on this device.

> Methodology warning that cost an hour: the first version used a small coprime stride
> (3) to build the "random" cycle. A stride-3 walk is exactly what a prefetcher eats,
> and it reported **5 ns for a 64 MiB working set** — physically impossible. If a
> latency benchmark says DRAM is 5 ns, it is measuring the prefetcher, not the DRAM.

## The cost of anonymous memory (VERIFIED)

Dirty N MiB of fresh `mmap`, measuring page-fault + allocation throughput:

| dirty MiB | sec | GB/s | ns/page | MemAvailable before |
|---|---|---|---|---|
| 256 | 0.118 | 2.27 | 1 807 | 2 861 MiB |
| 512 | 0.345 | 1.55 | 2 636 | 2 848 MiB |

Both runs stayed under MemAvailable, so these are allocation costs, not swap costs. The
test **refuses to run** when `MiB > MemAvailable - 1536`, because forcing an OOM here
would kill the 17 supervised services and invalidate the measurement.

## Swap activity (VERIFIED, sampled on the device)

Over 15 s with the lab idle-ish: **swapin 404.8 pages/s, swapout 0, major faults
452.5/s** (deltas: pswpin 6 072, pswpout 0, pgmajfault 6 788).

Read-back with zero write-out is a **drain** pattern, not steady-state thrash: pages
written to zram earlier are being faulted back while nothing new is being evicted. The
sample was taken minutes after a reboot with services cold-starting, so treat it as a
post-boot transient, not a steady state. Worth re-measuring on a warm system before
acting on it.

> **Trap:** proot's `/proc/vmstat` is a **fake static file** bind-mounted by
> proot-distro (`sysdata/vmstat:/proc/vmstat`), exactly like `/proc/uptime`. It
> permanently reports `pswpin 0 pswpout 0`. The device reported `pswpin 1236016` at the
> same moment. **Every swap counter must be read over adb, never from inside proot.**
> Same for `/proc/uptime`, `/proc/stat`, `/proc/loadavg`.

## Codec ratios on real lab bytes (VERIFIED, userspace)

8 MiB of `/root/.local/share/opencode/opencode.db`:

| codec | ratio | encode MB/s |
|---|---|---|
| zstd -1 | 3.991x | 24.2 |
| zstd -3 | 4.569x | 20.5 |
| gzip -1 | 3.549x | 22.0 |
| xz -1 | 4.919x | 14.0 |

**Honest limitation:** only `zstd` has a userspace binary in this proot. **lzo, lzo-rle
and lz4 are not measurable here at all** — no `lz4`/`lzop` binary and no python binding.
The authoritative lzo-rle figure is therefore the kernel's own counter, which measures
real swapped pages rather than a file:

`orig 2 428 821 504 / compr 680 014 394 = **3.59x**` (an earlier sample read 3.69x).

That is a *different workload* from the codec table (anon pages vs a SQLite file), so the
comparison is directional, not exact. Both point the same way: zstd compresses this data
better than gzip and better than the measured lzo-rle.

## Recommendations

`/root/devlab_bench/tune_s721b.sh --check` prints this table live and marks each knob
OK / DIFF / **UNREADABLE**.

| knob | recommend | why |
|---|---|---|
| `zram0.disksize` | keep 6 GiB | 6 GiB / 3.59 = 1.67 GiB of RAM worst case, already inside a 2 GiB budget |
| `zram0.mem_limit` | 2 GiB | rail above the 898 MiB peak; it never binds in normal use |
| `zram0.comp_algorithm` | `zstd` (test) | 3.991x vs the measured lzo-rle 3.59x on real bytes; CPU has headroom |
| `vm.swappiness` | 100 | zram is RAM-speed; 60 over-protects file cache. Gate: re-check `pgmajfault` |
| `vm.page-cluster` | 0 | zram has no seek cost; the default 8-page readahead decompresses 8 pages per fault |
| `vm.watermark_scale_factor` | 50 | default 10 = ~7 MB reserve on 7.06 GiB, too thin for 17 services + 6 GiB zram; 50 = ~37 MB |
| `vm.vfs_cache_pressure` | keep 100 | no measurement justifies moving it |
| `vm.dirty_ratio`, `dirty_background_ratio` | keep 0 | measured 0; that is the OEM f2fs configuration |

## What cannot be done from here (DEFECT-adjacent, honest limits)

**There is no root on this phone.** `su: inaccessible or not found`, and
`/system/bin/su` / `/system/xbin/su` do not exist. Consequently:

- `/proc/sys/vm/swappiness`, `page-cluster`, `watermark_scale_factor`,
  `vfs_cache_pressure`, `min_free_kbytes`, `overcommit_memory` and
  `/sys/block/zram0/mem_limit` return **Permission denied for BOTH proot uid 0 and adb
  uid 2000** on this Samsung kernel. Only `dirty_ratio` and `dirty_background_ratio`
  are world-readable.
- **Thermal and battery sensors are unreadable**: `/sys/class/thermal/*` and
  `/sys/class/power_supply/battery/*` return nothing for the shell uid. So no thermal
  throttling data exists for this profile — a real gap, not an oversight.
- Therefore `apply_root_s721b.sh` **cannot run today**. It is staged, self-checking and
  refuses to act without a working capability check.

## Tools

| path | what |
|---|---|
| `/root/devlab_bench/bench_mem.c` | C benchmark: `bw\|lat <MiB>`, `anon <MiB>`, `cpu1`, `cpumax` |
| `/root/devlab_bench/run_bench.sh` | `--quick`/`--full`; JSON + Markdown to `results/`, atomic writes |
| `/root/devlab_bench/tune_s721b.sh` | `--check`, `--json`, `--apply`, `--emit` — read-only inspector |
| `/root/devlab_bench/apply_root_s721b.sh` | the root half; backs up, applies, reads back, verifies |

Build the benchmark with:

```
gcc -O3 -mcpu=native -o /root/devlab_bench/bench_mem \
    /root/devlab_bench/bench_mem.c -lpthread
```

## Benchmark mistakes already paid for (do not repeat)

1. **`-O2` deletes timed loops.** The first build reported `write_gbs: 2567` and
   `ns: 0.03`. Every timed loop now ends with a read into a `volatile` sink plus
   `asm volatile("" ::: "memory")`.
2. **`taskset` is inherited by pthreads.** `taskset -c 9 ./bench_mem cpumax` silently
   ran all 10 threads on one core and reported "10 threads = 540 Mops", identical to
   single-thread. The all-core test is never pinned.
3. **A small coprime stride is prefetcher-friendly.** See the latency section.
4. **`pgrep -f <pat>` matches the shell that contains `<pat>`.** Counting services that
   way reported services as alive while `loop_watchdog.sh --status` said 0/17. Only the
   watchdog's own check is authoritative.
5. **A killed or empty probe is INCONCLUSIVE, never zero.** `adb_main.sh` failing with
   `no r12s transport found within 8s` says nothing about the device.
