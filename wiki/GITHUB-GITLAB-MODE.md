# GitHub / GitLab mode — the profile and repository steward

**Built 2026-12-04.** A selectable primary agent (`github-gitlab` in `opencode.jsonc`,
mode `primary`, colour `#6e5494`, 200 steps). It is **never the default** — `default_agent`
stays `dev-unlimited`.

Activate with **"github mode"**, **"gitlab mode"** or **"github/gitlab mode"**.
Exit with **"exit github mode"**.

## What it is for

The lab has more finished work on disk than it has published. This mode closes that gap:

1. **Walk every project on storage** — 90 git repos plus the project dirs without a remote.
2. **Read the docs and READMEs** to work out what is actually finished, what is a prototype,
   and what is already published.
3. **Add meaningful work to GitHub/GitLab** — publish the finished thing, push the commits,
   open the PR.
4. **Maintain the profile and the site** — the profile README and `digivasserver-ai.github.io`
   are the public face; a stale number or a 404 costs more credibility than a missing card.
5. **Follow up on repos** — open PRs, forks with unpushed branches, queued patches, mirror parity.

One activation should end with **one delivery**: something published, corrected, or explicitly
recorded as deliberately not published.

## The surfaces it owns

| surface | where | what "correct" means |
|---|---|---|
| profile README | `github.com/digivasserver-ai/digivasserver-ai` (default branch **main**) | every link resolves, every fact current |
| GitHub Pages site | `digivasserver-ai.github.io` → `/root/digivas-site` | claims match the lab's measured state |
| memory mirrors | `origin` (GitHub) + `gitlab` (GitLab) | both at the **same commit** |
| project repos | 50 ours-github clones under `/root` | pushed, clean, upstream set |
| forks / PRs | 49 account repos, 3 upstream PRs | open PRs followed up, drafts re-measured |
| upstream queue | `/root/gh_contribute` + `wiki/PENDING-CONTRIBUTIONS-QUEUE.md` | posted only after both gates |

## Live inventory (VERIFIED 2026-12-04, `/root/bin/gitprofile_check --net`)

```
repos on disk            90      ours-github 50 · upstream-github 37 · no-remote 3
dirty / untracked        12      (largest: /root/digivas-connect 60 modified + 3 untracked)
commits ahead            4       UpgradeAll-rules, aoooa-webadb, pg_listen, (profile-edit → fixed)
our repos, no upstream   4       UpgradeAll, devlab-digivas-connect, devterm-relay, mcp/suse-mcp
credential in a remote   2       → stripped same day (see DEFECT-63)
inconclusive probes      0
account repos            49
token perms (own repo)   admin, maintain, push, pull, triage
```

The full table is regenerated at `/root/artifacts/gitops/latest.md` (and a dated copy per run).
It is **read-only**: one `git status --porcelain=v2 --branch` per repo, remotes parsed from
`.git/config` (no spawn), every URL credential-redacted before it reaches the report.

## Tools

| tool | what it does |
|---|---|
| `/root/bin/gitprofile_check` | the inventory above. `--net` adds the live account view, `--json` for machine use, `--quiet` for one line, `--fetch` fetches our repos first |
| `/root/bin/lab_v` | `/v` — lab vitals in one pass (39/39 services, v3 cycle, mirror parity, library base, inventory age) |
| `/root/check_evidence.sh` | the commit gate: blocks screenshots, dumpsys, APKs, keystores, IMEI shapes |
| `/root/github_sync.sh` / `gitlab_sync.sh` | the only sanctioned way to commit the memory repo |

`trap '' 36` is the first line of both wrappers and `SIG_IGN` is set again inside Python —
signal-36 exposure is spawn **count**, and a 90-repo walk is a lot of spawns.

## First delivery, 2026-12-04 (the worked example)

Three real defects found by walking the account, all fixed and verified from the remote:

1. **The profile rewrite was invisible.** Commit `5e3f7b0` ("Reposition around
   Android/Termux/proot/Tumbleweed; correct Android 17 SDK 37") was pushed to branch
   **`master`**, while the repo's **default branch is `main`** at `971b513`. Visitors were
   still seeing the old README. `971b513` is an ancestor of `5e3f7b0`, so the fix was a
   fast-forward: `git push origin HEAD:main` → `971b513..5e3f7b0`.
   **VERIFIED** `git fetch && git show origin/main:README.md` → headline
   "Android · Termux · proot · openSUSE Tumbleweed — on a phone, no root, no VM".

   **Durable rule: a commit is not published until it is on the DEFAULT branch.**
   "Pushed" and "visible" are different claims. `git branch -r` shows the ref; the default
   branch shows the *content*. Check the default branch's SHA, not the existence of a ref.

2. **The site carried four stale facts.** `d6e126f` (pushed, verified `fbd18a8..d6e126f`):
   Android 16 → Android 17 (SDK 37) in `index.html`, `signal-36.html`, `arm64.html`;
   `compileSdk 36` → 37 on the Digivas Connect card; the **refuted** "all three clusters
   pinned to 1.536 GHz" claim replaced with the durable finding that the ceiling moves
   (1.44 / 1.537 / 1.632-1.728 GHz / absent); and the false "blocked only by a fine-grained
   PAT" line replaced with the real route (fork → branch → push → PR needs write only on
   the fork). The Digivas Connect card no longer links to a 404.

3. **DEFECT-63 — a live GitHub token was embedded in two git remotes.**
   `/root/UpgradeAll` (`myfork`) and `/root/UpgradeAll-rules` (`origin`, `myfork`) carried
   `https://digivasserver-ai:ghp_…@github.com/...` in `.git/config`. Stripped with
   `git remote set-url` (the credential is no longer in either config — re-checked).
   **Rotation is still required**: the value was printed into this session's log before it
   was found, and `opencode.log`/`opencode.db` are not scrubbed while the server runs.
   A token that has been displayed is a token that must be replaced, not merely hidden.

## Hard rules of the mode

- **Never commit evidence-bearing files.** Screenshots, dumpsys, APKs, keystores,
  IMEI-shaped strings. `/root/check_evidence.sh` gates every commit; never bypass it.
- **No credential in a file, commit, or remote URL.** If you find one, strip it and report
  it for rotation.
- **No `--force` on a shared branch, no history rewrite, no deleting repos/branches that
  are not ours.**
- **Upstream delivery = fork → branch → push to OUR fork → pull request.** Direct pushes to
  upstream are denied and are not the route. The path is verified end to end
  (`wiki/PENDING-CONTRIBUTIONS-QUEUE.md` §FLOW).
- **Two gates before any upstream patch**: it helps the overall project, **and** upstream
  does not already have it (search issues, PRs and source first).
- **Re-measure before posting.** A queued draft is a claim with an expiry. `proot-distro-567`
  said every cluster was pinned to 1.536 GHz; live reads showed `scaling_max == cpuinfo_max`
  on all of them, so it was refuted and never posted
  (`wiki/DRAFT-REFUTED-BEFORE-POSTING-20261204.md`).
- **Rule 13**: nothing public names Kazang/Lesaka/Ozow/provider internals. No PII, customer
  data, session ids, private endpoints or credentials in a public repo.
- **No spend.** A green `gh auth status` is not permission — read the token's real
  permissions from the API (`gh api repos/OWNER/REPO --jq .permissions`).
- **Mirror parity**: fetch both sides inside one command before declaring drift. A stale
  tracking ref proves nothing (`MIRROR-PARITY-FALSE-ALARM-20261204.md`).
- **Verify a GitHub write from the remote**, with `git fetch` + `git show origin/<branch>:<path>`
  or the commit API — the `contents` API can serve the pre-change file for 30+ seconds.

## Backlog the mode inherits (2026-12-04)

| item | state | next action |
|---|---|---|
| `digivas-connect` 404 | **deliberately not published** — two different local projects want the name: `/root/devlab-digivas-connect` (16-file web platform, GPL-3.0, clean) and `/root/digivas-connect` (CloudStream rebrand, 60 files uncommitted) | owner decision: publishing the commercial web platform is not a mechanical call. Site now says "source not yet public" |
| 4 repos ahead of upstream | UpgradeAll-rules, aoooa-webadb, pg_listen (+ profile fixed) | inspect each commit, push if it is ours and coherent |
| 4 our-repos with no upstream | UpgradeAll, devlab-digivas-connect, devterm-relay, mcp/suse-mcp | set upstream only once a remote branch exists |
| 12 dirty repos | mostly upstream clones carrying local patches | decide per repo: PR it, or record it as a local experiment |
| 3 queued drafts | proot-distro (refuted), termux-adb#43, gateway#52 | re-measure, rewrite, then the five proven commands |
| library base | DOWN (on-demand by design, F-080) | `library-base start` when needed |

## Verify the mode is wired

```bash
grep -n '"github-gitlab"' /root/.config/opencode/opencode.jsonc     # agent present
grep -n '"github-gitlab-mode"' /root/.config/opencode/opencode.jsonc # reference present
/root/bin/lab_v                                                     # 39/39, mirrors at HEAD
/root/bin/gitprofile_check --net --quiet                            # 90 repos, 0 inconclusive
```

Related: `wiki/GITHUB-PROFILE-REPOSITION-20261204.md`,
`wiki/PENDING-CONTRIBUTIONS-QUEUE.md`, `wiki/DRAFT-REFUTED-BEFORE-POSTING-20261204.md`,
`wiki/MIRROR-PARITY-FALSE-ALARM-20261204.md`, `GITHUB.md`, `GITLAB.md`, `MEMORY-CORE.md` F-086.

## DEFECT-63 ADDENDUM (2026-12-04) — the live token is on disk in TWO session logs

Recorded because DEFECT-63 already existed ("token in two git remotes, stripped, rotation
owed") and the scope was **larger than recorded**.

Found during the profile work, by a content-based sweep of `/tmp/opencode` rather than by
extension:

```code
live token    93 chars   sha256[:16] 7c4142dfe8621d08
  /tmp/opencode/users.txt            <- LIVE TOKEN (identical sha256)
  /tmp/opencode/users_e53e.txt       <- LIVE TOKEN (identical sha256)
2nd token     40 chars   sha256[:16] b08b501f117b3b19   (ghp_ classic, different value)
  /tmp/opencode/ses_asst.txt
```

**Scope is bounded, and that is the one good fact:**

- `git log --all -S<sha>` on `dev-lab-memory` → **0**. The value never entered the repo.
- The three files are **not tracked** by any repo.
- No token-in-URL remote remains in any `.git/config` on `/root`.
- My own instance created today — the `gh-compare` clone pushed with a token-in-URL, which
  wrote the value into `.git/config` — was scrubbed with `git remote set-url` and the clone
  deleted.

**So: not published, not in git history, not in a mirror. Two plaintext copies in session-log
artifacts under `/tmp/opencode/`, plus the two git-remote instances DEFECT-63 already
recorded.**

**ROTATION IS OWED AND IS AN OWNER ACTION.** The token is live and its value is on disk; a
hash comparison proved the identity, not a prefix guess. Nobody can revoke it from inside the
lab — the fix is `github.com/settings/tokens` → revoke the 93-char fine-grained PAT →
re-issue → update `GITHUB_TOKEN` in `/root/.profile` and `opencode.jsonc`. Until that is done
the token must be treated as compromised.

A first substring check reported "SAME? YES" for the wrong reason — `github_` is a prefix of
`github_pat_…`, so the comparison matched itself. Re-run as a **SHA-256 comparison of whole
values** before believing any "same token" verdict. Recorded because the near-miss is the
same class as everything else this session: a check that cannot fail isn't a check.

Local cleanup (redacting the two files) was **not** performed — they are session logs owned
by the running service, and destroying them needs an explicit go. The offer stands.
