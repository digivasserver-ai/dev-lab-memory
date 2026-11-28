# Sentinel T-10 — source of truth (snapshot 2026-11-28)

Live source: `/root/sentinel_t10/` (heartbeat.py, test_t10.py, README.md).
This directory is the durable mirrored copy in the memory repo. After any edit
to the live source, refresh this snapshot and update the hashes below.

| file | SHA-256 |
|---|---|
| heartbeat.py | `b4fad8423e189dcd3889375368fe669fe6abdf9b9a135c3b17be8a57b7f0acca` |
| test_t10.py | `1ce7f94a0587ba8bb21a38b84f62cc3f5b39c38cc57f41af8d83df5a7d02e71d` |
| README.md | `0ea8d816ff4eaed94e0dc2302f88e19902a5ae0798b65abc94114934effd1a7e` |

**Drift check:**
`sha256sum /root/sentinel_t10/{heartbeat.py,test_t10.py,README.md}`

**Restore:** copy the three files from this directory back to
`/root/sentinel_t10/`, keep `hb.db` (the live chain) untouched, then run
`heartbeat.py verify` before restarting the supervised emitter.

**Evidence:** 12/12 conformance tests passed in a temp `T10_DIR` (includes the
2026-11-28 refinement: per-chain cadence, worst-chain state, INCONCLUSIVE sweep
stalls, pid+ns boot epochs); live node beat witnessed V3 cycle 269; watchdog
reports `sentinel t10 emitter up` at 36/36 services up. T-11 (daily digest to
git/mirrors/OTS) and T-20 field proof remain OPEN.
