# MEGA reference (AI)
Account: Digivas.server@gmail.com | 1.7G/25G used, 7492 entries (2026-09-30)
SDK: mega.py, requires Python<=3.10 (asyncio.coroutine removed in 3.11+).
Wrapper: /root/mega_cli.py [info|ls] — run with:
  export PATH="/root/.local/bin:$PATH" MEGA_EMAIL="Digivas.server@gmail.com" MEGA_PASSWORD="$MEGA_PASSWORD"
  uv run --with mega.py --python 3.10 python /root/mega_cli.py [info|ls]
Mapper: /root/map_mega.py -> /root/storage_map.db table mega_files(scan_id,ts,mega_key,name,ftype,size)
Latest: scan_id=11, 7492 entries, total 1698422792 bytes.
Env: MEGA_EMAIL/MEGA_PASSWORD in /root/.profile (never commit secrets).
Use for: primary cloud storage (Nutstore parked). Upload memory/backups here on request.
Division of labour: Mega = bytes + backup tarballs (/Tumbleweed-Dev-Lab). GitHub = versioned mirror of this memory repo -> see GITHUB.md + /root/github_sync.sh. Mega copies of the repo were taken 2026-09-30 and contain a since-scrubbed GitLab PAT, so the GitLab token must be rotated.
