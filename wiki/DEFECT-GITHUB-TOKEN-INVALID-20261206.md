# DEFECT-66: the GitHub mirror token is invalid, and nothing was watching for it (2026-12-06)

**GitHub parity has been broken for two weeks and is 223 commits behind. GitLab is fine.
The fix is an owner action: a new PAT.**

## The evidence

```
git push origin master
  remote: Invalid username or token. Password authentication is not supported for Git operations.
  fatal: Authentication failed for 'https://github.com/digivasserver-ai/dev-lab-memory.git/'

gh auth status
  X Failed to log in to github.com using token (GITHUB_TOKEN)
  The token in GITHUB_TOKEN is invalid.

gh api repos/digivasserver-ai/dev-lab-memory
  { "message": "Bad credentials", "status": "401" }
```

The token is still present and intact - **93 chars, `github_pat_` prefix, one occurrence in
`/root/.profile`** - so this is not a missing or truncated credential. It was working on
2026-12-05 (live `gh api` calls returned repo lists and branch SHAs) and is invalid by
2026-12-06 08:54Z. Something revoked or rotated it in that window, and `/root/.profile` still
holds the **old** value. No newer GitHub token exists in `/root/.secrets/` (that directory
holds only Google OAuth client secrets).

## The scale: this is not one event

`audit.jsonl` records **31** `github_sync.sh rc=1` failures across **17 distinct days**,
escalating:

```
2026-11-24 :  2      2026-11-30 :  1      2026-12-04 :  1
2026-11-26 :  5      2026-12-01 :  2      2026-12-05 :  5
2026-11-27 :  1      2026-12-02 :  1      2026-12-06 : 10   <- worst day
2026-11-28 :  1      2026-11-29 :  2
```

**10 failures today**, the worst day on record. `git rev-list --count origin/master..master`
= **223** unpushed commits; GitHub's last known ref is `36293390 audit github_sync` against
a local HEAD of `dc488129 sync 20261206_111946`.

GitLab is unaffected: `git rev-list --count gitlab/master..master` = **0**, and `glab api`
still returns the current SHA. So this is a **GitHub-credential** failure, not a network or
permissions-layer one.

## Why nothing caught it: the watchdog watches the wrong thing

`token_watchdog_loop.sh` (supervised, pid 21289, alive) runs
`/root/devspace/scripts/token_watchdog.py` and compares a **token volume** metric
(`max_total`) against a `5000` threshold. Its log today:

```
[11:21:04Z] token_watchdog window done max_total=134238 (threshold=5000)
[11:21:04Z] ALERT: max_total=134238 exceeds 5000
[11:21:42Z] ... max_total=155151 ... ALERT
[11:22:16Z] ... max_total=137008 ... ALERT
```

It has **never tested whether the credential works.** It counts tokens (the owner's
"run watchdog constant with short token 5000" instruction, read as a volume metric) and it
alerts **every ~30-second window, continuously** - so its alert carries no information: a
signal that fires every window cannot distinguish a working credential from a dead one. The
GitHub auth failure was invisible to the one service whose name suggests it should have
caught it.

The only thing that *did* record it was `audit.jsonl`, written by the ai-memory-layer's own
hourly commit - which means the failure was **logged but nobody was alerted**.

## What the fix requires - an owner action

The lab cannot mint a PAT. Required, from `digivasserver-ai`:

- a fine-grained PAT (or classic `repo`-scope token) with **`contents: write`** on
  `digivasserver-ai/dev-lab-memory`,
- written to `GITHUB_TOKEN` in `/root/.profile` only (never into the repo, never into a
  git remote URL - see DEFECT-63, where a live token reached a remote and had to be stripped).

Once a valid token is in place the recovery is a **single fast-forward push** - local is
ahead, not diverged, so **no `--force`** (F-016b):

```
export GITHUB_TOKEN=<new>
/root/github_sync.sh --push-only        # reported parity OK when it works
```

## The durable lesson

**A watchdog that counts a proxy metric is not watching the thing.** `token_watchdog_loop`
measured how many tokens were flowing and never asked whether the credential still
authenticates; the fix is to add a real liveness probe (`gh auth status` or
`gh api /rate_limit` -> 200) and to alert on *state change*, not on *threshold breach*.
An alert that fires every window is a log line, not an alarm.

And the second lesson: **a mirror that is behind is not a mirror.** 223 unpushed commits
across two weeks means any recovery from the GitHub copy alone would restore a two-week-old
lab. The local repo and GitLab are authoritative during the outage.

## Evidence tags

- **VERIFIED** (2026-12-06, live): `git push origin master` -> "Invalid username or token";
  `gh auth status` -> "The token in GITHUB_TOKEN is invalid"; `gh api` -> 401 Bad credentials;
  token length 93 and `github_pat_` prefix from `/root/.profile`; 223 unpushed commits;
  `36293390` vs `dc488129`; GitLab 0 unpushed and `glab api` returning `dc488129`;
  token_watchdog_loop pid 21289 alive and its three most recent log lines.
- **RECORDED** (read from `audit.jsonl`, not re-derived): 31 `github_sync.sh rc=1` failures
  on 17 distinct days from 2026-11-24 to 2026-12-06, with today's count of 10.
- **DEFECT**: GitHub mirror unreachable since 2026-12-06 08:54Z (and intermittently for two
  weeks before that), 223 commits behind, no working credential.
- **DEFECT**: `token_watchdog_loop.sh` does not test credential validity.
- **INCONCLUSIVE**: what revoked the token - a rotation by the owner, an expiry, or a GitHub
  suspension; the API returns 401 for every path, so the reason cannot be read from here.
  **What would settle it:** looking at the token's entry in GitHub's settings, or simply
  minting a replacement.
- **NOT DONE:** the push itself, deliberately - it needs the new token, and forcing it is
  forbidden by F-016b.


---

## CLOSED 2026-12-06 — DEFECT-66 resolved by the owner supplying a replacement token

Owner: *"SHHH-JSON.txt its compressed and has a secret token to rotate git token its a fresh
one locked key is Digi321"*. Both `/sdcard/SHHH-JSON.txt` (93 B, the plaintext) and
`/sdcard/SHHH-JSON.zip` (283 B) were found. The new token is a 93-char `github_pat_…`, written
into `GITHUB_TOKEN` in `/root/.profile` **only** — never into a repo, a remote URL, or a doc.

Verification chain, in order:

1. `gh auth status` → **"✓ Logged in to github.com account digivasserver-ai (GITHUB_TOKEN)"**
2. `git push` → `7708b937..b45fa77e master -> master`, a **clean fast-forward** (local was
   ahead, not diverged, so no `--force` was used or needed).
3. Parity read **from the remotes**, not from tracking refs: local `b45fa77e` = GitHub
   `b45fa77e` = GitLab `b45fa77e` — **all three equal**.
4. Tags: 143 local, **143 on GitHub** (counted with `ls-remote`, which is not paginated; the
   REST API caps at 100 per page and had been reporting `100` for both mirrors, which is a
   pagination artefact and not a gap).

### Two things worth keeping from the fix

**`gh api` and `git push` used different credentials.** A fresh shell still inherited the
*old* env token, so `gh api` kept answering `401 Bad credentials` while `github_sync.sh` -
which sources `/root/.profile` - succeeded. Rotating the value on disk does not rotate it in
an already-running process's environment. Any verification after a rotation must source the
file first, or it will read as "still broken".

**Tag pushes are partially destructive if you let them be.** `git push origin --tags` pushed
the 43 missing tags, then reported `! [rejected] ... (already exists)` for four whose local
and remote commits differ, and exited non-zero. Moving those requires a force, which F-016b
forbids — a published tag is a published ref. The correct action was to push only the
genuinely missing refs (43) and leave the 4 divergent ones pointing where their mirrors put
them. `ls-remote --tags` first, then push the difference.

The GitHub mirror is no longer behind. The `github_sync.sh` rc=1 failure count in
`audit.jsonl` should now stop growing; that is the independent check.
