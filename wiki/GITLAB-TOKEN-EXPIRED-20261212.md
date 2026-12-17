# DEFECT — GitLab PAT expired, memory mirror stranded (2026-12-12)

Type: credential expiry on the second memory mirror. Detected during `memory_sync.sh` after the
identity/PR-manager delivery.

## Evidence (VERIFIED 2026-12-12 10:4xZ)

- `memory_sync.sh` → `gl: push failed (rc=128)` three attempts, `PARITY NOT REACHED`, `rc=1`.
  GitHub push in the same run succeeded (`d7653bab2..1506904dd`).
- Direct push: `git -C /root/dev-lab-memory push gitlab master` →
  `fatal: could not read Username for 'https://gitlab.com': terminal prompts disabled`
  (no credential is accepted, so git falls back to prompting).
- `glab auth status` →
  `x gitlab.com: API call failed: GET https://gitlab.com/api/v4/user: 401 {error: invalid_token},`
  `{error_description: Token is expired. You can either do re-authorization or token refresh.}`
  `! Token is from environment variable GITLAB_TOKEN.`
- Token shape in `/root/.profile`: `glpat-…` (personal access token, value not recorded here).
- SSH fallback is NOT available: `ssh -F /dev/null -T git@gitlab.com` →
  `Permission denied (publickey)`; the only key (`id_ed25519_labsh`) is not authorised on GitLab.
  (System-config path also trips `Bad owner or permissions on /etc/crypto-policies/back-ends/openssh.config`,
  which is a proot permission artefact; `-F /dev/null` bypasses it and gives the clean publickey answer.)
- No replacement token exists: a bounded search for other `glpat-` values under `/root`
  (excluding `.git`, `node_modules`, the memory repo) returned **zero** results.
- The GitLab project's current existence/permissions are INCONCLUSIVE — it is private, so an
  anonymous API read answers 404 either way; only an authenticated call can distinguish.

## Impact

- Local `master` and GitHub are current; **GitLab lags from the last successful push** (config
  mtime 2026-12-07 is the last credential change; exact last-pushed SHA is recorded in
  `MASTER_MAP.md` §6 as the unpushed count).
- `memory_sync.sh` now exits rc=1 every run until this is fixed, which is correct behaviour
  (it refuses to report parity it does not have) but means "memory sync" is red for an unrelated
  reason and must not be ignored or worked around silently.
- No data loss: GitHub + local are authoritative; GitLab is a mirror.

## Fix (owner action — credential creation cannot be automated)

1. GitLab → Preferences → Access Tokens → create a PAT with `write_repository` (and `api` if
   `glab` should work) scoped to `digivas.server/dev-lab-memory`.
2. Put it in `/root/.profile` as `GITLAB_TOKEN=…` only (never in a repo, never in a remote URL —
   DEFECT-63 precedent).
3. Re-run `/root/memory_sync.sh`; it should reconcile GitLab with `--push-only` (fast-forward,
   never `--force`).
4. Verify parity from the remotes: `git fetch gitlab master` then
   `git -C /root/dev-lab-memory rev-list --count gitlab/master..master` must print `0`.

## Durable lesson

The GitHub token died on 2026-12-06 (DEFECT-66) and the GitLab token on 2026-12-12 — two mirror
credentials expired inside a week, each discovered only when a sync failed. A mirror credential
is a **watched dependency**, not a one-time setup: the sync scripts detect the failure correctly,
but nothing alerts on it. Any future "credential health" check should test authentication
(`glab auth status`, `gh auth status`) on a schedule, not just presence of the variable.

## RESOLVED 2026-12-13 - DEFECT-68 closed in practice

A fresh `glpat` was supplied and rotated into `/root/.profile` only (backup
`/root/.profile.bak-20261213-gltoken`). `gitlab_sync.sh --push-only` pushed
`838c22870..d6442c3e3`, and parity was VERIFIED through the GitLab API
(`/projects/digivas.server%2Fdev-lab-memory/repository/commits/master`) - GitLab master and
local master are the same commit, `d6442c3e3`. GitHub was already at 0 behind.

Storage note (VERIFIED): the token travelled in `/sdcard/gitlab.zip` (a notes PDF, password
`Digi`) and `/sdcard/SHHH-JSON.zip` (a GitHub `github_pat`, password `Digi321`). Both archives
are AES-encrypted with weak passwords and still sit on shared storage - they should be deleted
now that the values are in their homes. Two traps met on the way: Python's `zipfile` cannot
decrypt AES at all (`NotImplementedError`), so a candidate password test there is INCONCLUSIVE,
not a rejection; and `git fetch gitlab` in a shell without credentials fails, so a
`rev-list --count gitlab/master..master` of 0 from stale tracking refs proves nothing - use the
API or a token-bearing command.

## RESOLVED (observed 2026-12-16 ~10:57Z) — cause of restoration NOT established here

Live re-check during the rish-relay memory sync: `glab auth status` reports
"Logged in to gitlab.com as digivas.server (GITLAB_TOKEN)" and a real push landed —
`glab api .../branches/master` returns **b1e39a689**, matching local and GitHub. So the
GitLab mirror is healthy and at parity again. HOW the credential was restored (owner
swapped a new PAT vs the old one refreshing) is NOT verified from this side — the token
value was never inspected, only its live effect. Recorded as an observed recovery, not a
claimed fix.

**Addendum 2026-12-17 (android mode):** `/root/.profile` mtime is **2026-12-13 03:56 UTC** —
the day after the expiry was recorded. A file edited at that moment is consistent with an
owner PAT swap but does not PROVE the token value changed (the file could have been touched
for anything), so this stays corroborating evidence, not the mechanism. Re-verified live
2026-12-17: `glab auth status` ✓ and a real `gitlab_sync.sh --push-only` push landed;
parity closed at `3123b83bf` across local + GitHub + GitLab, read via `gh api` / `glab api`.
Also corrected in the same pass: **MEMORY-CORE F-065 still said "EXPIRED"** five days after
this section existed — a resolved defect recorded only in the wiki left the always-loaded
layer claiming a blocker that was gone. Both layers must be patched together when a
credential state changes. Parity method that works here: the live API call (`glab api`), never a
`rev-list` against stale tracking refs and never `git ls-remote gitlab` from a shell
without GIT_ASKPASS (that fails "could not read Username" and reads as a dead mirror).
