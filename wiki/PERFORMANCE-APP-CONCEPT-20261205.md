# A performance app for this device — concept, grounded in today's measurements (2026-12-05)

Owner ask: *"samsung save docs and reserch and a possible performance app"*. The Samsung
research is verified intact (below). This is the app concept, built only from what this
session measured.

## The measured problem it would solve

Five facts, all verified live today:

```code
246 third-party packages installed, 11 of them never-launched  (froze 11 successfully)
CPU cap oscillates ~21 times/hour                             (1.44 -> 2.88 GHz and back)
MemAvailable falls to ~1.7 GB, MemFree to 127 MB             (swap thrash on system_server)
The lab's own proot is 64-88% of a core, mostly kernel time   (the largest single consumer)
A stray npm install reached 830 MB RSS and 86,889 major faults (killed by signal 36 repeatedly)
```

**None of that needs an AI, a cloud, or root.** It needs a supervisor that watches the
signals and acts on the reversible ones. That is a small app, and this session has already
prototyped every part of it as shell scripts.

## What it does — three functions, in priority order

### 1. Freeze (verified working, reversible)
`pm disable-user --user 0 <pkg>` puts an app in `enabled=3` (DISABLED_USER). Proven today on
11 never-launched packages with independent verification, plus a control package restored to
`enabled=1`. **Data is not deleted and every freeze has a matching `pm enable`.**

The app's value over the shell command: it picks the candidates from measurement rather than
from a list. Rule: freeze a third-party package only when `notLaunched=true` **and** it has
no accessibility service, no notification listener, no Device Admin, and is not a launcher,
IME, dialer or payment app. That last exclusion is the one that matters — this device holds a
live wallet, and `za.co.vodacom.vodapay` was in the never-launched set.

### 2. Watch (already built)
`/root/bin/device_metrics.py` + `metrics_watch.py` are the prototype: a CSV series and a
slope-fitting follower that projects memory-to-floor, load-to-danger, cap oscillation and
swap thrash. The app wraps the same logic with a UI and a policy hook instead of a cron.

### 3. Act on the projection (the honest part)
The follower already anticipates *"MEMORY FALLING … floor in ~72 min"*. The action that
follows from it is the hard part, and the walls decide it:

| projection | safe action from an app | needs root |
|---|---|---|
| memory falling | freeze the largest never-launched app; clear app caches (`pm trim-caches`) | — |
| thermal severe | suggest stopping the identified top consumer | — |
| cap oscillating | nothing — it moves on its own | — |
| swap thrashing on pid X | name it to the user | killing X |

**So the app can only ever *recommend* or *freeze*.** It cannot re-prioritise the scheduler,
cap a process, or clear another app's data without root, and root does not exist on this
device. Claiming otherwise would be the same overstatement this session keeps correcting.

## How it would run, given the walls

Privilege matters most, and there are exactly two options:

| option | how | verdict |
|---|---|---|
| normal app, no privileges | `pm disable-user` needs shell or DO | **cannot freeze** |
| via Shizuku / rish | uid 2000 shell, `pm` works — verified today | **viable** |
| as Device Owner | full `pm` control | Shizuku is already DO; a second DO is impossible |

**So: a normal APK + a Shizuku/rish bridge for the privileged verbs.** That is the same shape
as the lab's existing `device-control` MCP and `request-router`, both of which already gate
act-mode behind a flag — a pattern worth copying rather than reinventing.

## Honest scope, before anyone builds it

- **The freeze half is proven today**, as shell commands, with verification. The app adds
  selection and a UI, not a new capability.
- **The watch half is proven today** as scripts; the app adds a display and a policy.
- **The act half is mostly advisory.** Everything interesting needs root, and root is absent.
- ~~**The GPU columns of the recorder are still empty**~~ **CORRECTED 2026-12-05 — this was
  wrong.** They were populated for 485 rows; the *reader* was broken, not the data. See
  `wiki/METRICS-GPU-COLUMNS-RESOLVED-20261205.md`: an 11-column header sat over 15-column
  rows, so `csv.DictReader` put the GPU values in the `None` key. A GPU panel would have had
  data (sgpu 0-450 MHz, gralloc 86-273 MiB).
- **Not a claim that this improves anything measurable.** The freeze moved neither load
  average nor memory today, because the apps it froze were never running. The honest thesis
  is that it would *prevent* the next never-launched install from mattering, not that it
  speeds up a running phone.

## Evidence tags

- **VERIFIED** (2026-12-05, live): `pm disable-user` reversibility on 11 packages with a
  control · `notLaunched=true` selection · the cap oscillation rate · the memory and load
  numbers · the proot's share of CPU · the 246 third-party count.
- **RECORDED:** the prototype at `/root/bin/device_metrics.py` and `metrics_watch.py`.
- **INCONCLUSIVE:** whether freezing ever-launched apps (rather than never-launched ones)
  would measurably help — untested, and it is the version that would actually matter.
- **NOT CLAIMED:** any speed-up. The freeze demonstrably freed nothing today, and the doc
  says so.
