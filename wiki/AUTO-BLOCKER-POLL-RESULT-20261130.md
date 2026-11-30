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
