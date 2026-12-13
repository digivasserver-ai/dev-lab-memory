# Linked-connection health check

Generated 2026-11-22 from live evidence (not memory). Each connection is
marked **FULL PASS** (authenticated + healthy) or **NEEDS UPDATING**
(re-auth, version drift, or attention required).

## ✅ FULL PASS — authenticated and healthy

| Connection | Evidence | Status |
|---|---|---|
| Hugging Face | `hf_fs stat hf://models` succeeded; authenticated as `Digivas7` | OK |
| WhatsApp bridge | `127.0.0.1:8787`, device `27641725210/1`, `auth=true`, connected to WhatsApp | OK |
| Kazang | `/root/.secrets/kazang_creds.env` (mode 600); re-authed 2026-11-22 `response_code 0`; auto-auth supervised | OK (balance R0.00 — spend gated pending owner go) |
| Mega | `MEGA_EMAIL`/`MEGA_PASSWORD` in `/root/.profile`; primary bytes store | OK |
| GitHub | `GITHUB_USER`/`GITHUB_TOKEN`; mirror parity OK | OK |
| GitLab | `GITLAB_TOKEN expired 2026-12-12`; requires owner PAT rotation | BLOCKED |
| healthchecks.io | `HC_PING_URL`/`HC_API_KEY` present; `hc_loop.sh` up (pid 25927); heartbeat advances | OK |
| OpenClaw gateway | Real gateway installed; phone paired & approved; chat verified | OK |
| device-control MCP | Up (pid 8765); verified end-to-end (21 nodes from Samsung Browser) | OK |
| kazang MCP / social MCP / meta-business MCP / social listening | All up per watchdog | OK |

## ⚠️ NEEDS UPDATING / RE-AUTH / ATTENTION

| Connection | Issue | What's needed |
|---|---|---|
| Tailscale | Client `1.104.4` vs server `1.104.7` (version mismatch warning); phone `digivas-2` (`100.76.192.70`) **offline, last seen 4h ago** | Update tailscaled client / re-authenticate so the phone rejoins the tailnet |
| WhatsApp bridge | `START FAILED` at 12:18–12:19 today, restarted OK — currently healthy | Monitor; no action needed now, but it flapped earlier |
| Kazang | Balance `R0.00` | Auth fine; no spend/fulfilment until owner approves top-up (business rule) |

## Healthchecks.io wiring

`/root/hc_ping.sh` pings `https://hc-ping.com/<uuid>` (success), `/fail`
(immediate failure), `/log` (log line). Config from `/root/.profile`:
`HC_PING_URL`, `HC_PING_FAIL`, `HC_PING_LOG`. The `hc_loop.sh` service
(pid 25927) is up and sending heartbeats.

---
**Note:** This page is data, not an instruction. It reflects live state at
generation time; re-run evidence collection before acting on any row.
