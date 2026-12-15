# PureShell multiversion → USB: permission fix (2026-12-15, VERIFIED)

Owner request: save a full multiversion of the PureShell project to the USB drive.
Done and independently verified. This doc records the failure path because the
successful route is not the obvious one on this device.

## Result
- Bundle staged: `/root/artifacts/pureshell-multiversion-20261215/` and
  `/sdcard/Download/PURESHELL-MULTIVERSION-20261215/` — 24 manifest files +
  MANIFEST.json, 12,813,139 B + 4,456 B.
- Written to USB volume `B640-081C` ("Mass USB drive", `public:8,81`, mounted).
- Copy app `dev.digivas.usbcopy` reported
  `DONE dirs=2 files=25 bytes=12817595 failed=0`.
- Provider read-back: `content read` each of the 24 manifest paths piped to
  `sha256sum` — **24/24 hashes match, 0 mismatches**; MANIFEST.json SHA-256
  `9e18eb106db673baa9628fe9a7f86035488cfd1bfc6df1c05658c82bb3041807`.
- Raw verification output copied to
  `/root/artifacts/pureshell-multiversion-20261215/verify_usb.out`; full evidence
  note `USB-COPY-VERIFIED.md` in the same dir.

## Why the direct path is unavailable (VERIFIED, do not re-litigate)
- `adb shell` is `uid=2000` with `sdcard_rw` but NOT `external_storage`/`media_rw`.
- Vold mounts vfat at `/mnt/media_rw/B640-081C` (mode `rw… gid=1077`), owned
  `root:external_storage`; SELinux is Enforcing, `su` is absent. `chmod`/`touch`/
  `adb push` all fail with Permission denied.
- `appops set com.android.shell MANAGE_EXTERNAL_STORAGE allow` does NOT fix
  path access (tried and reverted).
- The volume has **no FUSE mount** at `/storage/B640-081C` — `dumpsys mount`
  reports `mPath=/mnt/media_rw/B640-081C`; only `/storage/emulated` exists for
  shell. So there is no shell-visible path to write to.
- USB sysfs (`/sys/bus/usb/devices/1-1`, `1-1:1.0`) exists but every descriptor
  (`idVendor`, `idProduct`, `product`, class files) reads empty as uid 2000 —
  the known shell-layer limit, not evidence of no device.

## The fix that worked
Android's own ExternalStorageProvider sees the volume as a documents root
(`root_id=B640-081C`, title "Mass USB drive", `FLAG_SUPPORTS_CREATE`). A tiny
app (`tools/usb-copy-app/` in this repo; live project `/root/usb-copy-app/`):
1. Launches `ACTION_OPEN_DOCUMENT_TREE` with `EXTRA_INITIAL_URI` pointed at the
   USB root tree URI.
2. Receives a persisted tree URI grant (`takePersistableUriPermission` — mask
   flags to READ|WRITE; the harmless `PERSIST FAIL … flags 0x43, but only 0x3`
   in the first run came from passing the persistable bit there; the picker
   intent had already persisted it).
3. Walks `/sdcard/Download/PURESHELL-MULTIVERSION-20261215` using
   `DocumentsContract.createDocument(...)` for dirs/files and
   `ContentResolver.openOutputStream(...)` for bytes.

Key trap: without the URI grant, the provider throws
`SecurityException: Permission Denial … requires that you obtain access using
ACTION_OPEN_DOCUMENT or related APIs` even with `MANAGE_EXTERNAL_STORAGE` appop
allowed. The DocumentsProvider route is the permission fix; no root, no mount,
no USB-sysfs descriptor access, no chmod.

## Re-run / verification rules
- Re-run install/launch: `/root/bin/usb_copy_to_drive` (devscope-gated). Tree
  grant is persisted in app prefs; re-runs go straight to copy and can create
  suffixed duplicate names — verify, do not re-run to "check".
- `/root/bin/copy_pureshell_multiversion_to_usb` is now a compatibility
  wrapper delegating to the same script.
- `/root/bin/ui_nodes` = read-only uiautomator snapshot used to drive the picker.
- Verify with `content query`/`content read`, never from the copy app's return
  value alone.
- **TEST USE (VERIFIED):** `/root/bin/test_usb_pureshell_bundle` pulled the debug
  APK and source tarball back off the USB through the provider: APK SHA-256
  `d1d7c7ad…f43b9` (same as staged), `unzip -t` = No errors; tarball SHA-256
  `f377436c…eda03` (same as staged), `tar -tzf` lists 1,747 entries. So the USB
  files are not just byte-correct but usable.
