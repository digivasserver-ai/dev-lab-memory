trap '' 36
set -u
CLI=/root/ai_memory_v3/memory_v3.py
PY=$(command -v python3)

echo '### E: status "latest root" reports lexicographic MAX(root), not the newest digest'
T=$(mktemp -d /tmp/v3bug.XXXXXX); export V3_DIR="$T"
"$PY" "$CLI" reset >/dev/null; "$PY" "$CLI" seed --count 96 >/dev/null
for i in $(seq 1 30); do "$PY" "$CLI" step >/dev/null || exit; done
"$PY" "$CLI" status | grep -E 'digests|latest root'
"$PY" - <<'PY'
import os, sqlite3
c = sqlite3.connect(os.path.join(os.environ['V3_DIR'], 'v3.db'))
print('actual last digest root:', c.execute('SELECT root FROM digest ORDER BY id DESC LIMIT 1').fetchone()[0])
print('all roots in id order:')
for r in c.execute('SELECT id,root FROM digest ORDER BY id'): print(' ', r)
PY
rm -rf "$T"

echo '### F: T3 trusts the unauthenticated touchlog, not the hashed cycle.buckets'
T=$(mktemp -d /tmp/v3bug.XXXXXX); export V3_DIR="$T"
"$PY" "$CLI" reset >/dev/null; "$PY" "$CLI" seed --count 96 >/dev/null
for i in $(seq 1 8); do "$PY" "$CLI" step >/dev/null || exit; done
echo "before tamper: verify tail"
"$PY" "$CLI" verify | tail -3
"$PY" - <<'PY'
import os, sqlite3
c = sqlite3.connect(os.path.join(os.environ['V3_DIR'], 'v3.db'))
c.execute('DELETE FROM touchlog')
import json
for n in range(8):
    buckets = json.loads(c.execute('SELECT buckets FROM cycle WHERE n=?', (n,)).fetchone()[0])
    for k, b in enumerate(buckets):
        c.execute('INSERT INTO touchlog(n,lane,bucket,hits,ts) VALUES(?,?,?,?,?)', (n, k, b, 0, 1.0))
# fabricate touches for the other 28 buckets that no cycle ever swept
for b in range(32):
    c.execute('INSERT INTO touchlog(n,lane,bucket,hits,ts) VALUES(?,?,?,?,?)', (0, 99, b, 0, 1.0))
c.commit()
PY
echo "after replacing touchlog with fabricated full coverage: verify tail"
"$PY" "$CLI" verify | tail -3
rm -rf "$T"

echo '### G: out-of-order commit inserts a cycle with prev="" and verify catches it (control)'
T=$(mktemp -d /tmp/v3bug.XXXXXX); export V3_DIR="$T"
"$PY" "$CLI" reset >/dev/null; "$PY" "$CLI" seed --count 96 >/dev/null
mkdir -p "$T/lanes"
for k in 0 1 2 3; do "$PY" "$CLI" touch --cycle 5 --lane "$k" --out "$T/lanes/lane.$k.json" >/dev/null; done
"$PY" "$CLI" commit --cycle 5 --results "$T/lanes"
"$PY" "$CLI" verify | grep -E 'FAIL|VERIFY'
rm -rf "$T"
