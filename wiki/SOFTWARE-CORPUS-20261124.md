# Software corpus — the unrecorded 2026-11-24 build

**Recovered 2026-12-02 from the owner's instruction to "read your own output" on all
session MDs.** The build itself is from session `ses_df3b2af49ffe0mzVX3vtWt79fT`
(2026-11-24, *"Samsung Cloud shared note invite"*), and was verified end-to-end when built
— but **nothing in the memory repo pointed at it.** This is a memory gap, not a lost
artifact: the output survives on disk.

## What it is

Owner's ask, verbatim: *"Add vast amount of binary, machine logic, all data on my device,
all functions, drives, shells, kernel, all languages that we have, all repos, all archives
of software, all uses."*

Delivered as a classified inventory of `/root` — 388,256 files, written to a single JSON:

```json
{
 "corpus": "SOFTWARE_CORPUS",
 "generated_at": "2026-11-24T11:31:12+0000",
 "root": "/root",
 "counts": { "files": 388256, "binary": 21170, "source": 112554,
             "archive": 1897, "data": 252635 }
}
```

So **21,170 binary files** — the AArch64/ELF layer of the whole lab — were enumerated and
classified by walking `/root`, and the catalogue was written to
`/root/artifacts/corpus/CORPUS.json`, a path none of those 388,256 files knew about.

## Live state, re-verified 2026-12-02

| artefact | state |
|---|---|
| `/root/artifacts/corpus/CORPUS.json` | **present**, 207 B, mtime 2026-11-24 11:31 — byte-intact, counts above |
| `/root/corpus_build.py` | **present**, 2,869 B, mtime 2026-11-24 11:14 — the builder survives |
| `/root/corpus_build.sh` | **ABSENT** — the shell wrapper is gone; only the `.py` remains. The session record claimed both; only one is on disk |
| `/root/artifacts/papers/` | **present** — `content/` (52 dirs, the 343 JPEGs), `library/`, `METADATA.json` (77 KB), the Samsung Notes ZIPs, `archive.jsonl` (396 B) |
| Mega `SOFTWARE_CORPUS_20261124.json` | **UNVERIFIED** — the Mega grep returned nothing this session; either the node is absent or the CLI needs re-auth. Not asserted either way |

The 2026-11-24 session also recorded a hash-verified push/pull round trip
(`adb push` → `adb pull`, `e89586ba…2549`), a gzip/tar read of the archive, EXIF on all 343
images, and the `papers_archive.py` scorer reaching 0.75 with `confidence_hit True`.

## Why this matters now

The owner has asked **four times** about *"a space that outputs aarch64 coding out what was
not designed to do to a file path not known tonit."* This build is the closest material
match in the entire record: a walk of `/root` that enumerated **21,170 binary files** and
wrote their catalogue to `/root/artifacts/corpus/CORPUS.json` — a fresh path, created by
the builder, unknown to every file it catalogued.

**That mapping is my inference, not a confirmed identification** — the owner's phrase is
garbled and this is the only candidate that has both an AArch64-code population *and* a
path that was not known to what it described. Recording it as the candidate, clearly
labelled, rather than as the answer.

## Evidence tags

- **VERIFIED** (2026-12-02, live): `CORPUS.json` present, 207 B, `generated_at
  2026-11-24T11:31:12+0000`, root `/root`, the five counts exactly as recorded ·
  `corpus_build.py` present 2,869 B · `corpus_build.sh` absent · the papers artefact set
  present with its 52 `content/` dirs and 77 KB `METADATA.json`.
- **RECORDED:** the session's end-to-end verification claims (hash round trip, gzip/tar
  rc=0, EXIF on 343 images, scorer 0.75) — true when built, not re-tested today.
- **DEFECT (memory layer):** an 8-day-old, Mega-stored, hash-verified deliverable with no
  wiki entry until now. Found only by reading assistant output instead of user turns.
- **UNVERIFIED:** whether `SOFTWARE_CORPUS_20261124.json` still exists on Mega (grep
  inconclusive this session) · whether the 2026-11-24 counts still describe `/root` today
  (the tree has grown since; a re-run would give a new number).
- **INFERENCE, flagged:** the mapping to the owner's "space that outputs aarch64 coding"
  phrase. Not a confirmed identification.
