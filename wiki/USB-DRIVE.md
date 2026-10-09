# The USB drives — what they actually are

**Status: VERIFIED 2026-10-09** by `dumpsys mount` (vold), which reports the disk's own
self-description rather than a guess from the block-device size.

Two disks are attached: an **80 GB spinning disk** (identified) and a **second SSD that
Android cannot read at all**. Only the first is verified — the second is diagnosed from vold's
own failure, and its size and format remain unverified because uid 2000 cannot read it.

| field | value |
|---|---|
| label | **ST380215** |
| size | 80026361856 bytes (**80 GB**) |
| flags | `USB` |
| volumeCount | 2 |
| partition 1 | `ntfs`, fsUuid `70402EB4402E8148`, fsLabel **`System Reserved`** |
| partition 2 | `ntfs`, fsUuid `64703A88703A614A`, fsLabel empty |
| block device | `sdf` — `sdf1` 102400 KiB, `sdf2` 78046208 KiB |
| USB path | `xhci-hcd-exynos.3.auto/usb1/1-1/1-1.3/1-1.3.1:1.0` |
| state during test | mounted `ro,ntfs3` → later `unmounted`, `sdf` still present |

**`ST380215` is a Seagate Barracuda 7200.11 — an 80 GB 3.5" SATA hard disk**, not an optical
drive and not an SSD. The self-description is unambiguous: the model string is the disk's own
ATA identify, and the "System Reserved" partition means it came out of a Windows machine.

This matters because the two candidate identities imply different things:

- **SSD** — no seek penalty, so it *could* have been a metadata tier if it were writable.
- **Optical drive** — slow random access; the "metadata is faster" observation would have to
  come from the drive reading a small TOC first, which is a real effect but a different one.
- **spinning disk (what it is)** — the slowest of the three for random reads, and randomly
  wrong for a latency tier even if the lab could write to it.

So the earlier verdict stands, now for a second, independent reason: it was mounted **`ro`**
*and* it is a spinning disk behind a USB bridge.

## Why it still cannot be a tier

1. **`ro` mount** — `ntfs3` mounted `ro,dirsync,nosuid,nodev,noexec,noatime`; nothing can be
   written to it.
2. **`/mnt/media_rw/*` Permission denied for uid 2000** — the adb shell is outside the
   `media_rw` group (gid 1077), so it cannot even read the contents.
3. **`/mnt/media_rw/` does not exist inside the proot** — no visibility at all from where the
   lab runs.
4. **A USB 2.0/3.0 bridge plus 7200 rpm mechanics** — the transport penalty alone would put it
   behind the 155 ms adb floor, and its random-read latency behind local flash by orders of
   magnitude.

## The second disk: a 120 GB SSD that Android cannot read

`dumpsys mount` lists **two** USB disks. The second is almost certainly the SSD:

```
flags=USB size=-1 label=Generic volumeCount=0
```

`size=-1` (unknown) and `volumeCount=0` (no volumes) is why it does not appear on the phone
side — vold found no mountable volume, so nothing was ever mounted for it.

The reason is in the same dump, three times over:

```
vold sgdisk failed to scan /dev/block/vold/disk:8,96
```

Disk `8,96` is the `sdg` block device. vold's partition-table probe (`sgdisk --android-dump`)
**failed** — GPT *and* MBR both unreadable — so vold created zero volumes. That is exactly
the "not showing, maybe due to its format" symptom.

What I could **not** establish, and will not guess:

- **its real size.** vold reports `-1`, and `sdg` has since dropped off `/proc/partitions`
  entirely (only `sdf`, the 80 GB Seagate, remains). The 120 GB figure is from the user, not
  measured here.
- **its filesystem.** `dd if=/dev/block/sdg bs=512 count=1` → **Permission denied** for
  uid 2000, so sector 0 was never read. The format is unverified.

Usual causes of `sgdisk` failing on a whole SSD: a filesystem written directly to the device
with no partition table (`mkfs.ext4 /dev/sdX` rather than `/dev/sdX1`), a GPT whose protective
MBR this build rejects, or a layout vold does not know.

**This cannot be repaired from the lab.** uid 2000 cannot read the raw block device, there is
no root, and the failing probe is vold's own. Making it usable means repartition + format —
most safely on a PC. Nothing here should be attempted blind: it would destroy whatever is on
the disk, and the disk's contents are currently unreadable and therefore unknown.

## The measured alternative, which already exists

| call | p50 |
|---|---|
| local read on `/` (f2fs, `inline_data`) | **0.37 ms** |
| adb `echo` | 155 ms (419×) |
| `pm list packages -3` | 219 ms (590×) |
| `dumpsys package` | 6 149 ms + 12 MB |

The lab does not need a second device. It needs to stop crossing the device link, and to stop
re-deriving what is already parsed — see `wiki/METADATA-TIER.md`.

## Reproduce

```
adb shell 'dumpsys mount | grep -E "ST38|fsType=ntfs"'
```
