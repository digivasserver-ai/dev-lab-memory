# Sentinel T-10 — source of truth (snapshot 2026-11-28)

Live source: `/root/sentinel_t10/` (heartbeat.py, test_t10.py, README.md).
This directory is the durable mirrored copy in the memory repo. After any edit
to the live source, refresh this snapshot and update the hashes below.

| file | SHA-256 |
|---|---|
| heartbeat.py | `60269affc1e7be1b8cb773ce36a4383f8ce5e223b8e3863817e25752c7d6f3a8` |
| test_t10.py | `3d5c46e77c17f0b1e90a486d7e4be24874fd87c004083f241ac0b94bb8c2bde5` |
| README.md | `0e5fb4c9a2da91ce8ad506f03f5f26e69a60b52741e2697af3e156646c6e9674` |

**Drift check:**
`sha256sum /root/sentinel_t10/{heartbeat.py,test_t10.py,README.md}`

**Restore:** copy the three files from this directory back to
`/root/sentinel_t10/`, keep `hb.db` (the live chain) untouched, then run
`heartbeat.py verify` before restarting the supervised emitter.

**Evidence:** 10/10 conformance tests passed in a temp `T10_DIR`; live node
beat witnessed V3 cycle 269; watchdog reports `sentinel t10 emitter up` at
36/36 services up. T-11 (daily digest to git/mirrors/OTS) and T-20 field proof
remain OPEN.
