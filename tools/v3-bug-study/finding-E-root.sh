trap '' 36
# Finding E: status "latest root" uses lexicographic MAX(root), not newest digest.
set -u
CLI=/root/ai_memory_v3/memory_v3.py
PY=/root/bin/python3
T=$(mktemp -d /tmp/v3bug-root.XXXXXX)
export V3_DIR="$T"
"$PY" "$CLI" init >/dev/null
"$PY" - <<'PY'
import os, sqlite3
c=sqlite3.connect(os.path.join(os.environ['V3_DIR'],'v3.db'))
c.execute("INSERT INTO digest(rev,first_n,last_n,root,ts) VALUES(1,0,7,?,1)", ('ffffffff'+'0'*56,))
c.execute("INSERT INTO digest(rev,first_n,last_n,root,ts) VALUES(2,8,15,?,2)", ('00000000'+'f'*56,))
c.commit()
PY
echo "status reports:"; "$PY" "$CLI" status | grep -E 'digests|latest root'
echo "actual newest (id=2) starts: 00000000"
rm -rf "$T"
