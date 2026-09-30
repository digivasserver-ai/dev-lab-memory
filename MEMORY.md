# MEMORY — long-term facts (AI continuous memory)

Updated: 2026-09-30 | owner: divivas.server@gmail.com

## Identity
- Terminal: aarch64 openSUSE Tumbleweed (proot on Android), /root container, /sdcard shared storage 225G
- AI: opencode 1.18.32, model muse-spark-1.3-contributor-free
- Cloud: Nutstore/Jianguoyun (WebDAV dav.jianguoyun.com), GitLab gitlab.com (planned)

## Credentials (refs only, secrets in opencode.jsonc / env)
- NUTSTORE_USER=divivas.server@gmail.com, NUTSTORE_PASS in opencode.jsonc (currently 401 — needs app password, not login password)
- GITLAB_TOKEN env required for gitlab MCP (api scope), not yet set

## Storage map (auto every 30min)
- DB: /root/storage_map.db tables scans/disks/files/sessions
- Mapper: /root/map_storage.sh + /root/map_storage_loop.sh (pidfile /tmp/map_storage_loop.pid, log /tmp/map_storage.log)
- AI dumps: /root/STORAGE_MAP.md, /root/sessions/LATEST.md, per-run /root/sessions/terminal_<scan>_<ts>.md
- Key files: /sdcard/Download/nautilus_nutstore_amd64.deb (64386), nautilus_nutstore_amd64-1.deb (63728), -2.deb
- .deb verdict: nautilus-nutstore-public 6.4.3 amd64 Debian GNOME extension — incompatible with aarch64 openSUSE. Correct core: nutstore_linux_dist_aarch64 6.4.3 in /root/.nutstore/dist (headless limits: no which/gi/Nautilus)

## Audit
- Nutstore MCP audit: /sdcard/Download/Nutstore-*-490Z.jsonl (JSONL, appended per call)
- Backup: /root/backup/ + /sdcard/Download/terminal-backup-*.tar.gz + rebuild.sh

## GitLab plan (selected)
- Use: Wiki pages (dev lab docs) + Repo memory (code+maps) + Work items (notes/tasks), toolsets=all (enables wikis opt-in)
- Repo: dev-lab-memory (this repo) = MEMORY.md + STORAGE_MAP.md + sessions/ + audit.jsonl
- Agent: opencode instructions load STORAGE_MAP.md + LATEST.md + MEMORY.md; sync DB->repo each scan

## Rules for AI
- On load: read MEMORY.md, STORAGE_MAP.md, sessions/LATEST.md first
- On each task: append audit.jsonl entry; update MEMORY.md facts if changed; commit dev-lab-memory
- Never commit secrets (NUTSTORE_PASS, GITLAB_TOKEN) — keep in opencode.jsonc/env only

## Mega integration (2026-09-30)
- Account Digivas.server@gmail.com verified via mega.py (py3.10): 1.7G/25G used, 7492 entries
- SDK: mega.py (needs python<=3.10, asyncio.coroutine removed in 3.11+). Wrapper: /root/mega_cli.py [info|ls]
- Env: MEGA_EMAIL/MEGA_PASSWORD in /root/.profile (not in git)
- MCP options rejected: mega-claude-connector 0.1.9 broken (Server.list_tools removed); mega-mcp-server needs node+MEGAcmd; Anicodeth/mega-mcp public-links only

## Storage decision (2026-09-30)
- Nutstore PARKED (401, app password outstanding). MCP disabled (enabled:false), config kept.
- Primary: Mega (Digivas.server@gmail.com, 1.7G/25G) via /root/mega_cli.py

## Known benign warnings (2026-09-30, accepted)
- `background dependency install failed (NpmInstallFailedError)` in /root/.config/opencode: no node/npm/bun in container; no plugins configured so init continues normally. Install nodejs via zypper only if JS plugins needed.
- `failed to initialize fff` in /root: opencode file picker refuses fs-root/home dirs by design. Work in /root/dev-lab-memory for full picker features.

## Mega backup (2026-09-30)
- Folder /Tumbleweed-Dev-Lab (Km4VADbK) holds terminal-backup-20260930_203732.tar.gz (562023 bytes, qvZjwJjA)
- Upload path: root upload then move (mega.py dest-folder upload returns ENOENT, two-step works)

## Savepoint (2026-09-30)
- Script /root/savepoint.sh: on user request "save point" run it. Does: local scan + mega map + git commit + savepoint-<ts> tag + tarball to /sdcard/Download + audit entry.
- First savepoint: 20260930_205504 (716K tarball, includes savepoint.sh itself).

## One-word commands
- "Dev-Lab-init" -> AI runs /root/devlab_init.sh (memory check, loop ensure, fresh scan+mega map, env checks).
- "save point" -> AI runs /root/savepoint.sh (scan, commit, tag, tarball, github sync, audit).

## GitHub integration (2026-09-30)
- Division: Mega = bulk storage + backup tarballs; GitHub = versioned mirror of /root/dev-lab-memory.
- gh 2.102.0 at /root/bin/gh (official linux_arm64 static build). Sync script /root/github_sync.sh [--check|--init|--push|--tag NAME], docs /root/dev-lab-memory/GITHUB.md.
- Push uses GIT_ASKPASS so GITHUB_USER/GITHUB_TOKEN stay in /root/.profile only; repo had no remote at install time.
- Blocked until user adds GITHUB_TOKEN + GITHUB_USER (fine-grained PAT, repo scope) to /root/.profile, then run `github_sync.sh --init`.
- Secret guard: github_sync.sh scans before every commit (glpat-…, ghp_…, github_pat_…, the Mega password literal, literal *_TOKEN=/*_PASS=) and aborts.
- Leak found+scrubbed: live GitLab PAT glpat-<redacted> was committed in sessions/terminal_8..13. History rewritten (filter-branch + reflog expire + gc), tree clean. Rotate that GitLab PAT — still present in /sdcard and Mega tarballs.
- Also fixed: savepoint.sh and devlab_init.sh had MEGA_PASSWORD hardcoded; both now source /root/.profile. /root/bin/python3 shim (uv 3.10) added for the Nutstore client.

## Nutstore Linux verdict (2026-09-30)
- Downloads page "arm64" option serves nutstore_linux_dist_aarch64.tar.gz (200); nutstore_linux_dist_arm64.tar.gz is 403 (no such file).
- install_core.sh ran ok -> ~/.local/share/applications/nutstore-menu.desktop. Python side starts, but bundled JRE/SWT dies (no DISPLAY, no Xvfb) => GUI client unusable headless. Nutstore stays parked.

## GitHub live (2026-09-30 21:54Z)
- Private repo created: https://github.com/digivasserver-ai/dev-lab-memory (visibility PRIVATE, verified via gh api)
- Token in use: classic PAT ghp_… supplied by user, stored /root/.profile (0600) only; push path = GIT_ASKPASS, never in git config/remote.
- Local branch `master` tracks origin/master. `savepoint-<ts>` and snapshot tags mirrored.
- Token also lives in opencode session logs (/root/.local/share/opencode/*) because it was pasted in chat — rotate the PAT once a fine-grained one replaces it.
- map_storage.sh now redacts tokens/passwords from every generated snapshot before git (belt-and-braces after the leak).
- Still outstanding: rotate the GitLab PAT glpat-<redacted> (present in old /sdcard + Mega tarballs) and consider purging those tarballs.

## GitLab integration complete (2026-09-30 22:0xZ)
- glab 1.120.0 (official linux_arm64 tarball, sha256 verified) at /root/bin/glab.
- /root/gitlab_sync.sh [--check|--init|--push|--tag NAME] — same contract as github_sync.sh; remote name `gitlab`; push user `oauth2` via GIT_ASKPASS.
- Private project https://gitlab.com/digivas.server/dev-lab-memory created via POST /api/v4/projects; master pushed with tags; api 200 verified. Namespace/user digivas.server (id 38708282).
- Auto-push wired into map_storage_loop.sh (after each scan, next to GitHub) and into savepoint.sh with the savepoint-<ts> tag.
- Docs: dev-lab-memory/GITLAB.md; master map + spider map updated (GitLab no longer "parked").
- Env knobs: GITLAB_HOST, GITLAB_NAMESPACE, GITLAB_REPO.

## Credential policy (decided by user 2026-09-30)
- Keys and accounts are FREE AND DISPOSABLE. Rotation is explicitly deprioritised; do not keep pushing it.
- Verified: chmod 600 is NOT enforced in this proot (user nobody read a 600 root file). File modes are cosmetic; only real fix is not writing secrets to disk / swapping them.
- CREDENTIALS.md = swap runbook: one file (/root/.profile) holds all env credentials; nothing hardcoded in scripts; no creds cached in git config, remotes, ~/.config/gh, ~/.config/glab-cli.
- Guards kept because they are free: mapper redacts secrets from snapshots; both sync scripts abort on a secret before committing.
- prompt-history.jsonl scrubbed (backup /root/backup/prompt-history.jsonl.bak). opencode.db/-wal/opencode.log still hold pasted keys — deliberately not touched while opencode runs (live SQLite + log fd); acceptable for disposable keys.
