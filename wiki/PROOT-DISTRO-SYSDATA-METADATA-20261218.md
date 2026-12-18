# proot-distro ↔ metadata state: the correlation is structural (VERIFIED 2026-12-18)

Owner: *"i just realised there is a correlation between proot-distro and my meta-data state."*
**VERDICT: YES — they are the same object, in two measurable senses.** The lab's metadata
state *lives inside* the proot-distro `tumbleweed` container rootfs (same inodes), and the
"frozen `/proc` metadata" the lab has been documenting is literally proot-distro's
`containers/tumbleweed/sysdata/` files bind-mounted over `/proc`.

All reads are read-only, taken on `r12s` (Android 17/SDK 37) 2026-12-18 ~09:40–09:47Z.

## 1. The lab state IS the container rootfs — same inodes

The running proot's argv (`/proc/5155/cmdline`, pid re-reads may differ):

```
/data/data/com.termux/files/usr/bin/proot --link2symlink --sysvipc --kernel-release=...6.17.0-PRoot-Distro... -L --change-id=0:0 --rootfs=. --cwd=/root ... (33 --bind= args)
```

`--rootfs=.` = the container rootfs. Inode equality across the two paths:

| file | inode (container rootfs path) | inode (proot `/root`) |
|---|---|---|
| `dev-lab-memory/MEMORY-CORE.md` | 3264214 | 3264214 |
| `storage_map.db` | 169423 | 169423 |
| `.local/share/opencode/opencode.db` | 81651 | 81651 |

Paths compared:
`/data/data/com.termux/files/usr/var/lib/proot-distro/containers/tumbleweed/rootfs/root/...`
vs `/root/...` — identical inodes, i.e. the memory repo, the storage map DB and the
OpenCode session DB are not copies, they are the files inside the proot-distro container.
(`/root` file count == rootfs `root/` count: 418.)

**Consequence (a):** `proot-distro reset tumbleweed` / reinstall / container removal would
destroy the lab metadata state. Only the two git mirrors + Mega tarballs are off-device.

## 2. The "frozen /proc" files are proot-distro's sysdata bind-mounts

`tr '\0' '\n' < /proc/5155/cmdline | grep -- --bind=` shows 10 binds from the container's
`sysdata/` (`containers/tumbleweed/sysdata/`):

| sysdata file | bound over |
|---|---|
| `loadavg` | `/proc/loadavg` |
| `stat` | `/proc/stat` |
| `uptime` | `/proc/uptime` |
| `version` | `/proc/version` |
| `vmstat` | `/proc/vmstat` |
| `sys_empty/` | `/sys/fs/selinux` |
| `sysctl_entry_cap_last_cap` | `/proc/sys/kernel/cap_last_cap` |
| `sysctl_inotify_max_user_watches` | `/proc/sys/fs/inotify/max_user_watches` |
| `sysctl_kernel_overflowuid` | `/proc/sys/kernel/overflowuid` |
| `sysctl_kernel_overflowgid` | `/proc/sys/kernel/overflowgid` |

`cmp` is **byte-identical** (5/5) between `/proc/<f>` and `sysdata/<f>` for
uptime, loadavg, stat, version, vmstat. The values are a snapshot, not a fake syscall:

```
uptime  : 124.08 1164.47        (mtime 2026-10-24 21:47)
loadavg : 0.12 0.07 0.02 2/165 765   (mtime 2026-09-30 09:04)
version : Linux version 6.17.0-PRoot-Distro (proot@termux) ...
stat / vmstat : frozen blobs (stat updated 2026-10-24 21:47)
```

`/sys/fs/selinux` resolves to `sysdata/sys_empty` → `0` entries (that is the empty
"selinux" seen earlier).

This is the **mechanism** behind the six-frozen-file finding in
`LINUX-SIDE-VERIFY-20261202.md`: the files are static because they are static files
from the container's `sysdata/`, captured at container install (Sep 30) with `stat` and
`uptime` updated once on Oct 24 — NOT because proot fakes the syscalls.

**CORRECTION — the sixth "frozen" file was an empty-probe artefact.** `/proc/cpuinfo` is
**not** in the bind list; it is the real kernel `/proc/cpuinfo` passed through `--bind=/proc`
(90 lines, identical first 8 lines to `adb shell head /proc/cpuinfo`: BogoMIPS 51.20,
CPU part 0xd80, etc.). aarch64 cpuinfo has **no "cpu MHz" field** — a `grep 'cpu MHz'`
returned empty both times, so the old double-read "identical ⇒ frozen" result was
comparing empty to empty. Corrected classification: 5 bound-static files, cpuinfo is a
passthrough (static content by aarch64 nature, not a fake).

## 3. proot-distro's own metadata surface (context)

- `var/lib/proot-distro/sessions/` holds **3,621** per-session JSONs (~225 B each:
  pid, container, kind, command, user, start_time, flags).
- `du -sh` = **15 MB** for ~0.8 MB of content — 8×512B blocks = 4 KB each, despite `/data`
  mounting f2fs with `inline_data,inline_dentry` (same dev fe48/dm-72 as `/root`).
- **3,547 stale by /proc pid** vs **2 live by flock** (`active_sessions()` = 2): liveness
  is the exclusive flock inherited by the session, not the pid name; stale files are
  pruned only when `active_sessions()` runs.
- `/data` and `/metadata` are both f2fs (`inline_data,...`); `/metadata` (63,488 K total,
  27,192 K free = 42% free, `dumpsys diskstats`) is unreadable to shell uid 2000
  (`Permission denied` — INCONCLUSIVE scope; property `ro.crypto.metadata.enabled=true`,
  `ro.crypto.type=file`, `ro.crypto.state=encrypted`). This is the FBE metadata partition
  and is a different object from the sysdata files above — no linkage found.

## Evidence commands (bounded, read-only)

```sh
# 1. rootfs identity
stat -c '%i %s %n' /data/data/com.termux/files/usr/var/lib/proot-distro/containers/tumbleweed/rootfs/root/{dev-lab-memory/MEMORY-CORE.md,storage_map.db}
stat -c '%i %s %n' /root/{dev-lab-memory/MEMORY-CORE.md,storage_map.db}
# 2. bind list
tr '\0' '\n' < /proc/$(pgrep -f 'proot.*--rootfs' | head -1)/cmdline | grep -- '^--bind='
# 3. identity
cmp /proc/uptime /data/data/com.termux/files/usr/var/lib/proot-distro/containers/tumbleweed/sysdata/uptime
# 4. cpuinfo correction
wc -l /proc/cpuinfo; grep -c 'cpu MHz' /proc/cpuinfo   # 90; 0
```
