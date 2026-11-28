# V3 Bug Hunt — study 2026-11-28

**Evidence** VERIFIED (all six findings reproduced in temp DBs) / REFUTED (two controls) / **fixes NOT applied**
**Scope** `/root/ai_memory_v3/` (memory_v3.py, rosette.py, sweep.sh, test_v3.py, test_rosette.py) plus the OpenCode `/v3` wrapper and config wiring.
**Repro scripts** `tools/v3-bug-study/` (`findings-A-D.sh` f69d88ce…, `finding-E-root.sh` 485a8a1a…, `findings-F-G.sh` cf9429fa…). Every script starts with `trap '' 36`, uses `mktemp -d` + `V3_DIR`, and never touches the live DB.

Two independent passes were made: a fresh-eyes review and a parent replication of each candidate. Existing suites (`test_v3.py`, `test_rosette.py`) pass throughout — none of these defects is caught by them. No live code, DB, watchdog entry or supervised process was changed by this study.

---

## 1. Findings

| # | Severity | Finding | Status |
|---|---|---|---|
| A | **HIGH** | `rev` is committed in a **second** transaction; a kill between commits silently shifts the Merkle windows and leaves early cycles unanchored | VERIFIED |
| B | **MEDIUM** | `commit` never checks the lane result's `cycle` field or enforces `n == MAX(cycle.n)+1`; stale lane files are accepted as fresh | VERIFIED |
| C | **MEDIUM** | T3 reads unauthenticated `touchlog`, not the hashed `cycle.buckets`; fabricated coverage passes `VERIFY OK` | VERIFIED |
| D | LOW | `verify` falsely fails a clean, freshly initialised DB (0/32 "starved") | VERIFIED |
| E | LOW | `status` "latest root" is lexicographic `MAX(root)`, not the newest digest | VERIFIED |
| F | LOW | `commit --strategy` is parsed but ignored | VERIFIED |
| G | LOW | Test blind spots: no tamper/negative verify test, no stale-rev/signal-36 test, one bare `cli(...,"step")` call that can flap under signal 36 | VERIFIED (code inspection) |

### A — HIGH: non-atomic rev/digest commit (`memory_v3.py:326-381`)

`cmd_commit` inserts the cycle row and touchlog rows, calls `c.commit()`, **then** reads/updates `rev` and commits again. Signal 36 kills short-lived processes at a measured 10–15%, so a kill in that gap is reachable.

Observed (`findings-A-D.sh` §D): 7 clean steps → simulate `rev` 7→6 (the killed-between-commits state) → 2 more steps → `digests: [(rev=8, first_n=1, last_n=8)]` while cycles `[0..8]` exist. **Cycle 0 is in no digest**, yet `VERIFY OK` — T4 validates digests that exist; nothing checks that every cycle is covered by one. `next` derives from `MAX(cycle.n)+1`, so the supervised retry moves on to n+1 rather than hitting a UNIQUE error; the damage is the shifted anchor, not a crash.

**Fix:** fold the rev update (and digest insert) into the same `BEGIN IMMEDIATE` transaction as the cycle insert. Add a T4 sub-check that digest ranges tile `0..n-1` with no gaps.

### B — MEDIUM: stale lane files accepted (`memory_v3.py:288-330`)

`cmd_touch` writes `"cycle": n` into each result file, but `cmd_commit` validates only `strategy`, `lane`, and `bucket`. Under round-robin the bucket repeats every 8 cycles, so cycle-0 lane files pass as cycle 8.

Observed (`findings-A-D.sh` §A): committed cycle-0 files as cycle 8 → `touchlog rows for n=8: [(8,0,0,3),(8,1,1,5),(8,2,2,1),(8,3,3,6)]` with cycle-0 staleness, `cycle count: 9`, `VERIFY OK`.

Reachability caveat: the normal four-lane sweep overwrites all lane files before commit, so this is primarily a CLI/validation gap (a manual or half-finished sweep), not a routine supervised failure.

**Fix:** require `r.get("cycle") == n` and `n == MAX(cycle.n)+1` before any writes.

### C — MEDIUM: T3 trusts unauthenticated `touchlog` (`memory_v3.py:473-490`)

T3 builds coverage from `touchlog`, while the authenticated bucket set lives in the hashed `cycle.buckets` payload. Manipulating touchlog alone changes the verdict.

Observed (`findings-F-G.sh` §F): after deleting all touchlog rows and inserting fabricated full 32-bucket coverage (including lane 99 rows no sweep ever produced), `VERIFY OK` — while `cycle.buckets` for n=0 still held only `[0,1,2,3]`. This is the same false-green family as the lab's other "file parses but guarantee is broken" defects.

**Fix:** derive T3 from `cycle.buckets` (hashed), or include touchlog rows in the chain/digest.

### D — LOW: empty DB fails verify (`memory_v3.py:481-482`)

`init; verify` → `[FAIL] every bucket touched at least once 0/32`, rc=1. `R.stats([], 32)` reports 32 starved buckets. A freshly initialised database is not broken; the check has no "nothing to check yet" case.

**Fix:** skip starvation checks when `len(rows) == 0` (T1/T2/T4 still run).

### E — LOW: wrong "latest root" (`memory_v3.py:414,432`)

`SELECT COUNT(*), MAX(root) FROM digest` picks a lexicographic maximum, not the newest by insertion order. Reproduced directly (`finding-E-root.sh`): status showed `ffffffff…` while the actual newest row (id=2) was `00000000…`.

**Fix:** `SELECT root FROM digest ORDER BY id DESC LIMIT 1`. Cosmetic today (misleading operator output), but it is exactly the wrong number to quote in an evidence claim.

### F — LOW: ignored `--strategy` on commit (`memory_v3.py:571,316`)

The CLI declares `commit --strategy`, but `cmd_commit` derives strategy solely from lane files and never calls `strategy_of(args)`.

Observed (`findings-A-D.sh` §C): lane files say `roundrobin`, call `commit --cycle 0 --strategy rosette` with `V3_STRATEGY=rosette` → stored `cycle.strategy='roundrobin'`, phase 0.0. The flag is silently inert.

**Fix:** pass `strategy_of(args)` in and reject disagreeing lane files.

### G — LOW: test blind spots

No negative/tamper verify test, no stale-rev or signal-36 test, and `test_v3.py:76-83` uses bare `cli(env,"step")` instead of the `step_retry()` helper defined at `:36-42` — so the suite itself can flap under the same signal that motivates the retries.

**Fix:** add §7 tamper + stale-rev cases; route every `step` through `step_retry()`.

---

## 2. Checked and refuted (do not re-litigate)

- **T1 dual-format fallback is not a one-column forgery.** Changing only `cycle.strategy` cannot pass: T2 re-derives the phase from that column and detects the mismatch. (Fresh-eyes review agrees.)
- **Concurrent commits for the same n are safe.** `cycle.n` PRIMARY KEY makes the loser roll back; no partial mem/touchlog writes were observed. Note this is distinct from finding A: concurrency is safe, sequential kill-between-commits is not.
- **Lane collisions and the 4096-cycle starvation measurements stand.** No geometry defect found; `test_rosette.py` passes.

---

## 3. Integration-layer bugs found and fixed during this study

- `/root/.config/opencode/opencode.jsonc` reference description still said "four defects" after DEFECT-E → corrected to five (A–E). Config revalidated: **5 instructions / 65 references / 0 missing**.
- `/root/.config/opencode/commands/v3.md` description listed plural `tests/docs` while its own allow-list accepts only singular `test/doc` → aligned.

Both are live config, not in the memory repo; no git commit needed for them.

---

## 4. Recommended fix order and definition of done

1. **A** (atomic rev/digest + digest tiling check) — it is the only one that silently weakens the continuity claim.
2. **B** and **C** (validate result cycle; authenticate coverage source) — both are false-green paths.
3. **D**, **E**, **F** (empty DB, latest root, ignored flag) — small, independent.
4. **G** (negative tests, retry-all-steps) — land with the fixes above so each has a regression test.

Done means: all four repro scripts fail against the patched code (or produce the corrected values), `test_v3.py` + `test_rosette.py` ALL CHECKS PASSED, live `VERIFY OK` with cycles still advancing, watchdog `35/35 up`, and both mirrors at one commit. **Until then, treat the live chain as VERIFIED for T1/T2/T4 but NOT proven to have every cycle anchored by a digest.**

**Reproduce:** `bash /root/dev-lab-memory/tools/v3-bug-study/findings-A-D.sh` (and the other two scripts). All writes are confined to `mktemp` dirs.
