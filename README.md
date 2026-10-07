# dev-lab-memory
Continuous AI memory — versioned, survives rebuilds. Start at DEV-PAPERS.md.
- MEMORY.md: long-term facts | MASTER_MAP.md: live system map | SPIDER_MAP.md: visual map
- STORAGE_MAP.md: auto map | sessions/: snapshots | audit.jsonl: call log
- MEGA.md / GITHUB.md / GITLAB.md: the three cloud surfaces | CREDENTIALS.md: key swap runbook | SUSE.md: SUSE/openSUSE MCP
- GMAIL.md (planned): Gmail App Password in /root/.profile via GMAIL_APP_PASSWORD + GMAIL_USER | imap.gmail.com:993
- wiki/: origin post (POST-TUMBLEWEED) + sidebar
Mirrors: private GitHub `digivasserver-ai/dev-lab-memory` + GitLab `digivas.server/dev-lab-memory`.
Sync: map_storage_loop.sh (30min) auto-commits and pushes both; `"save point"` -> savepoint.sh; `"memory sync"` -> memory_sync.sh (verify + repair + push).
