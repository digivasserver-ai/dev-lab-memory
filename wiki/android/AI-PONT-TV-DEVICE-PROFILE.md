# Secondary Device Profile — AI PONT (Changhong TV)

Lab device, NOT the main device. It was previously committed here as the
main device profile by mistake; the main device is the SM-S721B.
Main device profile: `/root/device_profile.md` (live copy, outside this repo).
Target the TV with `/root/adb_tv.sh` (`$ADB_TV`). Fixed address, no resolver
needed. To aim the usual tools here, `export ADB=/root/adb_tv.sh`.

Probed 2026-10-05. Anything in "System" below is a count captured at that
moment and will drift.

## Basics
- Model: AI PONT
- Manufacturer: Changhong
- Device: changi
- Hardware: m7332
- Serial: G99GLO0CHOD00138042
- Android: 14 (SDK 34)
- Arch: armv8l (32-bit compat)
- Kernel: 5.15.192++ #2 SMP PREEMPT (Toybox)

## CPU/Memory/Storage
- CPUs: 4x ARMv8 Processor rev 4 (v8l)
- RAM: ~1.8G total (1.6G available)
- Swap: 700M (532M used)
- /data: 4.0G (69% used), /sdcard (fuse): 4.0G
- /system: 655M (100%), /vendor: 222M (100%)

## ADB
- Address: 192.168.1.12:5555 (fixed, connected)
- ADB enabled: 1
- UID 2000(shell), not root. No `su`.
- Product string: DVB99OB (so `adb devices -l` shows `product:DVB99OB`)

## Wireless ADB pairing (2026-10-15)
- User calls this set the "Omega Android TV"; the device self-reports `ro.product.manufacturer=Changhong`, `ro.product.model=AI PONT`, `ro.product.device=DVB99OB`, `ro.product.name=changi` — same physical TV as the profile above (serial G99GLO0CHOD00138042, the pairing GUID confirmed it). VERIFIED 2026-10-15
- Paired over wireless debugging: `adb pair 192.168.1.12:36755 <pairing code>` -> `Successfully paired to 192.168.1.12:36755 [guid=adb-G99GLO0CHOD00138042-IConDf]`. **Never store the pairing code in this repo** (one-time, expires).
- `adb connect 192.168.1.12:36755` **fails** ("failed to connect", entry shows `offline`): that port is the pair target only. Pairing itself makes adb auto-discover the TV over mDNS, and it appears as `adb-G99GLO0CHOD00138042-IConDf._adb-tls-connect._tcp  device`.
- The serial alone is NOT a valid `-s` target for an mDNS device (`device 'G99GLO0CHOD00138042' not found`); use the mDNS name or the fixed transport. The guid suffix changes on re-pair.
- After pairing, `adb connect 192.168.1.12:5555` still works, so the TV is reachable by BOTH transports; `/root/adb_tv.sh` (fixed 5555) is unaffected.
- Scope entries added 2026-10-15 in `/root/devscope/devices.md` for: `192.168.1.12:36755` (pair-only, rotates) and the mDNS name (read+state; re-add after re-pairing). `## Authorised destructive` still lists the phone `r12s` only — the TV is NOT destructive-authorised.

## Apps (3rd party, user)
- 9 user apps: Anydesk, Betapix Pluginstream TV, WebView Dev, aShellYou (in.hridayan.ashell), TCL Browser, VLC, Google Videos, WADB, File Manager

## Notes
- mCurrentFocus observed: Launcher/Browser/aShell depending on state
- ADB is reached via `/root/adb_tv.sh` (`$ADB_TV`). The TV was previously the
  default `$ADB` target, which sent `android_ctl.sh` / `playbook_run.sh` here
  instead of the phone; those tools now default to the SM-S721B.
- To drive the TV with the usual tools, opt in per shell:
  `export ADB=/root/adb_tv.sh`
- `android_ctl.sh info` on this device reports 3840x2160 native, overridden to
  1920x1080, density 320, AC + USB powered.
- 32-bit userland (armv8l): arm64-only tooling will not run here.

## Security/Root
- Root: su not available; boot verified green; flash locked? (value empty)
- Build tags: release-keys

## System
- User 3rd-party apps: 9
- Total packages: not counted here (the "large" note in the original was a
  placeholder, not a measurement — do not read it as a fact)
- Permissions groups: 1346
- Features: 59
- Services: 232
- Running processes: 461
- Settings: secure 116, system 38, global 389

## Not to be confused with the phone
The phone (SM-S721B) has 653 packages / 174 user 3rd-party, 10 cores, ~7.1 GiB
RAM, 224G `/data` at 33%, 1080x2340 @450dpi, arm64-v8a, Android 16. This TV is
4 cores, ~1.8G RAM, 4.0G `/data` at 69%, 3840x2160 @320dpi, armv8l, Android 14.

## Provenance of the mistakes this page records
1. The TV profile was written to `/root/device_profile.md` and
   `/root/DEV-LAB-NOTES.md`, and `$ADB` was pointed at `192.168.1.12:5555` in
   both `/root/adb_env.sh` and `/root/.config/profile.d/adb.sh`, so
   `android_ctl.sh` / `playbook_run.sh` drove the TV while this page was
   committed as "the device profile".
2. `hc_ping.sh` used bare `adb get-state`, which passes on ANY connected device,
   so a live TV would report the lab healthy even with the phone gone.
3. `.bashrc` read `ANDROID_SERIAL` from `/root/adb_endpoint.txt`, which is stale
   after any wireless-debugging restart because the port rotates.

## Build
- Build ID: UKNV.260504.001
- Board: changi
- Fingerprints: oboni/DVB99OB/changi:14/UKNV.260504.001/15339957:user/release-keys
- Verified boot: green, release-keys

## USB mass storage (VERIFIED 2026-10-16)
- Only storage device seen so far: `Alcor Micro / Mass Storage Device` (058f:1234). vold cannot parse
  its partition table (`sgdisk failed to scan /dev/block/vold/disk:8,0`, exit 8) → unmountable,
  `size=-1 label=Generic`. /dev/block/sda root-only; sysfs SELinux-denied; `adb root` denied.
- Both TV file managers embed `com.github.mjdev` libaums (userspace mass-storage driver); File Manager +
  (com.alphainventor.filemanager) holds USB permission (uid 10097) but showed no USB tile for this drive.
- File Manager "Access from network" FTP exposes internal storage only. Details: `wiki/ANDROID-USB-BRIDGE.md`.
