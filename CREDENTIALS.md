# CREDENTIALS runbook (AI)

Accounts and keys here are **free and disposable** — treat them as replaceable, not as assets to defend. The rule that follows from that: never let a credential become structurally necessary. Everything must work again after a one-file edit.

## Single source of truth
`/root/.profile` (env exports only, never in git, never echoed by scripts):

```
export MEGA_EMAIL="<email>"
export MEGA_PASSWORD="<password>"
export GITLAB_TOKEN="<glpat token>"
export GITHUB_USER="<github username>"
export GITHUB_TOKEN="<github token>"
```

`/root/.config/opencode/opencode.jsonc` holds `NUTSTORE_PASS` (Nutstore is parked anyway).

## Swap procedure (all four surfaces, ~1 minute)
1. Replace the value in `/root/.profile` (append a new `export` line; last one wins).
2. Nothing else to edit. No secret is hardcoded in any script, and no credential is cached in git config, remotes, `~/.config/gh`, or `~/.config/glab-cli`.
3. Verify: `source /root/.profile && /root/github_sync.sh --check && /root/gitlab_sync.sh --check` — both must print `api: 200` and `pending: 0`.
4. Push: `github_sync.sh --push && gitlab_sync.sh --push`.
5. If the account itself is new/burned: the project path changes, so set `GITLAB_REPO` / `GITHUB_REPO` in `.profile` and run `--init` (creates the private project) followed by `--push`.

## When a key does leak
1. `/root/leak_scan.sh` ("leak scan") — read-only, tells you whether the leak is PUBLISHED (in pushed git history) or LOCAL.
2. `/root/scrub_history.sh` ("scrub history") — rewrites history from the values in `.profile`, rewrites tags too, and force-pushes both mirrors. It temporarily removes and restores the GitLab `master` protection, because GitLab rejects force-push on a protected branch.
3. Rotate anyway — a remote keeps dangling objects after a force-push, so rewriting is damage control, not a fix.

## What is not a credential risk here
- `chmod 600` is not enforced in this proot (`nobody` can read a 600 root file) — verified. Do not rely on file modes; rely on rotation.
- `opencode.db` / `opencode.log` / `prompt-history.jsonl` keep plaintext copies of anything pasted in chat. Not scrubbed while opencode runs (live SQLite); harmless for disposable keys, and `prompt-history.jsonl` is scrubbed anyway.
- `/root/backup/*.db` and `storage_map.db` verified clean of token shapes.

## Guards that stay regardless (they cost nothing and keep the mirror publishable)
- `map_storage.sh` redacts token/password patterns from every generated snapshot.
- `github_sync.sh` / `gitlab_sync.sh` re-scan before each commit and abort on a hit.
- `github_sync.sh --init` creates repos private; never switch to public.
