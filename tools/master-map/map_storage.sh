#!/bin/bash
# Storage + sessions mapper -> SQLite DB + AI markdown, every 30 min
# DB: /root/storage_map.db  (tables: scans, disks, files, sessions)
# AI dumps: /root/STORAGE_MAP.md, /root/sessions/LATEST.md
# Sessions subfolder: /root/sessions/terminal_<scanid>.md
set -u
DB="/root/storage_map.db"
MD="/root/STORAGE_MAP.md"
SESSDIR="/root/sessions"
PY="/root/.local/share/uv/python/cpython-3.14-linux-aarch64-gnu/bin/python3.14"
if [ ! -x "$PY" ]; then PY="python3"; fi
mkdir -p "$SESSDIR"

DF_TMP=$(mktemp)
df -h > "$DF_TMP" 2>/dev/null || df > "$DF_TMP" 2>/dev/null

# terminal snapshot (shell-side, fast)
TTY_INFO=$(tty 2>/dev/null || echo "no-tty")
WHO_INFO=$(who 2>/dev/null | head -20 || true)
PS_INFO=$(ps -o pid,ppid,tty,args 2>/dev/null | head -30 || ps 2>/dev/null | head -30 || true)
HIST_INFO=$(tail -30 ~/.bash_history 2>/dev/null | /root/.local/share/uv/python/cpython-3.14-linux-aarch64-gnu/bin/python3.14 -c "import sys,re; print(re.sub(r'glpat-[A-Za-z0-9_.-]+','**REDACTED**',re.sub(r'(MEGA_PASSWORD|NUTSTORE_PASS|GITLAB_TOKEN)=.*',r'\1=**REDACTED**',sys.stdin.read())))" || echo "no-history")
export MAP_TTY="$TTY_INFO" MAP_WHO="$WHO_INFO" MAP_PS="$PS_INFO" MAP_HIST="$HIST_INFO"
export MAP_USER="${USER:-root}" MAP_SHELL="${SHELL:-/bin/bash}" MAP_PWD="$(pwd)"

"$PY" - "$DB" "$MD" "$DF_TMP" "$SESSDIR" <<'PYEOF'
import sqlite3, os, sys, datetime, tempfile
def atomic_write(path, text):
    # Signal 36 kills short-lived processes at ~15%; a plain open(path,"w") that dies
    # mid-write leaves a truncated map (the AI reads these on every session load).
    # tmp+os.replace is atomic on the same fs, so the old page always survives intact.
    d = os.path.dirname(path) or "."
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".tmp_", suffix=".md")
    try:
        with os.fdopen(fd, "w") as f:
            f.write(text)
        os.chmod(tmp, 0o644)   # mkstemp is 0600; these are read by the AI on session load
        os.replace(tmp, path)
    except BaseException:
        try: os.unlink(tmp)
        except OSError: pass
        raise
db_path, md_path, df_file, sessdir = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
now = datetime.datetime.now().astimezone()
now_iso = now.isoformat(timespec='seconds')
con = sqlite3.connect(db_path)
cur = con.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS scans(id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT NOT NULL)")
cur.execute("CREATE TABLE IF NOT EXISTS disks(scan_id INTEGER, filesystem TEXT, size TEXT, used TEXT, avail TEXT, use_pct TEXT, mount TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS files(scan_id INTEGER, dir TEXT, name TEXT, path TEXT, size_bytes INTEGER, mtime TEXT)")
cur.execute("""CREATE TABLE IF NOT EXISTS sessions(
 id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT NOT NULL, scan_id INTEGER,
 tty TEXT, user_name TEXT, cwd TEXT, shell TEXT, who TEXT, ps TEXT, terminal_md TEXT)""")
cur.execute("INSERT INTO scans(ts) VALUES(?)", (now_iso,))
scan_id = cur.lastrowid

try:
    with open(df_file) as f: lines = f.read().strip().splitlines()
    for line in lines[1:]:
        p = line.split()
        if len(p) < 6: continue
        cur.execute("INSERT INTO disks VALUES(?,?,?,?,?,?,?)", (scan_id, p[0], p[1], p[2], p[3], p[4], p[5]))
except Exception as e:
    print(f"df parse error: {e}", file=sys.stderr)

SCAN_DIRS = ["/sdcard/Download", "/sdcard", "/root"]
for d in SCAN_DIRS:
    try:
        with os.scandir(d) as it:
            for e in it:
                try:
                    st = e.stat(follow_symlinks=False)
                    cur.execute("INSERT INTO files VALUES(?,?,?,?,?,?)",
                        (scan_id, d, e.name, e.path, st.st_size,
                         datetime.datetime.fromtimestamp(st.st_mtime).astimezone().isoformat(timespec='seconds')))
                except Exception: continue
    except Exception: continue

# opencode recent sessions (best-effort, read-only)
opencode_sess = ""
try:
    ocon = sqlite3.connect("file:/root/.local/share/opencode/opencode.db?mode=ro", uri=True, timeout=5)
    rows = ocon.execute("SELECT id, title, time_updated FROM session ORDER BY time_updated DESC LIMIT 5").fetchall()
    for r in rows: opencode_sess += f"- {r[0]} | {r[1]} | {r[2]}\n"
    ocon.close()
except Exception as e:
    opencode_sess = f"(unreadable: {e})"

tty_i = os.environ.get("MAP_TTY","")
who_i = os.environ.get("MAP_WHO","")
ps_i = os.environ.get("MAP_PS","")
hist_i = os.environ.get("MAP_HIST","")
user_i = os.environ.get("MAP_USER","root")
shell_i = os.environ.get("MAP_SHELL","/bin/bash")
cwd_i = os.environ.get("MAP_PWD","/root")

# terminal .md per session
safe_ts = now.strftime("%Y%m%d_%H%M%S")
tmd = os.path.join(sessdir, f"terminal_{scan_id}_{safe_ts}.md")
buf = []
buf.append(f"# Terminal session scan {scan_id}\n\nTime: {now_iso}\n\n")
buf.append(f"- tty: {tty_i}\n- user: {user_i}\n- shell: {shell_i}\n- cwd: {cwd_i}\n\n")
buf.append("## who\n```\n" + who_i + "\n```\n\n## ps\n```\n" + ps_i + "\n```\n\n")
buf.append("## bash_history tail\n```\n" + hist_i + "\n```\n\n")
buf.append("## opencode recent sessions\n" + (opencode_sess if opencode_sess else "(none)") + "\n")
# Atomic, like the other two pages: a kill mid-write here once left a COMMITTED session
# file at 0 bytes (git object 1625 bytes, worktree 0) - and the next unconditional
# `git add -A` shipped that destruction to both mirrors. Never truncate in place.
atomic_write(tmd, "".join(buf))
cur.execute("INSERT INTO sessions(ts,scan_id,tty,user_name,cwd,shell,who,ps,terminal_md) VALUES(?,?,?,?,?,?,?,?,?)",
    (now_iso, scan_id, tty_i, user_i, cwd_i, shell_i, who_i[:2000], ps_i[:4000], tmd))

# prune: keep last 48 scans + sessions
cur.execute("SELECT id FROM scans ORDER BY id DESC LIMIT -1 OFFSET 48")
old = [r[0] for r in cur.fetchall()]
if old:
    q = ",".join("?"*len(old))
    cur.execute(f"DELETE FROM scans WHERE id IN ({q})", old)
    cur.execute(f"DELETE FROM disks WHERE scan_id IN ({q})", old)
    cur.execute(f"DELETE FROM files WHERE scan_id IN ({q})", old)
    cur.execute(f"DELETE FROM sessions WHERE scan_id IN ({q})", old)
con.commit()

# AI markdowns
disks = cur.execute("SELECT filesystem,size,used,avail,use_pct,mount FROM disks WHERE scan_id=?", (scan_id,)).fetchall()
dl = cur.execute("SELECT name,size_bytes,mtime FROM files WHERE scan_id=? AND dir='/sdcard/Download' ORDER BY name", (scan_id,)).fetchall()
debs = [r for r in dl if r[0].endswith('.deb')]
sess_count = cur.execute("SELECT COUNT(*) FROM sessions").fetchone()[0]
buf = []
buf.append(f"# STORAGE_MAP (auto, every 30min)\n\nUpdated: {now_iso} | scan_id={scan_id}\n\n")
buf.append("## Disks\n\n| fs | size | used | avail | use% | mount |\n|---|---|---|---|---|---|\n")
for fs,size,used,avail,pct,mnt in disks:
    buf.append(f"| {fs} | {size} | {used} | {avail} | {pct} | {mnt} |\n")
buf.append(f"\n## /sdcard/Download ({len(dl)} entries)\n\n")
for name,sz,mt in dl: buf.append(f"- {name} ({sz} bytes, {mt})\n")
buf.append("\n## .deb highlight\n\n")
if debs:
    for name,sz,mt in debs: buf.append(f"- /sdcard/Download/{name} ({sz} bytes, {mt})\n")
else:
    buf.append("- none found\n")
buf.append(f"\n## Sessions\n- total logged in DB: {sess_count}\n- latest terminal_md: {tmd}\n- subfolder: /root/sessions/\n")
buf.append("\n## Notes\n- Nutstore cloud: auth 401, local map only until app password fixed.\n- DB: /root/storage_map.db tables scans/disks/files/sessions\n")
atomic_write(md_path, "".join(buf))
# LATEST.md for AI on load (small)
lat = [f"# LATEST scan {scan_id} @ {now_iso}\n\nterminal: {tmd}\n\n## disks\n"]
for fs,size,used,avail,pct,mnt in disks: lat.append(f"- {mnt}: {used}/{size} ({pct})\n")
lat.append("\n## .deb\n")
for name,sz,mt in debs: lat.append(f"- {name} ({sz})\n")
atomic_write(os.path.join(sessdir, "LATEST.md"), "".join(lat))
con.close()
print(f"scan {scan_id} @ {now_iso} -> {tmd}")
PYEOF
RC=$?
rm -f "$DF_TMP"

# secret redaction: snapshots must never carry tokens/passwords into git
redact_secrets() {
  [ $# -gt 0 ] || return 0
  for rf in "$@"; do
    [ -f "$rf" ] || continue
    sed -i -E 's/glpat-[A-Za-z0-9._-]{8,}/**REDACTED_GL**/g; s/ghp_[A-Za-z0-9]{20,}/**REDACTED_GH**/g; s/github_pat_[A-Za-z0-9_]{20,}/**REDACTED_GH**/g; s/(NUTSTORE_PASS|MEGA_PASSWORD|GITHUB_TOKEN|GITLAB_TOKEN|GH_TOKEN)=[^[:space:]]+/\1=**REDACTED**/g' "$rf"
  done
}
redact_secrets "$MD" "$SESSDIR"/*.md
echo "map_storage: scan done rc=$RC"

# dev-lab-memory sync (versioned, survives rebuilds)
# Every copy is tmp-then-mv. Plain `cp` truncates the destination first, so a kill mid-copy
# leaves the repo copy at 0 bytes while the source is intact - which is exactly how
# sessions/terminal_138 (git object 1625 bytes, worktree 0) happened, and the next
# `git add -A` then committed that destruction to both mirrors.
copy_atomic() {  # copy_atomic <src> <dst>
  _tmp="$2.tmp.$$"
  cp -a "$1" "$_tmp" 2>/dev/null && mv -f "$_tmp" "$2" 2>/dev/null && return 0
  rm -f "$_tmp" 2>/dev/null
  return 1
}
MEMDIR="/root/dev-lab-memory"
copy_atomic /root/STORAGE_MAP.md "$MEMDIR/STORAGE_MAP.md" || true
mkdir -p "$MEMDIR/sessions"
for _f in /root/sessions/*.md; do
  [ -f "$_f" ] || continue
  copy_atomic "$_f" "$MEMDIR/sessions/$(basename "$_f")" || true
done
# Dedupe audit.jsonl, merging the external Nutstore audit log ONLY when it exists.
# DEFECT (2026-11-18): the source list was unconditional, so once that Nutstore file
# disappeared awk exited non-zero AFTER it had already written the tmp file. The `&& mv`
# was then skipped and `|| true` hid it, leaving audit.jsonl.tmp on disk after EVERY pass.
# An auto scan committed it and /root/check_evidence.sh then blocked both mirror pushes
# ("temp-leftover") - four commits sat unpushed and nothing reported it. Build the source
# list from files that actually exist, and never leave the tmp behind on failure.
_audit_srcs=("$MEMDIR/audit.jsonl")
_nutlog="/sdcard/Download/Nutstore-坚果云-Agent-WebMCP-调用审计日志-2026-09-30T18-36-58-490Z.jsonl"
if [ -f "$_nutlog" ]; then _audit_srcs+=("$_nutlog"); fi
if awk '!seen[$0]++' "${_audit_srcs[@]}" > "$MEMDIR/audit.jsonl.tmp" 2>/dev/null; then
  mv -f "$MEMDIR/audit.jsonl.tmp" "$MEMDIR/audit.jsonl"
else
  rm -f "$MEMDIR/audit.jsonl.tmp"
fi
# Commit with the same care the sync scripts use: a kill mid-add leaves .git/index.lock
# behind, and every later add/commit then fails permanently until it is cleared. This was
# the ~18h wedge recorded in MEMORY.md, and this line was one of its sources - it did
# `add -A; commit; || true` with no lock clearing and no rc check.
_git_lock="$MEMDIR/.git/index.lock"
for _t in 1 2 3; do
  if [ -f "$_git_lock" ] && ! pgrep -x git >/dev/null 2>&1 && ! pgrep -f 'git-' >/dev/null 2>&1; then
    rm -f "$_git_lock"
  fi
  if (cd "$MEMDIR" && git add -A >/dev/null 2>&1); then
    _dr=0; git -C "$MEMDIR" diff --cached --quiet; _dr=$?
    if [ "$_dr" -le 1 ]; then
      git -C "$MEMDIR" -c user.name="opencode" -c user.email="digivas.server@gmail.com" \
        commit -qm "auto scan $(date +%Y%m%d_%H%M%S)" >/dev/null 2>&1
      break
    fi
  fi
  [ "$_t" -lt 3 ] && sleep 5
done
