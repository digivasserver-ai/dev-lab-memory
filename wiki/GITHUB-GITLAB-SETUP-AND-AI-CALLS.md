# GITHUB + GITLAB SETUP AND THEIR AI-MODEL CALL FEATURES

**Probed 2026-12-01 17:3x–17:4xZ, read-only except where stated.** Device/android mode session.
Question asked: "set up GitHub and GitLab along with their AI model call features".

Answer up front: **both git mirrors are already built and healthy — nothing needed setting up.**
The AI-model half is **entitlement-gated at the vendor** and cannot be switched on by config.
What *did* need attention is that **both tokens expire within 11 days**, one of them in 4.

---

## 1. What is already in place — VERIFIED

| item | state | how verified |
|---|---|---|
| `origin` remote | `https://github.com/digivasserver-ai/dev-lab-memory.git` | `git remote -v` |
| `gitlab` remote | `https://gitlab.com/digivas.server/dev-lab-memory.git` | `git remote -v` |
| branch | `master` tracking `gitlab/master` | `git branch -vv` |
| `gh` | 2.102.0, logged in as `digivasserver-ai` via `GITHUB_TOKEN` | `gh auth status` |
| `glab` | 1.120.0, logged in as `digivas.server` via `GITLAB_TOKEN` | `glab auth status` |
| GitHub API | `--check` → `api: 200`, secret scan clean | `/root/github_sync.sh --check` |
| GitLab API | `--check` → `api: 200`, project `200`, secret scan clean, evidence gate clean | `/root/gitlab_sync.sh --check` |
| auto-sync | live — commits landing 17:33:20Z / 17:33:34Z / 17:35:28Z / 17:35:55Z / 17:36:01Z | `git log --format='%h %cI %s'` |

### Mirror parity — VERIFIED, and the trap that nearly faked it

`git fetch gitlab master` **fails** with `could not read Username for 'https://gitlab.com'`:
a bare fetch has no `GIT_ASKPASS`, so the token is never offered. The `gitlab/master` tracking
ref therefore stays stale and `git rev-list --count gitlab/master..master` prints `0` **no matter
what the truth is**. That is exactly PLAYBOOK DEFECT-58 — a parity read from stale refs proves nothing.

Parity was established instead with an authenticated one-shot askpass + `ls-remote`:

```
local HEAD       469aaf60
origin/master    469aaf60   (real `git fetch origin master`)
gitlab/master    469aaf60   (authenticated `git ls-remote ... refs/heads/master`)
```

## 2. The three places "AI model calls" could come from — all gated

### 2a. GitLab Duo models — `403`, account is a free user namespace
25 `gitlab/duo-chat-*` rows exist in the 711-row catalog, so the *provider* is present. A real call:

```
opencode run --standalone --model gitlab/duo-chat-gpt-5-5 "Reply with exactly: PROBE-GL-OK"
→ retrying (attempt 2..10): Access denied to GitLab AI features (https://gitlab.com)
  Original error: 403 Forbidden - {"message":"403 Forbidden"}
```

Absence needs an explanation, so the account was inspected rather than just the error:
`glab api projects/digivas.server%2Fdev-lab-memory` → **`plan: None`**, namespace
`digivas.server` `kind: user`. So this is **not** a token-scope problem —
`/personal_access_tokens/self` confirms the token already carries **`ai_features`**.
It is a **seat/plan gate**: GitLab Duo requires an entitled seat on the namespace.

### 2b. GitLab MCP server — `403 insufficient_scope`, a *different* wall
The `gitlab` MCP server registered in `opencode.jsonc` hits `https://gitlab.com/api/v4/mcp`:

```
{"error":"insufficient_scope",
 "error_description":"The request requires higher privileges than provided by the access token.",
 "scope":"mcp"}
```

Same 403 sent with either `PRIVATE-TOKEN` or `Authorization: Bearer`. The demanded scope is
literally named **`mcp`**, and `mcp` appears **0 times** in the documented legacy PAT scope list
(`docs.gitlab.com/security/tokens/access_token_scopes/`, fetched and grepped — `ai_features` appears
once). So `mcp` is not obtainable through the legacy-PAT scope picker documented there.
**This one is probably fixable with a re-minted token** (see §3) — the scope name is a
server-side fact, the *route to obtain it* is **UNVERIFIED** because no `mcp`-scoped token exists
to test. Do not record the GitLab MCP as working; it is currently unusable.

### 2c. GitHub Copilot models — provider is gone from the catalog entirely
- `github-copilot/` rows in today's catalog: **0** (MODEL-400 recorded 17 on 2026-10-08).
- `gh api /user/copilot` → **404 Not Found**.
- Account: `plan: None`, `gh api user/memberships/orgs` → `[]` (no org that could carry a seat).

So there is no Copilot entitlement and no provider block for it in `opencode.jsonc`
(`provider` key is absent entirely). Nothing to wire up: the models are not listed and would be
refused if they were. This matches MODEL-400's standing instruction — **do not chase Copilot**.

### 2d. What actually answers today — VERIFIED
```
/root/model_probe.sh --check
→ default model: opencode/deepseek-v4.1-flash-free
→ check OK: answered the probe
```
The lab's working models (this session runs on `deepseek-v4.1-flash-free`) are unaffected by any of
the above. The platform AI features are a *bonus* path, not the thing that makes model calls work here.

## 3. Time-critical: both tokens expire inside 11 days — VERIFIED

| provider | expires | days left | renewable by API? |
|---|---|---|---|
| GitHub fine-grained PAT | `2026-12-05 18:46:31 UTC` | **4** | **No** — `/user/personal-access-tokens` → 404 |
| GitLab PAT `Termux Tumbleweed` | `2026-12-12` | **11** | rotate only, same scopes |

A dead token does not break anything loudly: `github_sync.sh`/`gitlab_sync.sh` fail auth, the
30-minute map loop only writes the reason into its own log, and the mirrors simply stop advancing.
That is the same failure shape as the 2026-11-13 relay-model rot (a note describing the fix mistaken
for the fix).

### New tool: `/root/bin/token_swap.sh`

```
/root/bin/token_swap.sh --check              # read-only; rc=1 if either token <7 days
printf 'NEW_TOKEN' | /root/bin/token_swap.sh --set github
printf 'NEW_TOKEN' | /root/bin/token_swap.sh --set gitlab
```

Design: the new token is **validated against the provider API before anything is written**; only a
`200` proceeds. Then `/root/.profile` is backed up (`*.bak-<ts>`), rewritten to a temp file with
`chmod 600`, the single `export VAR=` line replaced, and moved into place atomically. Only the
targeted assignment line changes — the rest of the profile stays byte-identical.

Verified refusal behaviour (all three write nothing; profile sha `77109d2e71e6d085` unchanged before
and after every test):

| test | result |
|---|---|
| bogus PAT, **no trailing newline** | `REJECTED (HTTP 401) - /root/.profile untouched`, rc=2 |
| empty stdin | `no token on stdin`, rc=2 |
| unknown provider `bitbucket` | `unknown provider`, rc=2 |

**Bug found in my own script while testing it:** `IFS= read -r new || die` reported a *missing*
token for input that had no trailing newline — `read` returns non-zero at EOF **even when it
captured the value**. Fixed to test the VALUE (`[ -n "$new" ]`) instead of `read`'s exit code, and to
strip `\r\n`. This is the same family as the `--providers opencode,nvidia` regex bug in MODEL-400:
a negative test on the happy path only is not a test.

## 4. A red herring, recorded so nobody re-chases it

Running `/root/check_evidence.sh` directly reported `EVIDENCE GATE FAILED … temp-leftover
sessions/terminal_*.md.tmp.12516`, a fresh scan ID on each run, and the named file did not exist
when checked. This looked like a stale-index defect blocking every commit.

It is **not**: the deep session writers create `.tmp` files constantly (atomic write), and
`github_sync.sh` already has a documented 75 s wait-and-sweep retry window (added 2026-11-17) around
the 2-minute sweep grace. A direct gate call bypasses that retry and truthfully reports the transient
race. Commits were landing throughout (17:33–17:36Z). **No defect. Do not "fix" the gate.**

## 5. What would settle the open items

1. **GitHub token (4 days):** re-mint in the UI, then `--set github`. Cannot be automated — the
   fine-grained PAT endpoints return 404, so UI is the only path.
2. **GitLab token (11 days):** re-mint with the same scopes **plus `mcp`**, then `--set gitlab`,
   then re-test `POST /api/v4/mcp` `tools/list`. That test is the only thing that decides whether
   §2b is fixable. Until it runs, the GitLab MCP stays **UNVERIFIED / unusable**.
3. **Duo / Copilot model calls:** a **spend/seat decision** (GitLab Duo seat, GitHub Copilot seat).
   Not a config change, and not something to switch on without an explicit owner decision.

## 6. Related
- `MODEL-400.md` — catalog ≠ entitlement; the relay-model rot incident.
- `wiki/MIRROR-PARITY.md`, MEMORY-CORE F-016b — both mirrors must end at the same commit; DEFECT-58.
- `GITHUB.md` / `GITLAB.md` — the reference docs for both mirrors.
- `wiki/SCOPE-AND-EVIDENCE-GATES.md` — `devscope` + `check_evidence.sh`.
