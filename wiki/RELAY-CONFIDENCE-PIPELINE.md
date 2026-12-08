# Relay confidence pipeline

Built 2026-12-08. Local, private, **dry-run by default**. No relay message was
sent while building or testing this.

## Why it exists

The lab already had two halves that were not connected:

- **`/root/lab_time/pulse.py`** — a deterministic receptor that forms an
  expectation, checks it next beat, and turns evidence into a confidence gate
  (`BLIND`, `GATHERING`, `HOLDING`, `COMMITTED`, `REVISING`).
- **`/root/inhouse-send` / `127.0.0.1:8390`** — the in-house relay, which moves
  messages between lab roles.

What was missing is the middle: the rule that a fact-shaped record must carry
its own provenance, evidence boundary and falsifier before it is allowed to
become a relay *action*. That is `/root/lab_time/relay_pipeline.py`.

The guiding sentence:

> **The archive preserves facts, not performances. A conclusion is admitted
> only when it carries its own evidence, boundary, and falsifier.**

And the separation that makes it work:

> **Confidence gates action, never truth.**

## Pipeline

```text
candidate fact
  -> 1. INGEST     one atomic claim + source + method + observed_at + falsifier
  -> 2. SCORE      confirmed / refuted / INCONCLUSIVE -> confidence
  -> 3. GATE       BLIND | GATHERING | HOLDING | COMMITTED | REVISING
  -> 4. RENDER     one relay line carrying its own evidence boundary
  -> 5. RELAY      only on the edge into COMMITTED; dry-run unless --send
  -> 6. AUDIT      append-only facts.jsonl + decisions.jsonl
```

## The record is not a fact until it is fact-shaped

Required fields:

```json
{
  "id": "optional; derived from claim + observed_at when absent",
  "claim": "one atomic statement",
  "source": "where it came from",
  "source_sha": "optional explicit source fingerprint",
  "method": "how it was checked",
  "observed_at": "2026-12-08T09:00:00Z",
  "tag": "VERIFIED | RECORDED | DEFECT | REFUTED | INCONCLUSIVE",
  "evidence_sha": "required for VERIFIED and DEFECT",
  "falsifier": "what future evidence would change it",
  "samples": [{"verdict": "confirmed"}, {"verdict": "refuted"}],
  "supersedes": "optional fact id",
  "scope": "optional layer/domain"
}
```

A record missing `claim`, `source`, `method`, `falsifier`, `observed_at`, a valid
`tag`, or the evidence hash required by its tag is **INCONCLUSIVE** and cannot
pass. It is not softened into a low-confidence relay.

## Confidence (how much action the record can carry)

```text
agreement  = (1 + confirmed) / (2 + confirmed + refuted)
evidence   = n / (n + 3)          # 0.50 at n=3, 0.80 at n=12
freshness  = 1 - inconclusive/usable
conf       = 0.5 + (agreement - 0.5) * evidence
```

States and decisions:

| state | meaning | decision |
|---|---|---|
| `BLIND` | freshest samples are inconclusive | hold |
| `GATHERING` | fewer than 3 scorable samples | hold |
| `HOLDING` | confidence inside 0.35–0.75 | hold |
| `COMMITTED` | confidence ≥ 0.75 | relay |
| `REVISING` | confidence ≤ 0.35 | revise the record |

Hysteresis is load-bearing: a `COMMITTED` fact is not dropped on one marginal
sample while confidence stays ≥ 0.65; a `REVISING` fact is not reopened until it
clears 0.45. Edge-triggering is also load-bearing: a fact that is already
`COMMITTED` does not relay again on every evaluation. A global rate floor
(default 900 s) prevents a rapid series of different facts from becoming a
message storm.

## What a relay line contains

```text
[TAG] claim | source=<fingerprint> evidence=<fingerprint>
| conf=0.75 state=COMMITTED | falsifier=<boundary>
```

No raw queue text, no customer message, no credentials, no free-form narrative.
The relay line is the conclusion **with its evidence boundary attached**.

## Commands

```bash
# show every gate state without sending anything
/root/bin/python3 /root/lab_time/relay_pipeline.py --demo

# inspect the live pipeline state
/root/bin/python3 /root/lab_time/relay_pipeline.py --status

# evaluate one fact file (dry-run)
/root/bin/python3 /root/lab_time/relay_pipeline.py --fact fact.json

# actually relay one eligible fact to a target session
/root/bin/python3 /root/lab_time/relay_pipeline.py --fact fact.json \
  --send --target ses_...
```

Environment: `RELAY_PIPE_HOME`, `RELAY_PIPE_WINDOW`, `RELAY_PIPE_PATIENCE`,
`RELAY_PIPE_RATE_LIMIT`, `RELAY_PIPE_SEND_BIN`, `RELAY_PIPE_CHANNEL`,
`RELAY_PIPE_SOURCE`.

## Verification

`--demo` runs six cases against a temporary home and asserts by printed result:

- no samples -> `GATHERING`, blocked
- five inconclusive probes -> `BLIND`, blocked
- six refuted samples -> `REVISING`, blocked
- six confirmed samples -> `COMMITTED`, allowed
- missing source -> `INCONCLUSIVE`, blocked
- the same committed fact again -> blocked as a repeat edge

`py_compile` passes. This proves the gate logic; it does **not** prove a live
relay send, which is deliberately not performed by the demo.

Additional checks run against temporary homes:

- `facts.jsonl` receives the fact once, not once per evaluation.
- a repeated `COMMITTED` fact is blocked as an edge repeat.
- the `--send` path was exercised with a fake sender (`RELAY_PIPE_SEND_BIN`),
  proving the argv shape (`message`, `source`, `channel`, `target`) and rc
  handling without touching the real relay.
- a second different fact immediately after a send was blocked by the 900 s
  rate floor.
- `--send` returns rc 1 when the sender fails or the gate blocks; dry-run returns
  rc 0 for an inspection.

## Status and boundaries

- **VERIFIED**: the gate blocks malformed/blind/refuted records and allows one
  edge into `COMMITTED`; dry-run only.
- **NOT YET DONE**: no live relay send, no supervision in `loop_watchdog.sh`, no
  automatic fact producer, no schema migration, no retention policy for
  `facts.jsonl` / `decisions.jsonl`.
- It is not a truth machine. It is a custody-and-action filter over
  fact-shaped records.
