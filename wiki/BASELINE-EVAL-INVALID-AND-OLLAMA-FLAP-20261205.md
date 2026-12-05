# The baseline eval is INVALID, and the tool that measured it committed the session's own error (2026-12-05)

Owner ask: *"begin the second phase"*. Phase 2 (QLoRA) is blocked on this host for measured
reasons; the runnable part was phase 5, the confusion-test baseline. It ran, and its result
must be thrown away — because the evaluator had the defect this whole session is about.

## What happened

`/root/home-model/eval/confusion_test.py` ran detached across both stock models:

```code
=== qwen25-coder-3b:latest : 0/8 ===
  [FAIL] What kernel is this host running?          (empty)
  [FAIL] What filesystem is /tmp on this host?      (empty)
  ...  every answer empty ...
  VERDICT: BASELINE FAIL - the corpus risk is real
=== qwen3:0.6b : 0/8 ===   identical
```

**Every answer was empty.** The cause is visible in the same window: ollama's port went
`HTTP 200` at 05:51, `HTTP 000` at 05:54, and `loop_watchdog --status` reports
`ollama local llm DOWN`. The service was dying mid-eval, so `curl` returned nothing, and my
script scored nothing as **FAIL**.

## The defect — F-012, committed by the measuring tool

`ok = any(w in low for w in want)` on an empty string is `False`, so empty scored as failure,
and the script then printed a confident causal claim: *"the corpus risk is real."*

**That is precisely the error this session has been correcting in every other direction:**
an empty or stale probe read as a measurement. Here it produced a verdict *more* confident
than the data allowed, in the tool whose entire job is to prevent exactly that.

Fixed — three outcomes, not two:

```python
if not a.strip():
    rows.append((q, None, "(empty response - INCONCLUSIVE, service likely down)"))
    continue
```

and the verdict block now refuses to grade a run with any unanswered question:

```code
VERDICT: INCONCLUSIVE - N of 8 had no answer. Re-run when the service is up.
```

## ollama is flapping, which is the actual blocker

| time | port | watchdog |
|---|---|---|
| earlier today | HTTP 000 | `DOWN` (pid 583 futex-blocked) |
| 05:51 | **HTTP 200** | `up (pid 12544)` — it had revived itself |
| 05:54 | HTTP 000 | `DOWN` — down again mid-eval |
| now | HTTP 000 | `DOWN` |

So the service recovered once and then failed again during the run it was supposed to serve.
The watchdog sees it; its 120 s backoff has not stabilised it. **Phase 5 cannot produce a
baseline until ollama holds, and that is a service fault, not a data or logic problem.**

## Phase 2 is genuinely blocked here, and this is the measurement

```code
PyTorch       ModuleNotFoundError
transformers  ModuleNotFoundError
peft          ModuleNotFoundError
libvulkan* / libOpenCL* : 0 files
host          aarch64, 7.1 GiB RAM
```

Not a configuration gap — the training stack and the GPU compute path do not exist on this
host, and the GPU that renders has no compute library behind it.

## State of the plan

| step | state |
|---|---|
| 1 dataset | DONE — 7,519 pairs, 16.6 MB, `wiki/TRAIN-DATASET-STEP1-20261205.md` |
| 2 QLoRA | **BLOCKED** — no PyTorch/transformers/peft, no GPU compute |
| 3 merge + GGUF | blocked (same) |
| 4 ollama import | ready, awaiting 2 |
| 5 confusion-test eval | **script ready and fixed; blocked on a flapping service** |

## Evidence tags

- **VERIFIED** (2026-12-05, live): the log at 1,225+ bytes showing 0/8 with empty answers on
  both models · ollama's port and watchdog state at 05:51 and 05:54 and now · the four
  `ModuleNotFoundError`s · 0 `libvulkan*`/`libOpenCL*` · the patched script at 3,342 bytes
  with the three-outcome scoring and the refusing verdict block.
- **REFUTED:** *"BASELINE FAIL — the corpus risk is real."* The run is INCONCLUSIVE; no
  baseline exists.
- **CORRECTED (my own tool):** the two-outcome scorer that turned empty into FAIL.
- **NOT CLAIMED:** anything about whether the stock models know the host. They were never
  actually asked — every question got an empty reply.
