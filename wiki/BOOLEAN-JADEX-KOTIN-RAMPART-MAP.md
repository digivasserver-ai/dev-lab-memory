# boolean · jadx · Kotlin · Rampart · Java · writer · 1/0 — orientation map

**Built 2026-11-30 from owner tokens** (`boolean-jadex-kotin-rampart-java-user-write-1-⁰`,
repeated twice). **RECORDED, owner-supplied wording; my decoding is interpretation,
not a verified instruction.** No device or repo write was performed on the strength
of this token; "user-write" was read as the **writer method**, never as "go write
something".

## The token decoded (RECORDED interpretation)
| token | meaning in this lab | evidence |
|---|---|---|
| boolean | the 23 packed `0`/`1` fields in `Settings.Secure.rampart_misc_settings` | `wiki/DECIPHERING-PACKED-SETTINGS.md` §2 |
| jadex | **jadx** (typo) 1.5.6 at `/root/tools/jadx/bin/jadx` — JVM jar, runs on aarch64 | `ls -l` VERIFIED 2026-11-30 |
| kotin | **Kotlin** — this lab's app language (PureShell); both Kotlin and Java compile on the same JVM toolchain | `wiki/PURESHELL-ANDROID.md` |
| rampart | Samsung **Rampart** / Auto Blocker, `com.samsung.android.rampart` (versionCode `140100000`) | `wiki/DECIPHERING-PACKED-SETTINGS.md` §3 |
| java | Rampart's decompiled source language (`y5/c.java`, `b.java`) | same doc, step 4-5 |
| user-write | the **writer**: `arrayListZ.set(bVar.d, str)` — `bVar.d` = enum ordinal ⇒ CSV index == ordinal | same doc line 89 |
| 1-⁰ | the boolean rule: live key exists and equals `1` ⇒ enforced; `ABSENT` (vendor deletes key) ⇒ configured-but-not-enforced | same doc line 134 |

## The whole recipe in one line
`settings blob → count fields → anchor (versionCode) → pm path → pull APK → grep -al dex → jadx that dex → find writer set(ordinal,value) → dump enum order → feature table → join live keys → derive 1/0 rule.`
Tool: `/root/bin/settings_decipher <blob> <enum.java> --anchor 140100000` (exit 0 verified / 1 parse / 2 field mismatch / **3 anchor not found — do not trust the table**; VERIFIED present 2026-11-30).

## The rule that survives all 17 features
> Enforced ⟹ live key exists and equals `1`. `ABSENT` means configured-but-not-enforced, never never-configured. Contrapositive: key absent or `0` ⟹ not enforced, regardless of persisted bit.

Counterexample that forces the one-directional form: `MTE` has persisted bit `0` and live key `ABSENT` — "bit 0 ⇒ live 0" is false. Operational consequence: `BLOCK_USB_DATA_TRANSFER` has persisted bit `1` but live key `ABSENT`; it is not blocking now, but re-enabling Auto Blocker would re-block cable transfer.

## Boundary
This is an **orientation map of already-recorded work**, not new RE. No Rampart APK was re-pulled and no device settings were re-read this turn. If "user-write" was meant literally as a write instruction, it needs an exact target and must pass `/root/devscope/devscope.py` (deny-first) — it was NOT executed.
