# MIRROR-PARITY — GitHub and GitLab must end at the same commit

**Owner doc.** Written 2026-11-17 after VERIFIED drift between the two memory mirrors.
Related: PLAYBOOK **DEFECT-48**, MEMORY-CORE **F-016b**.

## The invariant

The memory repo `/root/dev-lab-memory` has two independent mirrors:

| remote | role | credential |
|---|---|---|
| `origin` | GitHub `digivasserver-ai/dev-lab-memory` (private) | `GITHUB_USER` + `GITHUB_TOKEN` |
| `gitlab` | GitLab `digivas.server/dev-lab-memory` (private) | `GITLAB_TOKEN` (user `oauth2`) |

They are **mirrors**. A mirror that holds a different commit is not a mirror — it is a
fork that happens to be reachable. The invariant is therefore:

> after any sync, `origin/master` and `gitlab/master` must point at the **same SHA**,
> and that SHA must be the local `master`.

## What went wrong (VERIFIED 2026-11-17)

Each sync script ends its push mode like this:

```
… push branch to ITS OWN remote …          # github_sync.sh -> origin
append audit line to audit.jsonl
commit_all "audit github_sync"              # NEW commit, local only
push again to ITS OWN remote                # origin gets it, gitlab does not
```

`gitlab_sync.sh` does the same for `gitlab`. Two scripts, each owning one remote, each
creating a commit as its last act. The script that ran **last** therefore left the other
mirror one commit behind — every single time. The older drift (a commit made by the
AI memory layer between the two pushes) made it worse: that commit reached GitLab but
never GitHub, so the gap was 2.

**Measured**: after a full `memory_sync.sh` run that reported `rc=0`, "gh: pushed",
"gl: up to date" and "== memory_sync done (rc=0) ==",

```
git -C /root/dev-lab-memory rev-list --count origin/master..master   ->  2
git -C /root/dev-lab-memory rev-list --count gitlab/master..master   ->  0
```

Nothing in the output mentioned it. Each script only ever verified **its own** remote —
the false-green family this lab keeps hitting: the work was done, the report was clean,
and the guarantee ("both mirrors carry the memory") was quietly broken.

## The fix

### 1. `--push-only` mode (new in both sync scripts)

`/root/github_sync.sh --push-only` and `/root/gitlab_sync.sh --push-only`:

* push the **already-committed** `master` to that script's own remote;
* **no commit**, **no audit line** — writing one would recreate the drift it repairs;
* the secret scan and the evidence gate still run, so nothing reaches a mirror unscanned;
* both gates are scoped to **HEAD**, not the working tree (see "The gate scope" below);
* after the push it compares `git ls-remote <remote> refs/heads/master` with the local
  HEAD and prints `push-only: <remote> at <sha> (parity OK)`, or
  `PARITY NOT REACHED` and exits 1.

### The gate scope (`--committed`)

The first version of `--push-only` ran the gates against the **working tree** and was
wrong: the mapper writes its session files atomically (`mkstemp` → write → rename), so a
transient `sessions/terminal_*.md.tmp.<pid>` exists in the tree for a moment — and the
working-tree scan blocked the push of content that had already been committed and
scanned. VERIFIED 2026-11-17: `gitlab_sync.sh --push-only` aborted with
`push-only blocked (evidence)` while **both mirrors were already at the same commit**.

The rule: *a push carries the committed tree, so that is what must be checked.*

* `/root/check_evidence.sh <repo> --committed` now materialises `HEAD` with `git archive`
  (one spawn — exposure is process COUNT) into a temp dir and scans that. A leftover that
  **is committed** is still caught.
* `secret_scan` in both sync scripts takes an optional ref; `--push-only` passes `HEAD`
  (`git grep <PAT> HEAD -- .`), the commit path keeps scanning the working tree.

The commit path is unchanged: it still gates the working tree, because that is what is
about to be committed.

### 2. Reconcile phase (added to every path that syncs)

| caller | what was added |
|---|---|
| `/root/memory_sync.sh` | `-- reconcile --` block after the two pushes: `github_sync.sh --push-only` then `gitlab_sync.sh --push-only`, retried up to 3× **in the parent shell**; failure sets `rc=1`, so the run is reported degraded instead of ok |
| `/root/map_storage_loop.sh` | the same two `--push-only` calls after the two `--push` calls, so the 30-min loop can never leave the mirrors apart |
| `/root/savepoint.sh` | the same two calls after the tag pushes — a savepoint is exactly where parity matters most |
| `/root/ai_memory_layer_v2.py` | after its hourly auto-commit, `_push_mirrors()` calls both `--push-only` modes (best effort, failures logged to `audit.jsonl`, never fatal to the cycle). Its commit used to stay local until the next mapper cycle pushed it |

The audit line written by `memory_sync.sh` now carries the evidence:

```json
{"ts":"…","agent":"opencode","action":"memory_sync","result":"ok","head":"f3f5fbf","parity":"both-mirrors-identical"}
```

`result` is `degraded` and `parity` is `mirror-drift` whenever the reconcile could not
bring the two mirrors to the same commit.

## Verifying parity yourself

```bash
cd /root/dev-lab-memory
git rev-list --count origin/master..master    # must print 0
git rev-list --count gitlab/master..master    # must print 0
git rev-parse origin/master gitlab/master HEAD   # all three SHAs identical
```

A non-zero count means one mirror is behind. Repair it without committing anything:

```bash
/root/github_sync.sh --push-only    # pushes local HEAD to GitHub
/root/gitlab_sync.sh --push-only    # pushes local HEAD to GitLab
```

Note: an **empty** result here is INCONCLUSIVE, not "zero". The commands above print a
count; if a command is killed by signal 36 it prints nothing and exits non-zero — check
the exit code before believing a `0`.

## Traps

* **A running supervisor keeps the OLD code.** Editing `map_storage_loop.sh` does nothing
  to the loop that is already running: bash parses the whole `while` body when the file is
  read, so the running process executes the code it parsed at start. VERIFIED 2026-11-17 —
  after the reconcile was added to the loop, the drift came back within one cycle
  (origin 1 behind gitlab) because pid 12804 was still running the old body. Fix: kill the
  old process and let the watchdog relaunch it (`loop_watchdog.sh` matched the pattern,
  removed the stale pidfile and started the new one 3 s later: *"storage mapper loop DOWN
  (no process matching …) - restarting … restarted OK (pid 7910)"*). **Check the running
  pid's start time after editing a supervised script.**
* **`pgrep -f` matches your own command line.** While restarting the loop, `pgrep -f
  '/root/map_storage_loop.sh'` matched the shell running that very command (its arguments
  contained the pattern) and reported a "restarted pid" that was not the loop. Use
  `ps -eo pid,args | grep 'map_storage_[l]oop.sh'` — the bracket breaks the self-match.
* **A `commit blocked (evidence)` with a `temp-leftover` finding is usually transient.**
  It is the mapper's mkstemp file seen mid-write; the retry (5 s later) clears it. A
  leftover **older than 2 minutes** is the real thing — `sweep_tmp_leftovers` removes it.
* **Do not "fix" parity with a raw `git push`.** The repo's rule (MEMORY-CORE F-016) is
  that pushes go through the sync scripts, because the scripts carry the secret scan and
  the evidence gate. `--push-only` is the sanctioned way to push without committing.
* **Do not let the reconcile write an audit line.** An audit line is a *commit*, and a
  commit on the other mirror is exactly how the drift starts again.
* **`git push` does not always update the remote-tracking ref in a way the map trusts.**
  The authoritative check is `git ls-remote <remote> refs/heads/master` (what
  `--push-only` prints), not the local tracking ref. `MASTER_MAP.md`'s "unpushed commit(s)
  vs gitlab/master" measures the **GitLab** ref only — it says nothing about GitHub.
* The mapper loop and the AI memory layer both write to the repo. If you see a
  non-zero count right after a sync, check whether a commit landed in between — the
  hourly AI-memory commit used to do exactly that.

## Files touched (2026-11-17)

* `/root/github_sync.sh`, `/root/gitlab_sync.sh` — new `--push-only` mode; `secret_scan`
  takes an optional ref
* `/root/check_evidence.sh` — new `--committed` mode (scan the HEAD tree)
* `/root/memory_sync.sh` — reconcile phase + parity fields in the audit line
* `/root/map_storage_loop.sh`, `/root/savepoint.sh` — reconcile calls
* `/root/ai_memory_layer_v2.py` — `_push_mirrors()` after the hourly commit
* Backups: `*.bak-20261117-mirrorparity` beside each script

## 2026-11-30 — the case push-only CANNOT fix: true non-fast-forward divergence (DEFECT-58)

**Symptom:** `memory_sync.sh` → rc=1, "gl: PARITY NOT REACHED (attempt 1..3/3)".
GitHub pushed fine; every GitLab push was `! [rejected] master -> master
(non-fast-forward)`.

**Cause (VERIFIED, not inferred):** the two mirrors did not merely drift on
*content*, they held **different commits**. `git ls-remote gitlab refs/heads/master`
→ `0fc131fb sync 20261129_233322`, which was **not an ancestor of local master**
(merge-base `6e0769ee`; gitlab +1, local +10). A second writer had pushed an
auto-sync commit straight to GitLab — the exact failure the F-016b rule warns about,
one level worse: `--push-only` cannot reconcile *divergent histories*, only unpushed
ones, so the reconcile phase retried a push that could never fast-forward.

**Why the fix is a merge, not a force:** `--force` would have destroyed GitLab's
commit and re-created the asymmetry the moment the next writer ran.

**Fix actually used (VERIFIED, both mirrors now identical at `a236d849`, 0/0/0/0):**
1. `git fetch` both remotes — **the tracking refs were stale**; the authoritative
   read is `ls-remote`/fetch, not `rev-list master..gitlab/master`.
2. Commit the mapper's dirty generated files first (`git merge` refuses otherwise).
3. `git -c merge.autostash=false merge --no-edit gitlab/master`, resolving
   `STORAGE_MAP.md` + `sessions/LATEST.md` with **ours** (the newer local scan; both
   are generated, and the next scan rewrites them anyway).
4. Push both; `git branch -r --contains 0fc131fb` → both mirrors now carry it.

**New trap recorded — signal 36 kills `git merge`'s autostash child.** With the tree
dirty, `git merge` runs `git stash create` (GIT_TRACE showed
`run_command: git stash create`), and that short-lived child is a prime signal-36
target: three runs died with `fatal: stash failed`, while five *manual* `git stash
create` runs in a row all succeeded (rc=0). A `fatal: stash failed` here means
"retry or use `-c merge.autostash=false`", **not** "the merge is broken". Combined
with the MERGE note above: the mapper loop can also commit *your* resolved merge
mid-flight (that is how the merge commit got named `sync 20261130_002459`), so check
`test -f .git/MERGE_HEAD` before assuming a merge is unfinished.

**Durable rule added:** a parity check that reports 0/0 from *stale tracking refs* has
proved nothing. Fetch (or `ls-remote`) both, then compare SHAs.

## 2026-11-30 (later) — a THIRD way parity lies: two "parity OK" lines with different SHAs

Observed in a clean `memory_sync.sh` (rc=0):
```
gh: push-only: origin at 9820809 (parity OK)
gl: push-only: gitlab at 5a8f013 (parity OK)
```
Two green lines, two different commits. Live `ls-remote` afterwards: both mirrors
**and** local HEAD at `5a8f013`, 0/0/0/0 — so nothing was wrong.

**Mechanism (from `git log`):** the mapper commits every 30 min. At 07:06:31 it made
`fa8961c2`; GitHub's push-only ran and pushed then-HEAD (`98208098`); at 07:08:00 a
scan commit `5a8f013` landed; GitLab's push-only ran *after* that and pushed the newer
HEAD. The last writer wins on each remote, so between the two phases the mirrors are
unequal by design, and the next cycle folds it together.

**Rule (the third variant):** each `parity OK` proves only
*"this remote equals local HEAD at this instant"* — it is **not** a cross-mirror
comparison. Two green lines can carry two different SHAs. The only check that settles
it is the DEFECT-58 one: `git ls-remote <remote> refs/heads/master` for **both** remotes
plus `git rev-parse HEAD`, compared as SHAs. Do not read "rc=0" or "parity OK" as
"the mirrors are identical" without those three numbers.

---

## A bare `git fetch` cannot verify GitLab — it fails and leaves a stale ref (2026-12-02)

Found while checking parity after writing a new wiki doc. The DEFECT-58 rule says
"fetch first, never trust tracking refs". That is necessary but **not sufficient**,
because from a plain interactive shell the GitLab fetch does not work at all:

```
$ git fetch gitlab
fatal: could not read Username for 'https://gitlab.com': No such device or address
```

Credentials are supplied by `GIT_ASKPASS` **inside** `github_sync.sh` /
`gitlab_sync.sh`, not by the shell environment. So a bare fetch fails, prints a
one-line error, and **leaves `gitlab/master` exactly as stale as it was** — while
the next command, `git rev-list --count HEAD..gitlab/master`, happily prints `0`
and looks like perfect parity.

Observed that day: `gitlab/master` read `behind=0` against a HEAD the server had
never seen. The same run's `ls-remote gitlab` also failed (`fatal:`), so the
number that looked like proof was proof of nothing.

**Rule (the fourth variant):** to read GitLab's real HEAD, go through a path that
carries the credential —
- `glab api projects/digivas.server%2Fdev-lab-memory/repository/branches/master`, or
- `gitlab_sync.sh --push-only` and read its own reported SHA.

A `git rev-list` against `gitlab/master` is only meaningful if the fetch that
preceded it **succeeded** — check the fetch's exit status, not just the ref.
An empty or failed fetch is INCONCLUSIVE, never `0 behind`.

**Verified end state that day** (all three live, not tracking refs):
local HEAD `a21283d5`, GitHub `a21283d5` (via `gh api`), GitLab `a21283d5`
(via `glab api`), 0 ahead / 0 behind on both.

## 2026-12-19 addendum — reading sync output in a self-committing repo (one incident, three readings, one synthesis)

Three parity checks in one session produced three different-looking readings of the same
underlying behavior. Synthesis, after an explicit retraction of one imprecise phrase:

1. A sync run printing "parity OK" for both remotes at DIFFERENT sha pairs reports the
   remotes mid-churn (each phase commits its own audit line and pushes; the first and last
   phase can quote different shas). Such a line is NOT a parity proof — verify the final
   state from the remotes (ls-remote + API), never from the script's own claim.
   (Standing DEFECT-58/40s lesson.)
2. A later independent check finding one remote BEHIND local by a commit or two is an
   ACCURATE snapshot of a real, transient state — the loop had committed locally and not
   yet pushed. It is NOT a stale-ref artifact. ("Not a false alarm" — correct as far as it
   went; the lag was real at observation time.)
3. Calling such a reading a "mid-cycle timestamped sample" (phrasing used once on
   2026-12-19, RETRACTED here) conflates two things: the READING was accurate; the STATE
   was transient. The "sample" language belongs to the DEFECT-58 class (stale refs prove
   nothing), which is not what happened. An owner-side review caught the tension between
   (2) and (3) — recorded so the two never stand un-reconciled.

The safety conclusion that survives all three: origin was always an ANCESTOR of local
(never divergent — no commit on a remote that local lacked); the transient lag resolved by
the loop's own push, no manual intervention; final authoritative reads (ls-remote + glab
API) had both remotes at the same commit. Operational rule: in a self-committing repo,
parity = "both remotes at the same commit, each an ancestor of local"; a remote behind
local is cadence, divergence is a remote HOLDING commits local lacks (check with
`git merge-base --is-ancestor`; reconcile only with --push-only / a real merge, never
--force).

**Term-collision note (added post-close-out, same day).** "Timestamped sample" has an
ESTABLISHED prior sense in this lab: an accurate reading of a MOVING device value that must
never be quoted as fact (CPU caps, build strings — see DEVICE-OTA-MID-SESSION-20261205,
METRICS-COLLECTOR-AND-CAP-OSCILLATION-20261205, DEVLAB-DEFINITION,
DEVICE-ARCHITECTURE-AARCH64-20261202 and the INBOX entries citing them). Borrowing that
term for the git-state situation above dragged its DEFECT-58 connotation ("stale readings
prove nothing") along with it — which is what made an ACCURATE reading of a transient state
sound like a wrong reading. Writing rule, so the fix stays fixed: when writing about git or
mirror state, say **"transient reading"** (the reading was accurate; the state was moving);
reserve "timestamped sample" for its established sense (moving device values). Verification
used at close-out, re-runnable by anyone touching this vocabulary:
`grep -rn "mid-cycle\|timestamped sample\|not a false alarm" /root/dev-lab-memory --include="*.md"`
— every hit is either this addendum's own quotation (retraction site, not a live claim) or
the established device-value sense; the PureShell repo had zero hits.
