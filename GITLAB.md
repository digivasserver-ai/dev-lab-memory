# GITLAB reference (AI)

Second versioned mirror, independent of GitHub. Same repo, two remotes, one branch.

## Pieces
- CLI: `/root/bin/glab` (glab 1.120.0, official `linux_arm64` tarball from gitlab-org/cli generic package registry, sha256 verified against `checksums.txt`).
- Sync script: `/root/gitlab_sync.sh [--check|--init|--push|--tag NAME|--tag-only NAME]` — identical contract to `github_sync.sh`.
- Remote name: `gitlab` (GitHub's is `origin`), so `git push` alone is ambiguous; always use the script or `git push gitlab master`.
- Project: `https://gitlab.com/digivas.server/dev-lab-memory` (private, default branch `master`), namespace/user `digivas.server` (id 38708282).
- Host/API overridable: `GITLAB_HOST` (default `https://gitlab.com`), `GITLAB_NAMESPACE` (default `$GITLAB_USER`), `GITLAB_REPO` (default `dev-lab-memory`).

## Credentials
- `GITLAB_TOKEN` in `/root/.profile` only. Push authenticates as user `oauth2` through `GIT_ASKPASS`, so the token never lands in `.git/config`, the remote URL, or disk.
- Note: `chmod 600` is NOT enforced in this proot (verified: user `nobody` can read a 600 root file). Permissions are cosmetic — the only real protection is not writing the token into files, plus rotation if it ever matters.

## Safety
- Same pre-commit secret scan as the GitHub script, so a token pasted into a doc blocks the commit.

## Status
- 2026-09-30 22:0xZ: project created private via `POST /api/v4/projects`, branch `master` pushed with tags, `gitlab/master` tracks local `master`. Verified `api: 200`, `project: 200`.
- Auto-pushed by `map_storage_loop.sh` after each scan, alongside GitHub; also part of `savepoint.sh` with the `savepoint-<ts>` tag.
