# Android-Linux Request Pipeline — design doc (DRAFT 2026-11-28)

**Status (updated 2026-11-30): Scope A PROJECT — A0/A2/A3/A4 implemented & selftested 19/19; A5 supervision NOT done. Scope B remains design only. No watchdog edit, no DB edit.** Project: `/root/request-router/` (README.md, router.py, selftest.py, bench.py). A3 adapters normalize in-house relay (`{text,source,channel,target,sender_session,sender_role}`) and WhatsApp envelopes into `{op,source,args}`; relay/WhatsApp text is untrusted data, only an explicit `v3op:` prefix triggers a call, ACT ops stay gated. A4 added a 7th verb, `data` (READ): offline LEBA-corpus retrieval via `leba-ask --retrieve-only --json --backend none` — no model call, no network, no spend. Bench: ping 0.17s / status 0.30s / data 0.59s / ui_snapshot cold ~12s (uiautomator cost, F-070).
Owner idea (2026-11-28): "This is proot in Linux on Android but has good shell; no one knows the language — maybe we can build our own version of Android Linux where we map the relay or pipeline function to the request."

## 1. What is already VERIFIED (do not re-derive)

| Claim | Tag | Source / repro |
|---|---|---|
| aarch64 openSUSE Tumbleweed proot on SM-S721B, Android 17, inside Termux, full shell + system python 3.13 + JDK 17 | VERIFIED 2026-11-18 | MEMORY-CORE F-001 / F-030; `getprop` |
| `termux-ai` ships MCP over Unix socket: newline-delimited JSON-RPC 2.0, `initialize`/`tools/list`/`tools/call`, token auth, observe/act gate, TTL node refs, audit log | VERIFIED (static RE) | `wiki/TERMUX-AI-RE.md` §1, source `/root/termux-ai` |
| We already replicated that pattern as `/root/device_control_mcp.py`: ADB-backed `accessibility_status`, `ui_snapshot`, `tap`, `type`, `wake`, `launch_app`; act-gated; audit log | VERIFIED 2026-11-18 | `wiki/DEVICE-CONTROL-MCP.md`; `python3 /root/device_control_mcp.py --test`; live `ui_snapshot` → 21 nodes from Samsung Browser |
| Registered as OpenCode MCP `device-control` (stdio); supervised on HTTP 8790 + Unix socket `/root/.local/share/device-control-mcp/mcp.sock` | VERIFIED 2026-11-18 | `opencode.jsonc`; `loop_watchdog.sh` SVC_TABLE |
| ADB hop is expensive: local read 0.37 ms vs adb `echo` 155 ms, `getprop` 176 ms, `pm -3` 219 ms, `dumpsys package` 6.1 s / 12 MB | VERIFIED 2026-10-09 | MEMORY-CORE F-070; `wiki/METADATA-TIER.md` |
| In-APK AccessibilityService route is BLOCKED: APK version code 143 < installed Termux 1002, `pm install -d` fails | VERIFIED 2026-11-18 | `wiki/TERMUX-AI-RE.md` §Installation status |
| Separate pipes exist with different envelopes: in-house relay `127.0.0.1:8390` (`inhouse-send`), WhatsApp feed/salesbot, OpenClaw gateway `ws://127.0.0.1:18789`, device-control MCP | VERIFIED | `wiki/INHOUSE-RELAY.md`, `wiki/WHATSAPP-CLI.md`, `wiki/GEMINI-OVERLAY-AND-OPENCLAW-RE.md`, `wiki/DEVICE-CONTROL-MCP.md` |
| Signal 36 kills ~10–15% of processes >~20 ms; exposure = spawn count; write atomically; `trap '' 36` | VERIFIED | MEMORY-CORE F-010 / F-011 |
| One proot holds the whole lab (single TracerPid); proot exit SIGKILLs supervised services | VERIFIED | MEMORY-CORE F-055 |

## 2. The gap

The "function mapped to a request" exists **inside each pipe**, but there is no **single normalized request language** across relays. Each producer invents its own envelope. An agent that wants "tap this button" must know whether it is talking to the MCP, the relay, or the WhatsApp feed. That is the "language nobody knows" in the owner's framing.

## 3. Scope A — Request router (recommended first)

**Goal:** one dispatcher that accepts a normalized request from any pipe, resolves it to a registered handler, applies allow-list + audit + act gate, and returns a uniform result.

Proposed envelope (runbook-level, not yet implemented):

```json
{"op":"ui_snapshot","source":"relay","args":{},"nonce":"<uuid>"}
{"op":"tap","source":"relay","args":{"node_ref":"..."},"nonce":"<uuid>"}
```

Components:
1. **Registry**: `op → handler` map. Seed from the 6 device MCP tools; add relay ops later.
2. **Adapters**: thin wrappers converting each pipe's envelope into the normalized one (in-house relay → `source=relay`, WhatsApp feed → `source=whatsapp`, MCP → `source=mcp`).
3. **Policy**: allow-list of ops; act ops denied unless act flag exists (reuse device-control `act-enabled` semantics); no PII/secret in args (reuse `dict.py` PII-shape regex pattern as a library, not a copy).
4. **Audit**: JSONL, op + source + fingerprint + rc only — never raw args with secrets.
5. **Transport**: local Unix socket + stdio, no new network listener (fits proot).

### Gates
- **A0** router starts, `{"op":"accessibility_status"}` returns device reachability.
- **A1** all 6 device ops reachable through router with identical results to direct MCP calls.
- **A2** act gate denies `tap`/`type` by default; enabling flag allows them; audit records every attempt.
- **A3** relay and WhatsApp adapters produce identical normalized envelopes for the same logical request.
- **A4** 10 negative tests (unknown op, PII in args, malformed JSON, oversized args, act-denied, etc.) pass.
- **A5** supervised as a new watchdog service *only after* all gates pass (per F-036: restart daemon after SVC_TABLE edit).

Effort: small — glue over existing proven pieces. No Android app, no ADB change.

## 4. Scope B — Native companion app (larger, later)

**Goal:** an own-UID Android app exposing the same MCP contract in-process, removing the ADB hop (~155–220 ms per call) and the accessibility-tree dump cost (~7.8 s per `uiautomator dump`, wiki/TAPREC.md).

Patterns available from RE (not yet implemented):
- `McpSocketServer` / `McpDispatch` — JSON-RPC 2.0 over Unix socket, token auth, observe/act gate (wiki/TERMUX-AI-RE.md §1).
- `AndroidControlService` — AccessibilityService reading the active window, `ACTION_CLICK` then gesture fallback, `ACTION_SET_TEXT`, launch by package, wake activity; no root, no ADB (§2).
- `termux-ai-serve` — wrapping the socket as an OpenAI-compatible HTTP endpoint (§4).

Constraints / gates:
- **B0** own-UID app builds and installs on SM-S721B (version code must be ≥ installed; F from §Installation status).
- **B1** MCP socket + token auth + act gate reproduce the six-tool contract.
- **B2** accessibility tree returns stable TTL node refs (8 s, max 500) without root.
- **B3** measured latency improvement over ADB path is real (A/B baseline, not assumption).
- **B4** Rule 13 / PII: no customer data or credentials in tool args or audit; no new permissions without owner review.
- **B5** supervision: if it becomes a long-lived service, add to `loop_watchdog.sh` and restart daemon.

Ownership note: an AccessibilityService in a third-party app is a **powerful permission surface**.MEMORY-CORE F-043 already lists three accessibility services ON; adding a fourth needs explicit owner sign-off. Device Owner is Shizuku (wiki/DEVICE-OWNER-AND-NEW-APPS.md) — no DO verb set available via CLI, so no shortcut there.

Effort: large — APK build/sign, accessibility permission, socket service, plus an A/B latency proof before it is worth it.

## 5. Hard boundaries (apply to both scopes)

- **No device action from a design doc.** Every tool call goes through the existing `devscope.py` gate (F-013).
- **No v2 state touched.** V3 wrapper scope rule from the current session applies to memory V3 only; this project is separate.
- **No `loop_watchdog.sh` edit until gates pass** (F-036, owner-imposed refusal in device wrapper).
- **No editing a database to make a check pass** (V3 wrapper rule, generalized: if a check fails, stop and report).
- **No secrets/PII/customer data** in any envelope, log, or doc; Rule 13 generic names only to customers (F-019).
- **Atomic writes + `trap '' 36`** in every new script (F-010/F-011).
- **Evidence tags on every claim** (F-012): VERIFIED / RECORDED / INCONCLUSIVE.

## 6. Recommended next step

Build **Scope A gates A0–A2** in a named project dir `/root/request-router/` (per F-018: project source in a named home, not loose in `/tmp`). Do not register as a supervised service until A5. Then decide Scope B from measured A/B latency — not from assumption.

## 7. Reading order for whoever picks this up

1. This doc (design + gates)
2. `wiki/TERMUX-AI-RE.md` — the protocol pattern being replicated
3. `wiki/DEVICE-CONTROL-MCP.md` — the working reference implementation
4. `wiki/INHOUSE-RELAY.md` — the relay envelope to normalize
5. `wiki/DEVICE-OWNER-AND-NEW-APPS.md` — permission reality before any app
6. MEMORY-CORE F-010/F-011/F-012/F-013/F-018/F-036/F-055 — hard rules

## 8. Honest status

Everything in §1 is VERIFIED or static RE; everything in §3–§4 is a **proposal with ungated design**. Nothing has been built, no watchdog entry added, no device action taken, no database edited. This doc itself is the only artifact of this session.
