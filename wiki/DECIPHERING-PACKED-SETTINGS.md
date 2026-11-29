# DECIPHERING PACKED SETTINGS BLOBS

**Built 2026-11-29.** How to turn an opaque `Settings.Secure` string like
`,1,0,0,1,1,1,1,1,1,1,0,0,1,0,140100000,1,1,1,0,0,1,0` into a named, verified
feature table — and how to know when you have actually proved it rather than
guessed.

Worked example: Samsung **Rampart** / Auto Blocker (`com.samsung.android.rampart`).
Every step below is a step that was actually walked, including the four that failed
first. Tagged VERIFIED / RECORDED / REFUTED / UNTESTED.

**Not a KNOLLAGE doc.** `/root/devspace/reports/KNOLLAGE.md` is a *liveness probe*
by its own header ("not a knowledge base") and must stay that way. This is the
knowledge artifact.

---

## 1. When this applies

You have a vendor settings key whose value looks like a delimited list, a bitfield,
or a magic number, and you want to know what each part means. Signals:

- value is a CSV / pipe / colon list with an **empty first field** (`,`)
- one field is a large number that looks like a `versionCode` (`140100000`)
- a `*_misc_settings`, `*_state`, `*_flags`, `*_config` key name
- the vendor app is a system app you can pull (`/system/app/...`, `/system/priv-app/...`)

Do **not** bother when the key is already self-describing (`rampart_main_switch_enabled=0`).
Packed blobs are the only case that needs this method.

---

## 2. The method — 8 steps

### Step 1 — enumerate the vendor's whole vocabulary first

Before touching the blob, list every sibling key. The naming tells you what the
packed field is *for*.

```bash
for sp in secure global system; do
  adb shell "settings list $sp 2>/dev/null | grep -i <vendor>"
done
```

Rampart produced 13 `secure` keys, 2 `global`, 1 `system` — and the sibling names
(`rampart_blocked_adb_cmd`, `rampart_blocked_keystring`, …) revealed that the blob
was a *feature-state store*, not a random cache.

### Step 2 — count the fields and look for the alignment anchor

```bash
adb shell 'settings get secure rampart_misc_settings'
# ,1,0,0,1,1,1,1,1,1,1,0,0,1,0,140100000,1,1,1,0,0,1,0
awk -F, '{print NF}'   # → 23
```

23 fields. Now the critical move: **find a field whose value you can independently
verify.** Here, `140100000` — check the app's own versionCode:

```bash
adb shell 'dumpsys package com.samsung.android.rampart | grep versionCode'
# versionCode=140100000   ← MATCH
```

That single match is what proves the ordinal alignment. Without an anchor you have
a plausible ordering, not a verified one. **Find your anchor before you trust any
field mapping.**

### Step 3 — pull the app and find which dex owns the key

```bash
APK=$(adb shell 'pm path com.samsung.android.rampart' | sed 's/package://' | tr -d '\r')
adb pull "$APK" ./rampart.apk
unzip -o -q rampart.apk -d x
grep -al "rampart_misc_settings" x/*.dex
```

`grep -al` on the dex is enough to route you to the right file without decompiling
everything. One dex answered → decompile only that one.

### Step 4 — find the **writer**, because the writer is the schema

This is the whole trick. The reader is usually a generic split; the writer knows
the positions.

```java
// y5/c.java — the writer
arrayListZ.set(bVar.d, str);          // bVar.d = the enum's ordinal
... join(arrayListZ, ",")
```

`set(ordinal, value)` means **CSV index == enum ordinal**. That is the decoder ring.
A reader that does `string.split(",")` tells you nothing; a writer that writes by
ordinal tells you everything.

### Step 5 — dump the enum in declaration order

```bash
grep -oE '^[[:space:]]+[A-Za-z0-9_]+\("[A-Z0-9_]+",[[:space:]]*"[^"]*"\)' out/sources/<pkg>/b.java \
  | nl -v0 -w2 -s': '
```

Order in the source file **is** the ordinal order. This gave all 23 names, and
index 15 came out as `RAMPART_CURRENT_VERSION_CODE` — which is exactly where the
`140100000` anchor sat. Two independent confirmations of the same alignment.

### Step 6 — find the feature table (name → pref → bit → live key)

The enum gives you *names*. A second class usually joins each feature to its
storage locations:

```java
new c("BLOCK_USB_DATA_TRANSFER", 12,
      "pref_key_blocked_usb_data_transfer",   // SharedPreferences key
      b.f1685w,                               // ← the misc enum constant (bit 16)
      "rampart_blocked_usb_data_transfer",    // ← the Settings.Secure key
      24)
```

That row is the bridge from "field 16 = 1" to "`rampart_blocked_usb_data_transfer`".
Extract the whole table mechanically, not by eye — 23 rows is enough to mis-transcribe.

### Step 7 — join the decoded bits against live state

For each feature, print persisted bit, live key, and live value side by side.
This is where the real finding appeared.

### Step 8 — derive the **rule**, not just the mapping

A mapping is data. A rule is knowledge. Comparing bit vs live key across all 23
fields exposed the rule:

> **A feature is enforced only when its live key exists and equals `1`.
> The vendor *deletes* the per-feature key rather than writing `0` when a feature
> is off. So `ABSENT` means "configured but not enforced", never "never configured".**

No amount of reading a single key would have produced that. It only appears when
you tabulate all of them and look for the pattern.

---

## 3. The result (for the record)

`com.samsung.android.rampart` v1.4.01.0 / versionCode `140100000`, minSdk 34 / targetSdk 37.

| feature | bit | persisted | live Secure key | live |
|---|---|---|---|---|
| MAIN_SWITCH | 1 | 1 | `rampart_main_switch_enabled` | **0** |
| SECURITY_LEVEL (strict) | 13 | 1 | `rampart_strict_protection_switch_enabled` | 0 |
| AUTO_ENABLED | 21 | 1 | `rampart_auto_enabled_switch_enabled` | 0 |
| BLOCK_UNAUTHORIZED_SRC_APPS | 11 | 0 | `rampart_blocked_unknown_apps` | 0 |
| ENABLE_MESSAGE_GUARD | 2 | 0 | `rampart_enabled_message_guard` | 0 |
| BLOCK_COMMANDS_BY_USB_CABLE | 12 | 0 | `rampart_blocked_commands` | 0 |
| **BLOCK_USB_DATA_TRANSFER** | **16** | **1** | `rampart_blocked_usb_data_transfer` | **ABSENT** |
| BLOCK_AUTO_DOWNLOAD_ATTACHMENTS | 4 | 1 | `rampart_blocked_auto_download_messages` | ABSENT |
| BLOCK_HYPERLINK_AND_PREVIEW | 5 | 1 | `rampart_blocked_link_preview_messages` | ABSENT |
| MESSAGE_EXCLUDE_LOCATION | 6 | 1 | `rampart_blocked_location_messages` | ABSENT |
| BLOCK_DEVICE_ADMIN_APPS | 9 | 1 | `rampart_blocked_device_admin_apps` | ABSENT |
| DEVICE_SECURITY | 10 | 1 | `rampart_enabled_device_protection` | ABSENT |
| BLOCK_SHARED_ALBUM_GALLERY | 7 | 1 | `rampart_blocked_shared_album_gallery` | ABSENT |
| GALLERY_EXCLUDE_LOCATION | 8 | 1 | `rampart_blocked_location_gallery` | ABSENT |
| BLOCK_2G_NETWORK | 17 | 1 | `rampart_blocked_2g_network` | ABSENT |
| BLOCK_UNSECURE_WIFI_AUTOJOIN | 18 | 1 | `rampart_blocked_unsecure_wifi_autojoin` | ABSENT |
| MTE | 22 | 0 | `rampart_enabled_mte_state` | ABSENT |

**17 features across 23 fields** — the other six are metadata (`DEFAULT`, the
`*_PREVIOUS_UI_STATE` scaffolding, `RAMPART_CURRENT_VERSION_CODE`, and two
network-state fields). Do not assume `fields == features`.

**One counterexample worth keeping:** `MTE` has persisted bit `0` but its live key is
`ABSENT`, not `0`. So the weaker claim "bit 0 → live key reads 0" is **false**. The
rule that survives all 17 rows is the one-directional form: *enforced ⟹ key exists
and equals 1.* Its contrapositive is what you actually use: **key absent or 0 ⟹ not
enforced**, regardless of the persisted bit.

**Consequence for the original question:** `BLOCK_USB_DATA_TRANSFER` is not
blocking *now* (main switch `0`, per-feature key absent) — but its persisted bit is
`1`, so **re-enabling Auto Blocker would re-block the cable transfer**. That is the
operationally useful sentence, and it came from step 8, not step 6.

---

## 4. Traps — every one of these was actually hit

### 4.1 `aapt2` resource dump separates with a space, not a slash

```
resource 0x7f11098a string/smart_switch_cant_be_used_...
```

The class token is ` string/` (leading space, slash inside), so `'/string/'` matches
**zero** resources. Three parsing attempts returned 0 before this was noticed.
Match on `' string/'` or split on whitespace.

### 4.2 The default locale tag is empty, not `en`

```
() "Smart Switch can't be used when MDM's secure policy is applied."
(en-US) "…"
```

A regex requiring a non-empty tag (`\(([^)]+)\)`) silently drops every English
default. Use `\(([^)]*)\)` and treat `''` as the default locale.

### 4.3 A decimal port will not appear as a string in a dex

`grep -a "8322" x/*.dex` → nothing, because the port is compiled as the int
`0x2082`, not text. Same for any numeric constant. **Never conclude "not in the
binary" from a string grep on a number.** Use the runtime socket table instead.

### 4.4 `/proc/net/tcp` is Permission denied in the proot

So `ss -ltnp` and `lsof -i` both return **empty** — and empty is not "no listener".
This lab has already recorded a false `CLOSED` from a `/dev/tcp` probe. The reliable
route is the **device side**:

```bash
adb shell 'grep -iE ":(2082|2083) " /proc/net/tcp /proc/net/tcp6'
# field 8 = uid, field 10 = inode
adb shell 'pm list packages -U | grep -E "uid:10490$"'
```

That is how `:8322` was finally attributed (uid 10490 →
`io.github.swiftstagrime.termuxrunner`). **Decimal → hex before grepping**:
8322 = `0x2082`, 8323 = `0x2083`.

### 4.5 A `/proc` scan self-matches its own script

```bash
for d in /proc/[0-9]*; do case "$(tr '\0' ' ' < $d/cmdline)" in *8322*) ... esac; done
```

matches the shell running the loop, because the loop's own text contains `8322`.
Exclude `$$` and `$PPID`, or filter on the binary path, not the whole cmdline.

### 4.6 A parity read during the 30-minute push is a false divergence

`git rev-list --count gitlab/master..HEAD` returned **3** — and three seconds later
returned **0**, because the supervised loop was mid-push. A single sample of a
transaction in progress is not a verification. Re-read at rest before reporting
F-016b as broken.

### 4.7 `ABSENT` and `0` mean different things

The instinct is "no key = never configured". Here it is the opposite: the vendor
**deletes** keys for disabled features, so `ABSENT` = *configured, currently not
enforced*. Getting this backwards inverts the conclusion — you would report "Auto
Blocker never touched USB" when the truth is "Auto Blocker has USB blocking armed
and waiting for the master switch".

### 4.8 "Refuted" is not the same claim as "dead"

The first pass said the Rampart lead was **dead** because the live key read `null`.
The enforcement conclusion was right; the *reason* was unknown. Knowing the reason
(deletion, not absence) changed the interpretation. **Do not upgrade "this key is
not set" into "this feature is irrelevant" without the code that explains why.**

---

## 5. Copy-paste runbook

```bash
trap '' 36
PKG=com.samsung.android.rampart
KEY=rampart_misc_settings

# 1. vocabulary
for sp in secure global system; do adb shell "settings list $sp | grep -i ${PKG##*.}"; done

# 2. blob + field count + anchor
adb shell "settings get secure $KEY"
adb shell "dumpsys package $PKG | grep -E 'versionCode|versionName'"

# 3. pull + route to the owning dex
APK=$(adb shell "pm path $PKG" | sed 's/package://' | tr -d '\r')
adb pull "$APK" ./app.apk && unzip -o -q app.apk -d x
grep -al "$KEY" x/*.dex

# 4. decompile just that dex
/root/tools/jadx/bin/jadx -d out --no-res x/classes.dex

# 5. writer (the schema) and enum (the order)
grep -rn "\.set(" out/sources --include=*.java | grep -i "$KEY" -A2 -B2
grep -rn "enum" out/sources --include=*.java | head

# 6. feature table
grep -rn "new c(" out/sources --include=*.java | head -30

# 7. join bits vs live
# 8. derive the rule across ALL features
```

### The mechanical half is now a tool

`/root/bin/settings_decipher <blob> <enum.java> [--anchor V] [--live K=V]`

It parses `NAME("KEY","DEFAULT")` constants in declaration order, aligns them to the
CSV, and **refuses to bless the ordering unless `--anchor` matches**:

| test | input | expected | got |
|---|---|---|---|
| 1 anchor match | real blob + `c5/b.java`, `--anchor 140100000` | 23/23 rows, `ANCHOR` at idx 15, rc 0 | **PASS** |
| 2 wrong anchor | same, `--anchor 999` | refuse, rc 3 | **PASS** |
| 3 truncated blob | `,1,0,0` (4 fields vs 23) | mismatch warning, `<missing>`, rc 2 | **PASS** |
| 4 not an enum | `MEMORY-CORE.md` | "no constants found", rc 1 | **PASS** |
| 5 `--live` join | two named bits attached | values printed on the right rows | **PASS** |

Exit codes are the contract: **0** verified · **1** usage/parse · **2** field-count
mismatch · **3** anchor not found. A **3 is not a soft warning** — it means the
ordering is unproven and the table must not be used. That is the whole point of the
tool: it makes "I decoded it" falsifiable.

It reads only the blob you pass and a local `.java` file. It never touches the device.

---

## 6. Transferable lessons

1. **The writer is the schema.** Readers split; writers position. Find `.set(ordinal, x)`.
2. **Anchor before you trust.** One field you can independently verify (a versionCode)
   converts a guess into a proof.
3. **Tabulate all of it, then look for the rule.** The rule lived in the *pattern
   across* fields, not in any single field.
4. **Absence needs an explanation.** A missing key is evidence of *something*; find
   the code that deletes it before interpreting.
5. **A string grep cannot find a number.** Use the runtime, not the binary.
6. **Empty is not zero.** In this proot, denied `/proc` reads look exactly like "no
   results" — always ask whether the probe could read at all.
7. **Say which claim you are making.** "Not enforced now" and "not relevant" are
   different sentences; the second needs step 8.

---

## 7. Provenance

- APK `/system/app/Rampart/Rampart.apk`, 8 285 305 B, v1.4.01.0 / `140100000`
- Artifacts: `/root/artifacts/rampart-re/` (`rampart.apk`, `x/` dex, `out/` 3 824 jadx sources)
- Tool: `/root/bin/settings_decipher` (read-only; 5/5 tests PASS incl. 3 refusal cases)
- Related: `wiki/USB-INDEX.md` §2 (the tablet/USB thread this came out of),
  `wiki/AUTOMATION-PLAYBOOK.md` (the `:8322` attribution, same method, step 4.4),
  `wiki/ONE-UI-CONTAINERS-AND-USER-LIMITS.md`, `wiki/DEVICE-OWNER-AND-NEW-APPS.md`

---

## 5. The Rampart boolean writer chain (VERIFIED 2026-11-29, static RE)

Follow-up to §3: every Rampart boolean feature has **three** write sinks, not one, and
which sink fires depends on the field the enum row carries. Traced from
`/root/artifacts/rampart-re/out/sources/` (jadx output of `com.samsung.android.rampart`
v1.4.01.0), so no new pull was needed.

The feature-key enum is **`c5.c`** (18 rows, ordinal 0–17): each row is
`(KEY_NAME, ordinal, pref_key_string, c5.b misc_key, settings_secure_key, c5.f episode_field)`.
Examples: ordinal 12 `BLOCK_USB_DATA_TRANSFER` →
`pref_key_blocked_usb_data_transfer` / misc `b.f1685w` /
`rampart_blocked_usb_data_transfer`. The persisted-blob enum is **`c5.b`** (23 rows), which
carries only a **String default** and no bits — the "bit" column in the §3 table is a
position in the writer's packed form, not a field on either enum.

The writer is **`k5.k.h(kVar, c5.c cVar, t tVar, boolean persist)`** (`k5/k.java:10`):

| condition | sink | effect |
|---|---|---|
| `persist && value instanceof Boolean` | `y5.c.g0(c5.b, boolean)` | packed misc blob |
| `persist && value instanceof Enum` | `y5.c.f0(c5.b, String.valueOf(ordinal))` | packed misc blob |
| `cVar.f1710g != null && value instanceof Boolean` | `l9.d.r(z ? 1 : 0)` | Episode scene result |
| `cVar.f1709f != null && value instanceof Boolean` | `m5.a.d(1/0, key)` | **`Settings.Secure.putInt`** |

`m5/a.java` also exposes `b(int,String)` and `c(String,boolean)` → `Settings.Global.putInt`,
i.e. a Global sink exists in the same class but is **not** the path these features take:
probed live (`settings get secure` vs `settings get global`), every Rampart key is in
**secure**, `global` reads `null` for all of them.

Practical consequence for anyone re-running §3: reading only `Settings.Secure` can miss a
feature that was never mirrored there (its `f1709f` is null) — and the packed blob is
invisible to `settings get` entirely, which is why `ABSENT` is not the same as "off".

### 4.9 "the en_US strings are a functions list and it follows binary" — REFUTED 2026-11-29

Tested on Rampart's own resources rather than argued. `aapt2 dump resources` on
`/root/artifacts/rampart-re/rampart.apk` (37 103 lines, rc=0):

1. **There is no `en-US` locale in this APK.** `grep -c 'en-US'` → 0. English strings sit
   under `(en)` (142 entries) and the default `()` tag — the same trap as §4.2, hit again.
2. **The 244 string resources are UI preference titles, not a key list.** The feature
   vocabulary (`pref_key_*`, `rampart_*`) lives only in the dex (`c5.c`), never in `string/`.
3. **They do not follow binary/enum order.** Declaration order of the feature titles is
   `block_auto_download_attachments` (107), `block_hyperlink_and_preview` (108),
   `block_shared_album` (109), `block_device_admin_apps` (110) — i.e. enum ordinals
   **7, 8, 13, 10**. If the claim held it would read 7, 8, 10, 13. The titles are grouped
   by settings UI category (messages / gallery / mte / networks / usb headers at 111–117),
   which is *itself* useful: it is the screen layout, not the schema.
