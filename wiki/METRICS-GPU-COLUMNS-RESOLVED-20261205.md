# The metrics recorder's "empty GPU columns" — RESOLVED, and my diagnosis was wrong (2026-12-05)

Owner task carried from `41g`: "debug the metrics recorder's empty GPU columns by logging the
raw `sample()` dict from inside the daemon". Task complete. **The columns were never empty,
the daemon was never the problem, and the cause I had recorded was wrong.**

## What was actually true

`/root/metrics/device.csv` held **532 rows with 15 fields** written under an **11-column
header**. Three distinct defects, each hiding part of the picture:

| # | defect | effect | status |
|---|---|---|---|
| 1 | header written only when the file did not exist (`new = not os.path.exists(OUT)`); the GPU fields were added later | rows grew to 15 columns under an 11-column header. `csv.DictReader` maps the first 11 and dumps the four GPU values into the **`None` key**, so every header-keyed reader saw empty columns that were in fact full | **FIXED** — `ensure_header()` migrates in place, idempotently |
| 2 | the shell emits a **bare number** (`tr -dc '0-9'` strips `vkLoadingCount=`) while the parser required a `=` in the token | `vk_loads` and `vk_fails` were **0 of 532** populated — the one genuinely broken pair, in any reader | **FIXED** — `gpu_int()` accepts both shapes |
| 3 | a failed probe fabricated measurements: `d.get("load","0 0 0")` wrote `0 0 0` and mem/thermal/clk/cap blank | 50 rows since 15:52 read as *load zero, no data*, i.e. a healthy idle device | **FIXED** — `build_row({})` writes EMPTY fields and logs `PROBE FAILED` |

## The GPU series that no reader could see

After the header migration, **485 of 547 rows carry a GPU clock** and **482 carry gralloc**:

```
gpu_cur_khz : 0 kHz       286 rows   (idle)
             252000 kHz   166 rows
             315000 kHz     2 rows
             400000 kHz    27 rows
             450000 kHz     4 rows    (50% of the 900000 kHz maximum)
gralloc_kib : 86250 - 272811 KiB, median 119829 KiB
```

So the `22200000.sgpu` devfreq clock is **readable at shell uid and it genuinely moves** —
idle to 450 MHz and back, which is the time-series answer to the snapshot question `41y`
answered ("252000 of 900000 = 28 %, inside one read"). The `0` rows are the idle state, not
a failed probe, and the two are now distinguishable because defect 3 is fixed.

## Why the last 50 rows are blank — the actual operational state

**The ADB transport is gone.** `adb devices -l` returns an empty list; `/root/adb_main.sh`
answers *"no r12s (R5CY63RDARF) transport found within 8s"*; the last row with any real
reading is **15:52:52Z** (all four clusters capped at 1 440 000 kHz). `endpoint_sync.py`
(pid 3692) and `autoconnect.sh` (pid 15583) are both alive and have not recovered it, and
`adb connect 100.76.192.70:5555` produced no device. The recorder is healthy and the
supervised re-catch loops are running — the link itself is down, which is a phone-side fact
(USB unplugged, or the wireless-debugging port rotated past the loop's reach) and **not** a
recorder defect.

## Corrections to earlier records

- **`wiki/PERFORMANCE-APP-CONCEPT-20261205.md:76` said "the GPU columns of the recorder are
  still empty (unresolved defect, recorded in 41g), so a GPU state panel would be empty."**
  **REFUTED.** They were populated for 485 rows; the panel would not have been empty, and the
  defect that made them *look* empty was a header-width mismatch, not a probe failure.
- The session summary's cause — *"likely daemon adb/PATH difference"* — was wrong in the same
  way every other error this session was: I trusted a presentation (the reader's empty output)
  over the mechanism (the file's actual field layout). The daemon never had a PATH problem; it
  runs the same `adb_main.sh` the shell does.

## The durable rule

**A CSV whose header is narrower than its rows is a schema defect, not a data gap.** Any
`DictReader`/pandas read silently drops the surplus columns into `None`, so a consumer sees
"no data" while the data sits in the file. A schema change must rewrite the header in place —
and the width check belongs in the writer, not in the reader's hope.

## Evidence tags

- **VERIFIED** (2026-12-05, live): 532 fifteen-field rows under an 11-column header; 485 rows
  with `gpu_cur_khz`, 482 with `gralloc_kib`, 0 with `vk_loads` before the fix; the four
  offline assertions (bare-number vk, key=value vk, empty probe, header migration on a copy);
  the live restart writing `PROBE FAILED` with empty fields instead of `load1=0`.
- **VERIFIED**: `adb devices -l` empty, `adb_main.sh` no-transport, last good row 15:52:52Z.
- **CORRECTED**: `PERFORMANCE-APP-CONCEPT-20261205.md:76` (GPU columns are not empty).
- **REFUTED**: "the daemon cannot reach adb" as the cause of the empty GPU columns.
- **INCONCLUSIVE**: why the transport dropped at ~15:52 and whether it self-heals (the
  supervised loops are alive and have not recovered it in 50+ minutes). Restoring it is a
  phone-side action, not a lab one.
