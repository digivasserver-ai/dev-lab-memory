# ADB ROUTE, STORAGE PATHS AND PARTITIONS — what is actually under each name

**Probed 2026-12-01 18:5xZ, read-only.** Question: *what does ADB route through — storage, file
paths, and partition/filesystem extensions?*

The short answer corrects a common assumption: **ADB does not route through storage at all, and it
mounts nothing.** It is two things — a *shell* as `uid 2000 (shell)` and a *sync channel* for
`push`/`pull`. Storage paths only become relevant *after* you are already on the other side.

---

## 1. The transport is a socket, not a filesystem

| transport | what it actually is | here |
|---|---|---|
| USB | a socket over the USB gadget/ADB interface | a USB link appears as **`emulator-5554`** in `adb devices -l` — the name is a *transport label*, not an emulator. Identity is `ro.product.device` = **r12s** |
| TCP | a socket to `IP:port` | wireless debugging; **the port rotates on every restart**, so it is never hardcoded (`/root/adb_main.sh` resolves it) |

Neither is a mount. `adb push`/`pull` speak adbd's **sync protocol** over that socket; the bytes are
written by `adbd` on the device side, not by a mount you can `cd` into.

**Live state at probe time: `adb devices -l` → empty.** Every device-side item below is therefore
**RECORDED from the kernel mount table and `statfs` via the proot**, which sees the same kernel — not
re-tested through a transport. That distinction matters and is stated per row.

## 2. Storage, by real identity

`statfs` is authoritative for *type*; `/proc/mounts` is authoritative for *what is mounted where*.

| path | device | filesystem | mode | note |
|---|---|---|---|---|
| `/data` | `dm-72` | **f2fs** | rw | the userdata partition. **224 GB**, 58 805 755 blocks × 4096 |
| `/sdcard`, `/storage/emulated/0` | `/dev/fuse` | **fuse** | rw | **not a partition** — a FUSE daemon projecting `/mnt/user/0/emulated`, i.e. the same `dm-72` blocks through a permission layer |
| `/` (Android) | `dm-6` | **erofs** | ro | the system root, read-only |
| `/system` | `dm-6` | **erofs** | ro | |
| `/vendor` | `dm-7` | **erofs** | ro | |
| `/product` | `dm-10` | **erofs** | ro | |
| `/odm` | `dm-11` | **erofs** | ro | |
| `/prism`, `/optics` | `dm-12`, `dm-13` | **ext4** | ro | vendor carve-outs |
| `/metadata` | `by-name/metadata` | **f2fs** | rw | |
| `/mnt/vendor/efs` | `sda1` | **ext4** | rw | IMEI/EFS — a *physical* slice |
| `/mnt/vendor/cpefs` | `sdd1` | **ext4** | rw | |
| `/apex/*` | `dm-27…dm-55` | **ext4** | ro | each APEX is its own loop/dm image |
| `/apex` | — | **tmpfs** | rw | |

**Same disk, three names.** `/data`, `/sdcard` and `/storage/emulated/0` all report
**58 805 755 blocks / 4096** — they are one f2fs partition seen three ways. Quoting "free space" from
two of them is not two measurements.

## 3. "Partition extensions" — two separate vocabularies

**(a) Partition naming**, three families on this handset:

- **`dm-N`** — device-mapper *logical* nodes: `dm-6` (system), `dm-7` (vendor), `dm-10` (product),
  `dm-11` (odm), `dm-72` (userdata), `dm-12/13` (prism/optics), `dm-27…55` (APEX). The physical →
  logical mapping is why a partition's number is far above its position.
- **`sdaN` / `sddN`** — *physical* slices: `sda1` = efs, `sda13` = dtbo, `sda14` = blcmd,
  `sda15` = boot, `sda34` = cache, `sdd1` = cpefs.
- **`by-name/`** — stable symlinks (`/dev/block/by-name/boot → sda15`, `…/metadata`). **These are
  listable from the proot even though the raw table is not** — see §4.

**(b) Filesystem types**, which is what "extension" usually means in practice:

| fs | where | why that one |
|---|---|---|
| **f2fs** | userdata, metadata | flash-friendly, has `inline_data`+`inline_dentry`+`lz4` — small files live inside the inode, so the "fast metadata tier" already exists locally |
| **erofs** | system/vendor/product/odm | compressed **read-only** image format; that is why `/system` reports `free=0` — it is not full, it is immutable |
| **ext4** | efs, cpefs, prism, optics, APEX | journalled, mutable where a vendor needs rw |
| **fuse** | `/sdcard` | per-app storage redirection, not a disk format |
| **tmpfs** | `/dev`, `/mnt`, `/apex` | RAM |
| **ntfs3 / vfat** | *USB disks* (separate, see `wiki/USB-DRIVE.md`) | not part of this handset's layout |

`/system` reading `free=0 blocks` is **not** a full filesystem — it is erofs, which has no free space
to report. Reading that as "disk full" is a misread the lab has hit before.

## 4. What the proot can and cannot see

| probe | result | meaning |
|---|---|---|
| `/proc/mounts` | **readable** | full mount table, all of §2 |
| `statfs` on any path | **works** | filesystem type + block counts |
| `/dev/block/by-name/` | **listable** — returns `blcmd → sda14`, `boot → sda15`, `cache → sda34`, `efs → sda1`, `cpefs → sdd1`, … | the *names* are an SELinux-readable directory |
| `/proc/partitions` | **Permission denied** | the raw partition table is not readable by an app uid — an empty read here is INCONCLUSIVE, not "no partitions" |
| `/data/media/0` | **DENIED** | that is why `/sdcard` exists as a FUSE view: the same bytes are reachable *through* the daemon, not directly |

That last pair is the whole design in one line: **the friendly path is a projection, and the raw path
is denied.**

## 5. The trap this probe exposed: `/` means two different things

Inside the proot, `statfs("/")` returns **f2fs, 58 805 755 blocks** — because proot rewrites paths and
the proot's `/` is a directory living on `/data`. But `/proc/mounts` says **`/` is `dm-6 erofs ro`**,
because the kernel table still describes Android's root.

Both are correct about different objects. So:

> `df` in this proot is telling you about `/data`, not about Android's `/system`.

Never compare a proot `df /` against a device `df /system` and call the difference a change.

## 6. Related
- `wiki/USB-DRIVE.md` — the two USB disks (`ntfs3`, `ro`, unreadable second SSD)
- `wiki/USB-INDEX.md` — both USB roles; why the proot cannot open `/dev/bus/usb`
- `wiki/METADATA-TIER.md` — the measured cost of a local read vs an adb call
- `wiki/ADB-LINK-VIA-SHELL.md` — restoring the transport when it drops
- `MEMORY-CORE.md` F-071 (`/` is f2fs inline_data) — confirmed again here, and now scoped: that is true
  of the *proot's* `/`, while Android's `/` is erofs
