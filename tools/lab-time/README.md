# lab-time — the pulse loop and the relay confidence pipeline

Source snapshot of `/root/lab_time/` taken 2026-12-08. This directory exists
because the running copy lives in a directory that is **not a git repo**, so
without this snapshot the code has no version history and no mirror.

Two programs, one purpose: make the lab's own attention auditable.

| file | what it is |
|---|---|
| `pulse.py` | one receptor, one beat, one fraction. Samples the relay queue every 60 s, forms a prediction, checks it next beat, and maintains a confidence state. |
| `relay_pipeline.py` | INGEST → SCORE → GATE → RENDER → RELAY → AUDIT. Turns a **fact-shaped** record into a relay message, only when the gate opens. |
| `calibrate.py` | drives the gate with synthetic traffic so the thresholds are measured, not asserted. |
| `Modelfile.qwen35-0.8b` | the local rotor model definition (narrow classifier/router). |
| `timeline.jsonl` | the interval record the awareness figure is derived from — the DEFECT-8 evidence. |

Design record: `wiki/LAB-CONFIDENCE-GATE.md` and `wiki/RELAY-CONFIDENCE-PIPELINE.md`.

## The awareness unit

```
[t0, t1, receptor, attended | blind | unobserved]
awareness = attended_s / (attended_s + blind_s + unobserved_s)
```

Three states, not two:

- **attended** — we looked and it worked
- **blind** — we looked and the probe failed (absence of evidence, never a zero)
- **unobserved** — we were not running

## DEFECT 8 — the record vouched for time it was not running

The interval state was taken from the *current* sample and applied to the whole
preceding gap. A 1242 s stop between two runs was therefore stamped `attended`
by the healthy beat that followed it.

Measured on the real record:

```
as recorded        aware 1362s  blind 0s        awareness 1.000
re-read by gap     aware  120s  blind 0s  unobserved 1242s  awareness 0.088
```

**91% of the claimed attention did not exist.** The fix adds the third state
when `gap > 2 * TICK`. Historical rows are **not rewritten** — they keep what
they said; the corrected rule is applied at read time and a `correction` record
is appended to the journal. Corrections are children of facts, never
replacements.

Reproduce:

```sh
/root/bin/python3 pulse.py --status              # awareness + reclassified count
/root/bin/python3 relay_pipeline.py --demo       # 6 cases, no real send
```

## Boundaries — what this does NOT claim

- Not supervised. Adding it to `loop_watchdog.sh` `SVC_TABLE` needs a daemon
  restart, because a running daemon keeps its old in-memory table.
- No automatic producer wired yet: the `beat → fact → pipeline → relay` link is
  designed, not implemented. The pipeline is proven only against synthetic and
  hand-supplied facts.
- `lab-rotor` is a narrow classifier/router, not open-ended reasoning, and the
  OpenCode provider registration has not been proven through the interactive
  model picker.
- The confidence figure describes **this loop's** agreement history. It is not
  a measure of truth and it says nothing about anything the loop did not sample.
