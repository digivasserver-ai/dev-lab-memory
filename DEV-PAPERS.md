# Dev-Papers (LLM entry point)

Read in this order:
1. MEMORY.md — long-term facts, credentials refs, decisions, rules
2. STORAGE_MAP.md — disks + /sdcard/Download (auto, 30min)
3. sessions/LATEST.md — latest terminal snapshot
4. MEGA.md (@mega) — Mega SDK, CLI, DB mapping
5. wiki/POST-TUMBLEWEED.md — Tumbleweed data wiki + build study + extract study
6. audit.jsonl — every tool call / savepoint, JSONL

## Systems
- Mapper: /root/map_storage.sh (local) + /root/map_mega.py (Mega 7492 entries) + /root/map_storage_loop.sh (30min, pidfile /tmp/map_storage_loop.pid)
- DB: /root/storage_map.db (scans, disks, files, sessions, mega_files)
- Savepoint: /root/savepoint.sh on user request "save point"
- Backup: /root/backup + /sdcard/Download/terminal-backup-*.tar.gz + Mega /Tumbleweed-Dev-Lab/
- Secrets: NEVER in git. NUTSTORE_* in opencode.jsonc, GITLAB_TOKEN + MEGA_* in /root/.profile + env only.

## Status (2026-09-30)
- Nutstore PARKED (401). Primary Mega (1.7G/25G). GitLab MCP needs_auth until restart loads GITLAB_TOKEN.
- Terminal aarch64 openSUSE Tumbleweed proot; .deb amd64 incompatible — native aarch64 core in /root/.nutstore/dist.
