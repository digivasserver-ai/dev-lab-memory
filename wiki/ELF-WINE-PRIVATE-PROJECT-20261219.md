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
