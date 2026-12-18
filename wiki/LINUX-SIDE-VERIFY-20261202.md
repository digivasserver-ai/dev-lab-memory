# Linux side of the lab — what is real, what is faked (2026-12-02)

Companion to `wiki/PROCESS-VISIBILITY-IN-PROOT.md`. That doc established the
process-visibility limits; this one maps **which `/proc` files are live, which
are frozen snapshots, and which kernel facts are fabricated by proot-distro**.

All read-only. Nothing changed.

---

## 1. The userspace is real

```
NAME="openSUSE Tumbleweed"   VERSION_ID="20261125"
glibc   (GNU libc) 2.44
cc      (SUSE Linux) 16.2.1 20261106
make    GNU Make 4.4.1
rpm     843 packages installed
cores   10        MemTotal 7,397,724 kB (≈7.06 GiB)
rootfs  f2fs     (stat -f -c %T /)
```

## 2. The kernel is FAKE — two independent surfaces lie

```
$ uname -a
Linux localhost 6.17.0-PRoot-Distro #1 SMP PREEMPT_DYNAMIC Fri, 10 Oct 2025 ... aarch64

$ cat /proc/version
Linux version 6.17.0-PRoot-Distro (proot@termux) (gcc (GCC) 13.3.0 ...) #1 ...
```

Both say **6.17.0-PRoot-Distro**. The real kernel, read from the device:

```
$ adb_main.sh shell 'uname -a'
Linux localhost 6.1.162-android14-11 #1 SMP PREEMPT Mon Oct 19 11:41:26 UTC 2026 aarch64 Toybox
```

The give-aways: the build string names **`proot@termux`** as the compiler owner,
the date is a round `2025-10-10 00:00:00`, and `/usr/bin/uname` is a real ELF
binary (67,912 B) that has been replaced. This is proot-distro presenting a
plausible distro kernel so package scripts and `uname`-gated installers behave.

**Consequence:** any probe that infers kernel capability from `uname` here is
reading fiction. Kernel facts must come from the device (`adb shell`), never from
inside the proot. This is the same class as the "identity is `ro.product.device`,
never the transport" rule.

## 3. The `/proc` liveness map — MEASURED, not assumed

Read twice with a 0.4 s gap; identical ⇒ frozen snapshot.

| file | status | sample |
|---|---|---|
| `/proc/uptime` | **FROZEN** | `124.08 1164.47` — pinned at 124 s |
| `/proc/loadavg` | **FROZEN** | `0.12 0.07 0.02 2/165 765` |
| `/proc/stat` | **FROZEN** | `cpu 2030 0 3762 …` |
| `/proc/version` | **FROZEN** | fake kernel string |
| `/proc/vmstat` | **FROZEN** | `nr_free_pages 1743136 …` |
| `/proc/cpuinfo` | **FROZEN** | `processor : 0 / BogoMIPS : 51.20 …` |
| `/proc/meminfo` | **live** | `MemFree` moved 180,260 → 172,180 kB |
| `/proc/self/stat` | **live** | own process, changes per spawn |
| `/proc/swaps` | **DENIED** | unreadable |
| `/proc/diskstats` | **DENIED** | unreadable |
| `/proc/net/dev` | **DENIED** | unreadable |

**6 frozen · 2 live · 3 denied.**

This sharpens the earlier finding. `PROCESS-VISIBILITY-IN-PROOT.md` recorded
uptime/loadavg/stat as frozen; the freezing is now known to extend to `vmstat`,
`version` **and `cpuinfo`**, while `meminfo` is genuinely live. The split is not
"all of /proc is fake" — it is **specific files are bind-mounted static
snapshots**, and you cannot tell which without the two-read test.

> **CORRECTION 2026-12-04 (see `PROOT-FAKES-EVERYTHING-20261204.md` §st_size):** "frozen"
> does not mean "faked". The `st_size` discriminator shows uptime/loadavg/stat/version/vmstat
> are **synthesised** (non-zero size = real files with bytes), but `cpuinfo` is **genuine
> procfs** (size 0) whose content is static *by nature* — CPU info never changes. So the
> rule "do not derive CPU frequency from `cpuinfo` here" still holds, but the reason is
> "static by nature", not "proot faked it".

### RE-TESTED AFTER AN OTA REBOOT (2026-12-02 ~21:30 SAST / 19:30 UTC)

The device rebooted during this session: `ro.boot.bootreason = reboot,ota`, device-layer
`/proc/uptime` = 1866 s (~31 min). Two consequences, one of which refines this doc:

- **The frozen set is still frozen.** `/proc/uptime` read twice 2 s apart on the proot
  side returned `124.08` both times — `identical=YES-FROZEN`. So the finding survives a
  reboot and is not an artefact of one boot.
- **The value is UNCHANGED ACROSS THE REBOOT, and that is the stronger result.** This doc
  recorded `124.08` at ~17:00 UTC, before the reboot, and the same `124.08` reads now,
  after it. A proot-local file that does not change when the kernel restarts is not
  "frozen at proot start" — **it is a static snapshot written once**, at image creation
  or install, and never refreshed. The earlier wording ("bind-mounted static snapshots")
  was directionally right and too weak: the snapshots are permanent, so every uptime,
  load, CPU-frequency and CPU-time figure read from inside this proot is not merely
  stale, it is a fixed constant that will never agree with any device-side reading.

NB: an attempted device-layer re-test inside the same probe returned empty values — a
quoting fault in the nested shell (the `$( )` references did not survive), not an empty
result. The device-layer `uptime` (1866 s) was read separately and is a real reading.

Practical rules that follow:

- **Never** derive uptime, load, CPU frequency or CPU time from this proot.
  `cpuinfo` being frozen means a frequency reading from it is a snapshot of some
  earlier moment, not now.
- **Do** trust `meminfo` for a coarse RAM picture, but the device's own
  `dumpsys meminfo` is the authority.
- Swap configuration cannot be read here at all (`/proc/swaps` denied) — the
  zram facts in `SM-S721B-TUNING.md` came from the device side, correctly.

## 4. `/proc/mounts` shows the WRONG namespace

```
$ grep " / " /proc/mounts
/dev/block/dm-6 / erofs ro,seclabel,relatime,user_xattr,acl,...

$ stat -f -c %T /
f2fs
```

`/proc/mounts` reports **Android's** mount table — `/` as the read-only `erofs`
system partition. The proot's actual root lives on `/data`, which is **f2fs**,
and `stat -f` is the probe that reports it correctly.

So: `/proc/mounts` is not wrong data, it is the **wrong process's view**. Use
`stat -f` / `df` for the proot's own storage, and `adb shell` for the device's.

## 5. What this means for earlier work

Nothing in the memory repo is contradicted. The docs that needed kernel or swap
facts already sourced them from the device (`SM-S721B-TUNING.md`,
`DEVICE-STATE-VERIFY-20261130.md`), which is why they are right. This doc just
makes the boundary explicit and testable.

---

## Evidence tags

- **VERIFIED** (2026-12-02): openSUSE Tumbleweed `20261125`; glibc 2.44; gcc
  16.2.1; make 4.4.1; 843 rpm; 10 cores; MemTotal 7,397,724 kB; rootfs f2fs via
  `stat -f`; `uname`/`/proc/version` fake vs device `6.1.162-android14-11`;
  the 11-file liveness sweep with 0.4 s double-read; `/proc/mounts` erofs vs
  `stat -f` f2fs.
- **RECORDED:** `PROCESS-VISIBILITY-IN-PROOT.md`'s original three-file frozen
  set — confirmed and extended.
- **NOT CHECKED:** whether the frozen snapshots ever refresh (a longer
  observation, e.g. across an hour, would show if they are rewritten
  periodically or written once at proot start); `proot --version` did not emit a
  parsable version line, so the exact proot build is unrecorded.
- **INCONCLUSIVE:** whether `/proc/meminfo` is a passthrough of the device's
  global memory or a per-namespace view — it is live either way, but the
  semantics are untested.

## CORRECTION 2026-12-18 — the frozen /proc files are proot-distro sysdata bind-mounts

Mechanism found (see `PROOT-DISTRO-SYSDATA-METADATA-20261218.md`): `/proc/uptime|loadavg|stat|version|vmstat`
are `containers/tumbleweed/sysdata/*` files bind-mounted over `/proc` by proot-distro
(`cmp` byte-identical 5/5; `sys_empty` → `/sys/fs/selinux`). They are static because they are
static files, not because proot fakes syscalls. **`/proc/cpuinfo` is NOT bound** and is the
real kernel file (aarch64 has no "cpu MHz" field, so the earlier double-read "frozen" verdict
compared empty to empty — INCONCLUSIVE, not frozen). Frozen set = 5 bound files.
