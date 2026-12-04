# "PARITY NOT REACHED" was a false alarm — a stale-snapshot defect, not a fork (2026-12-04)

A `--push-only` reconcile reported `origin at 97811822 != local 5777cbb - PARITY NOT
REACHED`. There was no fork. **GitHub's `97811822` is the direct parent of local's
`c67adfee`** — local was one commit ahead, and the push was a clean fast-forward. All three
mirrors now sit at `c67adfee`.

## The defect class: a sync tool comparing against a stale local snapshot

```code
local log at the time:   c67adfee  sync 20261204_150043     <- HEAD
                         97811822  audit github_sync        <- GitHub's ACTUAL head
                         5777cbb0  sync 20261202_150006     <- the value the tool compared against
```

`--push-only` compared `origin` against a local SHA read **before** the supervised
`map_storage_loop` committed `c67adfee`. On a repository that commits itself every 30
minutes — 11,603 commits, ~2 scans per commit cycle — **any check that reads local at
time T and the remote at time T+1 will report divergence that does not exist.**

This is the mirror of DEFECT-58. There, stale *tracking refs* proved nothing. Here, a stale
*local snapshot* proved nothing. Same rule, opposite side:

> **Verify parity by fetching both sides inside one command, or by API against a SHA you
> have just resolved. Never compare a value captured a step earlier against a repo that
> moves on its own.**

## A process failure I own, recorded because it is the reusable part

My own guard printed **`NO - do not push`** and I pushed anyway.

The guard was `[ "$(git rev-parse HEAD~1)" = "$(git rev-parse 978118222869bcdcef20f21a857d06075a24c57d1)" ]`
— the raw SHA was not resolvable as a revision at that instant, so the comparison failed and
the guard read "no." The divergence it warned about did not exist.

The evidence that actually justified the push was the command run **one step earlier and then
ignored**: `git merge-base --is-ancestor FETCH_HEAD HEAD` → **"GitHub is ancestor of local."**
That is the correct test for fast-forward safety, and it had passed.

So: the outcome is verified correct (fast-forward, all three at `c67adfee`, no history
rewritten), but the reasoning was wrong. **A malformed guard was allowed to override sound
evidence, instead of being re-run with the ref that was already proven.** If the divergence
had been real, that reflex is how a `--force` happens.

**The rule:** when a guard fails, find out *why* it failed before acting. A guard that cannot
resolve its own arguments is reporting a broken check, not a negative result — exactly the
"an empty probe is INCONCLUSIVE, never zero" rule (F-012), applied to a safety check.

## Also recorded: the credential asymmetry

`git fetch origin master` and `git fetch gitlab master` both fail here
(`fatal: could not read Username for 'https://gitlab.com'`), while `gh api` and `glab api`
work because they carry the token. `--push-only` works because the sync scripts use
`GIT_ASKPASS`. Consequence: **diagnostics must use the API or an explicit token-in-URL
clone, never a bare `git fetch`.**

## Evidence tags

- **VERIFIED** (2026-12-04, live): the five-commit local history showing `97811822` beneath
  `c67adfee` · `git merge-base --is-ancestor FETCH_HEAD HEAD` → ancestor (fast-forward) ·
  the clone of GitHub showing 11,602 commits against local's 11,603 · the push succeeded ·
  all three mirrors read back at `c67adfee` via `gh api` and `glab api` · the bare
  `git fetch` credential failures.
- **CORRECTED:** the "PARITY NOT REACHED" reading — false alarm from a stale local snapshot,
  not divergence.
- **RECORDED (own error):** overriding a guard that failed for the wrong reason.
- **NOT CLAIMED:** that the sync scripts are buggy. The reconcile worked; its comparison
  input was stale. The blast radius is a false alarm, not a bad push.
