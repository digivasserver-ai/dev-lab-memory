# Dev-Lab System — Spider Map (Mermaid mindmap)

Rendered view of `MASTER_MAP.md`. Node = component, leaf = detail. Same data, one hop at a glance.

```mermaid
mindmap
  root((dev-lab<br/>aarch64 openSUSE<br/>proot terminal))
    MEMORY
      MEMORY.md
        long-term facts
        decisions + rules
        credentials refs
      MASTER_MAP.md
        live one-page map
        generator master_map.sh
        run: "master map"
      STORAGE_MAP.md
        auto 30min
        disks + /sdcard/Download
      DEV-PAPERS.md
        LLM entry point
      sessions/
        LATEST.md
        terminal_<scan>.md
      wiki/
        POST-TUMBLEWEED.md
      audit.jsonl
        every call + savepoint
    AUTOMATION
      map_storage.sh
        df ps who history
        writes DB + markdown
        redacts secrets
      map_mega.py
        Mega tree to DB
      map_storage_loop.sh
        30min cadence
        pidfile
      savepoint.sh
        scan commit tag
        tarball + audit
        github sync
      master_map.sh
      github_sync.sh
        check init push tag
        GIT_ASKPASS
        pre-commit secret scan
    STATE
      storage_map.db
        scans 23
        disks 207
        files 1562
        sessions 22
        mega_files 74934
      /root
        scripts + DB
      /sdcard/Download
        terminal-backup-*.tar.gz
      /root/backup
    CLOUD
      Mega
        primary bytes
        1.7G of 25G
        /Tumbleweed-Dev-Lab
        7494 entries
      GitHub
        private mirror
        digivasserver-ai/dev-lab-memory
        master tracks origin
        savepoint tags
        gh 2.102.0 arm64
      GitLab
        planned parked
        needs_auth
      Nutstore
        parked 401
        no X display
        aarch64 dist installed
        JRE SWT cannot start
    SECRETS
      /root/.profile 0600
        MEGA_EMAIL + PASS
        GITHUB_USER + TOKEN
        GITLAB_TOKEN
      opencode.jsonc
        NUTSTORE_PASS
      GUARDS
        mapper redacts
        sync script scans
        git_askpass
        history scrubbed
    OPS
      one-word commands
        Dev-Lab-init
        save point
        master map
      rebuild
        /root/backup/rebuild.sh
      python
        no system python
        bin/python3 to uv 3.10
    OPEN ISSUES
      rotate GitLab PAT
        in old sdcard + Mega tarballs
      GitHub PAT to fine-grained
        pasted in chat
        in opencode session logs
      purge old tarballs
      Nutstore revival
        app password + X server
```

## Backbone (linear view)

```
dev-lab
 ├─ MEMORY      MEMORY.md -> MASTER_MAP.md -> STORAGE_MAP.md -> sessions/ -> wiki/ -> audit.jsonl
 ├─ AUTOMATION  loop(30m) -> map_storage.sh + map_mega.py + master_map.sh -> git -> github_sync.sh
 │               savepoint.sh = scan + commit + tag + tarball + audit + push
 ├─ STATE       storage_map.db(scans,disks,files,sessions,mega_files) + /root + /sdcard + backup
 ├─ CLOUD       Mega(bytes) | GitHub(mirror) | GitLab(parked) | Nutstore(parked)
 ├─ SECRETS     .profile(0600) + opencode.jsonc  <- guarded by redaction + pre-commit scan + GIT_ASKPASS
 ├─ OPS         one-word commands + rebuild.sh + uv python shim
 └─ ISSUES      rotate GitLab PAT | fine-grained GitHub PAT | purge tarballs | Nutstore dead headless
```
