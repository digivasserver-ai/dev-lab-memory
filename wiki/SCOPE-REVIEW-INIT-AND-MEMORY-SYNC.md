# Scope review — `devlab_init.sh` and `memory_sync.sh`

**Written 2026-11-09.** A read-only review of the two scripts that keep the lab alive
and its memory consistent, against the scope criteria already encoded elsewhere in this
repo (`wiki/SCOPE-AND-EVIDENCE-GATES.md`, AGENTS.md, the DEFECT log). Every finding below
carries a status tag. **No script was modified as part of this review** except the one
DEFECT it produced (DEFECT-44, see §3).

Related: `wiki/SYSTEM-ARCHITECTURE.md`, `wiki/SIGNAL-36.md`, `PLAYBOOK.md` DEFECT-43.

---

## 1. `devlab_init.sh` — what it gets right

These are the choices another script should copy, not things to change:

| what | where | status |
|---|---|---|
| Retry loop lives in the **parent shell**, not in a `$( )` — a killed child does not take the retry with it | `run_step`, lines 14-34 | VERIFIED 2026-11-09 (read) |
| Service lifecycle is delegated to the watchdog via `devlab_ensure_stack.sh`, so init does not hand-start eight services and drift from `SVC_TABLE` | line 58 | VERIFIED 2026-11-09 (read) |
| Honest skips: MEGA step prints `skipped (MEGA_PASSWORD unset)` instead of silently succeeding | lines 61-63 | VERIFIED 2026-11-09 (read) |
| `trap '' 36` inline at the top, before any other command | line 4 | VERIFIED 2026-11-09 (read) |

## 2. `devlab_init.sh` — where it still trusts the wrong thing

### 2a. Pidfile liveness (`kill -0 $(cat pidfile)`)

Lines 38 and 48 test the mapper and relay loops with
`[ -f /tmp/*.pid ] && kill -0 $(cat ...)`. This is **not** the `[ -s pidfile ]` shape
AGENTS.md forbids, and it is better: a dead process fails `kill -0`. But it is still a
pidfile check, and **DEFECT-16** is exactly the case where the pidfile is deleted while
the process lives. `loop_watchdog.sh` pattern-checks (`pgrep -f`) for this reason; init
should use the same predicate.

Status: **DEFECT-class, not fixed.** Risk is duplication-of-loop, not data loss — two
mappers writing the same DB is survivable but wasteful.

### 2b. `setsid nohup` reads like protection it isn't

Lines 41 and 51 launch the loops with `setsid nohup ... &`. AGENTS.md §"Signal 36" says
plainly that **setsid/nohup do not help**; the only thing that does is `trap '' 36`
(line 4). The calls are harmless, but the launch line implies a guard that the reader
should not credit. A one-line comment would prevent a future reader re-learning this.

Status: **RECORDED 2026-11-09** (AGENTS.md is the source; the behaviour was not re-run).

### 2c. `sleep 40` after starting the mapper

Line 43 waits a fixed 40 s after launching `map_storage_loop.sh`. If the loop dies in
the first second, init waits 40 s to learn nothing. If it is slower than 40 s, init
proceeds before the first scan lands. A poll-until-pidfile-and-process-alive with a
deadline would cost less and say more.

Status: **DEFECT-class, not fixed.** Low risk; this is polish, not a correctness hole.

### 2d. The nutstore "check" is a config assertion wearing a status label

Line 67 greps `opencode.jsonc` for `"enabled": false`. It reports `nutstore: parked` if
the *config* disables it — which is true regardless of whether the MCP server is up. As
a status line it is misleading; as a config assertion it is fine. Rename or move it.

Status: **DEFECT-class, not fixed.**

### 2e. No scope gate on what init starts

Init calls `map_storage.sh`, `map_mega.py`, `master_map.sh` by literal path. None of
these are device actions, so `devscope` is not required — but it also means init would
start a script that *does* touch ADB without the gate being consulted. This is the known
generalisation gap noted in `wiki/SCOPE-AND-EVIDENCE-GATES.md` (scope covers devices,
not spawned processes).

Status: **GAP, not fixed** — this is a design question (a process/network scope file),
not a one-line correction.

---

## 3. `memory_sync.sh` — the one real false-green, now DEFECT-44

### 3a. The commit was swallowed by `|| true`

Line 103, before this review:

```sh
(cd "$MEMDIR" && git add -A ... && git commit -qm "..." ) || true
```

A failed `git add` (stale `index.lock`, signal-36 kill), a secret-scan abort, or an
evidence-gate block would be **swallowed by `|| true`**, then the two `push_mirror`
calls at lines 104-105 would run and could succeed — pushing the *previous* state while
the script printed `done`. This is the same false-green family that the `push_mirror`
comment (lines 20-27) documents and that `github_sync.sh`'s `commit_all` caller already
guards against with `if ! commit_all; then ... exit 1`. `memory_sync.sh` was the one
remaining caller using the unguarded form.

**This is DEFECT-44** in PLAYBOOK. Fixed in this review: see §3b.

### 3b. The fix (applied)

Replaced the `( ... ) || true` with an inline rc-aware commit that mirrors
`commit_all`'s contract — rc 0 = clean, rc 1 = real changes staged, rc>1 = killed /
failed, retry in the **parent** shell. See the diff of `memory_sync.sh` around line 103.

Status of fix: **VERIFIED 2026-11-09** — see PLAYBOOK DEFECT-44 for the reproduction.

### 3c. Not changed, but worth noting

| observation | where (pre-fix line) | why not touched |
|---|---|---|
| Mirrors are pushed twice — once before the commit, once after | 100-105 | The pre-commit push catches drift from the 30min mapper loop; the second carries the fresh commit. Redundant when the mapper already pushed, but not wrong |
| Audit entry is appended **after** the second push, so the commit that produces it does not contain it — the audit trail lags one sync | 111-112 | The lag is real but the alternative (write before push) is the shape the comment at 108-110 says was already fixed. Moving it inside the commit would need a redesign, not a patch |
| `master_map.sh` failing sets `rc=1` but the script still pushes, and the audit records `degraded` — this conflates "map broken" and "push failed" | 47-48, 111-112 | Arguably intentional (degraded is still worth mirroring). Split the audit vocabulary only if the distinction starts mattering |

---

## 4. What this review did NOT do

- Did not re-run `devlab_init.sh` end-to-end (it starts services and sleeps 40 s; out of
  scope for a doc review).
- Did not measure whether the DEFECT-43 hang is still present — that needs
  `timeout 600 bash -x /root/memory_sync.sh` under instrumentation, as DEFECT-43's
  interim rule already says.
- Did not open a process/network scope file. §2e names the gap; building it is a
  separate decision.
