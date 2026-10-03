# GITHUB reference (AI)

Role split: **Mega** = bulk cloud storage + backup tarballs (1.7G/25G). **GitHub** = versioned, diff-able mirror of the memory repo (`dev-lab-memory`).

## Pieces
- CLI: `/root/bin/gh` (gh 2.102.0, official linux_arm64 static build, installed from cli/cli releases).
- Sync script: `/root/github_sync.sh [--check|--init|--push|--tag NAME|--tag-only NAME]` (`--tag-only` re-points the tag at HEAD and force-pushes just that ref, no commit, no audit line)
- Local repo: `/root/dev-lab-memory` (branch `master`), remote `origin` -> `https://github.com/$GITHUB_USER/$GITHUB_REPO.git` (default repo name `dev-lab-memory`).
- Python shim: `/root/bin/python3` -> uv CPython 3.10 (needed by the Nutstore client, harmless elsewhere).

## Credentials (never in git)
- `GITHUB_USER` + `GITHUB_TOKEN` live in `/root/.profile` only.
- `github_sync.sh` pushes via `GIT_ASKPASS`, so the token never reaches `.git/config`, the remote URL, or disk.
- Fine-grained PAT needs `repo` scope (or `contents: read/write` on the one private repo).
- `--init` creates the repo private via `gh repo create` and sets the remote.

## Safety
- `github_sync.sh` runs a secret scan before every commit and aborts on `glpat-…`, `ghp_…`, `github_pat_…`, `**REDACTED_MEGA_PASS**`, or a literal `*_TOKEN=`/`*_PASS=` value. Verified clean after the 2026-09-30 scrub.
- Use a fine-grained PAT, not a classic PAT; rotate if it ever lands in a log or tarball.

## Status
- 2026-09-30: gh installed, script + guard in place.
- 2026-09-30 21:54Z: Private repo created at `github.com/digivasserver-ai/dev-lab-memory` (verified via gh api). Token in `/root/.profile` only; push path = GIT_ASKPASS.
- Auto-pushed by `map_storage_loop.sh` after each scan; `savepoint.sh` pushes with `savepoint-<ts>` tag.
- Verified: local branch `master` tracks `origin/master`, tags mirrored.

## Related
- @mega (MEGA.md) — Mega mapper/CLI and the backup copies of this repo.
- Savepoints tag `savepoint-<ts>`; `github_sync.sh --tag savepoint-<ts>` mirrors the same tag to GitHub.