# USB index — one map of every USB fact and tool in the lab

**Built 2026-11-28** as a consolidation, not a new investigation. Every row carries its own
evidence tag and points to the owner doc where the command output lives. Do not hand-edit generated
maps (`MASTER_MAP.md`, `STORAGE_MAP.md`); this page is a durable reading-order entry.

## 1. The two USB roles — never conflate

| role | what it means here | what the proot can do |
|---|---|---|
| **phone as USB device** (to a host PC) | ADB-over-USB appears as `emulator-5554` in `adb devices -l`; the phone may expose MTP, ADB, RNDIS — `sys.usb.config` showed `mtp,adb` (2026-11-23) and later `rndis,adb` (2026-11-28) | can run `adb -s emulator-5554 shell ...` — the functionfs link works; **cannot** open `/dev/bus/usb` even as uid 0 (Permission denied) |
| **phone as USB host** (external disks, docks, another phone) | Android's `dumpsys usb` host manager lists attached devices; `/dev/bus/usb/001/...` exists on the Android side | **cannot** reach the host bus: proot has no `/dev/bus/usb`; sysfs descriptors are Permission denied for uid 2000 even over adb (`lsusb` prints nothing = INCONCLUSIVE, not "no devices") |

Rule: `authorisation identity = ro.product.device` (e.g. `r12s`), **never** the transport name
(MEMORY-CORE F-003). The wireless ADB port rotates on every debugging restart; the USB transport is
always named `emulator-*`. A script that picks "the first device" can silently switch transports.

## 2. Known USB devices and outcomes

| device / situation | verdict | tag | owner doc |
|---|---|---|---|
| **Seagate ST380215**, 80 GB spinning disk, `ntfs3` mounted `ro` then unmounted | not a metadata tier: read-only mount, `/mnt/media_rw/*` denied for uid 2000, invisible in proot, and spinning rust behind a USB bridge | VERIFIED 2026-10-09 | `USB-DRIVE.md` |
| **second SSD** (`disk:8,96`, vold `size=-1`, `volumeCount=0`, `sgdisk failed to scan`) | never mounted; size and filesystem **UNVERIFIED** because uid 2000 cannot read sector 0. Repair needs a PC, not this lab | VERIFIED diagnosis / UNVERIFIED size+format | `USB-DRIVE.md` |
| **USB-C hub/dock** (RTL8153B NIC, GL3510 hub, CS5366 DP→HDMI) + Acer monitor | dock enumerated and USB power/ NIC worked, but `port0.0` never appeared, `card1-DP-1` stayed `unknown/disabled/Off`, `mHdmiPlugged=false` across three hotplug events. Addendum: board *is* DP-Alt-Mode capable, so a USB-2.0-only cable is back in scope | VERIFIED observation / RECORDED capability | `USB-C-HDMI-NO-VIDEO.md` |
| **second phone attached in MTP mode** to the lab handset (2026-11-28) | lab phone's USB **host** manager saw a Samsung Android device exposing **MTP + CDC ACM** at `/dev/bus/usb/...`; that is file transfer, **not ADB**, and the proot cannot reach the host bus. Wireless ADB pairing is the only viable path for a second phone | VERIFIED 2026-11-28 | `OPXFLASHER-ASSESSMENT.md` (device-test section) |
| **lab phone USB ADB** | Android side already configured (`adb_enabled=1`, `adbd running`, `sys.usb.config=mtp,adb`); `emulator-5554` is a working ADB transport; no root (`uid=2000(shell)`) | VERIFIED 2026-11-23 | `USB-ADB-AND-WORK-PROFILE.md` |
| **unidentified 3-interface peripheral in host mode** (2026-11-29) | the lab phone enumerates `usb1`/`usb2` root hubs plus device **`1-1` with interfaces `1-1:1.0`, `1-1:1.1`, `1-1:1.2`**; `dumpsys usb` confirms `IsHostConnected=true`, `data_role=host`, `connected=true` (`connected_at_millis=1561155`). **Identity cannot be established**: `idVendor`/`idProduct`/`product`/`manufacturer`/`bDeviceClass` all return **Permission denied** for uid 2000, `lsusb` outputs nothing (INCONCLUSIVE, not "no device"), and no USB network interface appeared (`ip -o addr` shows only `lo`, `dummy0`, `wlan0`) — so it negotiated neither RNDIS nor ECM/NCM nor ADB. The gadget side is `kernel_state=DISCONNECTED`, `current_functions=RNDIS` advertised but not configured | VERIFIED topology / **BLOCKED** on identity — needs root or a PC | `USB-INDEX.md` |
| **the escalation routes were tested and all fail** (2026-11-29, VERIFIED negatives) | rish/Shizuku through the aShellYou privilege model: rish is really at **`/data/local/tmp/rish`** (NOT `/sdcard/sui/rish` — that path is stale and does not exist), Shizuku server running (pid 3894), and `rish -c id` returns **`uid=2000(shell) … context=u:r:shell:s0`** — identical to plain `adb shell`, so it reads the same denied nodes. Root: **no `su`** at `/system/bin/su`, `/system/xbin/su`, `/sbin/su`, `/su/bin/su`, `/debug_ramdisk/su`; Magisk + APatch installed but inert, KernelSU-Next absent; `verifiedbootstate=green`, `ro.boot.flash.locked=1`, `ro.secure=1`. So no shell, no Shizuku, no Device Owner and no root manager can read that descriptor | VERIFIED (all negative) — **case CLOSED**: root or a PC is the only remaining identification path | `USB-INDEX.md` |
| **Samsung tablet in host mode — the full causal chain, CLOSED (2026-11-29)** | `1-1` = a **Samsung tablet**, `manufacturer_name=SAMSUNG`, `product_name=SAMSUNG_Android`, VID **1256** / PID **26720**, serial `5200b5fe4aabc500`, interfaces **MTP + CDC ACM + CDC ACM Data** and **no ADB interface**. Channels: (a) ADB — no interface to connect to; (b) `/dev/ttyACM0` exists (its CDC ACM serial node) but is `crw------- root root`; (c) `/dev/bus/usb/001/002` exists as `crw-rw---- root usb` — **group-gated**, shell is not in the `usb` group; (d) MTP — no mount, no volume, `/mnt/media_rw/` denied, volume `920C-18F2` destroyed 11-27; (e) wireless — full LAN sweep found **no wireless-ADB host**; (f) **EasyMover** holds USB permission with a `CableLauncherActivity` for `USB_DEVICE_ATTACHED` (`exported=false`, so `am start` is refused) → the intended data channel. **And EasyMover is closed by policy**: launching it returns a modal **"Security policy restricts use of Smart Switch."** with a single OK that does not dismiss it. The enforcing policy is the **Device Owner**, and the Device Owner is **`moe.shizuku.privileged.api` (Shizuku) via `DhizukuAdminReceiver`**, whose restriction set includes `no_debugging_features`, `no_bluetooth_sharing`, `no_factory_reset`, `no_install_unknown_sources`. Also admins: `com.samsung.android.kgclient` (Knox), `com.azure.authenticator` (Intune). USB restrictor shows `CurrentScrLckStateValue:SUNNY_WORK_MODE`, `mCurrentSysNodeValue:OFF`, `MDM bRestrictHostAPI:false` | VERIFIED (all negative) — **case CLOSED**: the only switch left is a tap on the tablet's screen (USB mode → File Transfer, or Wireless debugging) | `USB-INDEX.md` |
| **the Shizuku contradiction — worth flagging to the owner** | the same app that *grants* shell privilege (Shizuku, as `rish`) is also the **Device Owner whose restrictions block the data-migration channel** (EasyMover). Both facts are VERIFIED on the same device on the same day. Relaxing `no_debugging_features` may be what unblocks Smart Switch, but that is a device-owner policy change with its own consequences — **do not change it without the owner** | VERIFIED individually / consequence UNVERIFIED — owner decision required | `USB-INDEX.md` |
| **EasyMover static RE (2026-11-29) — the account gate, and what it is NOT** | APK pulled to `/root/artifacts/easymover-re/easymover.apk` (41 203 552 B, v3.7.74.7, targetSdk 37); jadx 1.5.6 decompiled `classes4.dex` + `classes.dex`. The transfer-eligibility check at `com/sec/android/easyMover/data/accountTransfer/c.java:196` reads `getUserRestrictions().getBoolean("no_modify_accounts", false)` and on true sets block reason **`i.DisallowModifyAccount`** (`:205`); a second gate reads `DevicePolicyManager.getAccountTypesWithManagementDisabled()`. **Both are UNSET on this device** — `no_modify_accounts` is absent from the DO restriction set (only `no_install_unknown_sources`, `no_factory_reset`, `no_debugging_features`, `no_bluetooth_sharing`, `allow_parent_profile_app_linking`), and `accountTypesWithManagementDisabled={}` on all three admins. So **that code path is not the blocker**. The "Security policy restricts use of Smart Switch." string lives in `resources.arsc` (not the dex) and the dialog's `com.sec.android.easyMover:id/button_ok` is not referenced in `classes.dex` or `classes4.dex` — the showing class is in the not-yet-decompiled `classes3/5.dex`. Honest status: **the exact gate is UNLOCATED** | VERIFIED negatives (the gate is not `no_modify_accounts`) / UNLOCATED source | `USB-INDEX.md` |
| **RESOLVED 2026-11-29 — the gate is Knox / Secure Folder, not a UserRestriction** | Found via the en_US resources you pointed at: `string/smart_switch_cant_be_used_when_mdm_secure_policy_is_applied` (0x7f11098a) and `string/security_policy_restricts_use_of_param` (0x7f110935 = "Security policy restricts use of **%s**"). Referenced from `com.sec.android.easyMover.host.ActivityBase.checkBlockAppRunning()` → gate 1 `if (s0.c(this) || !s0.f(this))` → shows the MDM dialog. `s0` = `com.sec.android.easyMoverCommon.utility.s0`, whose sibling methods are `g()` **isSecureFolderExist**, `h()` secure-folder-unlocked, `e()` isCurrentUserTwoPhone, `d()` two-phone — so gate 1 is the **secure-container / Knox** gate. **Live device state confirms it**: `com.samsung.knox.securefolder` **installed**, `persist.sys.knox.device_owner=true`, `persist.sys.knox.device_owner_state=true`, `knox.kg.state=Completed`. **Samsung blocks Smart Switch by design when a Knox secure container exists** — a device-to-device transfer cannot faithfully represent a Secure Folder. So this is not a misconfiguration to fix, and **removing the Secure Folder to unblock Smart Switch is an owner decision with real consequences** (it is the only true second space on this phone — see `ONE-UI-CONTAINERS-AND-USER-LIMITS.md`). Conclusions that survive: the tablet still has **no ADB interface**, and the earlier stated blockers (no `su`, rish = uid 2000, `/dev/ttyACM0` root-only, `/dev/bus/usb/001/002` group-gated) all remain true | VERIFIED (code + live state) — **the EasyMover channel is CLOSED by design** | `USB-INDEX.md` |

## 3. Tools (read-first list)

| path | purpose |
|---|---|
| `/root/adb_main.sh` | resolves the lab phone by `product:r12s`; bounded (8 s), never hardcodes the rotating wireless port |
| `/root/adb_tv.sh` | the secondary lab TV (`DVB99OB`) — different ADB target, do not mix |
| `/root/usb_adb.py` | USB-transport-only helper (`shell`, `devices`, `push`, `pull`, `info`), single signal-36-protected process, refuses to guess between transports |
| `/root/hdmi_probe.sh`, `hdmi_probe3.sh`, `hdmi_probe4.sh`, `hdmi_watch.sh`, `hdmi_sniff.sh` | USB-C/DP hotplug diagnosis; every one starts with `trap '' 36`. Re-run: `bash /root/hdmi_probe3.sh overview && bash /root/hdmi_sniff.sh` (`probe3` takes a label; `sniff` takes no duration argument) |
| `/root/devspace/scripts/android_device_intake_v2.py` | read-only device characterization for the OPxFlasher test; V2 guardrails, fingerprint-only identifiers, no device writes |
| `/root/endpoint_sync.py` + `:8399` | endpoint receiver for wireless ADB auto-reconnect; `curl -s localhost:8399/register/device` |
| `/root/loop_watchdog.sh --status/--health` | supervision + heartbeat check for the ADB autoconnect chain (derive service count live — F-036) |

Related runbooks: `ADB-LINK-VIA-SHELL.md` (mDNS/pairing/endpoint recovery),
`METADATA-TIER.md` (why local reads beat every USB path), `OPXFLASHER-ASSESSMENT.md` (device-test
gate), `DEVICE-OWNER-AND-NEW-APPS.md` (per-uid network logging unavailable).

## 4. Decision rules and traps

1. **MTP is not ADB.** A device in media-transfer mode cannot be reached as a debug device; pairing over wireless ADB is required.
2. **USB-only second phone is unavailable from this proot** — no `/dev/bus/usb`, and `termux-usb` fails from inside the proot (`app_process: Operation not permitted`). Run it only from real Termux, and remember it enumerates *host* devices, a different role from ADB-over-USB.
3. **Empty `lsusb` output is INCONCLUSIVE** (F-012), not "no USB devices". Infer host state from `dumpsys usb` and directory presence (`port0.0` = DP alt mode negotiated), never from a blank probe.
4. **No root on device:** `setprop sys.usb.config` fails `Must be root`; raw block reads and repartition/format are out of reach and destructive if attempted elsewhere.
5. **Permission denied ≠ absent.** `/sys/class/typec/**` and `/dev/block/sd*` are SELinux/uid-2000 barriers from both sides; do not re-derive facts already parsed in the owner docs (F-070).
6. **Signal 36:** every shell script begins `trap '' 36`; batch probes — exposure is spawn **count**, not process length (F-010).
7. **Hard boundary:** no `flash`, `unlock`, `root`, debloat, repartition, format, or restore command while testing. Read-only enumeration and dry-run only.

## 5. Reproduce (bounded, read-only)

```sh
trap '' 36
adb devices -l
adb mdns services | head -20
/root/adb_main.sh shell getprop sys.usb.config
/root/adb_main.sh shell dumpsys usb 2>/dev/null | grep -E 'current_functions=|IsHostConnected|IsDeviceConnected|kernel_state='
/root/adb_main.sh shell 'dumpsys mount | grep -E "ST38|fsType=ntfs"'
ls -ld /dev/bus/usb 2>&1                    # proot: Permission denied
python3 /root/usb_adb.py info
curl -sS -m 5 localhost:8399/register/device
```

## 6. Open (USB-only)

- Second phone: needs its wireless debugging `IP:port` (or pairing `IP:port` + 6-digit code) before any device implementation can proceed.
- **Hard blocker (RECORDED 2026-11-28, owner-confirmed):** the second phone has **no working display**, so the ADB-authorisation / pairing-code taps cannot be performed at all. No remote path exists — MTP cannot execute code, the proot cannot open `/dev/bus/usb`, and UI automation only works on devices already ADB-reachable. Remaining options are one-time setup from a PC already trusted by that device, display repair/replacement, or an external display path (DP Alt Mode / SmartView) if the model supports it — all UNVERIFIED. Do not repeat UI instructions for this device, and do not use unlock/fastboot/flash paths to work around it (destructive, out of scope). A clean official Termux arm64 APK is staged at `/root/artifacts/termux/` with provenance, ready for any device that does become reachable.
- HDMI: working DP-Alt-Mode adapter / known-SuperSpeed cable still to be tested; no live screen mirroring coverage (F-060).
- Second SSD: size and format remain UNVERIFIED; usable only after off-device repartition/format.
- Per-uid network logging for Kazang traffic: `force-network-logs` / `force-security-logs` return `logging is not available` (see `DEVICE-OWNER-AND-NEW-APPS.md`).
- **Flasher route CLOSED (2026-11-29):** two third-party tools were assessed and both proved unable to serve the SM-S721B — `OPXFLASHER-ASSESSMENT.md` (OnePlus/OPPO only) and `UNIVERSAL-FLASHER-ASSESSMENT.md` (5 Nothing/CMF Qualcomm boards, zero Samsung; Exynos `s5e9945` fails the tool's fail-closed board gate; `colorama` missing so it cannot even start here). Both are reference-only, no destructive command was run. Do not clone a third flasher for this phone — the blocker above is display/ADB, not flashing capability.
