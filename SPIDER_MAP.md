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
        origin post, 4.7G media
        + build artifacts
        "where this stands now"
      audit.jsonl
        every call + savepoint
    INTEGRATION
      opencode.jsonc
        instructions 5 always-on
        references 8 on-demand
      memory_sync.sh
        verify + repair
        push both mirrors
      master_map.sh
      loop 30min
        map + mega + push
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
      gitlab_sync.sh
        check init push tag
        GIT_ASKPASS
        pre-commit secret scan
      gitlab_sync.sh
        same contract
        remote name gitlab
        GIT_ASKPASS oauth2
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
        2nd mirror live
        digivas.server/dev-lab-memory
        glab 1.120.0 arm64
        gitlab_sync.sh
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
      Nutstore revival
        app password + X server
      no system python
        uv shim dependency
      chmod not enforced
        proot, perms cosmetic
      opencode.db keeps pasted keys
        accepted, disposable
```

## Backbone (linear view)

```
dev-lab
 ├─ MEMORY      MEMORY.md -> MASTER_MAP.md -> STORAGE_MAP.md -> sessions/ -> wiki/ -> audit.jsonl
 ├─ INTEGRATION opencode.jsonc wiring -> memory_sync.sh (verify/repair/push)
 ├─ AUTOMATION  loop(30m) -> map_storage.sh + map_mega.py + master_map.sh -> git -> github_sync.sh
 │               savepoint.sh = scan + commit + tag + tarball + audit + push
 ├─ STATE       storage_map.db(scans,disks,files,sessions,mega_files) + /root + /sdcard + backup
 ├─ CLOUD       Mega(bytes) | GitHub(mirror) | GitLab(mirror) | Nutstore(parked)
 ├─ SECRETS     .profile + opencode.jsonc + CREDENTIALS.md swap runbook  <- redaction + pre-commit scan + GIT_ASKPASS
 ├─ OPS         one-word commands + rebuild.sh + uv python shim
 └─ ISSUES      Nutstore headless | no system python | chmod cosmetic | keys disposable by policy
```
