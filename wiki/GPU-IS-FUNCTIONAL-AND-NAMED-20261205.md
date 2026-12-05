# The GPU is functional and named — correcting the "UNNAMED" verdict (2026-12-05)

Owner ask: *"this device has gpu functions"*. Correct, and the two earlier verdicts on this
(`UNCHARACTERIZED`, then `UNNAMED`, both in `wiki/CPU-STORAGE-GPU-DUMPSYS-20261202.md` §3 and
carried into `wiki/DEVICE-HARDWARE-MAP-AND-REAPPLICATION-20261130.md`) were wrong. They were
statements about a **vendor string**, not about capability, and they were read as capability.

## What the GPU actually does, verified live 2026-12-05

```code
DRM nodes            card0 · card1 · renderD128 · renderD129       all four present
Vulkan loads         183        failures 0        version 4206592 = 1.3.0
Platform device      22200000.sgpu              <- the name, in the kernel's own tree
Governor             sgpu_governor
Clock                252000 Hz of max 900000 Hz  (28 %)
Also present          exynos-gpu-profiler · gpu_buffer_dma_heap
Display              HWC display 0, pnpId=SAM, "samsung lcd",
                     RUNNING_WITHOUT_SYNC_FRAMEWORK=0  (fence sync active)
```

**So it is drawing, compositing the Samsung LCD, and loading Vulkan with zero failures.** The
183 clean loads against 0 failures is the strongest single fact: the driver works.

## The correction, stated plainly

| earlier claim | verdict | what was actually true |
|---|---|---|
| `GPU UNCHARACTERIZED / INCONCLUSIVE` | **wrong** | fully characterised — DRM nodes, Vulkan 1.3.0, governor, clock |
| `UNNAMED` | **wrong** | named by the platform device `22200000.sgpu` and its `sgpu_governor` |
| `~238 MB "Global total"` is VRAM | **already retracted** earlier this session | driver accounting, moves across reads; no dedicated VRAM |

The only thing that was genuinely unreadable was a **marketing vendor string** (`Xclipse`,
`Mali`, a model number). The kernel's own platform device name was there the whole time, one
`ls /sys/devices/platform/` away. **I searched for a label instead of reading the device
tree** — the same failure mode as `mount` reporting tmpfs, `uname` lying, and `/sdcard` being
a symlink.

## Bonus, from the same listing: the whole accelerator set is enumerated

`/sys/class/devfreq/` exposes 22 clocks, which is the machine's real accelerator inventory:

```code
22200000.sgpu      <- GPU          gov=sgpu_governor  cur=252 MHz / max=900 MHz
17000060.devfreq_npu0 · 17000070.devfreq_npu1     <- the NPU, two instances
17000120.devfreq_ufd · 17000130.devfreq_unpu      <- UFD / unified NPU
170000e0.devfreq_dsp · 17000140.devfreq_icpu      <- DSP
170000a0.devfreq_mfc                              <- multi-format codec
170000c0.devfreq_isp · 17000050.devfreq_cam       <- camera ISP
```

The other 21 nodes return empty `cur_freq`/`governor` for uid 2000 — **permission-denied, not
idle** (EACCES vs ENOENT again). So their state is INCONCLUSIVE, not zero. Only `sgpu` was
readable, which is why it is the one with a verified clock.

## Evidence tags

- **VERIFIED** (2026-12-05, live, read-only): the four DRM nodes · `vkLoadingCount=183`,
  `vkLoadingFailureCount=0`, `vulkanVersion=4206592` · platform device `22200000.sgpu` with
  `sgpu_governor`, `cur_freq=252000`, `max_freq=900000` · `exynos-gpu-profiler` and
  `gpu_buffer_dma_heap` present · HWC display 0 with pnpId SAM and
  `RUNNING_WITHOUT_SYNC_FRAMEWORK=0` · the 22 devfreq node names, of which only `sgpu`
  returned readable values.
- **CORRECTED:** the `UNCHARACTERIZED` and `UNNAMED` verdicts in the two docs named above.
- **INCONCLUSIVE:** the other 21 devfreq clocks — empty reads are permission denials, not
  idle states, and are not reported as "off".
- **RECORDED (earlier this session):** the no-dedicated-VRAM retraction stands unchanged.
