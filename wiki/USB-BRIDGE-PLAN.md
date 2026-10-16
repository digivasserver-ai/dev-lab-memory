# USB Bridge — Drive Read Project Plan

**Status:** PLAN (not implemented yet).  
**Goal:** Make the dev lab read any USB storage device like a PC, vold-independent, then feed the bytes into `storage_map.db` and expose public summary via GitHub profile.

---

## 1. Current verified state (2026-10-16)

### The one drive we can see
TV (AI PONT, `adb_tv.sh`) enumerates exactly one external USB mass-storage device:

| field | value |
|---|---|
| identity | Alcor Micro `058F:1234` "Mass Storage Device" |
| bus path | `/dev/bus/usb/002/004` |
| port | TV USB2 EHCI `Mstar-ehci-2/usb2/2-1` (known-good port) |
| class | 8/6/80 = Mass Storage, SCSI Bulk-Only |
| endpoints | bulk-IN `0x81` + bulk-OUT `0x01` (single LUN) |
| bMaxPower | raw 100 → 200 mA claimed |
| serial | null |
| vold disk | `disk:8,0`, flags `ADOPTABLE|USB`, size `-1`, label `Generic` |
| vold probe | `sgdisk --android-dump` exit 8 ×3 → **0 volumes** → unmountable |
| sysfs path | `/sys/devices/Mstar-ehci-2/usb2/2-1:1.0/host0/target0:0:0/0:0:0:0/block/sda` |
| USB permission | held by File Manager+ (uid 10097) |
| last attach | 2026-10-16 ~01:22 SAST, still present at re-check |

### What's NOT there (verified)
- No hub/dock device anywhere in either host's USB tree
- Phone (r12s): nothing attached, kernel `DISCONNECTED`, battery discharging
- Second SSD / "direct USB": not enumerated on either host
- Kernel `dmesg`, `/proc/partitions` (TV), `/dev/block/sda`, sysfs block attrs: all uid-2000 denied
- `adb root`: denied on both (production builds)
- Logcat buffer: attach rotated out (only ~3 h retained)

### Working assets on the TV
- `com.github.mjdev` libaums embedded in **File Manager+** (`com.alphainventor.filemanager`) and **Cx File Explorer** — userspace SCSI+BOT driver is on-device today
- File Manager+ already holds USB permission for this drive
- **No USB tile** appears in File Manager+ UI for it → driver present but not gated to surface raw unmounted devices

---

## 2. Phases (from ANDROID-USB-BRIDGE.md)

| phase | goal | exit criterion |
|---|---|---|
| **P1** | Read-only raw + `/meta`: prove we can read sector 0 / partition table of the blocked Alcor drive | `cat`-equivalent first 512 bytes delivered via HTTP to proot |
| **P2** | FAT browse + lab toolchain wrapper `/root/usb_bridge.sh` | `ntfs-3g`/`testdisk`/`photorec`/`ddrescue`/`mtools`/`exfatprogs` installable + runnable against exposed bytes |
| **P3** | Write/repartition: "fix the drive from the phone" | PUT ranges → repartition + mkfs succeeds on a scratch volume |
| **P4** | Lab integration: `map_storage` includes bridge drives; MEGA + indexing consume them | bridge disks appear in `storage_map.db` scans |

---

## 3. Next concrete actions

1. **Attach watcher** — 20–60 s poll on TV reseat: capture any new vendor/product strings if dock/SSD is re-plugged (rules out power/brownout vs. truly not present).
2. **Bridge prototype** — minimal app: `UsbManager` open → Bulk-Only Transport → READ10 sector 0 → serve `/meta` (capacity, sector size, MBR/GPT dump). First payload: the Alcor drive's partition table.
3. **Toolchain install** — `zypper in testdisk photorec gnu_ddrescue ntfs-3g mtools exfatprogs` (verified available 2026-10-16).
4. **DB wiring** — add bridge scans to `storage_map.db` once bytes are readable (see §5).
5. **GitHub profile** — public summary (see §6; no secrets, no raw disk contents).

---

## 4. DB-ready records (`storage_map.db`)

Schema confirmed: `scans(id, ts)`, `disks(scan_id, filesystem, size, used, avail, use_pct, mount)`, `files(scan_id, dir, name, path, size_bytes, mtime)`, `sessions(id, ts, scan_id, ...)`.

### Scan record (run when bridge read completes)
```sql
INSERT INTO scans (ts) VALUES (strftime('%s','now') OR <unix_ts>);
-- returns scan_id N
```

### Disk record for the Alcor (placeholder until P1 gives real size)
```sql
-- scan_id N from above; filesystem unknown until sector-0 read
INSERT INTO disks (scan_id, filesystem, size, used, avail, use_pct, mount)
VALUES (N, 'unknown', NULL, NULL, NULL, NULL, 'usb://058f:1234@tv-2-1');
```

### Files table — populated from bridge `/raw?off=&len=` pulls once readable
```sql
INSERT INTO files (scan_id, dir, name, path, size_bytes, mtime)
VALUES (N, 'usb', 'sector0.bin', 'usb://058f:1234/sector0.bin', 512, <mtime>);
```

**Rule:** never hand-write a live row without wrapping in the scan's transaction; write tmp-then-commit per signal-36 rules.

---

## 5. GitHub profile content (public-safe — no secrets)

Draft for `digivasserver-ai` profile README or a pinned repo description:

> **Digivas Connect Streaming** — ad-free Movies/TV streaming Android app (branded fork of CloudStream). Built on ARM via AGP 9.1.1, compileSdk 36, applicationId `com.digivas.connect`. Upstream GPL-3.0 terms apply; ships no content.
>
> **Dev lab:** continuous-AI lab on a Samsung Galaxy S24 FE (Android 16) in a Termux/proot openSUSE Tumbleweed. Memory layer: `MASTER_MAP.md`, `SESSION_INDEX.md`, `audit.jsonl`, mirrored to GitHub + GitLab.
>
> **USB bridge (in progress):** vold-independent raw USB mass-storage reader for Android — read blocked drives (Alcor 058F:1234 example) via userspace SCSI, serve bytes to a Linux toolchain (testdisk, ddrescue, ntfs-3g...). Phases P1–P4.

---

## 6. What needs a decision before committing

- **DB:** insert the placeholder scan/disk now (status "pending read"), or wait until P1 delivers real size/filesystem?
- **GitHub:** profile README update vs. new pinned repo `usb-bridge`? The profile repo is `digivasserver-ai/dev-lab-memory` (private) — public profile README is separate.
- **Watcher:** run the 20-s attach poll now, or proceed straight to bridge prototype?

Say which to lock in and I'll execute.