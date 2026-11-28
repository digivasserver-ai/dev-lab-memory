# AI Memory V3 — supervised revisit scheduler

**Date** 2026-11-28 · **Evidence** VERIFIED (build, tests, supervision, six fresh-eyes integrity fixes) / RECORDED (decisions) / OPEN (G4, G5, T-10 heartbeat)
**Code** `/root/ai_memory_v3/` · **Plan** `/root/.opencode/plan/V3-BLUEPRINT.md` (v0.4) · **OpenCode wrapper** `/root/.config/opencode/commands/v3.md`

V3 answers one question: *when was this memory record last considered?* It is a
revisit scheduler with a hash-chained history — **not** a retrieval-quality
system and **not** a replacement for v2's guardrails. Its promise is bounded to
one sentence: **no record is starved.**

---

## 1. Decision: round-robin for memory, rosette for patrol (RECORDED)

Measured 2026-11-28, 4096 cycles, 4 lanes, 32 buckets:

| scheduler | max gap | mean | ratio | starved |
|---|---|---|---|---|
| **round-robin (`(4n+lane) mod 32`)** | **8** | 8.00 | **1.00** | 0 |
| rosette φ⁻¹ | 14 | 8.00 | 1.75 | 0 |
| rosette π−3 | 25 | 7.98 | 3.13 | 0 |

Buckets are assigned by `sha256(id)`, so there is no periodic arrival pattern
to escape: the rosette's irrational rotation is pure cost in memory. The
rosette's **irregular gaps** (`[5,6,8,9,13,14]` over 256 cycles) are a security
property against a *person timing a physical camera sweep* — that is Sentinel
T-13 (`wiki/SENTINEL-COVERAGE-AND-CONTINUITY.md` §A3b), not memory. π−3 stays
rejected (292 → near-resonant at N≈113); √2−1 is genuinely competitive on this
sample (max 11) and noted, not dismissed.

---

## 2. Built and verified (VERIFIED 2026-11-28)

| item | evidence |
|---|---|
| `memory_v3.py` | CLI + SQLite + hash chain + Merkle digests + per-cycle `strategy` |
| `rosette.py` | pure geometry: phase, buckets, coverage, discrepancy, CFs |
| `sweep.sh` | 4 parallel lanes → atomic result files → one join commit; retries lanes + commit 3× for signal 36 |
| `test_v3.py` | strategy, default, mixed chain, legacy migration (temp DBs) → ALL CHECKS PASSED |
| `test_rosette.py` | 20 geometry checks → ALL CHECKS PASSED |
| integrity | live DB `VERIFY OK`; tampered copy fails T1 + T4 |
| liveness | watchdog service 35 (`ai memory v3`), `35/35 up`, cycles advancing 60→65 at 60 s cadence |

Defaults: `V3_STRATEGY=roundrobin`, `V3_INTERVAL=60`, `V3_HALF_LIFE=21600`
(6 h). CLI `--strategy` wins over env. Boot persistence is inherited from the
watchdog chain (`boot_tasks.sh` → `devlab_ensure_stack.sh` → watchdog → all
services); no second boot hook, no second supervisor.

**Invariants:** T1 chain recomputes + `prev`; T2 cycles contiguous and phase
re-derived from *that row's* strategy; T3 all 32 buckets visited and max gap
≤2.5× mean **within each contiguous strategy run** — cross-run gaps are
reported as `[INFO]`, never charged to either scheduler; T4 Merkle digest
recomputes. Legacy rows (pre-strategy) verify with their old hash shape; T2
independently re-derives their phase from the stored strategy, so neither a
hash-only nor a strategy-only edit forges a pass.

---

## 3. Defects found by running it (VERIFIED)

- **A** quadrant offsets (`k/4`) collapsed the drift to `{4α}` on an 8-ring;
  interleaving `m = LANES*n + lane` fixed it (ratio 2.13 → 1.00).
- **B** rev counter increment was not committed, so no digest was ever produced
  in 40 cycles; commit in both branches fixed it.
- **C** adding `strategy` to the hash payload broke all 60 legacy cycles; T1 now
  accepts either shape per row.
- **D** `stats()` counted revisits, not visits, so a once-visited bucket was
  "starved"; count distinct visited buckets, and materialise generator `seq`
  before `coverage()` consumes it.
- **E** the live mixed chain failed T3 at ratio 2.52 after the strategy switch:
  bucket 13 was uncovered from cycle 47→67 (gap 20) between rosette and
  round-robin, while each scheduler alone was within bound (1.78 / 1.00). T3
  now checks each contiguous strategy run via `stats_by_run()`;
  `cross_run_gaps()` reports the 32 transition gaps as `[INFO] ... max 20
  cycles on bucket 13 (47->67)` — reported, never charged to either scheduler.
  `test_v3.py` §6 reproduces the switch; live `VERIFY OK` restored.
- **Hardening** `commit` rejects mismatched bucket/strategy or disagreeing lane
  results, so a signal-36 retry cannot commit a stale lane under a new cycle.

---

## 4. Gates (2026-11-28)

| gate | state |
|---|---|
| G0 disk ≥60 G free | **CLOSED** — 64 G free / 72% used |
| G1 mirror parity 0/0 | **CLOSED** — live `ls-remote` `0d458148` on both remotes |
| G2 round-robin default | **CLOSED** — both suites pass, mixed chain `VERIFY OK` |
| G3 liveness | **CLOSED** — watchdog restart + auto-restart verified |
| G4 real data | **OPEN** — 300 synthetic records only |
| G5 field proof | **OPEN** — heartbeat interval / SD wear unmeasured |

**Calibration rule:** the 0.830 staleness residue came from a 2 s demo
half-life, not from system health. Staleness is a health metric only while the
sweep is turning with `V3_HALF_LIFE` in hours.

---

## 5. OpenCode wrapper (VERIFIED)

`/v3` is a global slash command at `/root/.config/opencode/commands/v3.md`. It
wraps the CLI behind an allow-list (`status|verify|test|log|doc`); destructive
operations (`reset`, `seed`, `step`, process kill, SVC_TABLE edits) are refused
through the wrapper. Config changes reload automatically — no OpenCode restart.

---

## 6. Boundaries and open decisions

- **v2 HOLD** (since 2026-11-09) is treated as a *publishing* hold; V3 runs on
  synthetic data and touches no v2 state. Merging the scheduler into v2 needs a
  real `corrections.jsonl` entry first.
- **No heartbeat yet.** Watchdog restarts prove liveness of the *process*, not
  continuity of the *record*. `max_gap` is not a customer contract number until
  Sentinel T-10 (heartbeat chain + gap detector) exists.
- No cloud inference, no spend, no PII. Only a Merkle root and timestamp would
  ever leave the hub (POPIA/trust argument). Rule 13: generic names to customers.

---

## 7. Fresh-eyes integrity fixes (2026-11-28, VERIFIED)

A separate study found six defects that the original five-defect log and both
suites had missed: non-atomic `rev` commit unanchoring early cycles (HIGH),
stale lane results accepted, T3 trusting editable `touchlog`, empty DB failing
verify, lexicographic "latest root", and an inert `commit --strategy`. All six
are fixed in `/root/ai_memory_v3/memory_v3.py`: one `BEGIN IMMEDIATE` spans
cycle + touchlog + rev + digest, T4 checks that digest windows tile `0..n-1`,
T3 reads hashed `cycle.buckets`, and commit validates cycle/lane/strategy and
monotonicity. `test_v3.py` §7 adds 10 tamper/rejection cases and all `step`
calls retry under signal 36. Both suites pass; live `VERIFY OK` reports every
cycle anchored with only a short trailing window unanchored. Full evidence,
reproductions and the refuted controls: `wiki/V3-BUG-STUDY.md`.

This strengthens the *record* claim, not the *liveness* claim: T4 proves each
recorded cycle is in a digest, but nothing yet proves the sweep fired between
anchors. That remains T-10, and G4/G5 stay OPEN.

**Reproduce:** `cd /root/ai_memory_v3 && V3_DIR=/root/ai_memory_v3 /root/bin/python3 test_v3.py && V3_DIR=/root/ai_memory_v3 /root/bin/python3 memory_v3.py verify`.

---

## 8. T-10 closes the liveness gap (2026-11-28, VERIFIED)

The limit stated at the end of §7 is now addressed by **Sentinel T-10** at
`/root/sentinel_t10/heartbeat.py` (full contract and limits in
`/root/sentinel_t10/README.md`; source snapshot in
`tools/sentinel-t10/`). It is a separate chain, not a change to V3: a node
beat reads V3's latest cycle **read-only** and stores its `n`/hash/time in the
preimage; a hub beat witnesses the node. Every beat carries `kind`, `site`,
`node`, `seq`, `boot`, `mono` and `prev` in a canonical-JSON preimage, with
wall-clock `t` beside the hash as §C1 of the Sentinel spec requires. A missed
beat produces an enumerable, hash-bracketed interval, signed as a `gap` event
in the hub chain.

VERIFIED: 12/12 conformance tests (canonical form, links, mutual witness, gap
signing, reboot gap, tamper rejection, deleted row, watermark states, sweep
stall and its INCONCLUSIVE case, CLI, per-domain cadence) all in a temp `T10_DIR`; a live-data smoke witnessed V3 cycle 269;
the supervised emitter is in `loop_watchdog.sh` SVC_TABLE (`sentinel t10
emitter`) and `--status` reported 36/36 up with one emitter. Note the watchdog
daemon must be restarted after an SVC_TABLE edit (F-036) — it was, and
`--health` returned rc=0 with the writer pid alive.

This proves liveness **between** V3 anchors; it does not make the chain durable
(T-11, daily `h_root` → git → dual mirror → OTS, is still OPEN) or field-proven
(T-20 still BLOCKED). G4 real data and G5 field proof remain OPEN for V3 too.
