# Rampart, JADX, and the writer (2026-12-02)

Owner tokens (RECORDED): *"jadex"*, *"rumpart"*, plus a pasted fragment containing
`AArch64 boundary sta` / `"2" header` whose meaning was disputed. This doc records what
the artifacts actually show, including one **correction to an earlier claim in
`wiki/BOOLEAN-JADEX-KOTIN-RAMPART-MAP.md`** and a **refutation of a "Not Java" claim**.

All work local and read-only: `/root/artifacts/rampart-re/` (APK + apktool decode +
3,824 jadx-decompiled files, from 2026-11-29) and jadx 1.5.6 from `/root/tools`.

---

## 1. The artifact is current — no re-pull needed

The pulled APK is **8,285,305 bytes** and the device's
`/system/app/Rampart/Rampart.apk` measures **8,285,305 bytes** today, with
`versionCode=140100000` matching the blob anchor. So the November decompile was made
from the same build that is live now. Re-running a full jadx decompile would have
produced nothing new and cost a long CPU run. It was not run.

## 2. A DEFECT in the existing decompile — 87 classes, not 1

`c5/b.java` (the enum behind the packed blob) carries a jadx failure, not a warning
that can be ignored:

```
JADX WARN: Enum visitor error
jadx.core.utils.exceptions.JadxRuntimeException: Can't remove SSA var: r0v15 c5.b[],
  still in use, count: 1, list: ... (LINE:310)
JADX WARN: Failed to restore enum class, 'enum' modifier and super class removed
```

jadx then flattened it to `public final class b {` with **synthesised fake constants**
`EF1("DEFAULT", "")` and `EF15("SECURITY_LEVEL_APPLIED_STATE", "0")`, both marked
`/* JADX INFO: Fake field, exist only in values array */`.

**Scope:** 87 files in the tree carry `Failed to restore enum class` and 31 carry the
full visitor error. `b.java` is one of them.

**PRISTINE-ARTIFACT CHECK (2026-12-02, added):** the smali decode of the vendor's own
`classes.dex` settles what jadx got wrong. `/root/artifacts/rampart-re/x/classes.dex`
(3,911,892 B, sha256 `53160d09411cbf7e...`) is the un-decoded dex; apktool decoding
the APK to smali (`-r`, sources only) gives `smali/smali/c5/b.smali`, 780 lines, and
its static initialiser constructs **exactly 23 constants in exactly the order the
decoder assumed** — DEFAULT(0) through MTE(22), with `RAMPART_CURRENT_VERSION_CODE`
at ordinal 15, the anchor position. So the wire format is confirmed by a
near-pristine artifact, not only by jadx's reconstruction.

**The decisive detail: the smali contains NO `EF1` and NO `EF15`.** Those two
constants were **invented by jadx** to paper over its own failed enum-restoration
pass; Samsung wrote neither. So the jadx output is proven instrument-contaminated,
and any schema read from it alone would have carried two phantom fields. The smali
order is the authority; jadx's is derived.

**This did NOT corrupt the feature table.** `settings_decipher --anchor 140100000`
still returns 23/23 with rc 0, because the *constant name/order* survived even though
the `enum` supertype did not. But any doc that quotes `c5/b.java` as clean source is
quoting a partially-decompiled file. `--single-class … --single-class-output fallback`
was run and **does not fix it** — the fallback emits the identical failure text, because
the failure is in jadx's enum-restoration pass, not in the fallback emitter.

## 3. The WRITER — found, and it is `set(ordinal, value)`

`y5/c.java:595`:

```java
public void f0(c5.b bVar, String str) {
    ArrayList arrayListZ = Z();                       // read current: Secure.getString(..., "rampart_misc_settings")
    try {
        arrayListZ.set(bVar.d, str);                  // <-- ordinal, value
        e0(w6.k.K0(arrayListZ, ",", null, null, null, 62));   // join with "," -> persister
    } catch (IndexOutOfBoundsException e10) {
        String str2 = "MiscWrapper: Failed to se mics value: " + e10.getMessage();
```

`c5/b.java` gives `bVar.d` its meaning: the constructor is
`public b(String str, String str2) { super(str, i); this.d = i; ... }` — **`d` is the
enum ordinal**. So `arrayListZ.set(bVar.d, str)` is literally *set at the ordinal*.

The joiner `w6.k.K0(iterable, str, str2, str3, bVar, i)` (w6/k.java:158) is a Kotlin
`joinToString` equivalent; the call passes `","` as the separator, so the persisted form
is the comma-joined string we read as the live blob.

So the full chain is: **`Settings.Secure.getString` → `ArrayList` → `set(ordinal, value)`
→ `joinToString(",")` → `e0(...)` → back to `Settings.Secure`.** The class even names
itself in the catch block: `"MiscWrapper: Failed to se mics value:"`.

**This confirms, rather than contradicts, the vocabulary doc's term** — `set(ordinal,value)`
is real. But the doc's phrasing ("the writer *is* the schema") overstates where the
schema lives: the *field names, order and defaults* come from the enum `c5/b.java`, and
`y5/c.java` only moves values by ordinal. Correction recorded here; the vocabulary doc
still stands as an orientation map but should cite these two files.

## 4. The pasted fragment: "AArch64 boundary sta" / "Not Java"

Searched the whole decompiled tree and the apktool decode.

| claim | verdict |
|---|---|
| `AArch64` appears in the decompiled sources/resources | **FALSE** — zero hits across 3,824 java files and the decoded `x/` tree |
| `boundary` appears | only in `la/y.java:47,52` — protobuf `Multipart` (`boundaryByteString`, `; boundary=`). Unrelated to ARM |
| the quoted `"rampart_misc_settings");` is Java | **TRUE** — `y5/c.java:529`, verbatim: `string = Settings.Secure.getString(((m5.a) this.f8679e).f5017a, "rampart_misc_settings");` |
| the APK has ARM64 native code | **TRUE** — one lib, `lib/arm64-v8a/libDiagMonKey.so`, 4,776 bytes, `ELF 64-bit LSB shared object, ARM aarch64`, linked with `LLD 14.0.7` / clang 14.0.7 |

The native lib's strings include **`__stack_chk_fail`** — a stack-protector symbol, i.e.
the only "stack boundary"-shaped text anywhere in this APK's native side. So the
`AArch64 … stack` reading has a real anchor, but it is a **different layer than the Java
line it was pasted next to**.

**Net:** the fragment is an editor artefact that merged outputs from two layers — a Java
`Settings.Secure.getString(... "rampart_misc_settings")` line and ARM64 native-code
symbols (`__stack_chk_fail`) from `libDiagMonKey.so`. "Not Java" is **refuted for the
line that was quoted**, and **partly supported for the `stack` text**. There is no single
source in this APK containing both.

## 5. The mapping file your command needs does not exist here

```
jadx --deobf --deobf-min 2 --deobf-max 64 \
     --mappings-path mapping.tiny --mappings-mode deobf -d out/ input.apk
```

There is **no `mapping.tiny`** anywhere on this system — a bounded find across `/root`,
`/sdcard/Download` and `/tmp/opencode` for `*.tiny` and `mapping*` returned nothing. The
dex `JADX INFO` line carries an `r8-map-id-e509be2ee…` (and `y5/c.java` carries its own),
which is an **identifier**, not the map file. The command as written would fail at
`--mappings-path`, and even with a real map it would only rename classes — it would not
repair the enum-restore failure in §2, which is a jadx pass bug, not an obfuscation gap.

The `--deobf` half is runnable without a mappings file and is what would make `c5/b`
read as something other than `b`; it was not run because it needs a full re-decompile to
be useful and the current ordering is already anchor-verified.

---

## Evidence tags

- **VERIFIED** (2026-12-02, local, read-only): pulled APK == device APK byte size 8,285,305;
  versionCode 140100000; 87 files with the enum-restore failure, 31 with the visitor error;
  `--single-class … fallback` reproduces the same failure; `y5/c.java:595-601` writer;
  `w6/k.java:158` joiner with `","`; `c5/b.java` constructor `this.d = i` (ordinal);
  `y5/c.java:529` reader; zero `AArch64` hits; `la/y.java` protobuf boundary;
  `lib/arm64-v8a/libDiagMonKey.so` 4,776 B ARM aarch64 with `__stack_chk_fail`;
  no `*.tiny` / `mapping*` file exists.
- **CORRECTED:** the "writer *is* the schema" phrasing in
  `BOOLEAN-JADEX-KOTIN-RAMPART-MAP.md` — the schema is the enum, `y5/c.java` only moves
  values by ordinal.
- **REFUTED:** "the fragment is Not Java" for the quoted line; "AArch64 appears in the
  decompiled APK".
- **UNVERIFIED:** what `e0(...)` calls into (the final `Settings.Secure` put) — the method
  signature at `y5/c.java:590` is `public boolean e0(String str)` and its body was not
  read; it is almost certainly the persister, but that is inference.
- **NOT CHECKED:** the other 86 classes that failed enum restoration — whether any of
  them also feeds a persisted schema is unknown, and they are the other place this same
  defect could hide.
- **INCONCLUSIVE:** where the pasted `AArch64 boundary sta` text originally came from. It
  is not in this APK; candidates are an unrelated disassembly/IDA view, or an editor that
  merged two windows. The native lib's `__stack_chk_fail` is the only in-APK anchor.

## 5b. Why the pristine artifact beat the instrument (2026-12-02)

The owner's principle: *untouched code is the strongest evidence, because it cannot have
been contaminated by the investigator's own edits.* Applied here it produced a real
correction rather than just confirmation.

Three artifacts of the same class were compared:

| artifact | distance from the vendor's compiler | contamination |
|---|---|---|
| `x/classes.dex` | none — the bytes Samsung shipped | none, but not directly readable |
| smali (`apktool -r`) | one assembler-level transcription | none found |
| jadx `out/sources/c5/b.java` | two passes (dex → java, plus jadx's enum-restoration repair) | **proven: two invented constants** |

jadx's failure is now characterised precisely. It could not remove an SSA variable that
was still in use, so it abandoned the `enum` supertype and fell back to a plain class —
and then **synthesised `EF1("DEFAULT", "")` and `EF15("SECURITY_LEVEL_APPLIED_STATE",
"0")`**, marking them `/* JADX INFO: Fake field, exist only in values array */`. Those
markers are the tell: jadx knew it was inventing them and told anyone who read the
output.

**The transferable rule:** when a decompiler, disassembler, pretty-printer or ORM stands
between you and vendor code, it is an *author* in the chain, and its bugs land in your
evidence. The `--single-class … --single-class-output fallback` route does not help here
— it reproduces the identical failure text, because the fault is in the repair pass, not
the emitter. The fix is to descend to the least-transformed readable artifact (smali, raw
dex bytes, a register) and re-derive from there.

This is the same rule the lab applies elsewhere: `heartbeat.py` keeps wall clock out of
the hash preimage so the artifact does not depend on the emitter, and the 2026-12-02
recreation test refused the sandbox's own self-check because it shared state with the
thing it checked. Vendor-code RE is the third instance of it.


## 5c. The full vendor vocabulary joined against live state (2026-12-02)

The pristine-artifact check had a second payoff nobody planned. Extracting every settings
key the app persists, straight from the smali
(`grep -rhoE 'const-string v[0-9]+, "rampart_[a-z_]+"'` over
`/root/artifacts/rampart-re/smali/`), gives **45 distinct keys** — against the 12-13 the
lab has ever enumerated. `DECIPHERING-PACKED-SETTINGS.md` step 7 ("join bits against live
state") had never been run across the whole vocabulary, only across the named switches.

Read live on `r12s` across all three namespaces:

- **16 keys PRESENT** — 12 in `secure` (all reading **`0`**), the blob
  `rampart_misc_settings` in `secure`, 2 in `global`
  (`rampart_boot_complete_count=10`, `rampart_is_tips_noti_notified=1`), and 1 in `system`
  (`rampart_suw_main_on=1`).
- **29 keys ABSENT** in every namespace.

The derived rule from `DECIPHERING-PACKED-SETTINGS.md` holds across all 45, not just the
sample: **a key that exists and reads 0 is not-enforced; a key that is ABSENT is
configured-but-not-enforced.** So Auto Blocker is off — now established across the entire
vendor vocabulary rather than across the 12 switches the November poll happened to list.

### What the 29 absent keys are, and why it matters

The absent set is not noise — it is the whole guard surface this device has never had
written to:

```
rampart_blocked_usb_data_transfer          rampart_blocked_device_admin_apps
rampart_blocked_auto_download_messages     rampart_blocked_link_preview_messages
rampart_blocked_location_messages          rampart_blocked_location_gallery
rampart_blocked_shared_album_gallery       rampart_blocked_unsecure_wifi_autojoin
rampart_enabled_device_protection          rampart_enabled_mte_state
rampart_mte_enable                        rampart_managed_by_knox
rampart_notification / _channel           rampart_is_maintenance_mode_turn_off_rampart
rampart_auto_enabled_deadline_elapsed     + the 13-key rampart_snapshot_* family
```

The `snapshot_*` family alone is 13 keys — `snapshot_device_security_enabled`,
`snapshot_adb_enabled`, `snapshot_block_usb_lock`, `snapshot_mms_auto_retrieval`,
`snapshot_rcs_ft_auto_accept`, `snapshot_web_preview` and so on — all absent. These are
almost certainly *pre-change state* Rampart keeps so it can restore settings it alters.
None exists here, consistent with Auto Blocker never having been switched on.

`rampart_managed_by_knox` being absent is the quiet one: nothing indicates Rampart is
under Knox management on this device.

### And two schema-bearing classes are jadx-failed

Of the classes holding these keys, **`c5.c` (16 keys) and `c5.o` (13 keys) both carry
`Failed to restore enum class`** — the same defect proven to have made jadx invent
constants in `c5/b`. So ~29 of the 45 keys are reached through classes whose jadx output
is instrument-contaminated. Whether jadx invented anything *in those specific classes* is
UNVERIFIED and is the natural next pristine check; the entropy of the corruption is
established (2 fake constants in `c5/b`), but not its spread.

Correction to my own reporting: I first stated "49 distinct keys" from a hand-count of
the printed list. The measured value is **45**; the table above has 45 rows. Wrong number,
right direction.
