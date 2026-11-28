#!/usr/bin/env python3
"""Sentinel T-10 conformance tests.

Every test uses a temp T10_DIR (and temp V3_DIR for the witness). The live
/root/sentinel_t10/hb.db is never touched. Run: heartbeat.py test
"""

import importlib
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
hb = importlib.import_module("heartbeat")


class T10Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="t10-test-")
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        hb.BASE = root / "hb"
        hb.DB = hb.BASE / "hb.db"
        hb.V3_DB = root / "v3" / "v3.db"
        hb.V3_DB.parent.mkdir(parents=True, exist_ok=True)
        hb.INTERVAL = 10.0
        hb.init_db()

    def rows(self, domain):
        c = hb.db(ro=True)
        try:
            return c.execute(
                "SELECT seq,kind,mono,t_epoch,prev,hash,payload FROM hb "
                "WHERE domain=? ORDER BY seq", (domain,)).fetchall()
        finally:
            c.close()

    def test_01_canonical_preimage(self):
        payload = {"v": 2, "site": "devlab", "café": "é"}
        raw = hb.canon(payload)
        self.assertTrue(raw.endswith(b"\n"))
        self.assertNotIn(b": ", raw)
        self.assertNotIn(b", ", raw)
        self.assertEqual(hb.nfc("cafe\u0301"), "café")
        self.assertEqual(raw, hb.canon({"site": "devlab", "v": 2, "café": "é"}))
        self.assertTrue(hb.sha(raw).startswith("sha256:"))
        self.assertEqual(len(hb.sha(raw)), 71)

    def test_02_chain_links_and_verify(self):
        for i in range(3):
            hb.beat("node", t_epoch=100 + i * 10, mono=i * 10000, epoch="ep-A")
            hb.beat("hub", t_epoch=100 + i * 10, mono=i * 10000, epoch="ep-A")
        rows = self.rows("node")
        self.assertEqual([r[0] for r in rows], [1, 2, 3])
        self.assertIsNone(rows[0][4])
        for a, b in zip(rows, rows[1:]):
            self.assertEqual(b[4], a[5])
            p = json.loads(b[6])
            self.assertEqual(p["prev"], a[5])
        ok, failures = hb.verify()
        self.assertTrue(ok, failures)
        for domain in hb.DOMAINS:
            self.assertEqual(len(self.rows(domain)), 3)
        p = json.loads(rows[0][6])
        self.assertNotIn("t", p)
        self.assertNotIn("t_epoch", p)
        self.assertEqual(p["site"], hb.SITE)
        self.assertEqual(p["node"], hb.NODE)

    def test_03_mutual_witness(self):
        c = sqlite3.connect(hb.V3_DB)
        c.execute("CREATE TABLE cycle(n INTEGER PRIMARY KEY, hash TEXT, ts REAL)")
        c.execute("INSERT INTO cycle VALUES(?,?,?)", (42, "sha256:abc", 100.0))
        c.commit()
        c.close()
        nd = hb.beat("node", t_epoch=100, mono=0, epoch="ep-A")
        self.assertEqual(nd["witness"],
                         {"cycle": 42, "hash": "sha256:abc", "t": hb.iso(100.0)})
        hd = hb.beat("hub", t_epoch=101, mono=1000, epoch="ep-A")
        self.assertEqual(hd["witness"]["seq"], nd["seq"])
        self.assertEqual(hd["witness"]["hash"], nd["hash"])
        p = json.loads(self.rows("hub")[0][6])
        self.assertEqual(p["seen"]["hash"], nd["hash"])
        ok, failures = hb.verify()
        self.assertTrue(ok, failures)

    def test_04_gap_detected_and_signed(self):
        hb.beat("node", t_epoch=100, mono=0, epoch="ep-A")
        hb.beat("node", t_epoch=110, mono=10000, epoch="ep-A")
        hb.beat("node", t_epoch=130, mono=30000, epoch="ep-A")
        c = hb.db(ro=True)
        gaps = hb.detect_gaps(c)
        c.close()
        self.assertEqual(len(gaps), 1)
        self.assertEqual(gaps[0]["duration_ms"], 20000)
        self.assertEqual(gaps[0]["cause"], "silent")
        hb.beat("hub", t_epoch=131, mono=1000, epoch="ep-A")
        gap_events = [r for r in self.rows("hub") if r[1] == "gap"]
        self.assertEqual(len(gap_events), 1)
        p = json.loads(gap_events[0][6])
        self.assertEqual(p["from_seq"], gaps[0]["from_seq"])
        self.assertEqual(p["to_hash"], gaps[0]["to_hash"])
        ok, failures = hb.verify()
        self.assertTrue(ok, failures)
        # A second hub beat must not re-sign the same gap.
        hb.beat("hub", t_epoch=141, mono=11000, epoch="ep-A")
        gap_events = [r for r in self.rows("hub") if r[1] == "gap"]
        self.assertEqual(len(gap_events), 1)

    def test_05_reboot_gap_uses_wall_clock(self):
        hb.beat("node", t_epoch=100, mono=0, epoch="ep-A")
        hb.beat("node", t_epoch=160, mono=0, epoch="ep-B")
        c = hb.db(ro=True)
        gaps = hb.detect_gaps(c)
        c.close()
        self.assertEqual(len(gaps), 1)
        self.assertTrue(gaps[0]["cross_boot"])
        self.assertEqual(gaps[0]["cause"], "reboot")
        self.assertEqual(gaps[0]["duration_ms"], 60000)

    def test_06_tamper_rejected(self):
        hb.beat("node", t_epoch=100, mono=0, epoch="ep-A")
        hb.beat("node", t_epoch=110, mono=10000, epoch="ep-A")
        c = hb.db()
        c.execute("UPDATE hb SET payload=json_set(payload, '$.mono', 999) "
                  "WHERE domain='node' AND seq=2")
        c.commit()
        c.close()
        ok, failures = hb.verify()
        self.assertFalse(ok)
        self.assertTrue(any("hash mismatch" in f for f in failures), failures)

    def test_07_deleted_row_is_not_a_quiet_night(self):
        for i in range(3):
            hb.beat("node", t_epoch=100 + i * 5, mono=i * 5000, epoch="ep-A")
        c = hb.db()
        c.execute("DELETE FROM hb WHERE domain='node' AND seq=2")
        c.commit()
        c.close()
        c = hb.db(ro=True)
        gaps = hb.detect_gaps(c)
        c.close()
        self.assertEqual(len(gaps), 1)
        self.assertEqual(gaps[0]["missing_seq"], 1)
        ok, failures = hb.verify()
        self.assertFalse(ok)
        self.assertTrue(any("seq 3" in f for f in failures), failures)

    def test_08_status_states_and_silent(self):
        for domain in hb.DOMAINS:
            for i in range(3):
                hb.beat(domain, t_epoch=100 + i * 5, mono=i * 5000, epoch="ep-A")
        pinned = hb.status(now=110)
        self.assertEqual(pinned["state"], "PINNED")
        self.assertFalse(pinned["SILENT"])
        rolling = hb.status(now=150)
        self.assertEqual(rolling["state"], "ROLLING")  # worst chain: node at 10 s
        silent = hb.status(now=800)
        self.assertEqual(silent["state"], "STALLED")
        self.assertTrue(silent["SILENT"])
        self.assertEqual(silent["lag_s"], 690.0)

    def test_09_sweep_stall_from_v3_witness(self):
        c = sqlite3.connect(hb.V3_DB)
        c.execute("CREATE TABLE cycle(n INTEGER PRIMARY KEY, hash TEXT, ts REAL)")
        c.execute("INSERT INTO cycle VALUES(?,?,?)", (7, "sha256:x", 50.0))
        c.commit()
        c.close()
        hb.beat("node", t_epoch=700, mono=0, epoch="ep-A")
        st = hb.status(now=700)
        self.assertTrue(st["sweep_stalled"])
        self.assertEqual(st["v3_witness"]["cycle"], 7)
        # Same stale witness, but the node is SILENT: inconclusive, not a claim.
        hb.beat("node", t_epoch=100, mono=0, epoch="ep-B")
        dead = hb.status(now=700)
        self.assertTrue(dead["SILENT"])
        self.assertIsNone(dead["sweep_stalled"])
        self.assertIn("INCONCLUSIVE", dead["sweep_stalled_note"])

    def test_11_hub_gap_uses_hub_cadence(self):
        for t, mono in ((100, 0), (160, 60000), (280, 180000)):
            hb.beat("hub", t_epoch=t, mono=mono, epoch="ep-A")
        c = hb.db(ro=True)
        hub_gaps = hb.detect_gaps(c, "hub")
        c.close()
        self.assertEqual(len(hub_gaps), 1)  # 60 s spacing is normal at 60 s cadence
        self.assertEqual(hub_gaps[0]["duration_ms"], 120000)
        self.assertEqual(hb.interval_for("hub") * 1.5, 90.0)

    def test_12_per_domain_status_and_watermark(self):
        hb.beat("node", t_epoch=100, mono=0, epoch="ep-A")
        hb.beat("hub", t_epoch=160, mono=0, epoch="ep-A")
        st = hb.status(now=190)
        self.assertEqual(st["domains"]["node"]["state"], "ROLLING")
        self.assertEqual(st["domains"]["hub"]["state"], "PINNED")
        # Hub is PINNED at 30 s of a 60 s cadence; node's 90 s makes the
        # overall state ROLLING (worst-chain rule).
        self.assertEqual(st["state"], "ROLLING")
        self.assertEqual(st["lag_s"], 90.0)
        self.assertEqual(st["domain_intervals_s"], {"node": 10.0, "hub": 60.0})

    def test_10_cli_smoke(self):
        env = dict(os.environ)
        env["T10_DIR"] = str(hb.DB.parent)
        env["V3_DIR"] = str(hb.V3_DB.parent)
        py = sys.executable
        cli = str(HERE / "heartbeat.py")

        def call(*args):
            return subprocess.run([py, cli, *args], env=env, capture_output=True,
                                  text=True, timeout=60)

        self.assertEqual(call("verify").returncode, 0)
        self.assertIn("VERIFY OK", call("verify").stdout)
        r = call("beat", "--domain", "node")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["domain"], "node")
        self.assertIn("no gaps", call("gaps").stdout)
        self.assertIn("state=", call("status").stdout)


if __name__ == "__main__":
    unittest.main()
