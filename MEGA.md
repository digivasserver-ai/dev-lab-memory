# MEGA reference (AI)
Account: Digivas.server@gmail.com | 1.7G/25G used, 7494 entries (2026-10-03)
SDK: mega.py, requires Python<=3.10 (asyncio.coroutine removed in 3.11+).
Wrapper: /root/mega_cli.py [info|ls] — run with:
  export PATH="/root/.local/bin:$PATH" MEGA_EMAIL="Digivas.server@gmail.com" MEGA_PASSWORD="$MEGA_PASSWORD"
  uv run --with mega.py --python 3.10 python /root/mega_cli.py [info|ls]
Mapper: /root/map_mega.py -> /root/storage_map.db table mega_files(scan_id,ts,mega_key,name,ftype,size)
Retention: mapper keeps only the 2 newest scan_ids (only reader, master_map_probe.py, reads the newest). Insert-only history had grown to 2.7M rows / 179MB by 2026-10-10; pruned to 2 scans + VACUUMed to 3.4MB same day (/root/mega_files_compress.sh; pre-prune backup /root/backups/storage_map.db.bak-20261010-pre-mega-prune). VERIFIED 2026-10-11: held at exactly 2 scan_ids / 14,782 rows / 4.0MB across ~15 overnight scans.
Latest: scan_id=453, 7391 entries, total ~1.36G bytes (2026-10-10).
Env: MEGA_EMAIL/MEGA_PASSWORD in /root/.profile (never commit secrets).
Use for: primary cloud storage (Nutstore parked). Upload memory/backups here on request.
Division of labour: Mega = bytes + backup tarballs (/Tumbleweed-Dev-Lab). GitHub = versioned mirror of this memory repo -> see GITHUB.md + /root/github_sync.sh. Mega copies of the repo were taken 2026-09-30 and contain a since-scrubbed GitLab PAT, so the GitLab token must be rotated.
