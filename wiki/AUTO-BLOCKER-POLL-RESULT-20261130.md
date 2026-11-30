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

Consequence: `settings_decipher` cannot be re-run against today's blob without
re-decompiling `classes.dex` to recover the 23-row enum in declaration order.
The prior session's verified result (23/23 rows, ANCHOR idx 15, rc 0) stands as
RECORDED from `wiki/DECIPHERING-PACKED-SETTINGS.md` §5, but today's bit-to-feature
join is therefore **INCONCLUSIVE** — I will not reconstruct an enum from memory and
claim verification.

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
