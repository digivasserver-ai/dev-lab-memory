trap '' 36
# Read-only bug-hunt reproductions. Every command below targets a mktemp dir.
set -u
CLI=/root/ai_memory_v3/memory_v3.py
PY=$(command -v python3)

fresh() {
  T=$(mktemp -d /tmp/v3bug.XXXXXX)
  export V3_DIR="$T"
  "$PY" "$CLI" reset >/dev/null
  "$PY" "$CLI" seed --count 96 >/dev/null
}

echo '### A: commit accepts lane results from a DIFFERENT cycle (no cycle field check)'
fresh
for i in 0 1 2 3 4 5 6 7; do "$PY" "$CLI" step >/dev/null || exit; done
mkdir -p "$T/lanes"
for k in 0 1 2 3; do "$PY" "$CLI" touch --cycle 0 --lane "$k" --out "$T/lanes/lane.$k.json" >/dev/null; done
echo "lane files now describe cycle 0; committing them as cycle 8 (roundrobin bucket period is 8):"
"$PY" "$CLI" commit --cycle 8 --results "$T/lanes"
"$PY" - <<'PY'
import os, sqlite3
c = sqlite3.connect(os.path.join(os.environ['V3_DIR'], 'v3.db'))
print('touchlog rows for n=8:', c.execute('SELECT n,lane,bucket,hits FROM touchlog WHERE n=8 ORDER BY lane').fetchall())
print('cycle 8 row:', c.execute('SELECT n,phase,prev,touched,strategy FROM cycle WHERE n=8').fetchone())
print('cycle count:', c.execute('SELECT COUNT(*) FROM cycle').fetchone()[0])
PY
echo "verify after stale commit:"
"$PY" "$CLI" verify | tail -3
rm -rf "$T"

echo '### B: verify on a freshly initialised empty DB'
T=$(mktemp -d /tmp/v3bug.XXXXXX); export V3_DIR="$T"; "$PY" "$CLI" init >/dev/null
"$PY" "$CLI" verify; echo "verify rc=$?"
rm -rf "$T"

echo '### C: commit --strategy flag is ignored (strategy derived only from lane files)'
fresh
mkdir -p "$T/lanes"
V3_STRATEGY=roundrobin "$PY" "$CLI" touch --cycle 0 --lane 0 --out "$T/lanes/lane.0.json" >/dev/null
V3_STRATEGY=roundrobin "$PY" "$CLI" touch --cycle 0 --lane 1 --out "$T/lanes/lane.1.json" >/dev/null
V3_STRATEGY=roundrobin "$PY" "$CLI" touch --cycle 0 --lane 2 --out "$T/lanes/lane.2.json" >/dev/null
V3_STRATEGY=roundrobin "$PY" "$CLI" touch --cycle 0 --lane 3 --out "$T/lanes/lane.3.json" >/dev/null
echo "calling: commit --cycle 0 --strategy rosette (env V3_STRATEGY=rosette, files say roundrobin)"
V3_STRATEGY=rosette "$PY" "$CLI" commit --cycle 0 --results "$T/lanes" --strategy rosette
"$PY" - <<'PY'
import os, sqlite3
c = sqlite3.connect(os.path.join(os.environ['V3_DIR'], 'v3.db'))
print('stored cycle.strategy:', c.execute('SELECT strategy,phase FROM cycle WHERE n=0').fetchone())
PY
rm -rf "$T"

echo '### D: stale rev counter (killed between cycle commit and rev commit) silently unanchors early cycles'
fresh
for i in 0 1 2 3 4 5 6; do "$PY" "$CLI" step >/dev/null || exit; done
"$PY" - <<'PY'
import os, sqlite3
c = sqlite3.connect(os.path.join(os.environ['V3_DIR'], 'v3.db'))
c.execute("UPDATE meta SET v='6' WHERE k='rev'"); c.commit()
print('simulated rev after 7 committed cycles:', c.execute("SELECT v FROM meta WHERE k='rev'").fetchone()[0])
PY
"$PY" "$CLI" step >/dev/null; "$PY" "$CLI" step >/dev/null
"$PY" - <<'PY'
import os, sqlite3
c = sqlite3.connect(os.path.join(os.environ['V3_DIR'], 'v3.db'))
print('digests (rev,first_n,last_n):', c.execute('SELECT rev,first_n,last_n FROM digest ORDER BY id').fetchall())
print('cycle numbers present:', [r[0] for r in c.execute('SELECT n FROM cycle ORDER BY n')])
PY
echo "verify:"
"$PY" "$CLI" verify | tail -4
rm -rf "$T"
