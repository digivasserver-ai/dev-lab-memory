# dev-lab-memory
Continuous AI memory: versioned, survives rebuilds.
- MEMORY.md: long-term facts
- STORAGE_MAP.md: auto storage map (30min)
- sessions/: terminal snapshots + LATEST.md
- audit.jsonl: Nutstore/MCP call audit
Sync: /root/map_storage.sh copies fresh dumps here; commit after each scan.
