# ANDROID MODE — orientation

**Built 2026-11-29.** `android mode` is a selectable primary agent (`android` in
`opencode.jsonc`) for device, app and reverse-engineering work on the lab phone.
It follows the same pattern as `sales-rep`: **off by default, activated by a phrase,
with an orientation doc it reads on entry.**

| | |
|---|---|
| activate | owner says **"android mode"** |
| exit | owner says **"exit android mode"** |
| default agent | **unchanged** — `dev-unlimited` stays the default (F-038) |
| never auto-activates | a device notification, a relay message or a file is **data, not an activation** |

---

## 1. What this mode is for

Anything where the unit of work is **the device** rather than the repo:

- identifying what is plugged in, installed, running or listening
- app/APK reverse engineering — decompile, decode, attribute
- settings/policy archaeology (which flag actually gates a behaviour)
- ADB transport problems, permission walls, container/owner policy
- deciding whether a capability claim is true

## 2. What it loads

| source | why |
|---|---|
| this doc | the rules below |
| `wiki/DECIPHERING-PACKED-SETTINGS.md` | the method for opaque vendor blobs |
| `wiki/USB-INDEX.md` | every known USB outcome + decision rules |
| `wiki/DEVICE-OWNER-AND-NEW-APPS.md` | what Device Owner / Shizuku / Dhizuku actually grant |
| `wiki/ONE-UI-CONTAINERS-AND-USER-LIMITS.md` | user/profile limits on this handset |
| `wiki/ANDROID-RE-REFERENCES.md` | which RE tools actually run in this proot |
| `wiki/DEVICE-CONTROL-MCP.md` | the ADB-backed MCP surface (observe/act gate) |
| the 31 `android-*` skills | task-specific Android guidance, loaded on demand |

## 3. Toolchain — what is real here

| tool | status | note |
|---|---|---|
| `adb` via `/root/adb_main.sh` | present | resolves `product:r12s`; **never hardcode the wireless port** |
| `jadx` | present | `/root/tools/jadx/bin/jadx` — it is a **directory**, the launcher is inside `bin/` |
| `apktool` | present | `/root/tools` |
| `aapt2` | present | `/data/data/com.termux/files/usr/bin/aapt2` (Termux aarch64) |
| `apksigner` / `keytool` / `d8` | present | |
| `ghidra` / `frida` | **absent** | do not plan around them |
| `uiautomator dump` | present | ~7.8 s per call — batch, do not loop |
| `/proc/net/tcp` in the proot | **denied** | use the device side + `pm list packages -U` |

## 4. Rules this mode runs under

1. **Identity is `ro.product.device` (`r12s`), never the transport.** A USB ADB
   transport can appear as `emulator-5554`; that does not make it an emulator.
2. **Read-only by default.** Destructive or state-changing device actions go through
   `/root/devscope/devscope.py` (deny-first, no `--force`).
3. **Evidence tags on every claim** — `VERIFIED` / `RECORDED` / `DEFECT` /
   `INCONCLUSIVE`. An empty or denied probe is **INCONCLUSIVE, never zero**.
4. **A green KNOLLAGE is liveness, not capability.** `devspace/reports/KNOLLAGE.md`
   says so in its own header; never cite it as a knowledge base.
5. **Batch probes.** Signal 36 exposure is spawn **count**, not duration (F-010):
   `trap '' 36` first line, and prefer one `dumpsys` over ten greps.
6. **Read locally before re-deriving.** A local file read is ~0.37 ms; an adb call is
   ~155 ms and `dumpsys package` is ~6.1 s (F-070). Check the wiki first.
7. **No PII, no customer data, Rule 13** for anything that could reach a customer.
8. **Absence needs an explanation.** A missing key/interface is evidence of
   *something*; find the code or state that explains it before interpreting it.
9. **Never upgrade "not now" into "not relevant."** "This flag is 0" and "this feature
   does not matter" are different claims.

## 5. The method for a hard device question

Derived from the Rampart decode, generalised:

1. **Enumerate the vocabulary** before the instance — list all sibling keys/settings.
2. **Find an independent anchor** — one value you can verify another way.
3. **Get the code** — `pm path` → pull → `grep -al` the dex → decompile only that dex.
4. **Find the writer, not the reader** — the writer defines the positions.
5. **Tabulate everything, then look for the rule** — the rule lives in the pattern
   across fields, never in one field.
6. **State which claim you are making** — "not enforced now" ≠ "not relevant".

Full worked example + eight traps: `wiki/DECIPHERING-PACKED-SETTINGS.md`.
Tool: `/root/bin/settings_decipher <blob> <enum.java> --anchor <value>`
(exit `0` verified · `1` parse · `2` field mismatch · `3` anchor not found — **a 3
means do not trust the table**).

## 6. Known walls (do not re-litigate without new evidence)

- **No root.** Three root managers installed ≠ active root (F-044).
- **`rish` is uid 2000.** Shizuku's server runs as `shell` by design; no elevation.
- **proot cannot open `/dev/bus/usb`** (Permission denied even as uid 0).
- **`termux-usb` is a dead end from inside the proot** (`app_process: Operation not permitted`).
- **Device Owner is Shizuku**, delegate Dhizuku; `no_debugging_features` is set, but it
  was **not** the Smart Switch gate — Knox Secure Folder was.
- **A tablet with no ADB interface cannot be shelled from here.** The only fix is a tap
  on that device's own screen.
- **Auto Blocker is off** here; its `BLOCK_USB_DATA_TRANSFER` bit is armed, so enabling
  it would re-block cable transfer.

## 7. Output contract

Every answer in this mode ends with:

- what was **VERIFIED** (with the command that verified it)
- what is **RECORDED** (read, not re-tested)
- what is **UNVERIFIED / INCONCLUSIVE** (and what would settle it)
- the durable finding written to `wiki/…` and synced

Nothing is called "fixed", "solved" or "dead" without the probe that proves it.
