#!/usr/bin/env python3
"""Strategy conformance for AI Memory V3. Run after any scheduler change.

Uses a temporary V3_DIR so the prototype database is never touched.
"""
import argparse
import json
import os
import sqlite3
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rosette as R
import memory_v3 as M

FAILS = []


def check(name, cond, detail=""):
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}{('  ' + detail) if detail else ''}")
    if not cond:
        FAILS.append(name)


def cli(env, *args):
    p = subprocess.run([sys.executable, str(HERE / "memory_v3.py"), *args],
                       env=env, capture_output=True, text=True)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


def step_retry(env):
    """Signal 36 kills ~10-15% of short-lived processes; retry in the PARENT."""
    for _ in range(3):
        rc, out, err = cli(env, "step")
        if rc == 0:
            return rc, out, err
    return rc, out, err


def main():
    print("=" * 70)
    print("V3 strategy conformance")
    print("=" * 70)

    print("\n1. round-robin default")
    check("default strategy is roundrobin", M.DEFAULT_STRATEGY == "roundrobin",
          M.DEFAULT_STRATEGY)
    check("roundrobin buckets are (4n+lane) mod 32",
          all(M.sweep_bucket(n, k, "roundrobin") == (4 * n + k) % 32
              for n in range(64) for k in range(4)))
    seq = [[M.sweep_bucket(n, k, "roundrobin") for k in range(4)]
           for n in range(4096)]
    s = R.stats(seq, 32)
    check("roundrobin max gap == 8", s["max"] == 8, f"max={s['max']} ratio={s['ratio']}")
    check("roundrobin starves nothing", s["starved"] == 0)

    print("\n2. rosette remains selectable")
    check("rosette matches rosette.py",
          all(M.sweep_bucket(n, k, "rosette") == R.bucket(n, k)
              for n in range(64) for k in range(4)))

    print("\n3. fresh round-robin database")
    tmp = Path(tempfile.mkdtemp(prefix="v3test-"))
    try:
        env = dict(os.environ, V3_DIR=str(tmp), V3_STRATEGY="roundrobin",
                   V3_HALF_LIFE="21600")
        rc, out, err = cli(env, "reset")
        check("reset", rc == 0, err)
        rc, out, err = cli(env, "seed", "--count", "96")
        check("seed", rc == 0, err)
        for i in range(8):
            rc, out, err = step_retry(env)
            if rc != 0:
                break
        check("8 steps cover all 32 buckets", rc == 0, err)
        rc, out, err = cli(env, "verify")
        check("verify fresh roundrobin db", rc == 0 and "VERIFY OK" in out,
              out.splitlines()[-1] if out else err)
        rc, out, err = cli(env, "status")
        check("status reports roundrobin", "roundrobin=8" in out,
              next((l.strip() for l in out.splitlines() if "strategies" in l), ""))

        print("\n4. mixed strategy chain verifies per-row")
        env2 = dict(env, V3_STRATEGY="rosette")
        rc, out, err = cli(env2, "step")
        check("rosette step into same db", rc == 0, err)
        rc, out, err = cli(env, "verify")
        check("mixed chain verifies", rc == 0 and "VERIFY OK" in out,
              out.splitlines()[-1] if out else err)

        print("\n5. legacy rosette chain migrates without breaking T1")
        old = Path(tempfile.mkdtemp(prefix="v3legacy-"))
        try:
            c = sqlite3.connect(old / "v3.db")
            c.executescript("""
              CREATE TABLE cycle(n INTEGER PRIMARY KEY, phase REAL NOT NULL,
                prev TEXT, hash TEXT NOT NULL, touched INTEGER NOT NULL,
                buckets TEXT NOT NULL, ts REAL NOT NULL);
              CREATE TABLE touchlog(id INTEGER PRIMARY KEY AUTOINCREMENT,
                n INTEGER NOT NULL, lane INTEGER NOT NULL,
                bucket INTEGER NOT NULL, hits INTEGER NOT NULL, ts REAL NOT NULL);
              CREATE TABLE meta(k TEXT PRIMARY KEY, v TEXT);
              CREATE TABLE digest(id INTEGER PRIMARY KEY AUTOINCREMENT,
                rev INTEGER NOT NULL, first_n INTEGER NOT NULL,
                last_n INTEGER NOT NULL, root TEXT NOT NULL, ts REAL NOT NULL);
            """)
            now = 1700000000.0
            prev = ""
            hashes = []
            for n in range(60):  # rosette needs >32 cycles to touch all buckets
                buckets = [R.bucket(n, k) for k in range(4)]
                payload = {"n": n, "phase": round(R.phase(n), 12),
                           "buckets": buckets, "touched": 0}
                h = M.sha(M.TAG_CYCLE + bytes.fromhex(prev or "")
                          + M.canon(payload))
                c.execute("INSERT INTO cycle VALUES(?,?,?,?,?,?,?)",
                          (n, payload["phase"], prev, h, 0,
                           json.dumps(buckets), now))
                for k, b in enumerate(buckets):
                    c.execute("INSERT INTO touchlog(n,lane,bucket,hits,ts) "
                              "VALUES(?,?,?,?,?)", (n, k, b, 0, now))
                hashes.append(h)
                prev = h
            # Anchor the first 56 cycles (7 full windows); the last 4 are the
            # still-filling trailing window that T4 explicitly permits.
            for i in range(0, 56, R.REVS_PER_DIGEST):
                hs = hashes[i:i + R.REVS_PER_DIGEST]
                c.execute("INSERT INTO digest(rev,first_n,last_n,root,ts) "
                          "VALUES(?,?,?,?,?)",
                          (R.REVS_PER_DIGEST, i, i + len(hs) - 1,
                           M.merkle(hs), now))
            c.commit()
            c.close()
            env3 = dict(env, V3_DIR=str(old), V3_STRATEGY="rosette")
            rc, out, err = cli(env3, "verify")
            check("legacy chain verifies after migration",
                  rc == 0 and "VERIFY OK" in out,
                  out.splitlines()[-1] if out else err)
        finally:
            shutil.rmtree(old, ignore_errors=True)

        print("\n6. strategy switch: T3 per run, transition gap reported")
        trans = Path(tempfile.mkdtemp(prefix="v3switch-"))
        try:
            env4 = dict(os.environ, V3_DIR=str(trans), V3_STRATEGY="rosette",
                        V3_HALF_LIFE="21600")
            rc, out, err = cli(env4, "reset")
            check("switch reset", rc == 0, err)
            rc, out, err = cli(env4, "seed", "--count", "300")
            check("switch seed", rc == 0, err)
            for _ in range(60):
                rc, out, err = step_retry(env4)
                if rc != 0:
                    break
            check("60 rosette steps", rc == 0, err)
            env5 = dict(env4, V3_STRATEGY="roundrobin")
            for _ in range(16):
                rc, out, err = step_retry(env5)
                if rc != 0:
                    break
            check("16 roundrobin steps", rc == 0, err)
            rc, out, err = cli(env4, "verify")
            check("mixed chain verifies after strategy switch",
                  rc == 0 and "VERIFY OK" in out,
                  out.splitlines()[-1] if out else err)
            check("cross-strategy gap reported explicitly",
                  "cross-strategy gap(s)" in out)
        finally:
            shutil.rmtree(trans, ignore_errors=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("\n7. tamper / negative cases (V3-BUG-STUDY findings A-F)")
    neg = Path(tempfile.mkdtemp(prefix="v3neg-"))
    try:
        def new_db(tag, steps=8, strat="roundrobin"):
            e = dict(os.environ, V3_DIR=str(neg / tag), V3_STRATEGY=strat,
                     V3_HALF_LIFE="21600")
            cli(e, "reset")
            cli(e, "seed", "--count", "96")
            for _ in range(steps):
                r = step_retry(e)
                if r[0] != 0:
                    return e, r
            return e, (0, "", "")

        def lanes_for(e, n, tag, strat=None):
            d = neg / tag
            d.mkdir(parents=True, exist_ok=True)
            for k in range(4):
                args = ["touch", "--cycle", str(n), "--lane", str(k),
                        "--out", str(d / f"lane.{k}.json")]
                if strat:
                    args += ["--strategy", strat]
                cli(e, *args)
            return d

        e, r = new_db("stale-rev")
        check("stale-rev setup", r[0] == 0, r[2])
        c = sqlite3.connect(neg / "stale-rev" / "v3.db")
        c.execute("UPDATE meta SET v='7' WHERE k='rev'")  # killed-between-commits
        c.commit(); c.close()
        rc, out, err = step_retry(e)
        check("step after simulated stale rev", rc == 0, err)
        rc, out, err = cli(e, "verify")
        check("stale rev unanchors a cycle and verify FAILS",
              rc != 0 and "digest ranges tile" in out,
              out.splitlines()[-1] if out else err)

        e, r = new_db("stale-lane")
        check("stale-lane setup", r[0] == 0, r[2])
        bad = lanes_for(e, 0, "stale-lanes")
        rc, out, err = cli(e, "commit", "--cycle", "8", "--results", str(bad))
        check("stale lane files rejected", rc != 0 and "stale lane result" in err,
              err)
        c = sqlite3.connect(neg / "stale-lane" / "v3.db")
        count = c.execute("SELECT COUNT(*) FROM cycle").fetchone()[0]
        c.close()
        check("rejected commit wrote no cycle", count == 8, f"cycles={count}")

        e, r = new_db("tl-tamper")
        check("touchlog-tamper setup", r[0] == 0, r[2])
        c = sqlite3.connect(neg / "tl-tamper" / "v3.db")
        c.execute("DELETE FROM touchlog")
        for n in range(8):
            for b in range(32):
                c.execute("INSERT INTO touchlog(n,lane,bucket,hits,ts) "
                          "VALUES(?,?,?,?,?)", (n, b % 4, b, 0, 1.0))
        c.commit(); c.close()
        rc, out, err = cli(e, "verify")
        check("fabricated full touchlog cannot pass verify",
              rc != 0 and "touchlog agrees with hashed cycle buckets" in out,
              out.splitlines()[-1] if out else err)
        check("coverage verdict still comes from hashed buckets",
              "[PASS] every bucket touched at least once" in out, out[:200])

        empty = dict(os.environ, V3_DIR=str(neg / "empty"))
        cli(empty, "reset")
        rc, out, err = cli(empty, "verify")
        check("fresh init;verify is clean", rc == 0 and "VERIFY OK" in out,
              out.splitlines()[-1] if out else err)

        e, r = new_db("latest-root")
        check("latest-root setup", r[0] == 0, r[2])
        c = sqlite3.connect(neg / "latest-root" / "v3.db")
        c.execute("INSERT INTO digest(rev,first_n,last_n,root,ts) "
                  "VALUES(8,8,15,?,1)", ("00000000" + "f" * 56,))
        c.commit(); c.close()
        rc, out, err = cli(e, "status")
        check("latest root is newest digest, not lexicographic MAX",
              "latest root   : 00000000" in out,
              next((l.strip() for l in out.splitlines() if "latest root" in l), err))

        e, r = new_db("strat-mismatch")
        check("strategy-mismatch setup", r[0] == 0, r[2])
        bad = lanes_for(e, 0, "strat-lanes")
        rc, out, err = cli(e, "commit", "--cycle", "0", "--results", str(bad),
                           "--strategy", "rosette")
        check("commit --strategy disagrees with lane files -> rejected",
              rc != 0 and "strategy mismatch" in err, err)

        e, r = new_db("nonmonotone")
        check("non-monotone setup", r[0] == 0, r[2])
        bad = lanes_for(e, 7, "nonmono-lanes")
        rc, out, err = cli(e, "commit", "--cycle", "7", "--results", str(bad))
        check("out-of-order commit rejected", rc != 0 and "non-monotone commit" in err,
              err)

        e, r = new_db("hash-tamper")
        check("hash-tamper setup", r[0] == 0, r[2])
        c = sqlite3.connect(neg / "hash-tamper" / "v3.db")
        c.execute("UPDATE cycle SET hash=? WHERE n=3", ("00" * 32,))
        c.commit(); c.close()
        rc, out, err = cli(e, "verify")
        check("tampered cycle hash caught by T1",
              rc != 0 and "chain recomputes" in out,
              out.splitlines()[-1] if out else err)
    finally:
        shutil.rmtree(neg, ignore_errors=True)

    print("\n" + "=" * 70)
    if FAILS:
        print(f"FAILED: {len(FAILS)} -> {FAILS}")
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
