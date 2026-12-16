# RISHMCP-RELAY — self-hosted loopback relay for the rish-mcp agent app

**Built 2026-12-16 (VERIFIED, self-test 14/14).** Owner pasted a config screen
("idleShizuku: bound … Relay URL wss://mcp.turin.my/agent … Device token 123456789")
and asked whether the pattern is good for the lab. Verdict: **the pattern is a real
gap-filler, the vendor is not** — so the relay was self-hosted and the app can be
pointed at OUR infrastructure instead of a third party.

## 1. The app — kr.scin.rishmcp "rish-mcp" v0.5.0 (RE, VERIFIED)

- APK pulled 2026-12-16: 5,020,146 B, SHA-256 `469213f6d58035b37fe74d060c54bd4e19c6f323694e310486f7a3fa064c9038`, kept at `/root/artifacts/rishmcp/` (jadx decompile in `out/`)
- Installed ~09:43 UTC same day; versionCode 5, minSdk 26, targetSdk 35; **CLOSED SOURCE** — the decompile is the only view into it
- Permissions: INTERNET, FOREGROUND_SERVICE(_SPECIAL_USE), RECEIVE_BOOT_COMPLETED, WAKE_LOCK, POST_NOTIFICATIONS, `moe.shizuku.manager.permission.API_V23`
- Architecture: WS client → relay; on `exec` frames it calls a **Shizuku UserService** (`ShellUserService.exec`) which runs `sh -c <cmd>` **as shell uid 2000**; stdout/stderr capped at 256 KB
- OkHttpClient: `pingInterval(20s).retryOnConnectionFailure(true)`, **default trust manager** (no custom TLS) — so `wss://` with a self-signed cert would be rejected; `ws://` cleartext is NOT checked by OkHttp (platform cleartext policy is not enforced on raw sockets) — **empirical confirmation still pending** (needs the app configured; see §5)

### Wire protocol (VERIFIED by decompile)

| direction | frame |
|---|---|
| app → relay | WS GET with query string = registration: `?token=…&deviceId=…&name=<model>&sdk=…&kind=android&ver=0.5.0&vc=5` — **no handshake frame** |
| relay → app | `{"type":"exec","reqId":…,"cmd":…,"timeoutMs":…}` |
| app → relay | `{"type":"result","reqId":…,"code":…,"stdout":…,"stderr":…,"truncated":…,"durationMs":…}` |
| keepalive | app pings every 20 s (WS protocol level); a 30 s local heartbeat only re-checks Shizuku and re-triggers connect() when idle; reconnect with backoff on failure |

### Did it ever phone home? NO (VERIFIED negative)

logcat `-s rishmcp:*` shows only "Shizuku binder received" / "user service bound"
(12:41–12:42 device time). Zero connection attempts to turin.my in the buffer; the
only "turin" matches were **my own grep commands echoed by adbd** (self-match trap,
third instance this session). The screen's "Commands: 0 / not configured" is
consistent: the app ran but never connected anywhere. `mcp.turin.my` itself answers
Cloudflare **525** to a plain fetch — exists, operator unverifiable.

## 2. The relay — /root/rishrelay/ (BUILT, VERIFIED)

`relay.py` (venv `/root/venvs/rishrelay`, websockets 16.1.1, uv CPython 3.10):

| face | address | purpose |
|---|---|---|
| WS (app side) | `ws://127.0.0.1:8395/<path>` | the app connects here; **loopback only** — the proot shares the phone's loopback, so nothing is exposed to any network |
| HTTP (lab side) | `http://127.0.0.1:8396` | `POST /exec {"cmd":…,"timeoutMs":…}` · `GET /status` · `GET /health` · `POST /pause` · `POST /resume` |

Guards (all exercised by self-test):
- **token auth**: must equal `/root/.secrets/rishrelay_token` (600, 32 random bytes hex, fingerprint `022c7f13e818…`); value never logged, rejects audited by fingerprint only, closed with 4401
- **act gate**: `/root/rishrelay/act-enabled` must exist or `/exec` answers 503 `gate_closed` (lab act-gate pattern)
- **kill switch**: `POST /pause` (or `/tmp/rish_relay_pause`) blocks exec; `/resume` clears
- **audit**: every exec + every reject + connect/disconnect → `/root/rishrelay/audit.jsonl` (ts, reqId, cmd, deviceId, code, stdout SHA-256 + len, stderr len, truncated, durationMs, outcome). **This file is not in any git repo** (F-018)
- **status**: `/root/rishrelay/status.json`, atomic tmp+replace (F-011)
- single-agent slot; a second connect replaces the first (audited)
- cmd size cap 64 KiB at the HTTP face; timeoutMs clamped 1 s–300 s; relay waits timeoutMs+10 s then audits `outcome:timeout`

### Self-test — 14/14 PASS (VERIFIED, `selftest.py`, mock agent, zero device involvement)

health · wrong-token reject · gate_closed denies · exec round-trip · pause ok ·
pause denies · resume ok · resume allows · status shows agent · no_agent named ·
audit has execs · audit sha present · audit reject logged · **audit contains no token value**

Two self-test bugs found and fixed by RUNNING it (the relay code was never at fault):
1. `mock_agent` returned from inside `async with` — the connection closed the moment
   the function returned, so the agent vanished before exec arrived
2. blocking `urllib` calls inside the async test froze the event loop, deadlocking
   against the relay's own wait — fixed with `asyncio.to_thread`
   (and a `cmd | tail` pipe once masked the script's real rc — the tail-swallows-exit-code trap again)

## 3. Supervision (VERIFIED)

- SVC_TABLE row added: `"rish relay|rishrelay/relay.py|/root/rishrelay/start.sh|rishrelay|120"` (line 195)
- Daemon restarted (no `--stop` verb exists; the duplicate guard made a naive relaunch exit silently — kill pid, remove pidfile + heartbeat, `setsid nohup … --daemon`): new pid 13607, heartbeat fresh, `--health` rc 0
- `--status`: **44 services**, `rish relay up (pid 31157)` — adopted, not double-launched; all pre-existing services survived the restart
- Launcher `start.sh` carries `trap '' 36` (F-010)

## 4. What this gives the lab

An **adb-independent shell channel** to the phone: when the adb transport is down
(rotating wireless port, auth revocation, the recorded outage class), a connected
agent still answers `POST /exec`. It is the same shape as the OpenClaw node and
termux-ai MCP patterns, with the relay under lab control and every command audited.

## 5. Owner setup (30 s, UI-only — the app's prefs are not writable from outside)

1. Open rish-mcp → Configuration
2. Relay URL: `ws://127.0.0.1:8395/agent` (replacing the turin.my default — **do not enable with the turin.my URL in the field**)
3. Device token: `cat /root/.secrets/rishrelay_token` (deliberately NOT pasted into chat — chat is persisted in opencode.db)
4. Enable. Then `curl http://127.0.0.1:8396/status` should show the agent; logcat `-s rishmcp:*` confirms the connection
5. **If the connection fails**, the first suspect is the OS cleartext policy on `ws://` (OkHttp should not enforce it, but that is inference, not measurement — this step is the empirical test). The `wss://` fallback needs a public-CA cert (DNS-01 on a domain we own); no such domain is on record, so that fallback is a GAP, not a plan. Second fallback: keep using adb and treat the app as unused.

## 6. Boundaries and honest caveats

- **The app executes whatever the relay sends — it has no allow-list of its own.** The gate therefore lives entirely on our side: if the relay is compromised, the shell is compromised. Loopback-only bind + token + gate + pause + audit are the mitigation; Tailscale exposure was considered and NOT done (loopback is sufficient because the app runs on the same phone).
- uid 2000 scope: reads all of /sdcard (photos, recordings, WhatsApp media, LEBA), ARP table, etc. Not root — the device's walls (verified boot, SELinux, no su) still hold, but the blast radius is large.
- Closed-source app: behaviour claims rest on the v0.5.0 decompile; an app update can change everything. Re-RE after any update (hash first: `469213f6…`).
- The weak token `123456789` seen in the owner's screen was never saved/used per §1's negative evidence — but if it ever was, it is compromised by definition.
- Whether the owner installed the app themselves was asked and is **unanswered**; if it appeared on its own, re-verify the binary against a second source before connecting it to anything.

## 7. Repro

```
/root/venvs/rishrelay/bin/python /root/rishrelay/selftest.py   # 14/14, rc 0
curl -s http://127.0.0.1:8396/status                            # live state
/root/loop_watchdog.sh --status | grep rish                     # supervision
sha256sum /root/artifacts/rishmcp/base.apk                      # 469213f6…c9038
```
