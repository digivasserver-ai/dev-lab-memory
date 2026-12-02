# aarch64 / Android kernel surface map — and the check

Built **2026-12-02** from the owner token *"the mapout aarch 64 android kurnal check"*.
Read-only throughout. No setting, sysctl, module or device state was changed.

> **Headline fact — and a provenance warning.** The kernel version reported **inside the proot
> is fabricated**: the lab runs **6.1.162-android14-11**, not the `6.17.0-PRoot-Distro` that
> `uname` prints. Every kernel fact below was taken from the device side (adb, uid 2000).
>
> **This was already recorded earlier the same day** in `wiki/LINUX-SIDE-VERIFY-20261202.md` §2
> ("The kernel is FAKE — two independent surfaces lie"). This document **re-derived** it before
> checking, which is exactly the "read locally before re-deriving" rule being broken. Treat
> LINUX-SIDE-VERIFY-20261202.md as the primary record; what is genuinely new here is the
> `st_size` discriminator (§2), the ENOENT-vs-EACCES table (§3), the kernel-config hardening
> table (§4), the CPU topology and the contested 1.44 GHz cap (§5).

## 1. Two layers, two privilege domains

| layer | uid | SELinux domain | what it can see |
|---|---|---|---|
| proot (openSUSE Tumbleweed) | `u0_a10386` (Termux app) | `u:r:untrusted_app_27:s0:c130,c257,c512,c768` | almost nothing kernel-side |
| device shell (adb) | 2000 `shell` | `u:r:shell:s0` | `/proc/modules`, `/proc/config.gz`, `/proc/zoneinfo`, `/proc/interrupts`, `/proc/1/cmdline` |
| root | — | — | **absent** (known wall, not re-litigated) |

The proot shares the phone's kernel but not its privilege. The adb shell is the only
layer that can introspect the kernel, and it is `Enforcing`.

## 2. Kernel identity — never read it from inside the proot

| probe | proot | device (truth) |
|---|---|---|
| `uname -a` | `6.17.0-PRoot-Distro #1 SMP PREEMPT_DYNAMIC Fri, 10 Oct 2025` | `6.1.162-android14-11 #1 SMP PREEMPT Mon Oct 19 11:41:26 UTC 2026` |
| `/proc/version` | `Linux version 6.17.0-PRoot-Distro (proot@termux) (gcc 13.3.0 …)` | `Linux version 6.1.162-android14-11 (build-user@build-host) (clang 17.0.2 … LLD 17.0.2)` |
| `/proc/version` stat | **regular file, inode 149948, size 151** | `-r--r--r-- root root`, **size 0** |
| `/proc/uptime` | `124.08 1164.47` | `8722.86 51117.48` |
| `/proc/loadavg` | `0.12 0.07 0.02 2/165 765` | `20.74 20.70 21.04 6/6233 22150` |

**The discriminator is `st_size`.** A genuine procfs file reports size **0**; proot-distro
serves a synthetic regular file at the same path and it reports a byte count. Same test
identifies the frozen `/proc/uptime`, `/proc/loadavg` and `/proc/stat` already recorded in
`wiki/PROCESS-VISIBILITY-IN-PROOT.md`.

Consequences, stated plainly:
- A "kernel 6.17" claim sourced from inside the proot is **wrong**. `6.17.0-PRoot-Distro`
  is a proot-distro label, and the `/proc/version` string was built with `gcc`, which no
  Android kernel is.
- **Proot `loadavg` understates the device by ~170×** (`0.12` vs `20.74`) and reports 165
  threads against the device's 6 233. Any "the phone is idle" claim read from inside the
  proot is an artefact.
- Proot `uptime` was 124 s against a real 8 723 s — the ratio (~70×) is the tell.

Mechanism of the fabrication is **INCONCLUSIVE**: proot-distro's `--kernel-release`
explains the `uname(2)` result, but how the same synthetic string ends up behind
`open("/proc/version")` while `/proc` is a genuine procfs mount
(`proc /proc proc rw,relatime,gid=3009,hidepid=invisible`) is not established from here.

## 3. The interface table — ENOENT and EACCES are different answers

First pass used `os.path.exists()`, which returns **False for EACCES-on-stat** and therefore
reported 13 interfaces as "ABSENT" when **11 of them exist and are merely denied**. That is
exactly the absence-needs-an-explanation rule applied to itself. Corrected:

| path | proot | device shell |
|---|---|---|
| `/proc/kcore` | **ENOENT** — genuinely absent | **ENOENT** — genuinely absent |
| `/dev/mem`, `/dev/kmem` | ENOENT | ENOENT |
| `/proc/kallsyms` | EACCES | **EACCES** (exists, SELinux-denied) |
| `/proc/iomem` | EACCES | **EACCES** |
| `/proc/cmdline` | EACCES | `-r--r----- root radio`, denied |
| `/proc/sysrq-trigger` | EACCES | EACCES |
| `/proc/sys/kernel/kptr_restrict` | EACCES | EACCES |
| `/proc/modules` | EACCES | **readable** `-r--r--r--` |
| `/proc/config.gz` | EACCES | **readable**, 61 327 B |
| `/proc/zoneinfo` | EACCES | **readable** |
| `/proc/interrupts` | EACCES | **readable** |
| `/proc/slabinfo` | EACCES | `-r--r----- root log`, denied |
| `/dev/kmsg` | EACCES | `crw------- root root` |
| `dmesg` | n/a | `klogctl: Permission denied` |

`/proc/kallsyms` is the interesting one: `CONFIG_KALLSYMS=y` **and**
`CONFIG_KALLSYMS_ALL=y`, so the symbols are compiled in — the wall is SELinux, not the build.

## 4. Kernel configuration (real, from `/proc/config.gz`)

Read from the device side only. 61 327 bytes, `-r--r--r--`.

| option | value | meaning |
|---|---|---|
| `CONFIG_PROC_KCORE` | **not set** | the interface is compiled out — no open, no race window |
| `CONFIG_KALLSYMS` / `_ALL` | `y` / `y` | symbols present, SELinux-gated |
| `CONFIG_RANDOMIZE_BASE` | `y` | KASLR on |
| `CONFIG_CFI_CLANG` | `y` | control-flow integrity |
| `CONFIG_ARM64_BTI` | `y` | branch-target identification |
| `CONFIG_ARM64_PTR_AUTH` | `y` | pointer authentication |
| `CONFIG_ARM64_MTE` | `y` | memory tagging compiled in (Rampart's `MTE` bit is 0, so unused) |
| `CONFIG_HARDENED_USERCOPY` | `y` | |
| `CONFIG_STACKPROTECTOR` | `y` | |
| `CONFIG_FORTIFY_SOURCE` | `y` | |
| `CONFIG_VMAP_STACK` | `y` | |
| `CONFIG_BUG_ON_DATA_CORRUPTION` | `y` | |
| `CONFIG_INIT_ON_ALLOC_DEFAULT_ON` | `y` | heap zeroing |
| `CONFIG_SLAB_FREELIST_RANDOM` | `y` | |
| `CONFIG_STATIC_USERMODEHELPER` | `y`, path `""` | no usermode-helper override |
| `CONFIG_SECURITY_SELINUX` | `y` | Enforcing |
| `CONFIG_IKCONFIG` + `_PROC` | `y` + `y` | that is why `/proc/config.gz` exists at all |
| `CONFIG_MODULES` | `y` | loadable modules present |
| `CONFIG_STRICT_DEVMEM` | **not set** | moot — `/dev/mem` is not present |
| `CONFIG_SECURITY_LOCKDOWN_LSM` | **not set** | no lockdown LSM |
| `CONFIG_SECURITY_DMESG_RESTRICT` | **not set** | the dmesg wall is SELinux, not this |

Read together: this is a hardened GKI-class arm64 kernel where the **walls are SELinux and
procfs permissions**, not lockdown or dmesg_restrict. Removing SELinux would not expose
`/proc/kcore` (compiled out) but would expose kallsyms, modules and config.

## 5. CPU topology (10 cores, `0x41` = ARM implementer)

| cores | CPU part | cluster | `scaling_max_freq` | `cpuinfo_max_freq` |
|---|---|---|---|---|
| 0–3 | `0xd80` Cortex-A520 | little | 1 728 000 | 1 959 000 |
| 4–8 | `0xd81` Cortex-A720 | mid | 2 304 000 (4–6), 2 400 000 (7–8) | 2 592 000 |
| 9 | `0xd82` Cortex-X4 | prime | 2 592 000 | 3 110 000 |

Governor `energy_aware` on all. Features include `sve2`, `bti`, `paca`/`pacg`, `i8mm`,
`bf16`, `sha512`, `sm4` — i.e. the ISA the aarch64 proot actually executes on.

**DEFECT candidate against `wiki/SM-S721B-TUNING.md`:** that doc records *"every CPU cluster
is capped at 1.44 GHz"*. The live `scaling_max_freq` today is **1.728 / 2.304 / 2.400 /
2.592 GHz**, i.e. 56–83 % of hardware maximum, not a uniform 1.44 GHz cap. Either the policy
changed since that reading, or the earlier value came from a different node
(`scaling_max_freq` vs a thermal/cpufreq limit). Not settled here — the earlier doc's exact
probe command needs re-reading before either value is retired.

## 6. Boot and integrity posture (props, device side)

| prop | value |
|---|---|
| `ro.boot.veritymode` | `enforcing` |
| `ro.boot.warranty_bit` | `0` |
| `ro.config.dmverity` | `G` |
| `ro.kernel.qemu` | `0` — **real hardware**, not an emulator |
| `ro.kernel.version` | `6.1` |
| `sys.boot.reason` | `shutdown,lpm` (normal power-off, not a crash) |

`ro.kernel.qemu=0` is the prop-level answer to the standing confusion about the ADB transport
appearing as `emulator-5554`: the transport name is cosmetic, the device is real.

## 7. What remains closed (and why)

- `/proc/kcore` — **doubly closed**: `CONFIG_PROC_KCORE` not set *and* ENOENT on the device.
  There is no interface to open, so the "delay then read" class of attack has nothing to aim at.
- `/dev/mem`, `/dev/kmem` — not present.
- `kallsyms`, `iomem`, `cmdline`, `sysrq-trigger`, `kptr_restrict` — SELinux-denied even to
  `u:r:shell:s0`.
- `dmesg` — `klogctl` denied for shell despite `CONFIG_SECURITY_DMESG_RESTRICT` being unset.
- No root: `/proc/sys` writes and `mem_limit` remain unreadable/unwritable as recorded.

## 8. Traps that cost time here

1. **`os.path.exists()` collapses EACCES into False.** Eleven interfaces were mis-reported as
   absent on the first pass. Capture `errno` per path, never a boolean.
2. **A real procfs file has `st_size == 0`.** Non-zero size means proot synthesised it.
3. **`uname` and `/proc/version` lie inside the proot.** Cross-check against adb before
   quoting any kernel version.
4. **Proot `loadavg`/`uptime` are frozen snapshots**, off by ~70× and ~170× respectively.
5. **`/proc` is genuine procfs** (`proc rw,relatime,gid=3009,hidepid=invisible`) — so "the
   proot has no /proc" is wrong; it has the app's restricted view of the real one.
6. `CONFIG_KALLSYMS=y` does **not** mean kallsyms is readable — SELinux decides that.

## 9. Repro (all read-only)

```sh
# device-side truth
/root/adb_main.sh shell 'uname -a; cat /proc/version; cat /proc/uptime; cat /proc/loadavg'
/root/adb_main.sh shell 'cat /proc/config.gz | gzip -dc | grep -E "PROC_KCORE|KALLSYMS|STRICT_DEVMEM|LOCKDOWN|DMESG_RESTRICT"'
/root/adb_main.sh shell 'grep -E "^(processor|CPU part)" /proc/cpuinfo'
/root/adb_main.sh shell 'for c in 0 4 9; do cat /sys/devices/system/cpu/cpu$c/cpufreq/scaling_max_freq; done'

# proot-side contrast (shows the fabrication)
uname -a; stat -c '%s %i %n' /proc/version /proc/uptime
```

## 10. Related
- `wiki/PROCESS-VISIBILITY-IN-PROOT.md` — frozen `/proc` files, the F-055 proot-root correction
- `wiki/PROC-KCORE-PROOT-ANDROID-PROBE.md` — the kcore probe and the sandbox PoC
- `wiki/DEVICE-HARDWARE-MAP-AND-REAPPLICATION-20261130.md` — hardware map, CPU cap claim
- `wiki/SM-S721B-TUNING.md` — the 1.44 GHz claim now contested in §5
- `wiki/DECIPHERING-PACKED-SETTINGS.md` — the method used for the Rampart decode
