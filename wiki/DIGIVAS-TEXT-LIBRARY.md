# Digivas text library (built 2026-11-29)

**What it is:** every referenced text artefact in the lab, gathered into one archived,
shelf-organised library with a SHA-256 manifest and catalog. VERIFIED build, not a plan.

- Location: `/root/artifacts/library/` (`README.md` = provenance, `CATALOG.md` = the
  456 KB card catalog, `manifest.json` = 4 078 per-file SHA-256 rows, `staging/` = the
  organised tree, `digivas-text-library-<ts>.tar.gz` = the archive, ~2.3 MB compressed
  against 16.0 MB of source text).
- Builder: `/tmp/opencode/build_library.py` — read-only copy + hashing. It never modifies,
  moves or deletes a source; re-running it regenerates the library and a new timestamp
  tarball. (Note: `/tmp/opencode` is a scratch path — if this becomes a repeat tool, move
  the builder into `/root/artifacts/library/` per F-018.)
- Sources: the 5 always-on `instructions` docs from `opencode.jsonc`, plus a **full walk**
  of the memory repo — that walk, not the config's reference list, is what actually carries
  all 73 on-demand `references` (corrected 2026-11-29: the first version of this doc
  claimed the gather read the 73 `instructions` paths, which was wrong — `instructions` is
  5 entries and `references` is a dict of 73); docs + config of 11
  reference repos (android RE list, cloudstream, streamit, digivas-connect, termux-ai,
  termux-browser-pilot, OPxFlasher, universal-flasher, ai_memory_v3, sentinel_t10,
  request-router).

## Shelves

`00-core` · `01-wiki` · `02-sessions` · `03-ledgers` · `04-refrepos/<repo>` · `09-other`.
Shelf names sort in catalog order; `CATALOG.md` lists every file with byte size and a
16-hex SHA-256 prefix, so a file can be checked against `manifest.json` without re-reading
the whole tree.

## What is deliberately NOT in it

- `.git`, `node_modules`, `build/`, `.gradle`, venvs, `__pycache__`
- binaries: APKs, images, PDFs, `.ko`, dex/oat, tarballs
- credential stores: `/root/.profile`, `/root/.secrets`, `opencode.db`
- device-side captures: screenshots, dumpsys output, IMEIs (evidence-gate rule F-014)

## Why it exists

Two reasons, both practical: (1) the tiered-reference system means most of this knowledge
is only loaded on demand, so there was no single offline copy of "everything we know in
text"; (2) `DEV-PAPERS.md` is a reading *order*, not a corpus. This is the corpus.

Refresh rule: re-run the builder after a "save point", or on demand. Do not hand-edit
`manifest.json` or `CATALOG.md` — both are generated.
