# Sentinel T-10 — heartbeat chain + gap detector (BUILT 2026-11-28)

**What this proves:** "we were watching, and here is the exact interval we were not."
That is claim 3 of `/root/.opencode/plan/SENTINEL-COVERAGE-AND-CONTINUITY.md` §B5.
V3's T4 digest tiling proves every *recorded* cycle is anchored; T-10 proves the
sweep fired **between** anchors, and enumerates the intervals where it did not.

## Contract implemented

| Spec rule | Implementation |
|---|---|
| `kind: hb` in the same chain shape | `v=2`, `kind=hb\|gap`, `domain=node\|hub`, `site`, `node`, `seq`, `boot`, `mono`, `prev` |
| canonical JSON | sorted keys, no whitespace, UTF-8 NFC, trailing `\n` (`heartbeat.canon`) |
| no wall clock in the preimage | `t` is a DB column beside the hash; `mono` enters the hash |
| no cross-site replay | `site`, `node`, `seq` inside the preimage |
| `prev` link + tamper detection | per-domain chain; `verify` recomputes every hash, prev link, seq, and row/preimage agreement |
| silence must be signed | a `gap` event in the hub chain signs each newly detected node gap (bracketing seq + hashes + interval) |
| mutual witness (§B4) | node beat reads V3's latest cycle **read-only**; hub beat records the last node beat's seq/hash/time |
| time watermark (§C2) | `status` reports `lag`, PINNED/ROLLING/STALLED, `SILENT`, and `sweep_stalled`, each chain judged against **its own** cadence (node 10 s, hub 60 s) |

| two tiers (§C3) | raw chain stays in local SQLite (not mirrored); T-11 will mirror only the daily digest |

Refinement 2026-11-28: a single 10 s threshold mislabelled the normal 60 s hub
beat as ROLLING. Each domain now carries `interval_s`; the overall state is the
**worst per-chain state**, not the raw watermark lag. Gap tolerance is likewise
per-chain (1.5× its interval). A stale V3 witness seen by a SILENT emitter is
reported as INCONCLUSIVE, not `sweep_stalled`, because emitter death and a dead
sweep are indistinguishable from that vantage point. `boot` includes pid + ns
stamp so two emitter lifetimes in the same second cannot share an epoch.

**Lab-honest note:** this proot has no reliable kernel boot monotonic, so `boot`
is an epoch id (`boot_id:process-start`) and `mono` is ms since that epoch. A
process restart starts a new epoch; the detector uses wall-clock time across
epochs and marks `cross_boot: true`. T-10 does not claim a hardware uptime
counter it cannot read.

## Files

- `/root/sentinel_t10/heartbeat.py` — chain, emitter, verifier, gap query, status
- `/root/sentinel_t10/test_t10.py` — 12 conformance tests (temp DB only)
- `/root/sentinel_t10/hb.db` — live raw chain (SQLite WAL, `synchronous=FULL`)

## Commands

```sh
/root/bin/python3 /root/sentinel_t10/heartbeat.py init            # schema only
/root/bin/python3 /root/sentinel_t10/heartbeat.py beat --domain node
/root/bin/python3 /root/sentinel_t10/heartbeat.py run             # supervised emitter
/root/bin/python3 /root/sentinel_t10/heartbeat.py verify
/root/bin/python3 /root/sentinel_t10/heartbeat.py gaps            # --domain all|node|hub, --json
/root/bin/python3 /root/sentinel_t10/heartbeat.py status          # add --json
/root/bin/python3 /root/sentinel_t10/heartbeat.py test
```

Env: `T10_DIR` (default `/root/sentinel_t10`), `V3_DIR` (default
`/root/ai_memory_v3`), `T10_SITE`, `T10_NODE`, `T10_INTERVAL` (10 s target),
`T10_HUB_EVERY` (6 → hub→cloud 60 s target), `V3_INTERVAL` (60 s, for
`sweep_stalled`). Tests only ever touch a temp `T10_DIR`.

## Supervision

`/root/loop_watchdog.sh` SVC_TABLE entry:

```
sentinel t10 emitter|/root/sentinel_t10/heartbeat.py run|/root/bin/python3 /root/sentinel_t10/heartbeat.py run|sentinel_t10|60
```

The emitter ignores signal 36 in-process (F-010); shell wrappers still need
`trap '' 36` on line 1. After editing SVC_TABLE the watchdog daemon **must** be
restarted or it keeps its old in-memory table (F-036).

## Evidence (VERIFIED 2026-11-28)

- `heartbeat.py test` → **Ran 12 tests ... OK**: canonical form, chain links,
  mutual witness, gap detection + signing, reboot gap via wall clock, tamper
  rejection, deleted-row detection, PINNED/ROLLING/STALLED + SILENT, sweep
  stall (and its INCONCLUSIVE case), CLI smoke, per-domain gap cadence,
  per-domain status + worst-chain watermark.
- Live-data smoke (temp T-10 DB, real V3 DB): node witnessed V3 cycle **269**;
  hub witnessed node seq 1; `VERIFY OK (2 heartbeat/gap event(s))`;
  `state=PINNED lag=0.87s SILENT=False gaps=0 sweep_stalled=False`.
- Live supervised run: `loop_watchdog.sh --status` → `sentinel t10 emitter up`,
  **36/36 up, supervision gap: none**, loop heartbeat OK; `--health` rc=0.
  Emitter produced node seq 1..8 and hub seq 1 in the first ~2 minutes;
  `VERIFY OK (9 heartbeat/gap event(s))`.

## Honest limits (not yet proven)

- T-10 is a **lab host** implementation, not a field node. T-20 (one node, one
  pouch, one week) is still BLOCKED, so battery cost, SD wear, and the 10 s
  target are **untested** in the field (T-04 remains OPEN as a contract).
- No Bluetooth/LTE transport; node→hub and hub→cloud are two local SQLite
  domains here. The mutual-witness *pattern* is real; the network hop is not.
- T-11 (`h_root` → git → dual mirror → `ots stamp`) is NOT built, so the chain
  is tamper-evident locally but not yet durable beyond this host.
- Gap detection is post-hoc from the hash chain. It cannot prove what happened
  during the gap — only that the interval is unaccounted for.
- `status.gaps` counts **signed** node gaps (rows in `gapmark`), the intervals
  anchored by a `gap` event in the hub chain. `gaps --domain all` also lists
  hub gaps, which are detectable from the hub's own beats but **not signed** —
  there is no tier above the hub in this lab until T-11 adds the daily digest.
  The two counts are therefore expected to differ; they are not a drift bug.
