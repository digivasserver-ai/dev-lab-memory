# Dev-Papers (LLM entry point)

Read in this order:
1. MEMORY.md — long-term facts, credentials refs, decisions, rules
2. MASTER_MAP.md — live one-page system map (components, DB, cloud roles, open issues)
3. STORAGE_MAP.md — disks + /sdcard/Download (auto, 30min)
4. sessions/LATEST.md — latest terminal snapshot
5. MEGA.md (@mega) — Mega SDK, CLI, DB mapping
6. GITHUB.md / GITLAB.md — gh + glab CLIs, two private versioned mirrors
7. CREDENTIALS.md — disposable-key swap runbook (chmod is not enforced here)
8. wiki/POST-TUMBLEWEED.md — Tumbleweed data wiki + build study + extract study
9. audit.jsonl — every tool call / savepoint, JSONL

## Systems
- Mapper: /root/map_storage.sh (local) + /root/map_mega.py (Mega 7492 entries) + /root/map_storage_loop.sh (30min, pidfile /tmp/map_storage_loop.pid)
- DB: /root/storage_map.db (scans, disks, files, sessions, mega_files)
- Savepoint: /root/savepoint.sh on user request "save point"
- Backup: /root/backup + /sdcard/Download/terminal-backup-*.tar.gz + Mega /Tumbleweed-Dev-Lab/
- Secrets: NEVER in git. NUTSTORE_* in opencode.jsonc, GITLAB_TOKEN + MEGA_* in /root/.profile + env only.

## Status (2026-09-30)
- Nutstore PARKED (401). Primary Mega (1.7G/25G). GitLab MCP needs_auth until restart loads GITLAB_TOKEN.
- Terminal aarch64 openSUSE Tumbleweed proot; .deb amd64 incompatible — native aarch64 core in /root/.nutstore/dist.

## GitHub (added 2026-09-30)
- gh 2.102.0 at /root/bin/gh; sync script /root/github_sync.sh [--check|--init|--push|--tag NAME]; details in GITHUB.md.
- Mega = storage/bytes, GitHub = versioned memory mirror. Push needs GITHUB_USER + GITHUB_TOKEN in /root/.profile (GIT_ASKPASS, token never on disk).
- Secret leak fixed: live GitLab PAT was committed in sessions/terminal_8..13 (2026-09-30). History scrubbed with filter-branch + reflog expire + gc; repo is clean and has no remote, so nothing left GitLab-style. **Rotate that GitLab PAT** — it still exists in /sdcard + Mega tarballs.

## Master map (added 2026-09-30)
- MASTER_MAP.md is the one-page live system map (purpose, data flow, components, DB counts, cloud roles, git state, secrets, one-word commands, open issues).
- Generator: /root/master_map.sh — called by map_storage_loop.sh after every scan and by "master map".
- Entry-point order updated: MEMORY.md, MASTER_MAP.md, STORAGE_MAP.md, sessions/LATEST.md, MEGA.md, GITHUB.md, wiki/, audit.jsonl.
