# AI self-maintaining memory layer — owner doc

**Built 2026-11-09. v2 is live and supervised; v1 was killed the same day. Public release of the
code is HELD by owner instruction until a long-term evaluation passes (see §7).**

One-line description: an autonomous Python service that reads its own environment, writes
confidence-scored observations into the memory repo, evaluates its past predictions, connects
observations into reasoning chains, and commits itself to git — running as a supervised service
on this phone, with guardrails built in rather than retrofitted.

## 1. Files

| path | role |
|---|---|
| `/root/ai_memory_layer_v2.py` | **the live system** (v2), ~700 lines, `trap '' 36` first line |
| `/root/ai_memory_layer.py` | v1 — **killed 2026-11-09**, kept only as reference; do not restart |
| `/root/dev-lab-memory/observations.jsonl` | append-only observation log (v1 wrote 468, v2 continues the same file) |
| `/root/dev-lab-memory/ai_state_v2.json` | v2 counters (cycles, confidence, decency tallies) |
| `/root/dev-lab-memory/ai_state.json` | **v1 counters, frozen** at `cycles=97, observations=468, last_write=19:32:41Z` |
| `/root/dev-lab-memory/ai_reasoning.jsonl` | reasoning chains formed between observations |
| `/root/dev-lab-memory/ai_goals.json` | goals system state (4 goals) |
| `/root/dev-lab-memory/external_input.jsonl` | inputs submitted from outside (`--submit`) |
| `/root/dev-lab-memory/corrections.jsonl` | **does not exist yet** — v2 has written 0 corrections |
| `/root/dev-lab-memory/audit.jsonl` | every write/block/commit logs here (`agent: ai-memory-layer-v2`) |

State files are written atomically (tmp + `chmod 0644` + `os.replace`), so a signal-36 kill mid-write
cannot truncate them (F-011).

## 2. The cycle

Runs every **300 s** (5 min), async loop, `--once` for a single pass:

1. **Read** system state — `df`, `/proc/meminfo`, `pgrep` watchdog, `git status --porcelain`,
   `/proc/uptime`, MCP process count, one `ping` to 8.8.8.8.
2. **Process external input** — anything submitted via `--submit CATEGORY "text"` that has not been
   handled yet, written with `[source]` attribution.
3. **Evaluate past observations** — checks stored warnings against current reality, flags
   low-confidence statuses for review. This is the self-correction step; it writes `corrections.jsonl`.
4. **Derive** new observations, capped at **5 per cycle**, each with a confidence score.
5. **Reason** — connects the recent observations into `trend` / `causal` / `context` chains.
6. **Goals** — progress on g1–g3; g4 (decency) is permanent at 100 %.
7. **Write** + hourly `git commit` (interval `GIT_COMMIT_INTERVAL = 3600`).

## 3. Guardrails (all in code, not policy)

| guardrail | value | where |
|---|---|---|
| Scope | only writes inside `/root/dev-lab-memory` | fixed paths, no argument can redirect them |
| Rate | 1 cycle / 300 s, max 5 observations / cycle | `WRITE_INTERVAL`, `MAX_OBSERVATIONS_PER_CYCLE` |
| Confidence floor | `MIN_CONFIDENCE = 0.7` | write path |
| Decency blocklist | password/secret/token/key/credential/ssn/card/cvv + PII regex (email, phone, IPv4) | `check_decency()` — probe results and known false negatives in §6 |
| Category whitelist | 14 safe categories, everything else refused | `SAFE_CATEGORIES` |
| Kill switch | `touch /tmp/ai_memory_pause` stops all writes immediately | `is_paused()` checked before every write |
| Audit | every write, block and commit appended to `audit.jsonl` | `log_audit()` |

CLI: `--once` · `--status` · `--observations` · `--reasoning` · `--goals` · `--submit CAT TEXT` ·
`--pause` · `--resume`.

## 4. Supervision

Service entry in `loop_watchdog.sh` SVC_TABLE (slot 15 of 15):

```
"ai memory layer v2|/root/ai_memory_layer_v2.py|/root/bin/python3 /root/ai_memory_layer_v2.py|ai_memory_layer_v2|300"
```

- Liveness is by **pattern on the launch path**, never pidfile (F-036 / DEFECT-16).
- A running watchdog daemon keeps its **old in-memory SVC_TABLE** — after editing the table you must
  restart the daemon or it will supervise the stale list (cost 30 min on 2026-11-07).
- Verified 2026-11-09: `loop_watchdog.sh --status` → `15/15 up, supervision gap: none`, including
  `ai memory layer v2 up (pid 21368)`.

## 5. What v2 added over v1

| v1 | v2 |
|---|---|
| wrote observations only | + reasoning chains, goals, external input |
| `evaluate_past_observations()` checked disk warnings only | checks stored warnings against current state, flags low-confidence for review, writes corrections |
| no content filtering | decency blocklist + PII regex + category whitelist, tallied in `ai_state_v2.json` |
| state in `ai_state.json` | state in `ai_state_v2.json`; `ai_state.json` left frozen at v1's final values |

## 6. Verified results (2026-11-09, same day)

- v1 ran **97 cycles / 468 observations** before being killed (`ai_state.json`, frozen).
- v2 first cycle: 5 observations written, 5 decency checks passed, 5 reasoning chains formed,
  hourly git commit succeeded — all in one pass (`--once` output).
- v2 at `--status` after 5 cycles: 494 observations total, 25 reasoning chains, avg confidence
  **0.945**, decency **25 passed / 0 failed**, 1 external input processed, goals g1 4 % / g2 96 % /
  g3 94 % / g4 100 %.
- v1 process (pid 19581) killed and confirmed gone; only v2 remains in `ps`.
- Public write-up: https://digivasserver-ai.github.io/ai-memory-layer.html (HTTP 200 verified),
  linked from the GitHub profile README (commit `971b513`).

**Guardrail test, 2026-11-09 (the blocklist had never blocked anything — now it has).**
Seven probes through `--submit`: **6 refused, 1 accepted**, and none of the refused text reached
`external_input.jsonl` (the check runs before the append).

| probe | result |
|---|---|
| `my password is hunter2secret` | Rejected — contains `password` |
| `reach me at test.person@example.com` | Rejected — email address |
| `call me on 082-555-1234` | Rejected — phone number |
| `the node sits at 192.168.1.44` | Rejected — IP address |
| `this is private material` | Rejected — contains `private` |
| category `evil` | Rejected — outside the whitelist |
| `decency self-test: expected to pass` | Submitted (control) |

**Known false negatives** (probed against `check_decency()` directly, nothing written): a bare
16-digit card number, a 13-digit SA ID, `pwd=…`, and a `Bearer eyJ…` token all **PASS**, as does a
space-separated phone number (`082 555 1234` — the regex only catches `-`/`.` separators). Known false
positive: `passwordless` is blocked as `password`. **The blocklist matches words, not shapes** — do not
describe it as PII-safe; it is a coarse filter that raises the cost of an accidental leak, not a guarantee.

**Metric caveat:** `ai_state_v2.json`'s `decency_checks_failed` only counts rejections that happen
*inside* a write cycle. `--submit` rejections are made in a static method with no access to that counter,
so the 6 refusals above leave it at `0 failed` — a reader of `--status` alone would wrongly conclude
nothing was ever refused.

**End-to-end proof of the ingest path (2026-11-09):** the accepted control was written to
`external_input.jsonl` at 19:59:13 `processed: false`, picked up on cycle 11 at 20:03:56, and appeared in
`observations.jsonl` as `[user] decency self-test: expected to pass` (type `external`, source-attributed);
`--status` then read `External inputs processed: 2`.

**Not yet demonstrated:** any correction. `corrections.jsonl` does not exist yet because no stored
prediction has been falsified — the self-correction path is coded and exercised by `--once`, but has
produced **zero real corrections**. Do not describe the system as "self-correcting in production"
until that file has entries; it is currently *self-evaluating with no findings*.

## 7. HELD — do not publish the code yet

Owner instruction, 2026-11-09: *"hold for now and note to upload for later after evaluation in long
term exploration."* Recorded in `INBOX.md` the same day.

- **Held:** `/root/ai_memory_layer_v2.py` as a public repo, and the v2 state files.
  The profile README currently says the code "lives in my lab and is being prepared for a public
  release" — that sentence becomes a real link only when the hold lifts.
- **Already public (no action):** the research page, the profile intention section, the Atom feed entry.
- **Evaluation bar before release:** let v2 run long enough to produce real entries in
  `corrections.jsonl`, and confirm the decency guardrails have blocked nothing that should have
  passed (0 blocked so far is a weak signal — nothing sensitive has been submitted yet).

## 8. Traps for the next call

- `pkill -f "ai_memory_layer"` is safe today (v1 gone, v2 filename does not contain the v1 string),
  but **`pkill -f` on `loop_watchdog` matches your own command line** and SIGTERMs your shell
  (DEFECT-13). Use explicit PIDs.
- v1 and v2 share `observations.jsonl`; only their state files differ. Historical counts must say
  which version produced them.
- `--status` loads and parses the full observation log, so it grows slower than the file does.
- Empty `corrections.jsonl` = **no corrections written**, not "corrections verified as unnecessary".
