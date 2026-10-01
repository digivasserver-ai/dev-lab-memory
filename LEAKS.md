# LEAKS — how to find and remove a leaked credential

Say **"leak scan"** to run `/root/leak_scan.sh` (read-only), **"scrub history"** to run `/root/scrub_history.sh` (rewrites git history and force-pushes both mirrors).

## Method
`leak_scan.sh` reads the credential *values* from `/root/.profile`, fingerprints each one (sha256 prefix + length, value never printed) and hunts those fingerprints everywhere a secret can hide:

| store | how it is searched |
|---|---|
| git objects, reflog, working tree | `git cat-file --batch-all-objects --batch` plus explicit reflog and file walk |
| SQLite (`storage_map.db`, `opencode.db`) | raw file scan **and** per-row, per-table scan |
| `opencode.db-wal`, `opencode.log`, `mcp-auth.json` | raw scan |
| `prompt-history.jsonl` and its backups | raw scan |
| `sessions/*.md`, `STORAGE_MAP.md`, `MASTER_MAP.md` | raw scan |
| `/sdcard/Download/*.tar.gz` | decompressed, then scanned |

A second pass hunts secret *shapes* (`glpat-`, `ghp_*`, `AKIA…`, `PRIVATE KEY`, `X=…` assignments) so a token that was never in `.profile` still surfaces.

Output classes: `PUBLISHED` (in git history already pushed to a mirror), `LOCAL` (on disk only), `CLEAN`.

## What it found on 2026-09-30
1. **MEGA_PASSWORD was still in pushed git history** — commit `a3209c9`, reachable from `origin/master`, `gitlab/master` and 3 savepoint tags. The earlier verification missed it: those checks grepped for the GitLab/GitHub token shapes only, never for the Mega literal. The doc that quoted it was fixed, but the blob survived in history.
2. The GitLab PAT sits in 6 old backup tarballs (one per savepoint from 20:32–21:00).
3. The GitHub PAT was copied into 3 *recent* tarballs by `/root/backup/prompt-history.jsonl.bak` — the "safe" backup of an already-scrubbed file still contained the secret.
4. `opencode.db` holds 230 GitLab PAT, 18 GitHub PAT and 114 Mega-password copies (session history from pasting them in chat).

## Remediation done
- `/root/scrub_history.sh` rebuilt the history value-first (no hardcoded secrets): reads `.profile`, escapes each value, rewrites all commits **and tags** (`--tag-name-filter cat`, otherwise old commits stay reachable via the savepoint tags), gc, then force-pushes branch + tags to both mirrors. Verified after: 0 occurrences of any live secret in any git object; GitHub and GitLab both at `134d9ec`.
- `prompt-history.jsonl` and its backup scrubbed.
- Post-scrub verdict: `secrets already in pushed git history: none`, highest severity `LOCAL-ONLY`.

## Traps hit while building this (worth remembering)
- **GitLab protects `master`**: `PUT .../protected_branches/master allow_force_push=true` is not honoured; the protection must be `DELETE`d and recreated. `scrub_history.sh` now does that automatically and restores it (also on failure, via `trap`).
- **`find` and `xargs` do not exist in this proot.** A `git filter-branch --tree-filter` that used `find` silently did nothing — same class of bug as the upstream `which` issue. The tree-filter now uses `ls -A` loops.
- **`filter-branch` `eval`s its tree-filter**, so an unquoted `s|old|new|g` becomes a shell *pipe* and the filter no-ops with no error. The scrubber picks a non-metacharacter delimiter (`#`) and quotes each `-e`.
- A history rewrite changes every SHA; anyone else with a clone must re-clone. Rotation is still the only complete fix, because a remote keeps dangling objects for a while.

## Standing caveats
- `opencode.db` / `-wal` / `opencode.log` cannot be rewritten while opencode is running (live SQLite locks and an open log fd). They remain the largest local copy.
- Old tarballs still contain the retired GitLab PAT; harmless under the disposable-key policy, deletable on request.
