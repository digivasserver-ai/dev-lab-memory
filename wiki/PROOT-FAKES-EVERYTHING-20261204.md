# PRoot fakes syscalls by design — the upstream doc that explains every wrong-layer finding (2026-12-04)

**The document:** Termux's own PRoot wiki page (`termux/termux.github.io`). It states, in the
"Important note":

> "PRoot can make program to appear under root user id due to **faking system call
> arguments and return values**, but it does not provide any way for the real privilege
> escalation."

That one sentence is the documented upstream cause of **every** wrong-layer contradiction
this lab hit across 2026-12-02/03 and 2026-12-04. The proot does not have a defect that
makes it lie; lying about the kernel is its purpose.

## The three uids — one real, two fiction

```code
id -u                -> 0          <- the lie (proot's -0 simulation)
/proc/self/status    -> Uid: 10386  <- the truth (bind-mounted real kernel file)
adb shell id -u      -> 2000       <- the device's own shell uid
```

`10386` is `u0_a10386` — the Termux application uid. The proot process genuinely runs as
Termux's uid; the `0` is manufactured so Linux package managers and install scripts behave.

## The full fake/real table, all measured this session

| surface | simulated return | verified real value | how the real one was proven |
|---|---|---|---|
| uid | `id -u` = **0** | `/proc/self/status` Uid = **10386** | read the bind-mounted kernel file |
| kernel release | `uname -r` = `6.17.0-PRoot-Distro` | `6.1.162-android14-11` | `adb shell uname -r` |
| `/tmp` filesystem | `findmnt` = **tmpfs** | **f2fs on dm-72** | fill test: 512 MB in `/tmp` drained `/` by 525,240 KB |
| `/proc/mounts` | reports **Android's namespace** | the proot's own view differs | the `/tmp` finding above |
| `/proc/uptime`, `loadavg`, `stat`, `vmstat` | frozen; static **across an OTA reboot** | live | two reads 45 s apart over adb |
| `/proc/cpuinfo` | *(not faked — see §st_size)* genuine procfs, **static by nature** | n/a | `st_size`=0 + identical two reads |
| root privilege | appears present | absent — no `su`, no `insmod` | six device paths |

## The rule that falls out of it

**Inside the proot, a simulated syscall return is never evidence. Only a bind-mounted real
file is.** Concretely: `/proc/self/status` over `id` · a fill test over `findmnt` · `dd` over
`stat -f` · and anything about the device itself, read over `adb shell`.

Generalised: **trust the mechanism, never the label.** Today's session produced ten
separate errors of this class and treated each as a fresh mistake. They were one mistake
repeated — reading a value out of a layer whose entire function is to return false values.

## The st_size discriminator vs the two-read test — they answer DIFFERENT questions (2026-12-04)

This table used to call `/proc/cpuinfo` a "frozen snapshot" alongside uptime/loadavg/stat,
implying it was synthesised the same way. **It is not**, and the distinction matters because
it corrects the reason for a rule that is still correct in effect.

There are two independent tests, and conflating them was my error:

| test | question it answers | method |
|---|---|---|
| **`st_size`** | is this a *synthesised* regular file, or genuine procfs? | a real procfs file reports **size 0**; a proot-synthesised one is a real file with bytes |
| **two-read** | does the value *change* between reads? | `md5sum` (or cat) twice with a gap |

A file can be **genuine procfs and still static** — because its content is static by nature,
not because proot faked it. Measured live 2026-12-04:

| file | `st_size` | two-read | verdict |
|---|---|---|---|
| `/proc/uptime` | 15 | frozen | **synthesised** (faked) |
| `/proc/loadavg` | 25 | frozen | **synthesised** (faked) |
| `/proc/stat` | 1352 | frozen | **synthesised** (faked) |
| `/proc/version` | 151 | frozen | **synthesised** (faked) |
| `/proc/vmstat` | 3557 | frozen | **synthesised** (faked) |
| `/proc/cpuinfo` | **0** | frozen | **genuine procfs** — static because CPU info is static (10 real Exynos cores, real `Features` line) |
| `/proc/meminfo` | **0** | live | genuine procfs, live |
| `/proc/self/stat` | **0** | live | genuine procfs, live |
| `/proc/swaps`, `/proc/diskstats`, `/proc/net/dev` | EACCES/ENOENT | — | denied, not present to this uid |

**The correction:** `cpuinfo` is *real*, not faked. So the old rule — "never derive CPU
frequency from `cpuinfo` here" — is still right, but for the correct reason: not "proot
faked the file" but "CPU info is inherently static and does not carry a live frequency on
this kernel". `vmstat` **is** synthesised (size 3557), which is why its `pswpin 0` is a
constant. The rule of thumb that survives: **`st_size != 0` on a `/proc` path is the
positive proof of a synthesised file; a frozen reading alone is not.**

`/root/devspace/scripts/knollage.sh` now encodes **both** tests in its "Layer truth" section
on every run, so this cannot silently rot back into a single ambiguous "frozen" label.

## Two doc details confirmed against the lab

- **`unset LD_PRELOAD`** — the documented Termux-exec conflict. Here `LD_PRELOAD` is
  **unset** and `libtermux-exec.so` exists as a symlink to `libtermux-exec-ld-preload.so`
  (dated 2026-09-30) but is **not preloaded**, so the documented trap is not armed.
- **`openSUSE (Tumbleweed)`** is one of the `proot-distro` supported aliases (alongside
  Alpine, Arch, Debian, Fedora, Manjaro, Ubuntu, Void) — the lab's rootfs came from the
  official installer, not a community script. `proot-distro` is present at
  `/data/data/com.termux/files/usr/bin/proot-distro` and `proot` has **0 unresolved
  libraries**.

The distro list is also the honest ceiling: eight supported **userspaces**, and the doc
says nothing about kernels, VMs, or `/dev/kvm`, because PRoot provides none. It is a
userspace layer, not a platform — the same distinction the Zygote measurement drew.

## Why the doc does NOT change the capability answer

"PRoot can make a program **appear** under root" is a presentation property. Every wall
measured the same session is untouched by it:

```code
vermagic mismatch  -> an LKM still refuses to load (loader string-matches the real kernel)
no root            -> insmod still denied (uid 10386/2000, su absent at six paths)
bootloader locked  -> flash.locked=1, no modified boot image
/dev/kvm           -> Permission denied for uid 2000 (verified by an open() attempt)
```

PRoot's fakes are aimed at **userspace programs**, not at the kernel's security
decisions. This is exactly the doc's own caveat: *"Programs requiring real root access to
modify kernel or hardware state will not work."*

## Evidence tags

- **VERIFIED** (2026-12-04, read-only): the Termux wiki's "Important note" wording · the
  three-way uid disagreement (`id` 0 vs `/proc/self/status` 10386 vs adb 2000) ·
  `uname -r` 6.17.0-PRoot-Distro vs the device's 6.1.162-android14-11 · `LD_PRELOAD`
  unset with `libtermux-exec.so` present but not preloaded · `proot` and `proot-distro`
  paths and 0 unresolved libraries · openSUSE Tumbleweed in the supported-alias list,
  matching the running rootfs.
- **RECORDED:** the fill test, the frozen-`/proc` set, the boot chain and the four kernel
  walls from earlier the same session (docs listed in §Companions).
- **NOT CLAIMED:** that the fakes are a bug, a vulnerability, or something to fix. They are
  the documented design, and the lab's only obligation is to know which layer it is reading.

## Companions

`wiki/LINUX-SIDE-VERIFY-20261202.md` (the faked kernel identity) ·
`wiki/PERFORMANCE-BURST-OTA-20261202.md` (the `/tmp`-is-f2fs correction) ·
`wiki/CPU-STORAGE-GPU-DUMPSYS-20261202.md` (load and proot's kernel-time cost) ·
`wiki/AARCH64-ANDROID-KERNEL-MAP.md` (the real kernel, read over adb) ·
`wiki/PROCESS-VISIBILITY-IN-PROOT.md` (the frozen `/proc` set) ·
`wiki/WHY-THE-ATTACKS-WERE-EVADED-20261202.md` (the four walls the fakes do not move) ·
`wiki/ANDROID-MODE-ORIENTATION.md`.

## ADDENDUM 2026-12-18 — not all of it is proot

The five static `/proc` files (`uptime, loadavg, stat, version, vmstat`) are not a proot fake
at all: proot-distro **bind-mounts** `containers/tumbleweed/sysdata/*` over them (`cmp`
byte-identical), and `/sys/fs/selinux` is `sysdata/sys_empty`. The lab's `$HOME`
(memory repo, `storage_map.db`, `opencode.db`) is the same inode inside that container
rootfs. Detail: `PROOT-DISTRO-SYSDATA-METADATA-20261218.md`.
