# Request-router as an OpenCode MCP server — integration research (2026-11-30)

**Status: APPLIED + VERIFIED LIVE 2026-11-30 (owner go: "continue linux intergration").** The block below was inserted after `device-control` in `opencode.jsonc`; OpenCode picked it up with no restart and the tool catalog now carries the router's 9 tools.

## 1. What was built (VERIFIED 2026-11-30)
`/root/request-router/router.py` gained a `--stdio` JSON-RPC 2.0 mode:
- `initialize` → protocolVersion 2024-11-05, serverInfo `request-router` 0.2
- `tools/list` → the 7 verbs as MCP tools with input schemas
- `tools/call` → delegates to the SAME `call()` policy (no bypass)

Live proof (VERIFY):
```
printf '%s\n' '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"data","arguments":{"query":"zram tuning","k":2}}}' \
  | /root/bin/python3 /root/request-router/router.py --stdio
→ isError:false, 2 chunks from wiki/SM-S721B-TUNING.md, source:"mcp"
# tap without act-enabled → isError:true, "POLICY_DENIED: act mode off"
```
Selftest 28/28 PASS (A0 ×7 incl. data/word/explain, A2 ×2, A4 ×10, A3 ×3, stdio ×3, relay-bridge ×3 — no-replay seeding, prefix gating, pause gate). Two verbs were added after the original 22/22 record: `word` (offline WordNet `wn -synsn`; note `wn` exits with the SENSE COUNT, not 0) and `explain` (personal shorthand dict + WordNet; allows digit-bearing keys like `v2`/`rule13`). A defect from the `word` edit — accidental replacement of `h_ping` — was found by the live test and fixed; regression tests added.

## 2. The OpenCode MCP registration pattern (VERIFIED, read from config)
Existing local servers in `/root/.config/opencode/opencode.jsonc` use:
```jsonc
"device-control": {
  "type": "local",
  "command": ["python3", "/root/device_control_mcp.py", "--stdio"],
  "enabled": true,
  "environment": {
    "PATH": "/usr/local/bin:/root/bin:/usr/bin:/bin:/usr/sbin:/sbin",
    "HOME": "/root",
    "ADB": "/root/adb_main.sh"
  }
}
```
Others follow the same shape: `kazang` (`/root/kazang_mcp.py --stdio`),
`flash`, `social`, `meta_business` — all `type:local`, `python3 <path> --stdio`, `enabled:true`.

## 3. Copy-paste registration (NOT APPLIED — needs explicit go)
```jsonc
"request-router": {
  "type": "local",
  "command": ["/root/bin/python3", "/root/request-router/router.py", "--stdio"],
  "enabled": true,
  "environment": {
    "PATH": "/usr/local/bin:/root/bin:/usr/bin:/bin:/usr/sbin:/sbin",
    "HOME": "/root"
  }
}
```
Config changes reload automatically (per `wiki/AI-MEMORY-V3.md` §5: no OpenCode restart).

## 4. Why NOT applied here
- Registering an always-on MCP server is a deliberate config change, not inspection.
- The router exposes ACT verbs (`tap`, `type`, `launch_app`) to any client; although
  the act gate denies them by default, adding a new tool surface deserves explicit owner go.
- `ALWAYS-ON` config currently has 5 instructions | 74 references; `memory_sync.sh`
  verifies paths. A new server must not break that config (parse it after any edit).

## 5. Safety invariants if it is registered later
- Act gate stays off until `touch /root/request-router/state/act-enabled` — never register with act mode on.
- `data` verb is offline (`--backend none`), no model call, no network, no spend.
- PII-shape refusals + fingerprint-only audit apply to stdio calls too.
- Do not register as a supervised watchdog service (A5) merely because it is an MCP server —
  stdio servers are invoked by the client, not daemonised (see `wiki/ANDROID-MODE-ORIENTATION.md` §NOT supervised).

## 6. Pre-application checks (VERIFIED 2026-11-30, still config untouched)
- `grep '"request-router"' opencode.jsonc` → no collision (name is free).
- Ran the router under the **exact** OpenCode command shape — fixed PATH
  `/usr/local/bin:/root/bin:/usr/bin:/bin:/usr/sbin:/sbin`, `HOME=/root`,
  `python3 /root/request-router/router.py --stdio` — initialize + tools/list both
  answered correctly; stderr only "[request-router] stdio mode ready".
- Reproduced `memory_sync.sh`'s own JSONC transform (lines 55-59: strip `//` line
  comments, trailing commas, control chars) and parsed the config with the proposed
  block merged in: baseline 14 MCP servers → 15, parse OK, router path exists.
  So the block is known-safe to apply — it was NOT applied (needs explicit go).

## 7. Repro
```
/root/bin/python3 /root/request-router/router.py --stdio   # paste JSON-RPC lines
/root/bin/python3 /root/request-router/selftest.py         # 28/28 PASS
grep -n -A10 '"device-control"' /root/.config/opencode/opencode.jsonc
```


## 8. APPLIED — what was done and what proves it (2026-11-30, VERIFIED)

1. **Pre-checks, all green:** `state/act-enabled` absent (act gate OFF) · `router.py` +
   `selftest.py` present, selftest `ALL CHECKS PASSED` · name free in config · config
   backed up to `opencode.jsonc.bak-20261130-routerint`.
2. **Edit:** the §3 block inserted after `device-control`, PATH written exactly as the
   doc's recipe (`/usr/local/bin:/root/bin:/usr/bin:/bin:/usr/sbin:/sbin`; a first pass
   duplicated `/usr/bin` and was corrected before verification).
3. **Config integrity:** re-parsed with `memory_sync.sh`'s own JSONC transform
   (strip `//`, trailing commas, control chars) → **parse OK, 15 MCP servers**,
   `request-router` present, every `type:local` command path exists.
4. **Live verification through OpenCode (no stdio shell needed):**
   `ping` → `{ok:true, pong:true, source:"mcp"}` · `status` → `device-control MCP
   reachable` · `word "dog"` → `primary:"dog, domestic dog, Canis familiaris",
   7 senses` (**rc 7 is `wn -synsn`'s exit status = the sense count**, per the router's
   own comment — not an error) · `data "zram tuning"` → 1 chunk from
   `wiki/SM-S721B-TUNING.md`, offline.
5. **Safety invariant re-proved live:** `tap` → `{"error":"POLICY_DENIED: act mode
   off","ok":false}`. ACT verbs exist as tools and are refused by policy, so the new
   surface adds observation, not action — which is exactly the condition the §4 note
   required before registering.
6. **Not supervised:** no `loop_watchdog.sh` SVC_TABLE entry, by design — stdio servers
   are client-invoked (§5).

**Correction to §3's note:** the doc said "config changes reload automatically (per
AI-MEMORY-V3 §5: no OpenCode restart)" — that is now **VERIFIED**, not assumed: the
tool catalog changed in-session after the edit, with no restart.
