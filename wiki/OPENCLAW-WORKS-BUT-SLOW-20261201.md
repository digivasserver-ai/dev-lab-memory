# OPENCLAW: WORKS, BUT A ONE-LINE TURN COSTS ~85 s

**Probed 2026-12-01 18:2x–18:29Z, read-only.** Owner report: "openclaw dosnt work here".

**Verdict: it is not broken. It answered a live probe correctly — it is just slow enough to look
broken.** One trivial turn measured **85 s wall clock**. That is the whole complaint, and it is a
latency problem, not a failure.

---

## 1. The probe that settles it — VERIFIED end to end

```
/root/oc-chat "Reply with exactly: OC-PROBE-OK"
→ OC-PROBE-OK
   (85s)                                    rc=0
```

The gateway's own log independently confirms a clean turn (not a timeout, not a retry):

```
18:28:32.923 [ws] ⇄ res ✓ agent 23989ms runId=98944f5f-… bytes=222
18:29:03.139 [agent/embedded] prep stages … phase=stream-ready  pid=28794
18:29:10.174 [agent/embedded] prep stages … phase=model-dispatch pid=…
18:29:20.245 OC-PROBE-OK
18:29:20.293 [agent-command] run 98944f5f-… ended with stopReason=stop
```

`stopReason=stop` is the success path. Nothing was refused, retried or token-mismatched.

## 2. The daemon was already up before the probe — it was never down

| check | result |
|---|---|
| `loop_watchdog.sh --status` | **openclaw gateway up (pid 28716)** |
| TCP `127.0.0.1:18789` | **ACCEPTING connections** |
| `/root/oc-chat`, `/root/oc`, `gw_supervise.sh` | present and executable |
| `openclaw` CLI | `/usr/local/bin/openclaw` |

So the "start it first" branch of `oc-chat` was never the issue.

### A flawed probe of my own, recorded
My first process scan printed "(no openclaw process)" — **wrong**, and in the most misleading
direction. It read only the first 400 `/proc` entries (the gateway's pid is far higher) and it spewed
`/proc/<pid>/cmdline: No such file or directory` as short-lived pids vanished mid-loop. That is the
documented `/proc` race + self-match trap. The authoritative signals (`--status`, a bind test on
18789) said *up* the whole time. **A `/proc` walk is not an inventory; a socket test is.**

## 3. Where the 85 s actually goes

| segment | measured | source |
|---|---|---|
| `agent` RPC round trip | **23 989 ms** | `[ws] ⇄ res ✓ agent 23989ms` |
| prep: stream-ready → model-dispatch | ~7 s | prep-stage lines |
| model dispatch → first token | ~10 s | 18:29:10 → 18:29:20 |
| remainder (client start, JSON parse, teardown) | ~44 s | 85 s total − 41 s observed |

Supporting causes visible in the log, all environmental rather than misconfiguration:

- **`[event-loop] main-thread stall: elapsedMs=1112`** and **`1615`**, with
  `readHostCpuTimes@node:os` and `node:fs` at the top of the stall profile — the gateway is blocked on
  CPU accounting and filesystem calls.
- **`database page-cache residency … resident=0.0%`** on most samples: the state DB
  (`openclaw.sqlite`, ~4.7 MB) is being re-read from disk instead of staying in page cache.
- **CPU is capped at 1.44 GHz on every cluster** (46 % of the Exynos 2400 hardware maximum —
  Samsung's performance policy, `SM-S721B-TUNING.md` §2). This is the dominant term and it is not
  liftable without root or the Device-care UI.

Boot is the same story: the most recent stability record
(`logs/stability/…2026-11-30T16-35-02…-gateway.startup_failed.json`) is
`GatewayStartupCleanupError: worker task timed out` where **`sessions.projection` alone took
62 626 ms** against the startup budget. The gateway is not crashing on config — it is losing a race
with its own timeout on slow hardware.

## 4. What is configured correctly (so do not "fix" these)

- `agents.defaults.model.primary` = `nvidia-api/nvidia/nemotron-3.5-bolt-e4b` — **matches**
  `oc-chat`'s `DEFAULT_MODEL`. No drift.
- Providers both credentialed: `openrouter` (`google/gemini-2.5-flash`, 180 s) and
  `nvidia-api` (`nvidia/nemotron-3.5-bolt-e4b`, 240 s). Both API keys present in the environment.
- `OPENCLAW_HANDSHAKE_TIMEOUT_MS` defaults to **180000** in `/root/oc` (line 22), and `oc-chat`
  invokes `"$OC"` (line 76), so the 180 s ceiling *is* inherited. The comment in `oc-chat` line 15
  describing this is accurate — checked, because this lab has twice mistaken a note for a fix.
- Lean-boot env is in place (`OPENCLAW_SKIP_*` set, `NODE_OPTIONS=--max-old-space-size=768`).

## 5. Honest options (no spend, nothing applied)

1. **Expect 60–120 s per turn** and treat it as working. Cheapest and true.
2. **Raise the startup budget** so a boot that needs ~90 s stops failing at all — but the failing
   phase is `sessions.projection` at 62 s, and no `OPENCLAW_*` timeout env was found for it in `dist`;
   the observable knob is `OPENCLAW_SQLITE_BUSY_TIMEOUT_MS` only. **UNVERIFIED** whether a startup
   deadline is configurable at all.
3. **Reduce the work at boot**: an oversized sessions projection suggests a large state DB worth
   compacting. Not attempted — pruning agent state is destructive and needs an explicit decision.
4. **Keep the state DB hot in page cache** — its residency reads 0.0 % repeatedly. A cheap periodic
   touch could shave the `node:fs` stalls. Unproven; would need an A/B measurement, not a guess.
5. For interactive work, **this OpenCode session is the faster path**; the OpenClaw gateway is worth
   keeping for the *phone app* pairing (verified historically: `Pending: 0 · Paired: 1`).

## 6. Side note worth acting on later
`/root/oc` carries the gateway token as a literal default (`OPENCLAW_GATEWAY_TOKEN=…`, line 21) and
`chmod` is not enforced in this proot, so any process that can read the file can read the token.
Value deliberately not reproduced here. Rotate + move to the env file if this ever matters
(`CREDENTIALS.md` is the swap runbook).

## 7. Related
- `wiki/GEMINI-OVERLAY-AND-OPENCLAW-RE.md` — §7c.2 the three restart-loop traps, §7c.11 speed anatomy.
- `wiki/SM-S721B-TUNING.md` — the 1.44 GHz cap.
- `wiki/CREDENTIALS.md` — token rotation.
- `MEMORY-CORE.md` F-035 — OpenClaw state as last recorded.
