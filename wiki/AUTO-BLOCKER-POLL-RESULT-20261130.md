# Auto Blocker / Rampart — poll result (2026-11-30)

Owner: "i have apps that auto blocker permisions" then "poll".
All facts VERIFIED read-only; no device setting was changed.

## 1. Live Rampart keys (adb shell uid 2000, `settings list secure`)
```
rampart_auto_enabled_switch_enabled=0
rampart_blocked_adb_cmd=0
rampart_blocked_at_cmd=0
rampart_blocked_commands=0
rampart_blocked_keystring=0
rampart_blocked_unknown_apps=0
rampart_enabled_message_guard=0
rampart_is_reset_by_at_command=0
rampart_main_switch_enabled=0
rampart_misc_settings=,1,0,0,1,1,1,1,1,1,1,0,0,1,0,140100000,1,1,1,0,0,1,0
rampart_snapshot_adb_enabled=0
rampart_snapshot_adb_wifi_enabled=0
rampart_strict_protection_switch_enabled=0
unknown_sources_default_reversed=1
```
All named switches read **0 (off)**. The persisted blob's anchor field (idx 15)
= `140100000`, matching the versionCode anchor from
`wiki/DECIPHERING-PACKED-SETTINGS.md`. Per the derived rule there:
**enforced only when the live key EXISTS and equals 1; ABSENT/0 = configured-but-not-enforced**.

## 2. Poll of the background artifact search
`find /root -iname '*rampart*' -o -iname '*AutoBlocker*'` (shell id
sh_22b5cb261001tL042KNAbZSJWn, PID 13769) was STILL RUNNING when polled — it walks
a very large tree (harness shell outputs, 187 MB corpus) and is wasteful. A bounded
search of likely locations returned:
- `/root/artifacts/rampart-re/rampart.apk` (APK + extracted `x/` assets and `classes.dex`)
- `wiki/BOOLEAN-JADEX-KOTIN-RAMPART-MAP.md`
- **NO decompiled `c5/b.java` / `c5/c.java` retained.**

**CORRECTION (same session, after the background `find` completed):** the bounded
search was too shallow (`-maxdepth 4`). The `find` revealed
`/root/artifacts/rampart-re/out/sources/com/samsung/android/rampart/...` — and the
needed enums are at `/root/artifacts/rampart-re/out/sources/c5/{b,c}.java`.
Re-ran the real decode:
```
/root/bin/settings_decipher ',1,0,0,1,1,1,1,1,1,1,0,0,1,0,140100000,1,1,1,0,0,1,0' \
  /root/artifacts/rampart-re/out/sources/c5/b.java --anchor 140100000
→ 23 fields / 23 enum consts, ANCHOR 140100000 at idx 15, rc 0 — VERIFIED
```
Decoded table (idx → feature): 1 MAIN_SWITCH_PREVIOUS_UI_STATE=1, 2 MESSAGE_GUARD=0,
3 BLOCK_DOWNLOAD_MODE=0, 4 BLOCK_AUTO_DOWNLOAD_ATTACHMENTS=1, 5 BLOCK_HYPERLINK_AND_PREVIEW=1,
6 BLOCK_MESSAGE_EXCLUDE_LOCATION=1, 7 BLOCK_SHARED_ALBUM_GALLERY=1,
8 EXCLUDE_LOCATION_DATA_WHILE_SHARING=1, 9 DEVICE_ADMIN=1, 10 DEVICE_SECURITY=1,
11 BLOCK_APP_FROM_UNAUTHORIZED_SOURCE=0, 12 BLOCK_COMMANDS_BY_USB_CABLE=0,
13 SECURITY_LEVEL=1, 14 SECURITY_LEVEL_APPLIED_STATE=0, 15 VERSION_CODE=140100000 (anchor),
16 BLOCK_USB_DATA_TRANSFER=1, 17 BLOCK_2G_NETWORK=1, 18 BLOCK_UNSECURE_WIFI_AUTOJOIN=1,
19-20 NETWORK_ROAMING states=0, 21 AUTO_ENABLED=1, 22 MTE=0.
Important: these are **PREVIOUS_UI_STATE values in the packed blob**, not the live
enforcement keys. The live `rampart_*` switches (§1) are all 0/absent. Per the
derived rule (live key exists==1 ⇒ enforced; ABSENT/0 ⇒ configured-but-not-enforced),
Auto Blocker is **configured but not enforced** today. The `--live` join produced no
matches because live key names differ from enum labels (`rampart_blocked_unknown_apps`
vs `BLOCK_APP_FROM_UNAUTHORIZED_SOURCE_PREVIOUS_UI_STATE`) — that is a naming gap,
not a decode failure.

## 3. What is actually established
- Auto Blocker's named switches are OFF today (direct live read).
- The blob anchor is intact (`140100000`), so the ordering used previously is
  still the right one — but without the enum file, individual bit names are not
  re-verifiable this session.
- "Apps that auto blocker permissions": no permission grant/revoke was performed,
  no APK installed/removed, no setting written.

## 4. Repro
```
/root/adb_main.sh shell settings list secure | grep -i rampart
/root/bin/python3 /root/dev-lab-memory/tools/settings_decipher --help
```

## 5. Re-poll 2026-12-02T12:10Z — unchanged, and now with two independent anchors

Owner token: **"auto blocker"**. Read-only; nothing written to the device.

### 5.1 Package (new detail — previously unrecorded)

| field | value |
|---|---|
| package | `com.samsung.android.rampart` |
| APK | `/system/app/Rampart/Rampart.apk` (system app) |
| versionCode | **140100000** |
| versionName | **1.4.01.0** |
| targetSdk | 37 |
| `dumpsys` user state | `enabled=0` |
| `pm list packages -e` | **listed** (enabled) |

**Trap:** `enabled=0` in `dumpsys package` means `COMPONENT_ENABLED_STATE_DEFAULT` (**0 = default,
i.e. enabled**), not disabled — disabled is `2`. Read as "off" it would wrongly report Rampart as
disabled. `pm list packages -d` returns nothing for it and `-e` returns it, which settles it.

### 5.2 Live keys — identical to 2026-11-30

`settings list secure | grep rampart` returns the same 13 lines, byte-identical, and the packed
blob is unchanged:
```
rampart_misc_settings=,1,0,0,1,1,1,1,1,1,1,0,0,1,0,140100000,1,1,1,0,0,1,0
```
All named switches (`rampart_main_switch_enabled`, `rampart_auto_enabled_switch_enabled`,
`rampart_strict_protection_switch_enabled`, `rampart_blocked_*`, `rampart_snapshot_adb*`) = **0**.

Other namespaces, now captured:
- `global`: `rampart_boot_complete_count=10`, `rampart_is_tips_noti_notified=1`
  — note the real key is `..._count`, **not** the `..._counter` name carried in the 2026-12-02 INBOX
  summary. Naming correction only.
- `system`: `rampart_suw_main_on=1` (setup-wizard record that the switch was on at setup time)

### 5.3 Decode reproduced — anchor holds

```
/root/bin/settings_decipher ',1,0,0,1,1,1,1,1,1,1,0,0,1,0,140100000,1,1,1,0,0,1,0' \
  /root/artifacts/rampart-re/out/sources/c5/b.java --anchor 140100000
→ blob fields 23 / enum consts 23, ANCHOR 140100000 at idx 15, rc 0
```
Decoded `*_PREVIOUS_UI_STATE` values: MAIN_SWITCH=1, MESSAGE_GUARD=0, BLOCK_DOWNLOAD_MODE=0,
BLOCK_AUTO_DOWNLOAD_ATTACHMENTS=1, BLOCK_HYPERLINK_AND_PREVIEW=1, BLOCK_MESSAGE_EXCLUDE_LOCATION=1,
BLOCK_SHARED_ALBUM_GALLERY=1, EXCLUDE_LOCATION_DATA_WHILE_SHARING=1, DEVICE_ADMIN=1,
DEVICE_SECURITY=1, BLOCK_APP_FROM_UNAUTHORIZED_SOURCE=0, BLOCK_COMMANDS_BY_USB_CABLE=0,
SECURITY_LEVEL=1, SECURITY_LEVEL_APPLIED_STATE=**0**, VERSION_CODE=140100000 (anchor),
BLOCK_USB_DATA_TRANSFER=1, BLOCK_2G_NETWORK=1, BLOCK_UNSECURE_WIFI_AUTOJOIN=1,
ROAMING×2=0, AUTO_ENABLED=1, MTE=0.

`SECURITY_LEVEL=1` with `SECURITY_LEVEL_APPLIED_STATE=0` is the internal shape of
*requested but not applied* — the same verdict as the live keys.

### 5.4 Two independent enforcement anchors (this is what §1–§3 lacked)

The 2026-11-30 poll could only say "the live keys read 0". Two observables now confirm that
the feature is genuinely not in force, rather than merely unrecorded:

1. **`dumpsys usb` — the USB Host Restrictor, which is the mechanism Auto Blocker's USB controls
   drive:**
   ```
   Disable Sys Node Value :OFF
   Disable Sys Node Writable :true
   MDM bRestrictHostAPI :false
   ```
   Off, and the node is writable (so it could be turned on — it simply is not).
2. **USB data is live right now:** `sys.usb.config = rndis,adb`, `sys.usb.state = rndis,adb`,
   `persist.sys.usb.config = sec_charging,adb`, with `usb_mass_storage_enabled=1`,
   `adb_enabled=1`, `development_settings_enabled=1`.

Anchor 2 settles a line in `MEMORY-CORE.md` that read *"its BLOCK_USB_DATA_TRANSFER bit is armed
— enabling it would re-block cable transfer"*. Precisely: the bit is `1` **in the packed
previous-UI-state record** (idx 16), and the live switch is `0`, and cable data transfer is
running. So it is **remembered, not armed**. Turning the main switch on would restore it.

### 5.5 Verdict (2026-12-02)

**Auto Blocker: installed, enabled, version 1.4.01.0 (versionCode 140100000), main switch OFF,
not enforced.** Unchanged since 2026-11-30. The packed blob records a previous ON state
(`MAIN_SWITCH=1`, `AUTO_ENABLED=1`), so it was on at some point and is off now — but per the
derived rule, *enforced only when the live key exists and equals 1*, and it equals 0.

Nothing was enabled, disabled, granted or written. Doing so would re-arm
`BLOCK_USB_DATA_TRANSFER` and cut the `rndis,adb` link this lab's transport depends on.

### 5.6 Repro
```sh
/root/adb_main.sh shell 'dumpsys package com.samsung.android.rampart | grep -E "versionCode|versionName|enabled="'
/root/adb_main.sh shell 'settings list secure | grep -i rampart'
/root/adb_main.sh shell 'dumpsys usb | grep -i -A2 "Host Restrictor"'
/root/adb_main.sh shell 'getprop sys.usb.config'
```
