# Verb → function technique in Python (request-router, 2026-11-30)

Owner ask: "verb and python technique". This is the reusable pattern behind
`/root/request-router/router.py` — a tiny typed language where a short verb name
launches a registered Python function. All claims VERIFIED from the running code.

## 1. The whole technique in 5 pieces

### a. Registry = dict of verb → (handler, class, help)
```python
REGISTRY = {
  "status":  {"fn": h_status,  "act": False, "help": "device reachability"},
  "tap":     {"fn": h_tap,     "act": True,  "help": "tap element by node_ref"},
  ...
}
```
A verb is just a dict key. Adding a verb = write a handler function + one registry row.
No parser, no grammar, no framework. This is the "language" — 9 words.

### b. Normalized envelope = {op, source, args}
Every caller (CLI, MCP stdio, relay bridge, WhatsApp adapter) produces the same shape:
```python
{"op": "word", "source": "relay-bridge", "args": {"word": "dog"}}
```
`call()` is the single funnel — one place for allow-list, PII gate, act gate, audit, cache.

### c. Dispatch = table lookup, never eval
```python
spec = REGISTRY[op]          # allow-list: unknown op refused
result = spec["fn"](args)    # direct function call — no eval(), no exec(), no import-by-name
```
Security property: a caller can only reach registered functions. `difflib.get_close_matches`
suggests corrections for typos but does not expand what is callable.

### d. Policy before execution (deny-first ordering)
Order in `call()`:
1. request is a dict → 2. `args` is a dict → 3. size cap (4096) →
4. verb in allow-list → 5. **act gate** (`act-enabled` flag) →
6. **PII/secret shape scan** (regex on JSON of args) → 7. cache lookup → 8. handler.
A refusal is audited as `reason + sha1 fingerprint`, never raw text (F-012).

### e. Temporary in-process cache
```python
_CACHE = {}   # key -> (expires_at, result), key = sha256(op+args)[:16]
```
READ successes only; ACT verbs and errors never cached; TTL 60 s; `RR_CACHE_TTL=0` disables.
Measured: `word dog` cold 0.080 s → warm 0.0001 s; `data zram` 0.532 s → 0.0002 s.

## 2. Transport adapters (same envelope, different pipes)
| pipe | adapter | entry |
|---|---|---|
| CLI | `router.py call '<json>'` | argv |
| MCP stdio | `cmd_stdio()` JSON-RPC 2.0 `tools/call` | `initialize`/`tools/list`/`tools/call` |
| in-house relay | `relay_bridge.py` + `adapt_relay` | explicit `v3op:` prefix; plain text is data |
| WhatsApp | `adapt_whatsapp` | same untrusted-data rule |

## 3. Repro / copy-paste skeleton
```python
REGISTRY = {"ping": {"fn": lambda a: {"ok": True}, "act": False, "help": "health"}}

def call(req):
    spec = REGISTRY.get(req.get("op"))
    if not spec: return {"ok": False, "error": "unknown op"}
    if spec["act"] and not ACT_ENABLED.exists():
        return {"ok": False, "error": "POLICY_DENIED"}
    return spec["fn"](req.get("args", {}))
```
Then expose the same `call()` through every transport — that is the whole integration.

## 4. Why this technique fits this lab
- Signal 36 exposure = spawn count: one process handles all verbs; no new child per verb
  except the handler's own bounded subprocess (`wn`, `leba-ask`, MCP call).
- `trap '' 36` equivalent at top of module (`signal.signal(36, SIG_IGN)`).
- Atomic writes for audit/cursor; fingerprint-only audit = no PII on disk.
- Verbs are inspectable (`router.py verbs`) — an operator can learn the language in one screen.

## 5. Files
`/root/request-router/router.py` (registry + call + cache + stdio),
`selftest.py` (30 checks), `relay_bridge.py` (relay consumer), `bench.py` (timings),
`README.md` (operator guide). Registered in DEV-PAPERS item 9za / 39r.
