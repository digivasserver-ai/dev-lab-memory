# Android USB Bridge — making this lab read any storage device like a PC

Status: **CONCEPT + VERIFIED findings, 2026-10-15/16** (written from the "3 storage devices / TV" session
at 80% token wrap; evidence tagged below). Not yet implemented.

## The gap, spec'd from real failures (not theory)

The user's 3 drives attached to the TV (AI PONT) surfaced every layer of it:

1. **vold is the only mount path.** When vold's `sgdisk --android-dump` fails (exit 8), it creates zero
   volumes and *nothing* — file managers, FTP, apps — can see the drive. VERIFIED on TV (Alcor Micro
   058f:1234, `disk:8,0`, 2026-10-16) and previously on the phone (mystery SSD, `disk:8,96`, 2026-10-09).
   Same signature both times: `size=-1 label=Generic`.
2. **Raw access is root-locked.** `/dev/block/sda` is `brw------- root root`; `dd` as shell → denied.
   `/sys/class/block/*` → SELinux denied for shell. `adb root` → *"adbd cannot run as root in production
   builds"* on **both** devices. No side channel exists.
3. **No kernel escape hatches.** NBD/loop/fuse-mount all need kernel modules or `/dev/fuse`; the proot gets
   `Permission denied` on `/dev/fuse`. (fuse3 is installed; unusable.)
4. **No fs/recovery tooling on Android itself.** A PC has ntfs-3g, testdisk, photorec, ddrescue, gparted.
   Android has none of it, nor any way to run it against a drive it cannot open.

**The missing piece is exactly one thing: a vold-independent raw byte path to the drive.**
Everything else the lab either has or can get: the proot is a full Linux userland (openSUSE Tumbleweed
aarch64) that already CAN run the PC toolchain — `zypper` has `testdisk`, `photorec`, `qphotorec`,
`gnu_ddrescue`, `ntfs-3g` (2026.7.7), `mtools`, `exfatprogs` (VERIFIED available 2026-10-16).

## The method

```
[drive] ──USB── [device: phone or TV]
                     │  (1) BRIDGE APP: UsbManager → Bulk-Only Transport + SCSI
                     │      (READ10 / READ CAPACITY / INQUIRY / WRITE10)
                     │      vold-independent — reads the partition table itself
                     ▼
                 HTTP/NBD on TCP  (localhost if drive on the phone = no WiFi hop)
                     ▼
[proot: openSUSE aarch64]  (2) LAB TOOLCHAIN on the exposed bytes:
                 /meta  → device capacity, sector size, MBR/GPT dump (finally SEE the disk)
                 /raw?off=&len= → read ranges; `pull` → local .img (resumable)
                 then: fdisk/sfdisk/file on the image · ntfs-3g utils · mtools · photorec/testdisk
                 · ddrescue (error-tolerant) — all userspace, no kernel mounts needed
                     ▼
             (3) WRITE PATH (phase 3): PUT ranges → repartition + mkfs (fix-drive flow)
                     ▼
             (4) INTEGRATION: map_storage includes bridge drives; automations (MEGA, indexing)
```

Phases: **P1** read-only raw + /meta (proves it on the blocked drives) → **P2** FAT browse +
full lab toolchain wrapper (`/root/usb_bridge.sh`) → **P3** write/repartition ("fix the drive from
the phone") → **P4** lab integration.

## Prior art (checked, not assumed)

- **libaums** (magnusja) — Apache-2.0, 1.4k★: "access USB Mass Storage devices on Android without
  rooting". SCSI command set + FAT32; ships **httpserver** + storageprovider + libusb-communication
  modules. Its original package is `com.github.mjdev.libaums` — and **that exact package is embedded in
  BOTH TV file managers** (`com.alphainventor.filemanager` "File Manager +", `com.cxinventor.file.explorer`
  "Cx File Explorer"), which is why they can talk to raw USB at all: VERIFIED by pulling both APKs from
  the TV and grepping the dex (markers: `mjdev`, `com/github/mjdev`, `UsbFile`, `bulkTransfer`,
  `claimInterface`, `Fat32`, `CSW`). alphaInventor **already holds USB permission** for our blocked Alcor
  drive (uid 10097) — the userspace driver is running on the TV *today*; its UI just showed no USB tile
  for this drive.
- **EtchDroid** — GPL-3.0, 3.5k★, active: writes OS images to USB, no root. Explicitly does **not**
  support USB hard drives/SSDs or hubs/docks — a reminder that power/hub limits are real, and that the
  read/export half is the underserved one.
- Not yet surveyed: Paragon's commercial NTFS/exFAT userspace mounter (known, unverified here).

**So the gap is not "how to talk USB without root" (solved: libaums/mjdev) — it is the *unbroken
loop*: raw access + partition awareness + export to a real Linux toolchain + write-back + lab
integration, on the device, vold-independent.** That loop is what this lab is uniquely positioned to build.

## Honest limits

- **Throughput**: TV→lab pull measured **2.4–2.6 MB/s** over WiFi (APK pulls, 2026-10-16). Phone-local
  (app + proot on the same device, localhost) avoids the WiFi hop and is the topology to build on.
  "As good as a PC" = capability parity, **not** speed parity.
- **Power**: TV USB ports ≈500 mA; spinning drives need their own PSU / powered hub (EtchDroid's stated
  HDD limitation rhymes with this). The current case's keyboard port proved a drive *can* enumerate.
- **arm32 TV**: builds must include `armeabi-v7a` to also serve the TV.
- USB permission is per-attach and user-visible (one dialog per device) — acceptable.

## Open experiments (next sessions)

1. **MJDEV path on TV**: open File Manager + with the drive attached; `UsbAttachActivity` fired on attach —
   find where its USB/OTG browse lives (home screen tiles shown 2026-10-16 did not include it).
   If it browses → extract path for today's drive *without* building anything.
2. **FTP re-test**: restart "Access from network" with the drive attached, re-list the FTP root
   (the FTP host app is the libaums-embedding one; earlier root had only `device`). Credentials are
   shown on the TV's own screen — not stored in this repo.
3. **Bridge prototype**: minimal app — open mass-storage device, READ10 sector 0, serve `/meta`.
   First payload: the actual partition table of the blocked Alcor drive (nobody has seen it yet).
4. **Toolkit install** (one `zypper in`): testdisk photorec gnu_ddrescue ntfs-3g mtools exfatprogs.
5. Then: the user's other 2 drives, one at a time, same known-good port.

## Evidence index

- TV vold log 2026-10-16 01:22:56: `sgdisk failed to scan /dev/block/vold/disk:8,0` (exit 8, ×3) →
  `DiskInfo{disk:8,0}: flags=ADOPTABLE|USB size=-1 label=Generic`; USB attach event
  `vidpid 058f:1234 … Alcor Micro/Mass Storage Device … Storage: true`; keyboard on the same controller
  enumerated normally. Details + session handoff: `INBOX.md` relay entry 2026-10-16 (TV/USB session).
- APK audit / prior-art fetches / zypper availability: this session (files in `/tmp/opencode/`, not
  committed — evidence gate blocks APKs/screenshots in the repo).
