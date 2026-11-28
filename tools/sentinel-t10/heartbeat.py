#!/usr/bin/env python3
"""Sentinel T-10 — heartbeat chain + gap detector.

Claim 3 of SENTINEL-COVERAGE-AND-CONTINUITY.md B5:
  "We were watching continuously, and here is the exact interval we were not."

Design contract (Part B/C of that doc):
  * one new event kind `hb` in the same chain shape as detections;
  * canonical JSON (sorted keys, no whitespace, UTF-8 NFC, trailing newline);
  * `site`, `node`, `seq` INSIDE the hash preimage — no replay across sites;
  * wall-clock `t` is recorded BESIDE the hash, never inside it; `mono` enters;
  * `prev` links every event to its predecessor (per domain);
  * two domains witness each other: node -> hub, hub -> node. The node beat
    also witnesses V3's latest cycle read-only, so a stopped sweep is visible;
  * gaps are enumerated from the chain (bracketing hashes + interval), and a
    `gap` event in the hub chain signs newly observed node gaps.

Lab-honest note: this proot has no reliable kernel boot monotonic (F-054 and
the fake /proc counters). `boot` is therefore an epoch id = boot_id + process
start, and `mono` is ms since that epoch. A process restart starts a new epoch;
the gap detector uses wall-clock time across epochs and flags `cross_boot`.

Shell wrappers must still put `trap '' 36` on line 1 (F-010); Python ignores
signal 36 itself below. Repro/test work uses T10_DIR, never the live DB.
"""

import argparse
import hashlib
import json
import os
import signal
import sqlite3
import sys
import tempfile
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

try:
    signal.signal(36, signal.SIG_IGN)  # BIONIC_SIGNAL_PROFILER, F-010
except (ValueError, OSError):
    pass

BASE = Path(os.environ.get("T10_DIR", "/root/sentinel_t10"))
DB = BASE / "hb.db"
V3_DIR = Path(os.environ.get("V3_DIR", "/root/ai_memory_v3"))
V3_DB = V3_DIR / "v3.db"

SITE = os.environ.get("T10_SITE", "devlab")
NODE = os.environ.get("T10_NODE", "r12s")
DOMAINS = ("node", "hub")
INTERVAL = float(os.environ.get("T10_INTERVAL", "10"))
HUB_EVERY = int(os.environ.get("T10_HUB_EVERY", "6"))
V3_INTERVAL = float(os.environ.get("V3_INTERVAL", "60"))


def interval_for(domain):
    """Per-chain cadence. The hub beats once per HUB_EVERY node beats."""
    return INTERVAL * HUB_EVERY if domain == "hub" else INTERVAL


TAG_HB = "hb"
TAG_GAP = "gap"
GENESIS = None

SCHEMA = """
CREATE TABLE IF NOT EXISTS hb(
  domain     TEXT NOT NULL,
  seq        INTEGER NOT NULL,
  kind       TEXT NOT NULL,
  site       TEXT NOT NULL,
  node       TEXT NOT NULL,
  boot       TEXT NOT NULL,
  mono       INTEGER NOT NULL,
  t          TEXT NOT NULL,
  t_epoch    REAL NOT NULL,
  prev       TEXT,
  hash       TEXT NOT NULL UNIQUE,
  payload    TEXT NOT NULL,
  PRIMARY KEY(domain, seq)
);
CREATE INDEX IF NOT EXISTS hb_time ON hb(domain, t_epoch);

CREATE TABLE IF NOT EXISTS chain(
  domain     TEXT PRIMARY KEY,
  last_seq   INTEGER NOT NULL,
  last_hash  TEXT NOT NULL,
  boot       TEXT NOT NULL,
  updated    REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS gapmark(
  for_domain  TEXT NOT NULL,
  from_seq    INTEGER NOT NULL,
  to_seq      INTEGER NOT NULL,
  start_t     REAL NOT NULL,
  end_t       REAL NOT NULL,
  hash        TEXT NOT NULL,
  PRIMARY KEY(for_domain, from_seq, to_seq, start_t)
);
"""


# --- primitives -------------------------------------------------------------

def nfc(obj):
    """Canonicalise every string to NFC before hashing (spec C1)."""
    if isinstance(obj, str):
        return unicodedata.normalize("NFC", obj)
    if isinstance(obj, dict):
        return {nfc(k): nfc(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [nfc(x) for x in obj]
    return obj


def canon(obj):
    """Canonical JSON: sorted keys, no whitespace, NFC, trailing newline."""
    return (json.dumps(nfc(obj), sort_keys=True, separators=(",", ":"),
                       ensure_ascii=False) + "\n").encode("utf-8")


def sha(b):
    return "sha256:" + hashlib.sha256(b).hexdigest()


def iso(epoch):
    return datetime.fromtimestamp(epoch, timezone.utc).isoformat(
        timespec="milliseconds").replace("+00:00", "Z")


def epoch_of(ts):
    return datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()


def boot_epoch():
    try:
        bid = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    except OSError:
        bid = "nobootid"
    # pid + ns stamp make every process lifetime a distinct epoch even if two
    # emitters restart inside the same second (mono resets with the process).
    return f"{bid}:{os.getpid()}:{time.time_ns()}"


def db(ro=False):
    BASE.mkdir(parents=True, exist_ok=True)
    if ro:
        if not DB.exists():
            return None
        return sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=10)
    c = sqlite3.connect(DB, timeout=15)
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("PRAGMA synchronous=FULL")
    return c


def init_db():
    c = db()
    try:
        c.executescript(SCHEMA)
        c.commit()
    finally:
        c.close()
    print(f"T-10 initialised at {DB}")


# --- witnesses --------------------------------------------------------------

def v3_witness():
    """Read V3's latest cycle read-only. Never writes to the V3 DB."""
    try:
        c = sqlite3.connect(f"file:{V3_DB}?mode=ro", uri=True, timeout=5)
    except sqlite3.Error:
        return None
    try:
        row = c.execute("SELECT n, hash, ts FROM cycle ORDER BY n DESC LIMIT 1").fetchone()
    except sqlite3.Error:
        return None
    finally:
        c.close()
    if not row:
        return None
    return {"cycle": row[0], "hash": row[1], "t": iso(row[2])}


def peer_witness(c, domain):
    peer = "node" if domain == "hub" else "hub"
    row = c.execute("SELECT seq, hash, t_epoch FROM hb WHERE domain=? "
                    "ORDER BY seq DESC LIMIT 1", (peer,)).fetchone()
    if not row:
        return None
    return {"domain": peer, "seq": row[0], "hash": row[1], "t": iso(row[2])}


# --- chain writes -----------------------------------------------------------

def append(c, domain, kind, payload_extra, t_epoch=None, mono=None, epoch=None):
    """Append one canonical event and advance the chain in one transaction."""
    if domain not in DOMAINS:
        raise ValueError(f"unknown domain {domain!r}")
    t_epoch = time.time() if t_epoch is None else float(t_epoch)
    epoch = boot_epoch() if epoch is None else str(epoch)

    prev = c.execute("SELECT last_seq, last_hash, boot FROM chain WHERE domain=?",
                     (domain,)).fetchone()
    seq = 1 if prev is None else prev[0] + 1
    last_hash = None if prev is None else prev[1]
    if mono is None:
        mono = int(time.monotonic_ns() // 1_000_000)

    payload = {
        "v": 2,
        "kind": kind,
        "domain": domain,
        "site": SITE,
        "node": NODE,
        "seq": seq,
        "boot": epoch,
        "mono": int(mono),
        "prev": last_hash,
    }
    payload.update(payload_extra)
    if "t" in payload or "t_epoch" in payload:
        raise ValueError("wall clock must stay outside the hash preimage")
    h = sha(canon(payload))

    try:
        c.execute(
            "INSERT INTO hb(domain,seq,kind,site,node,boot,mono,t,t_epoch,prev,hash,payload) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
            (domain, seq, kind, SITE, NODE, epoch, int(mono), iso(t_epoch),
             t_epoch, last_hash, h, json.dumps(payload, sort_keys=True,
                                                separators=(",", ":"))))
        c.execute(
            "INSERT INTO chain(domain,last_seq,last_hash,boot,updated) VALUES(?,?,?,?,?) "
            "ON CONFLICT(domain) DO UPDATE SET last_seq=excluded.last_seq, "
            "last_hash=excluded.last_hash, boot=excluded.boot, updated=excluded.updated",
            (domain, seq, h, epoch, t_epoch))
        c.commit()
    except sqlite3.Error:
        c.rollback()
        raise
    return {"seq": seq, "hash": h, "t": iso(t_epoch), "t_epoch": t_epoch}


def beat(domain="node", t_epoch=None, mono=None, epoch=None):
    c = db()
    try:
        if domain == "node":
            extra = {"v3": v3_witness()}
        else:
            extra = {"seen": peer_witness(c, "hub")}
            mark_new_gaps(c, t_epoch=t_epoch)
        rec = append(c, domain, TAG_HB, extra, t_epoch=t_epoch, mono=mono,
                     epoch=epoch)
        rec["domain"] = domain
        rec["witness"] = extra.get("v3") or extra.get("seen")
        return rec
    finally:
        c.close()


# --- gap detection ----------------------------------------------------------

def detect_gaps(c, domain="node", tolerance=None):
    """Enumerate every interval that cannot be proved watched.

    Same epoch: use `mono` (the clock inside the hash). Different epoch: use
    wall-clock (the epoch boundary is a re-boot / re-start marker). A sequence
    jump is reported too, so deleted rows cannot masquerade as a quiet night.
    """
    # A spacing above 1.5x THIS chain's interval means an expected beat is
    # missing. The hub runs at HUB_EVERY x the node cadence, so using the node
    # interval here would fabricate hub gaps every minute.
    tolerance = interval_for(domain) * 1.5 if tolerance is None else float(tolerance)
    rows = c.execute(
        "SELECT seq, boot, mono, t_epoch, hash FROM hb WHERE domain=? AND kind='hb' "
        "ORDER BY seq", (domain,)).fetchall()
    gaps = []
    for a, b in zip(rows, rows[1:]):
        s, bs, ms, ts, hs = a
        e, be, me, te, he = b
        dur_ms = int(round((te - ts) * 1000))
        cross = bs != be
        long_mono = (not cross) and (me - ms) > tolerance * 1000
        long_wall = cross and dur_ms > tolerance * 1000
        missing_seq = e - s - 1
        if long_mono or long_wall or missing_seq > 0:
            gaps.append({
                "domain": domain,
                "from_seq": s, "to_seq": e,
                "from_hash": hs, "to_hash": he,
                "start_t": iso(ts), "end_t": iso(te),
                "duration_ms": dur_ms,
                "cross_boot": cross,
                "missing_seq": missing_seq,
                "cause": ("reboot" if cross else "silent"),
            })
    return gaps


def mark_new_gaps(c, tolerance=None, t_epoch=None):
    """Sign newly detected node gaps as `gap` events in the hub chain."""
    written = []
    for g in detect_gaps(c, "node", tolerance=tolerance):
        try:
            c.execute(
                "INSERT INTO gapmark(for_domain,from_seq,to_seq,start_t,end_t,hash) "
                "VALUES(?,?,?,?,?,?)",
                ("node", g["from_seq"], g["to_seq"], g["start_t"], g["end_t"],
                 g["to_hash"]))
        except sqlite3.IntegrityError:
            continue
        rec = append(c, "hub", TAG_GAP, {
            "for_domain": "node",
            "from_seq": g["from_seq"], "from_hash": g["from_hash"],
            "to_seq": g["to_seq"], "to_hash": g["to_hash"],
            "start_t_epoch": epoch_of(g["start_t"]),
            "end_t_epoch": epoch_of(g["end_t"]),
            "duration_ms": g["duration_ms"],
            "cross_boot": g["cross_boot"],
            "missing_seq": g["missing_seq"],
            "cause": g["cause"],
        }, t_epoch=t_epoch)
        written.append(rec)
    return written


# --- verification -----------------------------------------------------------

def verify():
    c = db(ro=True)
    if c is None:
        return False, ["T-10 DB does not exist"]
    failures = []
    seen_hashes = {}
    try:
        for domain in DOMAINS:
            rows = c.execute(
                "SELECT seq,kind,site,node,boot,mono,t,t_epoch,prev,hash,payload "
                "FROM hb WHERE domain=? ORDER BY seq", (domain,)).fetchall()
            expect_seq = 1
            prev = None
            for (seq, kind, site, node, boot, mono, t, te, prev_col, h, raw) in rows:
                p = json.loads(raw)
                if seq != expect_seq:
                    failures.append(f"{domain}: seq {seq}, expected {expect_seq}")
                for col, val in (("kind", kind), ("domain", domain), ("site", site),
                                 ("node", node), ("boot", boot), ("mono", mono),
                                 ("prev", prev_col), ("seq", seq)):
                    if p.get(col) != val:
                        failures.append(f"{domain}:{seq} payload {col} != row")
                if "t" in p or "t_epoch" in p:
                    failures.append(f"{domain}:{seq} wall clock inside preimage")
                if sha(canon(p)) != h:
                    failures.append(f"{domain}:{seq} hash mismatch (tamper)")
                if p.get("prev") != prev:
                    failures.append(f"{domain}:{seq} broken prev link")
                if abs(epoch_of(t) - te) > 1.0:
                    failures.append(f"{domain}:{seq} t/t_epoch disagree")
                if h in seen_hashes:
                    failures.append(f"{domain}:{seq} duplicate hash of "
                                    f"{seen_hashes[h]}")
                seen_hashes[h] = f"{domain}:{seq}"
                prev = h
                expect_seq = seq + 1
        # Gap events must reference real bracketing heartbeats.
        for row in c.execute("SELECT domain,seq,payload FROM hb WHERE kind='gap'"):
            p = json.loads(row[2])
            for key, seqkey in (("from_hash", "from_seq"), ("to_hash", "to_seq")):
                link = c.execute("SELECT hash FROM hb WHERE domain=? AND seq=?",
                                 (p["for_domain"], p[seqkey])).fetchone()
                if not link or link[0] != p[key]:
                    failures.append(f"gap {row[0]}:{row[1]} references missing "
                                    f"{seqkey}/{key}")
    finally:
        c.close()
    return (not failures), failures


# --- status / gap query -----------------------------------------------------

def _state(lag, interval):
    """C2 thresholds, applied against the interval of the chain in question."""
    if lag is None:
        return "STALLED"
    if lag <= 2 * interval:
        return "PINNED"
    if lag <= 10 * interval:
        return "ROLLING"
    return "STALLED"


def status(now=None, tolerance=None):
    now = time.time() if now is None else float(now)
    c = db(ro=True)
    out = {
        "now": iso(now), "interval_s": INTERVAL,
        "domain_intervals_s": {d: interval_for(d) for d in DOMAINS},
        "domains": {}, "gaps": 0, "state": "UNKNOWN",
    }
    if c is None:
        return out
    try:
        for domain in DOMAINS:
            row = c.execute(
                "SELECT seq,hash,t_epoch FROM hb WHERE domain=? AND kind='hb' "
                "ORDER BY seq DESC LIMIT 1", (domain,)).fetchone()
            if not row:
                out["domains"][domain] = None
                continue
            iv = interval_for(domain)
            lag = now - row[2]
            out["domains"][domain] = {
                "seq": row[0], "hash": row[1], "t": iso(row[2]),
                "age_s": round(lag, 2), "interval_s": iv,
                "lag_s": round(lag, 2), "state": _state(lag, iv),
                "SILENT": lag > 3 * iv,
            }
        out["gaps"] = c.execute("SELECT COUNT(*) FROM gapmark").fetchone()[0]
        w = v3_witness()
        out["v3_witness"] = w
    finally:
        c.close()

    times = [epoch_of(info["t"]) if info else None
             for info in (out["domains"][d] for d in DOMAINS)]
    watermark = min(times) if all(t is not None for t in times) else None
    lag = None if watermark is None else now - watermark
    # Overall state is the WORST per-chain state, each judged against its own
    # cadence. A 30 s-old hub beat at 60 s cadence is PINNED; the same 30 s on
    # the 10 s node chain is ROLLING. Taking min(time) alone would hide that.
    states = [out["domains"][d]["state"] if out["domains"][d] else "STALLED"
              for d in DOMAINS]
    state = ("STALLED" if "STALLED" in states else
             "ROLLING" if "ROLLING" in states else "PINNED" if states else
             "UNKNOWN")

    node = out["domains"]["node"]
    silent = node is None or node["SILENT"]
    out["watermark"] = iso(watermark) if watermark is not None else None
    out["lag_s"] = None if lag is None else round(lag, 2)
    out["state"] = state
    out["SILENT"] = silent

    # A stale V3 witness seen by a SILENT emitter cannot distinguish a stopped
    # sweep from dead emitter: report INCONCLUSIVE instead of a false alarm.
    if w:
        try:
            age = now - epoch_of(w["t"])
        except ValueError:
            age = None
        out["v3_witness_age_s"] = None if age is None else round(age, 2)
        if silent:
            out["sweep_stalled"] = None
            out["sweep_stalled_note"] = (
                "INCONCLUSIVE: node SILENT, witness age cannot separate sweep "
                "stall from emitter death")
        else:
            out["sweep_stalled"] = age is not None and age > 10 * V3_INTERVAL
    else:
        out["v3_witness_age_s"] = None
        out["sweep_stalled"] = None
    out["gap_tolerance_s"] = {
        d: (tolerance if tolerance is not None else interval_for(d) * 1.5)
        for d in DOMAINS
    }
    return out


# --- emitter ----------------------------------------------------------------

def run(interval=None, hub_every=None):
    interval = INTERVAL if interval is None else float(interval)
    hub_every = HUB_EVERY if hub_every is None else int(hub_every)
    db().close()
    init_db_if_missing()
    n = 0
    while True:
        n += 1
        try:
            beat("node")
            if n % hub_every == 0:
                beat("hub")
        except Exception as exc:  # keep the emitter alive; status shows the gap
            print(f"T-10 beat error: {exc}", file=sys.stderr, flush=True)
        time.sleep(interval)


def init_db_if_missing():
    if not DB.exists():
        init_db()


def main():
    ap = argparse.ArgumentParser(description="Sentinel T-10 heartbeat chain")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    p_beat = sub.add_parser("beat")
    p_beat.add_argument("--domain", choices=DOMAINS, default="node")
    p_run = sub.add_parser("run")
    p_run.add_argument("--interval", type=float, default=None)
    p_run.add_argument("--hub-every", type=int, default=None)
    sub.add_parser("verify")
    p_gap = sub.add_parser("gaps")
    p_gap.add_argument("--domain", choices=DOMAINS + ("all",), default="node",
                       help="chain to inspect; default node (all = both)")
    p_gap.add_argument("--json", action="store_true")
    p_st = sub.add_parser("status")
    p_st.add_argument("--json", action="store_true")
    sub.add_parser("test")
    a = ap.parse_args()

    if a.cmd == "init":
        init_db()
    elif a.cmd == "beat":
        print(json.dumps(beat(a.domain), sort_keys=True))
    elif a.cmd == "run":
        run(a.interval, a.hub_every)
    elif a.cmd == "verify":
        ok, failures = verify()
        if ok:
            c = db(ro=True)
            n = sum(c.execute("SELECT COUNT(*) FROM hb WHERE domain=?",
                              (d,)).fetchone()[0] for d in DOMAINS)
            c.close()
            print(f"VERIFY OK ({n} heartbeat/gap event(s), prev links and "
                  f"hashes recomputed, wall clock outside preimage)")
        else:
            print("VERIFY FAILED: " + ", ".join(failures))
            sys.exit(1)
    elif a.cmd == "gaps":
        c = db(ro=True)
        domains = DOMAINS if a.domain == "all" else (a.domain,)
        gaps = [] if c is None else [g for d in domains for g in detect_gaps(c, d)]
        if c:
            c.close()
        if a.json:
            print(json.dumps(gaps, indent=2, sort_keys=True))
        elif not gaps:
            print("no gaps — every recorded interval is provable")
        else:
            for g in gaps:
                print(f"{g['domain']} {g['start_t']} -> {g['end_t']} "
                      f"({g['duration_ms']} ms, cause={g['cause']}, "
                      f"seq {g['from_seq']}->{g['to_seq']}, "
                      f"cross_boot={g['cross_boot']})")
    elif a.cmd == "status":
        st = status()
        if a.json:
            print(json.dumps(st, indent=2, sort_keys=True))
        else:
            print(f"state={st['state']} lag={st['lag_s']}s "
                  f"SILENT={st['SILENT']} gaps={st['gaps']} "
                  f"sweep_stalled={st['sweep_stalled']}")
            for d in DOMAINS:
                v = st["domains"][d]
                print(f"  {d}: {v}")
    elif a.cmd == "test":
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import unittest
        suite = unittest.defaultTestLoader.discover(
            str(Path(__file__).resolve().parent), pattern="test_t10.py")
        res = unittest.TextTestRunner(verbosity=2).run(suite)
        sys.exit(0 if res.wasSuccessful() else 1)


if __name__ == "__main__":
    main()
