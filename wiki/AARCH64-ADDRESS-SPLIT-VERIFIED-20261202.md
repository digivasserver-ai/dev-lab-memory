# AArch64 address-space split — verified against this kernel (2026-12-02)

Owner pasted AArch64 virtual-address documentation describing the TTBR0/TTBR1 split and
stating a **48-bit VA (256 TB) default**. Checked against the live kernel's own config.
The split is real; **the numbers in the pasted text are wrong for this device.**

## What the kernel actually says

Read from `/proc/config.gz` on the device (uid 2000, the layer that can read it):

```
CONFIG_ARM64_PAGE_SHIFT=12            -> 4 KB pages
CONFIG_ARM64_4K_PAGES=y
# CONFIG_ARM64_64K_PAGES is not set
CONFIG_ARM64_VA_BITS_39=y             <- 39-bit virtual addresses
# CONFIG_ARM64_VA_BITS_48 is not set  <- 48-bit NOT enabled
CONFIG_ARM64_VA_BITS=39
CONFIG_ARM64_PA_BITS_48=y             -> 48-bit physical addresses
CONFIG_ARM64_PA_BITS=48
CONFIG_ARM64_SW_TTBR0_PAN=y           <- Privileged-Access-Never is ON
```

## What that means, corrected against the pasted text

| claim in the pasted text | this device |
|---|---|
| userspace defaults to **48-bit VA, 256 TB** | **39-bit VA, 512 GiB** — `VA_BITS=39`, 48-bit not set |
| 4 KB pages: 3 levels (39-bit / 512 GB) **or** 4 levels (48-bit / 256 TB) | **3 levels** — with `VA_BITS_39` there is no 4-level option here |
| 64 KB pages: 2 levels or up to 52-bit with LVA | `64K_PAGES` **not set**; no LVA on this build |
| PAGE_OFFSET `0xFFF0000000000000` | wrong twice — 15 hex digits (a nibble error) **and** the wrong value: with 39-bit VA the kernel base is `0xFFFFFF8000000000` |
| optional 52-bit via mmap hints | no 52-bit path configured |

So on this device the split is **two 512 GiB halves**, not 128 TB/256 TB:

- **TTBR0 (userspace):** `0x0000000000000000` – `0x0000007FFFFFFFFF` — 512 GiB
- **TTBR1 (kernel):** `0xFFFFFF8000000000` – `0xFFFFFFFFFFFFFFFF` — 512 GiB

**Independently confirmed by measurement, not just config.** The highest userspace
mapping in `/proc/self/maps` is `0x7fe2dec000` (`tail` of the sorted address ranges) —
which is just under 2^39 = `0x800000000` = 512 GiB, exactly as `VA_BITS=39` requires and
impossible under a 39-bit *limit* larger than that. `getconf PAGE_SIZE` = 4096 confirms
4 KB.

## Why this is the session's central fact

This is the mechanism behind every kernel-side negative recorded today:

- **`/proc/kcore` absent** and **`/proc/kallsyms` EACCES** — the kernel lives in TTBR1's
  512 GiB, which TTBR0 has no mapping for. It is not a permission gate that could be
  lifted; the addresses are not in userspace's translation table at all.
- **`CONFIG_ARM64_SW_TTBR0_PAN=y`** — Privileged-Access-Never is on, so even the *kernel*
  cannot dereference userspace mappings while running in kernel mode. The boundary is
  enforced from both sides, which is why `process_vm_writev`-shaped ideas have no target.
- On top of the hardware split sits SELinux (`Enforcing`), which is the *second* wall and
  the one that actually denies `kallsyms`/`iomem` for `u:r:shell:s0`.

A hardened GKI kernel with 39-bit VA, 3-level tables, PAN on, and SELinux enforcing: the
"AArch64 boundary state disclosure" this session was named for is exactly this, and it is
much tighter than the generic documentation suggests.

## The "512 GiB ceiling breaks software" theory — tested, and it does not hold here

The follow-up claim was that 39-bit VA breaks memory allocators and runtimes: ASan, Go,
LuaJIT and V8 "expect 48-bit address spaces to map high-memory shadow regions or tag
pointers", and large reservations "hit the 512 GB ceiling and fail with mmap errors even
if physical RAM is free."

**No such failure exists on this device, and the mechanism is visible in the numbers.**

Largest virtual sizes on the device right now (`ps -A -o VSZ,RSS`):

| process | VSZ | RSS |
|---|---|---|
| `webview:sandboxed_process…SandboxedProcessService` ×2 | **330,210,352 KB ≈ 315 GB** each | 187 MB / 60 MB |
| `googlequicksearchbox:googleapp` | 45.7 GB | 291 MB |
| `com.google.android.gms` | 45.4 GB | 154 MB |
| `smartcapture` | 37.3 GB | 98 MB |

So **Chromium/V8 does reserve ~315 GB of virtual address space — about 60 % of the 512 GiB
userspace — and runs normally.** The theory's mechanism is real; its conclusion is not,
because *each process gets its own* 512 GiB TTBR0 space, so a 315 GB reservation and a
second concurrent one never contend for the same table.

The other named runtimes:

| tool | state on this device |
|---|---|
| **Go** | no `go` in the proot, but the lab's own `gh 2.102.0` and `glab 1.120.0` are official Go binaries and both work all day on this kernel |
| **V8 / node** | `node v26.13.1` — running; opencode itself (484 messages, 2.78 M tokens this session) runs on it |
| **ASan** | not used anywhere in the lab record |
| **LuaJIT** | absent |
| **Java 17** | `openjdk 17.0.21.1` — running (jadx and apktool are JVM) |
| **Python 3.10.21** | running (every probe this session) |

So: **no crash, no mmap ENOMEM, no startup failure attributable to the 39-bit VA width**
— on a device where the largest reservation is 60 % of the ceiling and the heaviest
workloads are V8, a JVM and a Python interpreter.

The one thing this does *not* rule out is a specific binary built with an assumption the
device never exercises. If a concrete crash appears, the log line is what settles it; the
theory as stated is refuted for this device, not in general.

## Evidence tags

- **VERIFIED** (2026-12-02, live `/proc/config.gz` on `r12s`): every config line quoted
  above; `getconf PAGE_SIZE` 4096; the top userspace address `0x7fe2dec000`;
  `CONFIG_ARM64_VA_BITS_48 is not set`.
- **REFUTED:** the pasted text's "defaults to 48-bit virtual addresses (256 TB)" for this
  device, its 4-level option, and both its PAGE_OFFSET constants (one mistyped, the other
  the wrong width).
- **INFERENCE, flagged:** the derived PAGE_OFFSET `0xFFFFFF8000000000` follows from
  `VA_BITS=39`; it was not read from the device, because `/proc/kallsyms` (which would show
  it) is EACCES.
- **NOT CHECKED:** whether the device supports LVA at all in silicon (the kernel does not
  enable it, which is the operative fact).
