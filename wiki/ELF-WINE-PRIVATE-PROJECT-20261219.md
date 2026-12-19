# Elf Wine — private project created (2026-12-19, VERIFIED local)

Owner ask: "can you create a private project - Elf wine". Scope chosen by
owner in-session: **Wine-style PE loader**, **local only** at
`/root/elf-wine` (no GitHub repo, no remote, nothing published).

## What was created

```
/root/elf-wine/
├── README.md            scope, evidence table, claim discipline
├── DESIGN.md            boundary analysis + rung ladder 0–6 + hazards
├── PROVENANCE.md        seed sources + fixture SHA-256
├── .gitignore
├── src/elfwine_pe.{c,h} baseline no-import PE32+ ARM64 loader
├── tests/host_test.c
├── tests/fixtures/      hello.c (entry=42), hello.exe, BUILD-FIXTURE.md
└── tools/build_host_test.sh
```

Git: `git init -b main`, one commit `4273e6e`, working tree clean,
`git remote -v` empty (VERIFIED — private/local is structural, not promised).

## Evidence

- Seed: PureShell `pe_loader.c` (commit `d847968` line) — the wedge measured
  2026-12-19: file-exec from app data DENIED (rc 126 EACCES) but anonymous
  `PROT_EXEC` mmap + call OPEN in `untrusted_app_34` (`pe_run=0 exit=42`).
  See `E2E-NATIVE-ARM64-PE-ON-DEVICE-20261219.md`.
- One deliberate change vs the seed: `MAP_FIXED` → `MAP_FIXED_NOREPLACE`
  (the seed's plain `MAP_FIXED` clobbers any live mapping at the PE image
  base — recorded latent hazard; rung-1 relocations remove the fixed-base
  need entirely).
- Fixture copied from `/root/ps-pe-poc/hello.exe`, SHA-256
  `d9342af054968a2b1daa7c3a32058fa05896ddfef7544de66447dd9bf8150fab`,
  verified byte-identical to source on copy.
- Host test VERIFIED at creation: `bash tools/build_host_test.sh` →
  `pe_run=0 exit=42 err=` / `PASS`, rc 0.

## Honest scope (do not inflate)

- Baseline = rung 0 only: no-import PE32+ ARM64, `int (*)(void)` entry.
  Imports are refused loudly. **No Wine compatibility is claimed.**
- Fixture rebuild command is a recorded TODO (`BUILD-FIXTURE.md`) — the
  copied binary is provenance-recorded, not yet reproducibly rebuilt here.
- x86 PE is emulation, explicitly out of scope (DESIGN.md non-goals).

## Next rung (owner-gated by evidence, not enthusiasm)

Rung 1 per DESIGN.md: relocations — a fixture that runs correctly at a
non-preferred base. Each rung needs its own host + on-device proof before
any capability claim moves.

## ADDENDUM 2026-12-19 — v1: Windows-native run implemented (VERIFIED host, INCONCLUSIVE on-device)

Owner: "implement windows native run". Elf Wine commit `434843b` (local,
no remote). `src/elfwine_pe.c` rewritten (seed lineage PureShell,
Apache-2.0) to: bounds-validate all headers/dirs/sections/thunks; map
preferred-base `MAP_FIXED_NOREPLACE` else anywhere; DIR64 relocations;
import resolution via resolver callback (builtin: `stub.dll!stub_answer`→77,
`elfwine.dll!elfwine_answer`→42, else loud fail); TLS callbacks with
DLL_PROCESS_ATTACH; mprotect normalisation (headers R, sections per
characteristics) before entry; EXE `int(void)` vs DLL `DllMain(base,1,NULL)`
dispatch; run-info struct (base/delta/reloc/imports/tls/dll/perms).

Fixtures are now **built, not copied**: `tools/build_fixtures.sh`
(clang `--target=aarch64-windows-msvc` + `lld-link /Brepro` — arm64 rejects
`/DYNAMICBASE:NO`; a NODEFAULTLIB stub DLL needs `/ENTRY:DllMain`) plus
`tools/make_tls_fixture.py` (deterministic hand-crafted TLS PE, SHA-256
`14397e55…`, because lld-link synthesises no TLS directory CRT-less —
measured). Double-run rebuild hashes byte-identical (VERIFIED).

Host suite `bash tools/build_host_test.sh` → ALL PASS: rung0 hello 42,
rung1 reloc 55 (anywhere, reloc=1), rung2 imp 77 (imports=1), rung5 dll 42
(dll=1), rung3 tls 42 (tls=1), perms=1 on every run. Two own-errors caught
by running: a host_test ternary passing NULL out_rc (read as entry=-1), and
a branch-offset error in the TLS generator (b.ne +20 vs +16) caught by
`llvm-objdump` review before the run.

**INCONCLUSIVE (not claimed):** on-device/in-app — PureShell's `libpejni`
still carries the v0 baseline; v1 must be integrated there and re-proven
in `untrusted_app` before any on-device claim. TLS thread storage itself
(index/per-thread blocks) is not modelled; non-DIR64 reloc types fail
loudly; rung 6 (real-world PE) not started. No Wine compatibility claimed.
