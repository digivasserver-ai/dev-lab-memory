# The lab's confidence gate

**BUILT + VERIFIED 2026-12-08.** The first decision rule for the lab's attention
loop: not *what* to look at (that comes later), but **when to move on and when to
hold on**.

Companion to `wiki/POSITIONING-AND-TITLE-ARCHITECTURE.md` (the "nervous system"
framing) and to `SENTINEL-T10` (the continuity half). This is the half that
decides.

---

## 1. Time as a fraction of consciousness

The unit is not a job, it is an **interval**:

```
[t0, t1, receptor, attended | blind | unobserved]
```

A system is awake for exactly the interval it can account for. The fraction:

```
awareness = attended_seconds / (attended_seconds + blind_seconds + unobserved_seconds)
```

Blind is a first-class state, not an error — an unreadable sensor is the
**absence** of evidence, never a zero.

**Unobserved is the third state, added 2026-12-08 after the record was caught
lying about its own gaps.** Blind means *we looked and the probe failed*.
Unobserved means *we were not running*. They are different facts and they must
not share a label. An interval longer than two beat-widths is a break, not a
sample — the beat that follows it is healthy, but its health cannot vouch for
the time nobody was watching. See defect 8.

## 2. The loop (one process, one receptor)

`/root/lab_time/pulse.py` — 60 s beat by default (`PULSE_BEAT`).

| step | what it does | failure mode it prevents |
|---|---|---|
| **sense** | read the in-house relay queue; count rows, track two cursors | — |
| **predict** | state what the next beat should see, *with its falsifier* | acting on an unstated expectation |
| **check** | score the previous prediction against this sample | grading your own homework |
| **confidence** | aggregate the score history into a gate decision | a single lucky sample becoming policy |
| **record** | interval, check, settle → `timeline.jsonl` / `journal.jsonl` | "what has the lab been doing for 24 h" having no answer |

Run: `pulse.py --beat` (one pass) · `--watch` (loop) · `--status` (meter).

## 3. Confidence is three quantities, kept separate

They fail differently, so they are never collapsed into one number:

| quantity | formula | meaning |
|---|---|---|
| **agreement** | `(1 + confirmed) / (2 + confirmed + refuted)` | Laplace-smoothed hit rate. **0.50 = no information**, not "half right" |
| **evidence** | `n / (n + 3)` | how much a decision this many samples can carry (0.50 at n=3, 0.80 at n=12) |
| **freshness** | `1 − inconclusive / window` | a failed probe is absence of evidence and must never read as either verdict |

```
confidence = 0.5 + (agreement − 0.5) × evidence
```

So a perfect streak still starts at 0.5 and must **earn** its way up. That is the
point: one correct guess cannot open the gate.

## 4. The gate — five states, two thresholds

| state | condition | decision |
|---|---|---|
| `BLIND` | freshness < 0.70 | **hold** — fix the receptor, decide nothing |
| `GATHERING` | n < 3 | **hold** — not enough samples to have an opinion |
| `COMMITTED` | confidence ≥ 0.75 | **advance** — act on the prediction |
| `REVISING` | confidence ≤ 0.35 | **revise** — the predictor is wrong |
| `HOLDING` | 0.35 < confidence < 0.75 | **hold** — dead band: keep sampling |
| `PROVISIONAL` | patience spent (12 beats) | act on the majority, **flagged as forced** |

**Hysteresis** (the part that stops flapping): once `COMMITTED`, it is not
abandoned until confidence falls below **0.65**; once `REVISING`, it holds until
confidence rises above **0.45**. Enter at one threshold, leave at another.

**Patience** (the part that stops holding forever): an undecided loop is still a
decision. After `PATIENCE` (12) held beats the gate forces a call on the
majority, records `forced: true`, and resets. A decision made on a deadline must
say so in the record.

## 5. Measured calibration (not asserted)

`/root/bin/python3 /root/lab_time/calibrate.py` — two worlds, 23 beats:

| beats | world | confidence | state | gate |
|---|---|---|---|---|
| 1–3 | quiet | 0.50 → 0.60 | GATHERING | closed |
| 4–6 | quiet | 0.65 → 0.72 | HOLDING | closed |
| **7** | quiet | **0.750** | **COMMITTED** | **OPEN** (after 6 agreeing samples) |
| 8–9 | quiet | 0.77 → 0.79 | COMMITTED | open |
| B1–B4 | alternating traffic | 0.74 → 0.67 | COMMITTED | open (hysteresis holds to 0.65) |
| **B5** | alternating | **0.635** | **HOLDING** | **CLOSED** (released below 0.65) |
| B6–B14 | alternating | 0.65 → 0.58 | HOLDING | closed |
| +2 | still alternating | 0.540 | **PROVISIONAL** | open **(forced, patience spent)** |

Cost: 28 beats, **0 subprocesses per beat** (the only child ever spawned is one
relay pulse, and only on an anomaly with a 15-minute cooldown).

## 6. Eight defects found by RUNNING it (the reusable part)

Each was found by executing the loop and reading its own record, not by review.

1. **Self-confirmation.** The prediction baseline was `max_signal` (world only)
   but the check read `max_rowid` (world + our own heartbeat) — so the loop
   confirmed itself with its own pulse. *One cursor per question: the one that
   formed it.*
2. **Source/channel collision.** The own-pulse filter keyed on
   `source == "pulse"`, but "pulse" is also the **channel** name, so two real
   acks from another tab were silently discarded. *Identity is the sender's
   session, never the source string.*
3. **The record lied.** Reasons read "confidence 0.69 ≥ 0.75" when 0.69 was
   retained only by hysteresis. *A threshold in a reason string must be the
   threshold that actually fired.*
4. **Level instead of edge.** Once COMMITTED, a `settle` line was written on
   every beat (six consecutive "advance"). *A decision is an event; re-announcing
   it is the same defect as a heartbeat in its own inbox.*
5. **Spent patience re-fired.** After the forced call, the hold streak was not
   reset, so every later beat was forced too. *Reset the budget when you spend
   it.*
6. **State contradicted the gate.** A forced call printed `HOLDING` while the
   gate was open. *A forced decision is a third thing — `PROVISIONAL`.*
7. **Writer and reader disagreed on the heartbeat format.** `beat()` wrote JSON,
   `--status` split on whitespace, so the meter printed `heartbeat absent` while
   the loop was running one beat earlier. *"Absent" must mean absent, not "my
   parser failed" — the same rule as an empty probe never being a zero.*
8. **The record vouched for the time it was not running** (2026-12-08). The
   interval state was taken from the *current* sample and applied to the whole
   preceding gap, so a 20-minute stop followed by one healthy beat stamped
   1242 s **attended**. Measured on the real record: `timeline.jsonl` contained
   one such interval among four wide ones, and it alone made awareness read
   **1.000** when the honest figure over that history is **0.088** — 91% of the
   claimed attention was a period nothing was watching. *A break is not a
   sample: the health of the return cannot vouch for the absence. Unobserved is
   a third state.* This is the defect that matters most for the archive,
   because it is not a missing record — it is a record asserting attention it
   did not have. A missing record is honest; a false one is a charade.

## 7. What this does NOT prove

- **Awareness 100.00 % is meaningless in a calibration run** — 22 s of intervals
  measured back-to-back. The fraction only means something on a real 60 s beat
  over hours.
- **One receptor only** (the relay). Service count, mirror parity, thermal state
  and defect latency are not yet claims the gate can judge.
- **Not supervised.** Not in `SVC_TABLE`; editing the table needs a daemon
  restart and a running daemon keeps its old in-memory table.
- **`corrections.jsonl` is still empty** — the gate scores its own predictions,
  not yet whether a *belief* was wrong and got fixed.

## 8. Reproduce

```bash
/root/bin/python3 /root/lab_time/pulse.py --beat      # one pass
/root/bin/python3 /root/lab_time/pulse.py --status    # the meter
/root/bin/python3 /root/lab_time/calibrate.py         # the two-world curve
```

State: `/root/lab_time/{state.json,journal.jsonl,timeline.jsonl,heartbeat}`.
Pause: `touch /tmp/lab_calendar.pause` (honoured by the watch loop).
