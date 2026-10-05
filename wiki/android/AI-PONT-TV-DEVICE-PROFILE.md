# Secondary Device Profile — AI PONT (Changhong TV)

Lab device, NOT the main device. It was previously committed here as the
main device profile by mistake; the main device is the SM-S721B.
Main device profile: `/root/device_profile.md` (live copy, outside this repo).
Target it with `/root/adb_tv.sh`. Fixed address, so no resolver needed.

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
- Total packages (f -f count): large
- Permissions groups: 1346
- Features: 59
- Services: 232
- Running processes: 461
- Settings: secure 116, system 38, global 389

## Build
- Build ID: UKNV.260504.001
- Board: changi
- Fingerprints: oboni/DVB99OB/changi:14/UKNV.260504.001/15339957:user/release-keys
- Verified boot: green, release-keys
