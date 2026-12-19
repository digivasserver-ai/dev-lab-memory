# PureShell native ARM64 PE loader — end-to-end demo on device (2026-12-19, VERIFIED)

Device: r12s (SM-S721B, Android 17, aarch64); transport via `/root/adb_main.sh --target`.

Steps actually run:
1. Fixture PE: `/root/ps-pe-poc/hello.exe` — PE32+ ARM64 (machine 0xAA64, entry `mov w0,#42; ret`), built by
   NDK clang 21 `--target=aarch64-windows-msvc -c hello.c` + `lld-link /entry:entry /subsystem:console /nodefaultlib`.
2. Build PureShell pieces for Android: `aarch64-linux-android24-clang -O1 -o pe_test_android
   /root/pureshell/conformance/pe/host_test.c /root/pureshell/app/src/main/c/pe_loader.c` → 9,312 B ELF.
3. Push: `adb push pe_test_android` + `hello.exe` → `/data/local/tmp/ps_pe/`.
4. On device: `adb shell 'cd /data/local/tmp/ps_pe && chmod +x pe_test_android && ./pe_test_android hello.exe'`
   → **`pe_run=0 exit=42 err=` / `PASS` / `rc=0`**.

So: PureShell's own `pureshell_pe_run_file()` parsed an ARM64 PE and called its native aarch64 entry
on the phone (adb shell domain, `/data/local/tmp`), **no emulation, no Wine, no root**.
Host test: `/root/pureshell/conformance/pe/run.sh` (PASS); commit `08b87a3` on `digivasserver-ai/pureshell` main.
Not yet: inside the Android app process (JNI/execmem SELinux) and PE import tables.

## Update 2026-12-19 (later): the app-process boundary, part 1 — file exec is DENIED (VERIFIED)

The "not yet" was attacked by staging the test binary into the app's own data dir and running
it from the app's shell session. Result: **untrusted_app cannot exec app_data_file on this
build** — and the denial is domain-pinned, proven by control:

- Staged `pe_test_android` (sha256 `251a3ab2...`, 9,312 B) + `hello.exe` (sha256
  `36843305...`, 1,024 B PE32+ ARM64) into `/data/data/com.digivas.deepsync.pureshell/files/ps_pe/`
  via `run-as` (streamed through adb stdin); labels verified identical to app-created files
  (`u:object_r:app_data_file:s0:c148,c258,c512,c768`), owner u0_a660, mode 755/644.
- **runas_app control** (`run-as pkg sh -c 'pe_test_android hello.exe'`): `pe_run=0 exit=42`
  **PASS** — the loader works in the runas_app domain.
- **App-domain test** (MainActivity `--es preset_command`, the app's own PTY session):
  `id -Z` → `u:r:untrusted_app_34:s0:c148,c258,c512,c768` (domain confirmed), then the SAME
  binary → `/system/bin/sh: .../pe_test_android: Permission denied`, **rc 126 (EACCES)**.
- **Decisive control**: the app's OWN extracted shell (`files/root/bin/sh`, the app's own
  Bootstrap extraction, same label/owner/mode) → also `Permission denied`, rc 126, from the
  app's own session. So it is not about my staged files: untrusted_app_34 cannot exec ANY
  app_data_file on this build.
- avc denials do NOT surface in this build's logcat buffers (two scans, broad and narrow —
  the only "avc:" hit was my own command echoed by adbd), so the SELinux attribution is
  INFERRED from the domain-pinned behaviour (DAC allows: same uid owner +x; the runas_app
  domain execs the same file fine). Not recorded as a verified SELinux verdict.

**Consequences recorded:** (1) `shell_mode=system` in the app's prefs is consistent with this
wall — the in-app terminal on this device can only ever run /system/bin/sh; (2) EVERY
bundled-shell proof in the earlier docs (FLOAT_OK, GATE_OK/EVAL_OK, capability builtins)
was executed via `run-as` (runas_app) or /data/local/tmp (shell) — NONE was in-app; the
bundled shell has never run inside the app process on this device. That is a correction to
the implicit assumption, not a new defect in the shell. (3) The mmap-anonymous-exec question
(the loader's actual mechanism) is STILL OPEN and now provably so: no external binary can
probe it in the app domain — the loader must run in-process, i.e. JNI. That step (libpejni.so
+ debug-gated `pe_debug` extra) is in flight; result recorded below when it lands.

## Update 2026-12-19 (latest): part 2 — the in-process answer: mmap-exec is OPEN (VERIFIED)

JNI integration (commit `d847968`): `pe_jni.c` (JNI wrapper, result to logcat tag PeDebug,
never to a file) + `NativePeLoader.kt` + a FLAG_DEBUGGABLE-gated `pe_debug` intent extra in
MainActivity + `libpejni.so` (arm64-v8a, 8,752 B, sha256
`12506f69a6f4f79ebd4db97a4132646bdf64f118c79ec26a8bdeca5fb61fa408`, DT_NEEDED
liblog+libdl+libc). APK native inventory 9→10 artifacts; gates+docs moved together.

**My own build bug, caught cleanly:** the first .so linked WITHOUT `-llog` → dlopen failed
`cannot locate symbol "__android_log_print"` (the symbol was UNDEF with no DT_NEEDED to
satisfy it). The debug try/catch logged it and the app did NOT crash — then fixed by linking
`-llog` (a stable public NDK stub). Second build installed and ran first try.

**Result (r12s, app process, uid 10660, `u:r:untrusted_app_34:s0:c148,c258,c512,c768`):**
`pe_run=0 exit=42 err=` (empty) + `kotlin_side: pe_run=0 exit=42` — the loader parsed
hello.exe (read from the app's own files/ dir — file READ is fine), mmap'd anonymous
PROT_READ|WRITE|EXEC at the PE ImageBase, called the native aarch64 entry, got 42 back.
No crash, no W^X denial, no SELinux kill; app alive afterwards.

**The boundary map is now complete, all measured on this build:**
| operation in untrusted_app_34 | result |
|---|---|
| read a file from app data | OK (loader read hello.exe) |
| exec a file from app data | DENIED — rc 126 EACCES, domain-pinned (runas_app control PASSes; includes the app's own extracted shell) |
| mmap anonymous PROT_EXEC + direct call | **OPEN** — pe_run=0 exit=42, no crash |

So the PE-loader capability is REAL in-process; delivery must be in-process (JNI), never an
external binary. The in-app terminal is system-shell-only on this device (bundled mode cannot
exec its own shell in-app here).

**Honest limits:** single build + single device — NOT a general Android claim (the W^X/
execmem policy landscape differs across versions/domains); MAP_FIXED without NOREPLACE at
0x180000000 happened to clobber nothing here — a latent hazard of the naive loader, a
hardening item, not a claim; no import/relocation handling; arm64-only; the trigger is
debug-gated (`pe_debug` extra, FLAG_DEBUGGABLE), not a release surface. App installed on
r12s (debug build, versionCode/versionName unchanged: 12/1.4.0-float); all probes cleaned
(files/ps_pe removed, /data/local/tmp/ps_b2.apk removed, app force-stopped, residue
verified absent).

**Answer-quality review (2026-12-19, owner-pasted review of the "can it run a full Windows
environment" scoping answer):** structure and honesty accepted; seven tag/evidence gaps
corrected on the spot. The durable discipline points, recorded because they generalize:
(1) scoping answers must DEFINE their terms — "fixture" needed a definition (here:
`conformance/pe/hello.c`, `int entry(void){return 42;}`, freestanding, `/nodefaultlib`,
entry `mov w0,#42; ret` — no imports/CRT/DLLs); (2) multi-domain claims must state the
observation status per domain — here all three domains (shell, runas_app, in-process
untrusted_app_34) were DIRECTLY observed with `pe_run=0 exit=42`, each with its own probe,
and the answer should have said so in one line instead of leaving "three domains" to trust;
(3) one tag vocabulary — "package reality verified" reconciled to VERIFIED 2026-12-19 with
the probe named (`zypper se wine` + Termux Packages grep); (4) time estimates get a basis
or no unit — "weeks-scale stub-DLL" dropped; the honest shape is "cost scales with the
target app's API surface, not the loader; without a named target app any time unit is
ungrounded"; (5) hazard words get a concrete mechanism — MAP_FIXED hazard = the loader's
`MAP_FIXED` at ImageBase silently unmaps any pre-existing mapping at that address
(point-in-time clear here, not a guarantee; fix direction MAP_FIXED_NOREPLACE + relocations);
(6) referenced artifacts (the boundary map) carry their own tag + date; (7) a fork answer
ends with which branch the CURRENT evidence supports committing to — here: stub-DLL can
start now (builds on the two measured primitives, no external gate, first decision = a
named target app); Wine is behind the aarch64-Wine packaging gate (verified absent locally)
and is a direction, not yet a project.
