# USB Copy — DocumentsProvider bridge

Purpose: copy the staged PureShell multiversion bundle from phone storage to the
mounted public USB drive without shell/root access to `/mnt/media_rw/B640-081C`.

- Source: `/sdcard/Download/PURESHELL-MULTIVERSION-20261215/`
- Target root: ExternalStorageProvider document `B640-081C:` (shown as “Mass USB drive”)
- Mechanism: `ACTION_OPEN_DOCUMENT_TREE` → persisted URI permission →
  `DocumentsContract.createDocument` + `ContentResolver.openOutputStream`.
- No shell mount, no chmod, no root, no `/dev/bus/usb` access.

Install/launch: `/root/bin/usb_copy_to_drive`
Log: `/root/adb_main.sh logcat -d -s USBCOPY:I`

First attempt (2026-12-15) FAILED with `SecurityException: requires that you obtain
access using ACTION_OPEN_DOCUMENT or related APIs` — the provider enforces a URI
permission grant even with `MANAGE_EXTERNAL_STORAGE` appop allowed. The picker
flow above is the fix.

VERIFIED 2026-12-15: picker granted the USB tree URI; `USBCOPY` reported
`DONE dirs=2 files=25 bytes=12817595 failed=0`; provider queries list all files;
`content read` + `sha256sum` matched 24/24 manifest hashes. Evidence:
`/root/artifacts/pureshell-multiversion-20261215/USB-COPY-VERIFIED.md`.
The `PERSIST FAIL ... flags 0x43, but only 0x3 are allowed` line is benign —
the picker intent already persisted the grant.

Re-running copies again and the provider may suffix duplicate names; do not
re-run just to "check" — verify with `content query` / `content read` instead.
