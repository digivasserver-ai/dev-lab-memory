# Upstream duplicates + tag-object display defect (2026-12-19, VERIFIED)

Two small defects found while auditing a savepoint report, both fixed at the cause.

## 1. `branch.master.merge has multiple values` (~200 identical lines)

- `.git/config` had ~200 duplicate `merge = refs/heads/master` under `[branch "master"]`
  (all the same ref, so git's choice was harmless but the config was malformed).
- ROOT CAUSE: `github_sync.sh` / `gitlab_sync.sh` ran `git push -u <remote> master` on every
  sync; each `-u` re-set the upstream. It also explains the MASTER_MAP flip-flop
  `master -> origin/master` vs `master -> gitlab/master`: whichever mirror synced last owned it.
- FIX: `-u` removed from every push in both scripts (0 occurrences left, `bash -n` clean,
  backups /tmp/*_sync.sh.pre-u-fix) + `git config --replace-all branch.master.merge refs/heads/master`.
- BEHAVIOURAL CONFIRMATION (not just the edit): after a full `memory_sync.sh` rc=0 with
  both mirrors at the same commit, `merge-lines: 1 remote: gitlab` - one line, upstream
  unchanged from its pre-sync value. Duplicates did not recur.

## 2. Savepoint printed the tag OBJECT id, not the commit

- An annotated (SSH-signed) tag is its own git object whose ID covers message/tagger/signature,
  so each mirror push can carry a re-created object with a different ID while both dereference
  to the same commit. `savepoint.sh` now prints `savepoint-$TS^{}` (the commit), so the line
  reads `TAG savepoint-… -> <head>` consistently.

## Tags

- VERIFIED: 0 `push -u`; `bash -n`; post-sync `merge-lines: 1 remote: gitlab`; parity OK rc=0.
- RECORDED: duplicates == number of sync passes (count-based inference, not proven per-write).
- INCONCLUSIVE: none remaining for these two items.
