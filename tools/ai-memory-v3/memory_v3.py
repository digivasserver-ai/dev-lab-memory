#!/usr/bin/env python3
"""AI Memory V3 — phase-rosette scheduler.

The scheduler walks a Kronecker sequence around a 32-bucket ring with drift
alpha = 1/phi. Four lanes sweep one bucket each per cycle, so 4/32 of memory
is revisited per cycle and the *set* rotates irrationally. Over time every
bucket is revisited, no bucket is starved, and no periodic ingestion pattern
can alias into permanent neglect.

Storage: SQLite (WAL). Every cycle appends a hash-chained row; every 8
revolutions (REVS_PER_DIGEST) the 8 cycle hashes are folded into a Merkle
root — that root is the thing you commit, mirror and timestamp, never the
raw heartbeats.

Invariants (see `verify`):
  T1 cycle chain recomputes and links          (tamper)
  T2 cycle numbers monotone, phases correct    (rollback / drift)
  T3 every bucket revisited, max gap bounded   (starvation)
  T4 digest recomputes from cycle hashes       (digest tamper)
"""

import argparse
import hashlib
import json
import math
import os
import sqlite3
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rosette as R

BASE = Path(os.environ.get("V3_DIR", "/root/ai_memory_v3"))
DB = BASE / "v3.db"
LANE_DIR = BASE / "lanes"

TAG_CYCLE = b"\x03"
TAG_MERKLE = b"\x05"

STRATEGIES = ("roundrobin", "rosette")
HALF_LIFE = float(os.environ.get("V3_HALF_LIFE", 6 * 3600.0))  # seconds

# 2026-11-28: round-robin is the memory default (measured ratio 1.00 vs
# rosette 1.75 over 4096 cycles). The rosette is kept for the physical patrol,
# where an irregular gap is a security property -- see V3-BLUEPRINT.md D1/D2.
DEFAULT_STRATEGY = os.environ.get("V3_STRATEGY", "roundrobin").lower()
if DEFAULT_STRATEGY not in STRATEGIES:
    raise SystemExit(f"V3_STRATEGY must be one of {STRATEGIES}, got {DEFAULT_STRATEGY!r}")


# --- primitives ------------------------------------------------------------

def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def atomic_write(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix="." + path.name + ".")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def bucket_for(mem_id):
    return int(sha(mem_id.encode())[:8], 16) % R.SLOTS


def strategy_of(args=None):
    """CLI flag wins over env; env wins over the round-robin default."""
    s = (getattr(args, "strategy", None) or DEFAULT_STRATEGY).lower()
    if s not in STRATEGIES:
        raise ValueError(f"unknown strategy {s!r}; expected {STRATEGIES}")
    return s


def sweep_bucket(n, lane, strategy):
    """Bucket lane `lane` touches on cycle `n` under `strategy`."""
    if strategy == "roundrobin":
        return (R.LANES * n + lane) % R.SLOTS
    return R.bucket(n, lane)


def phase_for(n, strategy):
    """The global phase recorded in the cycle chain."""
    if strategy == "roundrobin":
        return (R.LANES * n % R.SLOTS) / R.SLOTS
    return R.phase(n)


def lane_phase_for(n, lane, strategy):
    if strategy == "roundrobin":
        return sweep_bucket(n, lane, strategy) / R.SLOTS
    return R.lane_phase(n, lane)


def merkle(hashes):
    """Binary Merkle root over hex digests. Duplicates the last if odd."""
    if not hashes:
        return sha(b"")
    layer = [bytes.fromhex(h) for h in hashes]
    while len(layer) > 1:
        if len(layer) % 2:
            layer.append(layer[-1])
        layer = [hashlib.sha256(TAG_MERKLE + layer[i] + layer[i + 1]).digest()
                 for i in range(0, len(layer), 2)]
    return layer[0].hex()


# --- schema ----------------------------------------------------------------

SCHEMA = """
CREATE TABLE IF NOT EXISTS mem(
  id          TEXT PRIMARY KEY,
  bucket      INTEGER NOT NULL,
  body        TEXT NOT NULL,
  confidence  REAL NOT NULL,
  created_at  REAL NOT NULL,
  last_touch  REAL,
  touches     INTEGER NOT NULL DEFAULT 0,
  staleness   REAL NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS mem_bucket ON mem(bucket);

CREATE TABLE IF NOT EXISTS cycle(
  n        INTEGER PRIMARY KEY,
  phase    REAL NOT NULL,
  prev     TEXT,
  hash     TEXT NOT NULL,
  touched  INTEGER NOT NULL,
  buckets  TEXT NOT NULL,
  ts       REAL NOT NULL,
  strategy TEXT NOT NULL DEFAULT 'roundrobin'
);

CREATE TABLE IF NOT EXISTS touchlog(
  id      INTEGER PRIMARY KEY AUTOINCREMENT,
  n       INTEGER NOT NULL,
  lane    INTEGER NOT NULL,
  bucket  INTEGER NOT NULL,
  hits    INTEGER NOT NULL,
  ts      REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS tl_bucket ON touchlog(bucket);

CREATE TABLE IF NOT EXISTS digest(
  id      INTEGER PRIMARY KEY AUTOINCREMENT,
  rev     INTEGER NOT NULL,
  first_n INTEGER NOT NULL,
  last_n  INTEGER NOT NULL,
  root    TEXT NOT NULL,
  ts      REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT);
"""


def db(ro=False):
    BASE.mkdir(parents=True, exist_ok=True)
    if ro:
        return sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=10)
    c = sqlite3.connect(DB, timeout=15)
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("PRAGMA synchronous=NORMAL")
    return c


def init_db():
    c = db()
    c.executescript(SCHEMA)
    # Migration: the 2026-11-28 prototype ran with the rosette. Tag those
    # historical rows as rosette so T2 verifies them with the right phase
    # function instead of failing against the new round-robin default.
    cols = [r[1] for r in c.execute("PRAGMA table_info(cycle)")]
    if "strategy" not in cols:
        c.execute("ALTER TABLE cycle ADD COLUMN strategy TEXT NOT NULL "
                  "DEFAULT 'roundrobin'")
        n = c.execute("SELECT COUNT(*) FROM cycle").fetchone()[0]
        if n and not get_meta(c, "strategy_migrated"):
            c.execute("UPDATE cycle SET strategy='rosette'")
            set_meta(c, "strategy_migrated", 1)
            # Those rows were hashed before `strategy` entered the payload.
            # T1 must recompute them with the old shape or the whole legacy
            # chain fails -- which is exactly what happened on first migration.
            set_meta(c, "legacy_cycles", n)
    c.commit()
    c.close()


def get_meta(c, k, default=None):
    row = c.execute("SELECT v FROM meta WHERE k=?", (k,)).fetchone()
    return row[0] if row else default


def set_meta(c, k, v):
    c.execute("INSERT INTO meta(k,v) VALUES(?,?) "
              "ON CONFLICT(k) DO UPDATE SET v=excluded.v", (k, str(v)))


# --- commands --------------------------------------------------------------

def cmd_init(args):
    init_db()
    c = db()
    n_cycle = c.execute("SELECT COALESCE(MAX(n),-1)+1 FROM cycle").fetchone()[0]
    n_mem = c.execute("SELECT COUNT(*) FROM mem").fetchone()[0]
    c.close()
    print(f"v3 initialised at {DB}")
    print(f"  next cycle : {n_cycle}")
    print(f"  memories   : {n_mem}")
    return 0


def cmd_seed(args):
    """Insert synthetic memories so the scheduler has something to touch."""
    init_db()
    c = db()
    now = time.time()
    cats = ["observation", "correction", "goal", "link", "event"]
    added = 0
    for i in range(args.count):
        body = canon({
            "cat": cats[i % len(cats)],
            "text": f"synthetic memory {i}",
            "site": f"site-{i % 3:02d}",
        }).decode()
        mid = sha(body.encode())
        try:
            c.execute("INSERT INTO mem(id,bucket,body,confidence,created_at) "
                      "VALUES(?,?,?,?,?)",
                      (mid, bucket_for(mid), body, 0.7 + (i % 30) / 100.0, now))
            added += 1
        except sqlite3.IntegrityError:
            pass
    c.commit()
    n = c.execute("SELECT COUNT(*) FROM mem").fetchone()[0]
    c.close()
    print(f"seeded {added} (total {n})")
    return 0


def cmd_next(args):
    init_db()
    c = db(ro=True)
    n = c.execute("SELECT COALESCE(MAX(n),-1)+1 FROM cycle").fetchone()[0]
    c.close()
    print(n)
    return 0


def cmd_touch(args):
    """One lane's work for one cycle. Read-only; writes a result file."""
    n, lane = args.cycle, args.lane
    strategy = strategy_of(args)
    b = sweep_bucket(n, lane, strategy)
    now = time.time()
    c = db(ro=True)
    rows = c.execute("SELECT id, confidence, created_at, last_touch FROM mem "
                     "WHERE bucket=?", (b,)).fetchall()
    c.close()
    hits = []
    for mid, conf, created, last in rows:
        ref = last if last else created
        age = max(0.0, now - ref)
        hits.append({
            "id": mid,
            "staleness": round(age / (age + HALF_LIFE), 6) if age else 0.0,
        })
    result = {
        "cycle": n,
        "lane": lane,
        "bucket": b,
        "strategy": strategy,
        "phase": lane_phase_for(n, lane, strategy),
        "hits": hits,
        "ts": now,
    }
    out = Path(args.out)
    atomic_write(out, canon(result) + b"\n")
    print(json.dumps({"cycle": n, "lane": lane, "bucket": b,
                      "strategy": strategy, "hits": len(hits)}))
    return 0


def cmd_commit(args):
    """Fold all lane results into ONE transaction (cycle + rev + digest).

    DEFECT-A: the cycle used to be committed first and the rev counter in a
    SECOND commit. A signal-36 kill in that gap left a cycle with a stale rev,
    shifting every later Merkle window and leaving early cycles outside every
    digest -- while VERIFY OK still printed. SQLite rolls the whole transaction
    back on a kill, so a retry sees the same `next` and stays anchored.
    """
    n = args.cycle
    resdir = Path(args.results)
    lanes = []
    for k in range(R.LANES):
        p = resdir / f"lane.{k}.json"
        if not p.exists():
            print(f"missing lane result {p}", file=sys.stderr)
            return 2
        lanes.append(json.loads(p.read_text()))

    # DEFECT-B: a lane file records the cycle it was produced for. Under
    # round-robin the bucket repeats every 8 cycles, so bucket validation
    # alone would happily fold cycle-0 results into cycle 8.
    for k, r in enumerate(lanes):
        if r.get("cycle") != n:
            print(f"stale lane result: lane {k} says cycle {r.get('cycle')}, "
                  f"expected {n}", file=sys.stderr)
            return 2
        if r.get("lane") != k:
            print(f"lane result mismatch: file for lane {k} says lane "
                  f"{r.get('lane')}", file=sys.stderr)
            return 2

    strategies = {r.get("strategy", DEFAULT_STRATEGY) for r in lanes}
    if len(strategies) != 1:
        print(f"lane strategies disagree: {sorted(strategies)}", file=sys.stderr)
        return 2
    strategy = strategies.pop()
    if strategy not in STRATEGIES:
        print(f"unknown lane strategy {strategy!r}", file=sys.stderr)
        return 2
    # DEFECT-F: --strategy was parsed but ignored; the lane files won silently.
    expected = strategy_of(args)
    if strategy != expected:
        print(f"strategy mismatch: lane files say {strategy}, "
              f"requested {expected}", file=sys.stderr)
        return 2
    for r in lanes:
        want = sweep_bucket(n, r["lane"], strategy)
        if r["bucket"] != want:
            print(f"stale lane result: lane {r['lane']} says bucket "
                  f"{r['bucket']}, expected {want}", file=sys.stderr)
            return 2

    now = time.time()
    c = db()
    try:
        c.execute("BEGIN IMMEDIATE")
        next_n = c.execute("SELECT COALESCE(MAX(n),-1)+1 FROM cycle").fetchone()[0]
        if n != next_n:
            print(f"non-monotone commit: cycle {n}, expected {next_n}",
                  file=sys.stderr)
            c.rollback()
            return 2
        prev_row = c.execute("SELECT hash FROM cycle WHERE n=?", (n - 1,)).fetchone()
        prev = prev_row[0] if prev_row else ""

        touched = 0
        for r in lanes:
            for h in r["hits"]:
                c.execute("UPDATE mem SET last_touch=?, touches=touches+1, "
                          "staleness=? WHERE id=?",
                          (now, h["staleness"], h["id"]))
                touched += 1
            c.execute("INSERT INTO touchlog(n,lane,bucket,hits,ts) VALUES(?,?,?,?,?)",
                      (n, r["lane"], r["bucket"], len(r["hits"]), now))

        payload = {
            "n": n,
            "phase": round(phase_for(n, strategy), 12),
            "buckets": sorted(r["bucket"] for r in lanes),
            "touched": touched,
            "strategy": strategy,
        }
        h = sha(TAG_CYCLE + bytes.fromhex(prev or "") + canon(payload))
        c.execute("INSERT INTO cycle(n,phase,prev,hash,touched,buckets,ts,strategy) "
                  "VALUES(?,?,?,?,?,?,?,?)",
                  (n, payload["phase"], prev, h, touched,
                   json.dumps(payload["buckets"]), now, strategy))

        rev = int(get_meta(c, "rev", "0")) + 1
        root = None
        first = None
        if rev >= R.REVS_PER_DIGEST:
            rows = c.execute("SELECT hash FROM cycle ORDER BY n DESC LIMIT ?",
                             (R.REVS_PER_DIGEST,)).fetchall()
            hashes = [r[0] for r in reversed(rows)]
            root = merkle(hashes)
            first = c.execute("SELECT MIN(n) FROM (SELECT n FROM cycle ORDER BY n DESC "
                              "LIMIT ?)", (R.REVS_PER_DIGEST,)).fetchone()[0]
            c.execute("INSERT INTO digest(rev,first_n,last_n,root,ts) VALUES(?,?,?,?,?)",
                      (rev, first, n, root, now))
            set_meta(c, "rev", 0)
        else:
            set_meta(c, "rev", rev)
        c.commit()  # ONE commit: a kill cannot split cycle, rev and digest
        if root is not None:
            print(json.dumps({"cycle": n, "hash": h, "digest": root,
                              "range": [first, n]}))
        else:
            print(json.dumps({"cycle": n, "hash": h, "rev": rev}))
    finally:
        c.close()
    return 0


def cmd_step(args):
    """One full cycle in-process: no spawns. For tests and cheap hosts."""
    init_db()
    c = db(ro=True)
    n = c.execute("SELECT COALESCE(MAX(n),-1)+1 FROM cycle").fetchone()[0]
    c.close()
    LANE_DIR.mkdir(parents=True, exist_ok=True)
    strategy = strategy_of(args)
    for k in range(R.LANES):
        ns = argparse.Namespace(cycle=n, lane=k,
                                out=str(LANE_DIR / f"lane.{k}.json"),
                                strategy=strategy)
        cmd_touch(ns)
    # DEFECT-F: cmd_commit validates the requested strategy against the lane
    # files. Forward it, or `step --strategy rosette` would go red here.
    return cmd_commit(argparse.Namespace(cycle=n, results=str(LANE_DIR),
                                          strategy=strategy))


def cmd_status(args):
    init_db()
    c = db(ro=True)
    n_cycle = c.execute("SELECT COUNT(*) FROM cycle").fetchone()[0]
    n_mem = c.execute("SELECT COUNT(*) FROM mem").fetchone()[0]
    rev = get_meta(c, "rev", "0")
    last = c.execute("SELECT n, hash, touched FROM cycle ORDER BY n DESC LIMIT 1").fetchone()
    # DEFECT-C/E: coverage comes from the hashed cycle.buckets (not the
    # unauthenticated touchlog), and "latest root" is the newest digest by
    # insertion order, not the lexicographic MAX(root).
    touched_buckets = len({b for (bs,) in c.execute("SELECT buckets FROM cycle")
                           for b in json.loads(bs)})
    stale = c.execute("SELECT AVG(staleness), MAX(staleness), AVG(touches) FROM mem").fetchone()
    dig_n = c.execute("SELECT COUNT(*) FROM digest").fetchone()[0]
    dig_root = c.execute("SELECT root FROM digest ORDER BY id DESC LIMIT 1").fetchone()
    mix = c.execute("SELECT strategy, COUNT(*) FROM cycle GROUP BY strategy "
                    "ORDER BY strategy").fetchall()
    c.close()

    print(f"AI Memory V3 — {DB}")
    print(f"  cycles        : {n_cycle}")
    print(f"  strategies    : " + (", ".join(f"{s}={n}" for s, n in mix) or "-"))
    print(f"  default       : {DEFAULT_STRATEGY}")
    print(f"  memories      : {n_mem}")
    print(f"  rev counter   : {rev}/{R.REVS_PER_DIGEST}")
    print(f"  buckets seen  : {touched_buckets}/{R.SLOTS}")
    print(f"  last cycle    : {last[0] if last else '-'}")
    print(f"  last hash     : {(last[1][:16] + '…') if last else '-'}")
    print(f"  mean staleness: {stale[0] or 0:.3f}")
    print(f"  max staleness : {stale[1] or 0:.3f}")
    print(f"  mean touches  : {stale[2] or 0:.1f}")
    print(f"  digests       : {dig_n}")
    root = dig_root[0] if dig_root else None
    print(f"  latest root   : {(root[:32] + '…') if root else '-'}")
    return 0


def cmd_verify(args):
    init_db()
    c = db(ro=True)
    fails = []

    def check(name, cond, detail=""):
        print(f"  [{'PASS' if cond else 'FAIL'}] {name}{('  ' + detail) if detail else ''}")
        if not cond:
            fails.append(name)

    print("T1  cycle chain")
    rows = c.execute("SELECT n,phase,prev,hash,touched,buckets,strategy FROM cycle "
                     "ORDER BY n").fetchall()
    prev = ""
    chain_ok = True
    for n, ph, pv, h, touched, buckets, strategy in rows:
        base = {"n": n, "phase": ph, "buckets": json.loads(buckets),
                "touched": touched}
        chain = bytes.fromhex(prev or "")
        new = sha(TAG_CYCLE + chain + canon(dict(base, strategy=strategy)))
        # Rows written before the strategy field existed verify with the old
        # shape. Accept either FORMAT, never a wrong HASH: a tampered row fails
        # both, and the old-format fallback cannot be forged by editing only
        # the strategy column (T2 re-derives the phase from that same column).
        old = sha(TAG_CYCLE + chain + canon(base))
        if h not in (new, old) or (pv or "") != prev:
            chain_ok = False
            break
        prev = h
    check(f"chain recomputes over {len(rows)} cycles", chain_ok)

    print("T2  monotone cycles + correct phase")
    ns = [r[0] for r in rows]
    check("cycle numbers are 0..n-1 contiguous", ns == list(range(len(ns))))
    phase_ok = all(abs(r[1] - phase_for(r[0], r[6])) < 1e-9 for r in rows)
    check("every stored phase matches its cycle's strategy", phase_ok)

    print("T3  starvation")
    strategies = [r[6] for r in rows]
    if not rows:
        # DEFECT-D: an empty DB has nothing to starve; init;verify is clean.
        print("  [PASS] no cycles yet - starvation checks deferred")
    else:
        # DEFECT-C: coverage MUST come from the hashed cycle.buckets. The old
        # T3 read touchlog, which anyone could edit to fabricate full coverage
        # while VERIFY OK still printed. rows are ORDER BY n.
        seq = [json.loads(r[5]) for r in rows]
        whole = R.stats(seq, R.SLOTS)
        check("every bucket touched at least once", whole["starved"] == 0,
              f"{R.SLOTS - whole['starved']}/{R.SLOTS}")
        # DEFECT-E: a mixed chain has a one-off transition gap between
        # schedulers, so the 2.5x bound applies per contiguous run, not across
        # the whole chain.
        for run in R.stats_by_run(seq, strategies, R.SLOTS):
            st = run["stats"]
            check(f"max gap within 2.5x mean [{run['strategy']} "
                  f"cycles {run['start']}-{run['end']}]",
                  st["ratio"] <= 2.5,
                  f"max={st['max']} mean={st['mean']:.2f} ratio={st['ratio']:.2f}")
        cross = R.cross_run_gaps(seq, strategies, R.SLOTS)
        if cross:
            worst = max(cross, key=lambda x: x[3])
            print(f"  [INFO] {len(cross)} cross-strategy gap(s); max {worst[3]} cycles "
                  f"on bucket {worst[0]} ({worst[1]}->{worst[2]}) - reported, not "
                  f"charged to either scheduler")
        # touchlog is diagnostic only: it must agree with the authenticated
        # buckets, but it can never be the source of the coverage verdict.
        tl_by = {}
        for n, b in c.execute("SELECT n,bucket FROM touchlog ORDER BY n"):
            tl_by.setdefault(n, set()).add(b)
        mism = [n for n in range(len(seq)) if tl_by.get(n, set()) != set(seq[n])]
        check("touchlog agrees with hashed cycle buckets", not mism,
              f"{len(mism)} disagreeing cycle(s)" + (f" (first n={mism[0]})" if mism else ""))

    print("T4  digests")
    digs = c.execute("SELECT first_n,last_n,root FROM digest ORDER BY id").fetchall()
    d_ok = True
    for first, last, root in digs:
        hs = [r[0] for r in c.execute(
            "SELECT hash FROM cycle WHERE n BETWEEN ? AND ? ORDER BY n", (first, last))]
        if len(hs) != R.REVS_PER_DIGEST or merkle(hs) != root:
            d_ok = False
            break
    check(f"{len(digs)} digest(s) recompute", d_ok)

    # DEFECT-A: verifying the digests that exist is not enough -- every cycle
    # must be inside one. A kill between the old two commits shifted rev and
    # left early cycles outside every digest while T4 still said OK. Windows
    # must tile from n=0; only the still-filling trailing window may be bare.
    if digs:
        cursor = 0
        tile_ok = True
        problem = None
        for first, last, _ in digs:
            if first != cursor:
                problem = f"digest starts at n={first}, expected {cursor}"
                tile_ok = False
                break
            if last - first + 1 != R.REVS_PER_DIGEST:
                problem = (f"digest {first}..{last} is not a full "
                           f"{R.REVS_PER_DIGEST}-cycle window")
                tile_ok = False
                break
            cursor = last + 1
        trailing = (ns[-1] - cursor + 1) if ns and ns[-1] >= cursor else 0
        if trailing >= R.REVS_PER_DIGEST:
            problem = f"{trailing} trailing cycles exceed one window"
            tile_ok = False
        detail = problem or (f"anchored 0..{cursor - 1}, "
                             f"{trailing} unanchored trailing cycle(s)")
    else:
        trailing = len(ns)
        tile_ok = trailing < R.REVS_PER_DIGEST
        detail = (f"no digests; {trailing} cycle(s) awaiting first window")
    check("digest ranges tile every cycle with no gaps", tile_ok, detail)

    c.close()
    print()
    if fails:
        print(f"VERIFY FAILED: {fails}")
        return 1
    print("VERIFY OK")
    return 0


def cmd_digest(args):
    init_db()
    c = db(ro=True)
    rows = c.execute("SELECT n,hash FROM cycle ORDER BY n").fetchall()
    if not rows:
        print("no cycles")
        return 1
    hs = [r[1] for r in rows[-R.REVS_PER_DIGEST:]]
    root = merkle(hs)
    print(json.dumps({
        "cycles": len(rows),
        "range": [rows[-len(hs)][0], rows[-1][0]],
        "root": root,
        "sha256": root,
        "note": "this is the value to commit, mirror and OTS-anchor",
    }, indent=2))
    return 0


def cmd_reset(args):
    for p in (DB, Path(str(DB) + "-wal"), Path(str(DB) + "-shm")):
        try:
            os.unlink(p)
        except FileNotFoundError:
            pass
    init_db()
    print("reset")
    return 0


# --- cli -------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(prog="memory_v3")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init").set_defaults(fn=cmd_init)

    p = sub.add_parser("seed"); p.add_argument("--count", type=int, default=200)
    p.set_defaults(fn=cmd_seed)

    sub.add_parser("next").set_defaults(fn=cmd_next)

    p = sub.add_parser("touch")
    p.add_argument("--cycle", type=int, required=True)
    p.add_argument("--lane", type=int, required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--strategy", choices=STRATEGIES, default=None)
    p.set_defaults(fn=cmd_touch)

    p = sub.add_parser("commit")
    p.add_argument("--cycle", type=int, required=True)
    p.add_argument("--results", required=True)
    p.add_argument("--strategy", choices=STRATEGIES, default=None)
    p.set_defaults(fn=cmd_commit)

    p = sub.add_parser("step")
    p.add_argument("--strategy", choices=STRATEGIES, default=None)
    p.set_defaults(fn=cmd_step)
    sub.add_parser("status").set_defaults(fn=cmd_status)
    sub.add_parser("verify").set_defaults(fn=cmd_verify)
    sub.add_parser("digest").set_defaults(fn=cmd_digest)
    sub.add_parser("reset").set_defaults(fn=cmd_reset)

    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
