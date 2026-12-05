# Session artifact bundles — the data that cannot be remade from the repo (2026-12-05)

Owner ask: *"save all docs"*. The docs are in the repo and mirrored. This records the **data**
behind them, which is not in the repo and cannot be rebuilt from it.

## Why this exists

The git repo holds knowledge (docs, findings, registered entries). It does not, and should not,
hold 158 MB of derived data. But that data is the product of hours of work and cannot be
re-derived from the repo alone — the same *"cant remake that"* gap raised earlier in the
session. So it is bundled, hashed, and recorded here.

## The bundles

| bundle | compressed | source | sha256 (first 16) |
|---|---|---|---|
| `corpus-both-sides.tar.gz` | 29,467,701 B | `/root/corpus-both-sides/` | `cd775bf6a38e35aa` |
| `home-model-data.tar.gz` | 8,373,839 B | `/root/home-model/data/` | `6fbfce459bf7521a` |
| `metrics.tar.gz` | 17,889 B | `/root/metrics/` | `117cb896d90cf5b9` |
| **total** | **37,859,429 B (36.1 MB)** | from 158 MB of source | — |

Stored at `/root/artifacts/session-artifacts-20261205/`. Per F-018, `/root/artifacts/` is the
named home for deliverable artifacts; `/tmp` is not storage.

## What is inside each

**`corpus-both-sides`** — 15,799 per-session text files (both owner and assistant turns,
extracted from `data.content[]`, the schema the old extractors missed) plus the three-layer
training set. Built from `opencode.db` (949 MB, live and growing, so not itself archivable).
**This is the one that cannot be remade cheaply** — rebuilding means re-walking the DB.

**`home-model-data`** — 6 JSONL files including `train.jsonl` (7,519 pairs, 16.6 MB) and
`canonical.md` (the hand-written canonical truth, 6,731 B).

**`metrics`** — `device.csv` (98,999 B) and the watcher's state.

## Honest state

- **The bundles are compressed 4.3× overall** (158 MB → 36.1 MB) because they are text.
- **Not yet off-device.** They live in `/root/artifacts/`, which is on the same disk as
  everything else. Mega is the bulk store and the obvious next step for a real backup; that
  has not been done.
- **The hashes above are of the compressed archives**, not of the source trees, so they prove
  the bundle is intact rather than that extraction reproduced the source.

## Evidence tags

- **VERIFIED** (2026-12-05, live): the three archive sizes, the SHA-256 prefixes, the total,
  the source directories and their uncompressed sizes, `device.csv` at 98,999 B, 6 JSONL files
  in `home-model/data`.
- **NOT DONE:** the Mega upload, and any extraction round-trip test.
- **NOT CLAIMED:** that this is a backup. It is a bundle on the same disk.
