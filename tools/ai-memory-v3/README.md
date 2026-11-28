# AI Memory V3 — revisit scheduler with an integrity trail

**Built** 2026-11-28 · **Status** working, tested, **supervised** (watchdog service 35) · **Data** still synthetic · **Size** ~90 KB · **Integrity** six fresh-eyes findings fixed and regression-tested 2026-11-28

A memory scheduler that cannot starve a record. Its default is **round-robin**
(`bucket = (4·n + lane) mod 32`), which measured best on the only metric that
matters here: worst revisit gap. A **rosette** Kronecker walk (`α = φ⁻¹`) is kept
as a selectable strategy — its irregular gaps are a security property for the
*physical camera patrol* (Sentinel T-13), not for hash-assigned memory buckets.
See `/root/.opencode/plan/V3-BLUEPRINT.md` D1/D2.

---

## 1. The idea in one paragraph

Append-only memory has a defect nobody names: **the oldest record is the least
likely to be recalled.** Recency-ranked retrieval starves it; a fixed-period
sweep starves it *systematically*, because a rational sweep locks to a rational
ingestion period and always arrives just after the same records were written.
V3 walks every bucket on a fixed schedule and hashes every cycle, so "no record
is starved" is a checkable claim instead of an intention.

**Why round-robin is the default.** Buckets are assigned by `sha256(id)`, so
there is no periodic arrival pattern to escape. Against a hash, the rosette's
irrational rotation is pure cost: 75% worse max gap (14 vs 8) for the same mean.
**Why keep the rosette.** A physical camera sweep has an opponent who can time a
constant, published gap. Round-robin's gap is exactly constant; the rosette's
gaps are `[5,6,8,9,13,14]` and must be measured, not known. Different adversary,
different scheduler.

---

## 2. The maths (the rosette strategy)

```
point index   m  = LANES*n + lane        (one global sequence, NOT quadrants)
phase         p  = { m * alpha }         (Kronecker, alpha irrational)
bucket        b  = floor(p * SLOTS)      (32 bins)
```

Round-robin instead uses `b = m mod 32` — consecutive positions of the same
four-lane index sequence, just without the rotation.

Over all cycles the rosette union is exactly `{m*alpha : m >= 0}` — the optimal
sequence, consumed four positions at a time.

**Why `alpha = 1/phi`.** Its continued fraction is `[0;1,1,1,1,…]` — all ones,
the slowest-converging rational approximation, i.e. the worst-approximable
irrational. That minimises star-discrepancy and therefore the worst revisit gap.

**Why not `pi - 3`.** Continued fraction `[0;7,15,1,292,…]`. The 292 is the
Milü fraction (`pi ≈ 355/113`): it makes the sequence near-resonant at
`N ≈ 113`, so it measures well at exactly one sample size and worse than every
alternative either side of it. Measured below — this is not a preference, it is
a rejection.

---

## 3. Measured

4096 cycles, 4 lanes, 32 buckets. `max`/`mean` are gap statistics in cycles.

| scheduler | max gap | mean | ratio | starved |
|---|---|---|---|---|
| **round-robin (`m mod 32`)** | **8** | 8.00 | **1.00×** | 0 |
| rosette φ⁻¹ | 14 | 8.00 | 1.75× | 0 |
| rosette π−3 | 25 | 7.98 | 3.13× | 0 |

For the rosette constants alone (`test_rosette.py`):

| alpha | continued fraction | max gap | ratio | D\* |
|---|---|---|---|---|
| **φ⁻¹** | `[0;1,1,1,…]` | 14 | **1.75×** | **0.00049** |
| π−3 | `[0;7,15,1,292,…]` | **25** | **3.13×** | 0.00825 |
| √2−1 | `[0;2,2,2,…]` | **11** | 1.38× | 0.00060 |

**Honest note:** √2−1 beats φ⁻¹ on this particular max-gap sample (11 vs 14).
Both are badly approximable, so both are in the optimal class. φ⁻¹ wins on
star-discrepancy (17× better than π−3) and on the worst case across *all* N;
√2−1 can win at a specific N. Either is defensible for patrol; π−3 is not.

Three-gap theorem confirmed at N = 16, 32, 64, 128, 256, 512, 1024 for all
three constants: never more than 3 distinct gap lengths.

---

## 4. Files

| file | role |
|---|---|
| `rosette.py` | pure maths — phase, buckets, coverage, discrepancy, continued fractions. No I/O. |
| `test_rosette.py` | the measurement that chose the constant. 20 checks, exit code meaningful. |
| `memory_v3.py` | CLI + SQLite store + hash chain + Merkle digests + strategy switch + migration |
| `test_v3.py` | strategy conformance: default, buckets, mixed chain, legacy migration (temp DBs) |
| `sweep.sh` | the parallel bash pipeline: 4 lanes, one join, one commit, parent retries |
| `lanes/` | atomic per-lane result files (`lane.0.json` … `lane.3.json`) |
| `v3.db` | live state (WAL): 60 legacy rosette cycles + round-robin cycles |

---

## 5. Usage

```bash
export V3_DIR=/root/ai_memory_v3
PY=/root/bin/python3

$PY test_v3.py                         # strategy conformance (temp DBs, safe)
$PY test_rosette.py                    # the maths
$PY memory_v3.py reset                 # wipe (destructive)
$PY memory_v3.py seed --count 300      # synthetic memories
./sweep.sh 40                          # 40 cycles, 4 lanes parallel
$PY memory_v3.py status
$PY memory_v3.py verify                # T1–T4 invariants
$PY memory_v3.py digest                # current Merkle root to anchor
```

Environment:

| variable | default | meaning |
|---|---|---|
| `V3_STRATEGY` | `roundrobin` | `roundrobin` or `rosette`; CLI `--strategy` wins |
| `V3_INTERVAL` | `60` | seconds between cycles in forever mode |
| `V3_HALF_LIFE` | `21600` (6 h) | staleness half-life in seconds |
| `V3_DIR` | `/root/ai_memory_v3` | database and lane-result directory |

`sweep.sh 0` runs forever — that is the production mode, supervised by
`loop_watchdog.sh` as **ai memory v3** (35 services total). Each lane result and
each commit is retried up to 3× in the parent: signal 36 (SIGRTMIN+2) kills
~10–15% of short-lived processes, and exposure is spawn *count*, not length.
Boot persistence is inherited from the watchdog (`boot_tasks.sh` →
`devlab_ensure_stack.sh` → watchdog → all services); no second boot hook exists.

**Staleness is calibrated in hours.** The 60-cycle prototype run used
`V3_HALF_LIFE=2` to make staleness visible in one minute, leaving a residue of
mean 0.830 / max 0.906. That measures the demo setting, not system health.
Staleness is only a health metric while the sweep is turning *and* with a
half-life in hours.

---

## 6. Invariants (`verify`)

| # | Check | Catches |
|---|---|---|
| T1 | every cycle hash recomputes and links to `prev` | any edit to history |
| T2 | cycles `0..n-1`; each phase re-derived from **that row's** strategy | rollback, drift, strategy tamper |
| T3 | all 32 buckets **visited**, max gap ≤ 2.5× mean **within each contiguous strategy run** | starvation; cross-run gaps reported as `[INFO]`, never charged to a scheduler |
| T4 | every Merkle digest recomputes from its 8 cycles | digest tamper |

**Verified by tamper test:** rewriting one cycle hash in a copy of the database
fails T1 *and* T4. The original still verifies. The live mixed chain (60 legacy
rosette rows + round-robin rows) verifies with `VERIFY OK`; the old rows accept
their pre-migration hash shape, and T2 independently re-derives their phase from
the `strategy` column, so editing that column alone cannot forge a pass.

---

## 7. Defects found while building this

**DEFECT-A — the quadrant offset collapsed the drift.**
The first construction gave each lane a fixed offset `k/4`. Because `LANES`
divides `SLOTS` exactly, the four lanes formed a rigid comb 8 buckets apart, so
the *effective* drift was `{4·alpha}` on an 8-ring, not `alpha` on a 32-ring.
Measured consequence: ratio 2.13 and **worse than π−3**. Fixed by interleaving
(`m = LANES*n + lane`) so the lanes are consecutive positions of one sequence
rather than quadrants of the circle. The quadrant intuition was wrong; the
interleaving is right.

**DEFECT-B — the rev counter never persisted.**
`set_meta(rev)` was called in the non-digest branch but `commit()` was not, so
the increment rolled back on close. Every cycle reported `rev=1` and **no
digest was ever produced** across 40 cycles. Caught by T4. Fixed by committing
in both branches.

**DEFECT-C — migration broke the legacy chain.**
Adding `strategy` to the hash payload made all 60 existing rosette cycles fail
T1. Fixed by accepting either hash shape per row (old without `strategy`, new
with it) while T2 re-derives the phase from the stored strategy, so a hash-only
or strategy-only edit still fails.

**DEFECT-D — the starvation metric counted revisits, not visits.**
`stats()` marked any bucket with no *gap* as starved, so a bucket visited exactly
once was called starved; an 8-cycle round-robin run failed T3 while `touchlog`
showed 32/32. Fixed by counting distinct visited buckets. Related: `seq` was a
generator consumed by `coverage()` before the visit count — now materialised
once with `list(seq)`.

**DEFECT-E — a strategy switch broke T3 on the live mixed chain.**
After 60 rosette cycles followed by round-robin, `verify` reported
`VERIFY FAILED: ['max gap within 2.5x mean']` at ratio 2.52 — just over the
2.5 bound. The cause was one transition gap: bucket 13 was last visited at
cycle 47 under rosette and first visited at cycle 67 under round-robin (20
cycles). Each scheduler alone was well within bound (rosette 1.78, round-robin
1.00); the 2.5× bound is calibrated for **one** scheduler and does not cover a
one-off handover between two. Fixed by `R.stats_by_run()` (T3 checks each
contiguous strategy run) and `R.cross_run_gaps()` (transition gaps are printed
as `[INFO] 32 cross-strategy gap(s); max 20 cycles on bucket 13 (47->67)`).
Cross-run gaps are reported, never charged to either scheduler, and never
silently discarded. `test_v3.py` §6 reproduces the 60→16 switch and requires
`VERIFY OK` plus the explicit INFO line.

**Hardening — stale lane guard.** `commit` now refuses lane files whose bucket
does not match `sweep_bucket(n, lane, strategy)`, or whose strategies disagree.
A retry after a signal-36 kill can no longer commit a previous cycle's result
under the new cycle's hash.

All five were found by running the thing, not by reading it.

### Fresh-eyes study — six more defects (2026-11-28, all fixed)

A second pass with temp DBs found six defects the first five fixes and both
suites had missed. Full evidence, reproductions and refuted controls:
`/root/dev-lab-memory/wiki/V3-BUG-STUDY.md`.

| # | Defect | Fix now in `memory_v3.py` |
|---|---|---|
| A **HIGH** | cycle committed first, `rev` in a *second* commit: a signal-36 kill left early cycles outside every digest while T4 still said OK | cycle + touchlog + `rev` + digest in **one** `BEGIN IMMEDIATE`; T4 now requires windows to tile `0..n-1` (only the still-filling tail may be bare) |
| B | lane file's `cycle` never checked — cycle-0 results committed as cycle 8 | require matching `cycle`, `lane`, bucket and `n == MAX(cycle.n)+1` before any write |
| C | T3 read unauthenticated `touchlog`; fabricated rows gave `VERIFY OK` | T3 uses the hashed `cycle.buckets`; touchlog must agree but can never decide coverage |
| D | `init; verify` on an empty DB failed `0/32` | starvation checks deferred when there are no cycles |
| E | `status` "latest root" used lexicographic `MAX(root)` | newest digest by `ORDER BY id DESC` |
| F | `commit --strategy` was inert | requested strategy validated against lane files and forwarded by `step` |
| G | no negative tests; one bare `step` call could flap under signal 36 | `test_v3.py` §7 adds 10 tamper/rejection cases; every `step` uses `step_retry()` |

Acceptance: `test_v3.py` **ALL CHECKS PASSED** (7 sections), `test_rosette.py`
**ALL CHECKS PASSED**, all three `tools/v3-bug-study/*.sh` reproductions now
reject the forgeries, and the live chain reports `VERIFY OK` with
`digest ranges tile every cycle with no gaps  anchored 0..119, N unanchored
trailing cycle(s)` (N < 8). Every recorded cycle is now proved anchored — but
that is not the same as proof the sweep ran between anchors (see §8).

---

## 8. Honest limits

1. **This does not make memory smarter.** It makes it *not starved*. Retrieval
   quality is a separate problem and no scheduler touches it.
2. **The bound assumes the sweep runs.** T4 now proves every recorded cycle is
   inside a digest, and watchdog supervision proves restarts — neither proves
   the sweep actually fired on schedule. The real heartbeat chain + gap records
   are Sentinel T-10, still unimplemented. `max_gap` is not a contract number
   yet; do not sell it as one.
3. **`SLOTS=32` is a choice, not a law.** More buckets = finer granularity and
   longer per-bucket gaps. Re-measure with `test_rosette.py` before changing it.
4. **Supervised but not field-proven.** Watchdog restarts are verified; there is
   no one-week field run measuring heartbeat interval or SD wear (G5).
5. **Synthetic memories only.** Nothing here touches the real v2 memory layer,
   which remains on HOLD since 2026-11-09 (G4).

---

## 9. Relation to v2

v2 (`/root/ai_memory_layer_v2.py`) is a 5-minute cycle with guardrails and a
HOLD on publication. V3 is **only the scheduler** — the part v2 does not have.
It does not replace v2's guardrails, scope rules, decency filter or audit
trail. Merging V3's scheduler into v2 is a separate decision, and the HOLD
question (does it cover *running* or only *publishing*?) is still open.

---

## 10. The one line

> **Round-robin because the adversary is a hash, not a person; rosette because a
> camera sweep has one; and a heartbeat because neither pattern means anything
> if nobody proves it turned.**
