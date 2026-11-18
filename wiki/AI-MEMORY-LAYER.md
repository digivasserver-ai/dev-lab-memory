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
| `/root/ai_memory_layer.py` | v1 — **killed 2026-11-09**, kept as reference; **not to be restarted**. Its decency filter was back-ported from v2 the same day so the reference copy cannot mislead (§6) |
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
| Decency blocklist | password/secret/token/key/credential/ssn/card/cvv + PII regex (email, phone, IPv4) + **shape checks** (Luhn card/ID, inline credential, bearer/JWT, space-separated phone) | `check_decency()` — round-1 findings and fixes in §6 |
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
| no content filtering at v1 ship time | decency blocklist + PII regex + shape checks + category whitelist, tallied in `ai_state_v2.json`; the same `check_decency` was back-ported into v1 on 2026-11-09 so both files agree (verified on 18/18 probes) |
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

**Round-1 findings → fixed same day (2026-11-09).** The first probe round found the blocklist matched
*words* only. Every gap below was closed, then re-probed:

| probe (round 1) | then | now |
|---|---|---|
| `card number 4111111111111111` | PASS — no shape check | BLOCK: Luhn-valid 13–19 digit run |
| `sa id 8001015009087` | PASS | BLOCK: same Luhn run (13-digit IDs are Luhn-valid) |
| `pwd=hunter2` / `pw: x` | PASS | BLOCK: inline credential assignment |
| `Bearer eyJ…` | PASS | BLOCK: bearer token / JWT shape |
| `082 555 1234` (space-separated) | PASS | BLOCK: space-separated phone regex |
| `passwordless` | BLOCK — false positive | PASS: whole-word match |

**The fix caused its own regression, and probing is what caught it.** Plain `\bword\b` silently stopped
matching `secret_key`, `CLIENT_SECRET`, `password_file` and `passwords` (an underscore or a plural `s` *is*
a word boundary). The shipped rule is now `(?<![a-z])word(?:s)?(?![a-z])`, which keeps those blocked while
letting `passwordless` through. **18/18 probes behave as expected on both files.**

**Both CLIs carry the same filter.** v1 (killed, kept as a reference copy) was back-ported the identical
`check_decency` — a reference copy weaker than the live system is a trap for whoever reads it next.
Verified side-by-side: both files return the same verdict on all 18 probes.

**Still not PII-safe — say so.** No base64-blob detection, no SA ID *format* rules (checksum only),
no handling of mangled spellings, and nothing inspects attached files or images. This is a coarse filter
that raises the cost of an accidental leak, not a guarantee.

**Refusals are auditable without storing what was refused.** A block writes
`action: submit_blocked | decency_block`, the reason and a 12-hex `sha1` fingerprint — never the refused
text, which must not exist anywhere once refused. `--status` now reports
`Refusals in audit (incl. --submit)` counted from `audit.jsonl`, because `ai_state_v2.json`'s
`decency_checks_failed` only counts in-cycle rejections and cannot see `--submit` ones (the round-1 runs
showed `6 refusals … 0 failed`). The in-cycle figure is still printed, labelled `Decency (in-cycle)`.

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

## 9. Incident 2026-11-18 — two live copies, double-writing state

**VERIFIED 2026-11-18.** The layer had been running as **two processes for ~3h41m**, both
executing the same 5-minute cycle and both writing `ai_state_v2.json`:

| pid | PPid | age at detection | identity |
|---|---|---|---|
| `7232` | `28139` (= `loop_watchdog`) | 16m57s | the supervised child, restarted 10:29:15 |
| `27895` | `1` (orphaned) | 3h41m | survivor of the 07:04 `ensure_stack` launch |

`loop_watchdog` flagged it every ~30-40 s — nine times between `10:45:31Z` and `10:52:12Z`:

```
ai memory layer v2 DUPLICATE: 2 live processes match '/root/ai_memory_layer_v2.py': 7232 27895 - review manually, no auto-kill
```

**Impact.** Two readers/writers of one state file, last-writer-wins: cycles, counters and
observations from whichever process finished second survive while the other's are lost. This is
the most plausible cause of the continuous `ai_state_v2.json` / `ai_reasoning.jsonl` churn
observed the same day (files re-dirtying within seconds of every commit).

**Resolution.** `kill 27895` (the orphan). Re-verified after a full watchdog pass at `10:53:25Z`:
one process (`7232`, PPid `28139`), `ai_state_v2.json` still valid JSON (the layer writes
atomically, so the kill truncated nothing), `22/22 up, supervision gap: none`.

**How to spot it again** — the discriminator is the parent, not the age:

```bash
for p in $(pgrep -f 'ai_memory_layer_v2[.]py'); do
  awk -v p="$p" '/^PPid:/{print "pid "p" ppid "$2}' /proc/$p/status
done
```

A copy whose `PPid` is `1` is an orphan; the supervised one's `PPid` is the watchdog's pid.
The bracket in the pgrep pattern prevents the check matching its own command line.

**Why it happened — INCONCLUSIVE.** The watchdog logged `DOWN (no process matching ...)` at
`10:29:15` and restarted, while `27895` had been alive since 07:04 and matched the pattern. Whether
the check raced a `/proc` read, or `27895` was momentarily unreadable, is **not established**. Do
not record a cause without evidence.

**Design note — the no-auto-kill policy is deliberate.** The watchdog detects duplicates and
refuses to resolve them, because killing the wrong copy loses state. That means a duplicate
persists until a human or an agent acts; it will not self-heal. Check for duplicates after any
`ensure_stack` relaunch.
