# Three memory ledgers — zram, VRAM and the 39-bit space (2026-12-02)

Owner prompt: *"keep in mind zram vram 39bit and gpu"*. These are three **different
ledgers**, and the lab has been quoting numbers from one as though they constrained
another. Measured live on `r12s`.

## Ledger 1 — virtual reservation (TTBR0, 39-bit VA = 512 GiB *per process*)

| process | VSZ | RSS | committed |
|---|---|---|---|
| `com.microsoft.emmx` (Edge) | **372,895 MB (364 GiB)** = 71% of the ceiling | 144 MB | **0.04%** |
| `emmx:sandboxed_process0` | 324,862 MB | 65 MB | 0.02% |
| `webview:sandboxed_process0` | 322,418 MB | 58 MB | 0.02% |

So the biggest claim on the userspace address space commits **0.04% of what it reserves**.
The "~60% of the 512 GiB ceiling" figure quoted in
`AARCH64-ADDRESS-SPLIT-VERIFIED-20261202.md` is a *reservation* number and carries no
memory pressure at all. It is also why the "512 GiB ceiling breaks software" theory fails:
the reservation is sparse (PROT_NONE), each process has its own 512 GiB, and nothing
commits against it.

`Committed_AS` across all processes is **162,355,652 kB (155 GiB)** — which still dwarfs
physical RAM, and is normal for Android's overcommit.

## Ledger 2 — zram (kernel space, TTBR1) — **and the recorded figure is now wrong**

```
disksize         12,884,901,888 B  = 12 GiB     <- the doc says 6 GiB
mem_limit        0 (unlimited)
comp_algorithm   lzo [lzo-rle] lz4 zstd
mm_stat          4640608256 1176095024 1242984448 0 1775759360 65572 2479028 26072 858201
                 |          |           |         |  |
                 orig       compr       mem_used  |  mem_used_max
                 4.32 GiB   1.09 GiB    1.16 GiB    1.65 GiB
```

- **zram is 12 GiB on disk, not the 6 GiB recorded in `MEMORY-CORE` F-054 /
  `SM-S721B-TUNING`** (`disksize=6442450944`). The backing store doubled; the doc is stale.
- Compression is doing real work: **4.32 GiB of pages compressed to 1.09 GiB = 4.27×**,
  with 1.16 GiB actually resident.
- Swap state confirms pressure: `SwapTotal 12,582,908 kB` (12 GiB), `SwapFree 8,050,072 kB`
  → **4.44 GiB is currently swapped out.**

**DEFECT (doc drift):** F-054 and `SM-S721B-TUNING` both record a 6 GiB zram. Live is
12 GiB with 1.16 GiB in use. Re-read before quoting.

## Ledger 3 — GPU memory, and the ledger I had wrong

**CORRECTED the same day: there is no separate VRAM ledger here.** My earlier entry said
`dumpsys gpu` *"Global total = 222 MiB"* was "the GPU's own device memory". It is not a
capacity and there is no dedicated VRAM to quote. Three proofs, in the doc above:

- the per-process totals in that same dump include `magisk`, `shizuku` and
  `permissioncontroller`, all of whose lines read `createdGlesContext=0, gl1InUse=0`;
- the figure moves across reads (237,072,384 → 240,222,208), so it is an allocation, not a
  capacity;
- the authoritative number is **`dumpsys SurfaceFlinger`: "Total imported by gralloc:
  146211.00 KiB" = 143 MiB**, and its `GraphicBufferAllocator` estimate reads `0.00 KB`.

So the GPU draws its graphics buffers from **system RAM** via gralloc/dma_heap — the same
7.06 GiB ledger as everything else, not a separate device. `dumpsys gpu`'s "Global total"
(~225-240 MB) is driver-internal accounting that counts apps doing no GPU work.

**What replaced it:** `/dev/dri/card0`, `card1`, `renderD128`, `renderD129` exist (major
226, `system:graphics`) — the DRM driver is present; `vulkanVersion = 4206592` = Vulkan
1.3, `vkLoadingCount=44`, no failures; and `/sys/class/devfreq/` carries Samsung's
`devfreq_mif` / `devfreq_int` / `devfreq_intcam` / `devfreq_disp`. The GPU's make and
model remain UNVERIFIED — no readable interface exposes a vendor string.

## Ledger 4 — physical RAM (the one that actually constrains)

```
MemTotal       7,397,720 kB   (7.06 GiB)
MemFree          103,612 kB   (101 MB — 1.4%)
MemAvailable   1,919,320 kB   (1.83 GiB)
Cached         1,778,476 kB
AnonPages      1,997,212 kB
Slab             910,124 kB   (SUnreclaim 606,104 kB)
Committed_AS  162,355,652 kB   (155 GiB)
```

**MemFree is 101 MB.** The device is genuinely tight, and the thing absorbing the pressure
is zram (4.44 GiB swapped) — not the 512 GiB address space.

## The point

| ledger | size | who pays |
|---|---|---|
| TTBR0 userspace VA | 512 GiB **per process** | nobody — sparse reservation |
| TTBR1 kernel space | 512 GiB | not consumed here |
| zram | **12 GiB** | physical RAM (1.16 GiB resident) |
| VRAM | **222 MiB** | the GPU, separately |
| physical RAM | 7.06 GiB, 101 MB free | everything |

Quoting the largest VSZ as memory use, or the 512 GiB as a limit anything approaches,
produces a wrong picture in both directions. The real constraint on this device today is
**1.4% MemFree with 4.44 GiB in zram** — which is a completely different fact from the
address-space arithmetic, and a much more actionable one.
