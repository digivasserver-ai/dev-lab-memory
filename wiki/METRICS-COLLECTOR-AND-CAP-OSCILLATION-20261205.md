# Real measurement software, and the first thing it proved (2026-12-05)

Owner ask: *"okay get some real mesurement software in"*. Built and started
`/root/bin/device_metrics.py` → `/root/metrics/device.csv`. And within two samples it
settled the question this lab has been asking all week.

## What was built

A time-series collector. One `adb shell` per sample (batched deliberately — spawn count is
what signal 36 kills), one CSV row per `METRICS_INTERVAL` (default 60 s), 7-day rotation:

```code
ts, iso, load1, load5, load15, memavail_kb, thermal, clk, cap, uncapped, top5
```

Why it was needed: every "did it get faster?", "was there a burst?", "was the cap ever
lifted?" this session was answered from a **snapshot**, and a snapshot cannot answer a rate
question. The lab had `devlab_bench` (one-shot benchmarks) and a shelf of ad-hoc probes but
no continuous record — which is why I repeatedly reported a value and then corrected it.

## The first thing it measured: the CPU cap oscillates

Three consecutive samples, one minute apart:

```code
sample    cpu0      cpu4      cpu7      cpu9     (scaling_max, kHz)
06:54:21  1728000   2304000   2496000   2496000     <- cpu7 at 86 % of hw max
06:55:22  1824000   2304000   2784000   2880000     <- lifted
06:56:22  1728000   2304000   2592000   2592000     <- dropped again
```

**The cap moves minute to minute.** cpu0 1.728 → 1.824 → 1.728 GHz; cpu7 2.496 → 2.880 →
2.592 GHz. So the owner's *"maybe the cpu has no limits there"* is answered precisely:
**sometimes yes, sometimes no.** Earlier this session I recorded "FULLY UNCAPPED" from a
single reading; that was a timestamped sample of an oscillating value, not a state.

This is the same class of correction as the build string (`S721BXXUFEZJ6` →
`S721BXXSGEZK1` mid-session) and the zram ratio (4.27× → 4.77×): **a single read of a moving
value is a sample, and quoting it as a fact is the error.** The collector exists so the next
one is a series instead of a guess.

## Two defects in my own build, recorded

1. **Trailing-separator bug** — `printf '%s:'` left `1728000:2304000:…:` on both `clk` and
   `cap`. Fixed to `%s ` and the collector restarted.
2. **`top5` is not a time series.** `dumpsys cpuinfo` is a *sliding* window (~100 s), so
   consecutive 60 s rows overlap and repeat the same values. Recorded in the collector's
   docstring as "indicative, not precise"; the clocks, load and MemAvailable columns are
   instantaneous and are the ones to trust for a rate question. **An attempt to insert that
   note failed on an anchor mismatch and was not retried** — the caveat lives here and in the
   owner briefing instead.

## Honest state

- **2 rows of clean data** at the time of writing; the collector was killed once mid-restart
  by SIGTERM and relaunched. It is running but **not yet supervised** — if it dies, the
  series stops and we are back to snapshots.
- **NOT supervised:** adding it to `loop_watchdog.sh`'s `SVC_TABLE` requires a daemon
  restart, and a running daemon keeps its old in-memory table — so that change costs a
  restart of the supervisor and was not made unilaterally.
- **NOT claimed:** that the collector is durable. It is a `nohup` process.

## Evidence tags

- **VERIFIED** (2026-12-05, live): the CSV schema and interval · three consecutive rows
  showing the cap moving between 1.728/2.496, 1.824/2.880 and 1.728/2.592 GHz · the trailing
  separator defect and its fix · the `dumpsys cpuinfo` sliding-window overlap.
- **CORRECTED:** the "FULLY UNCAPPED" reading is a sample of an oscillating value, not a
  state — and "sometimes uncapped" is the correct claim.
- **INCONCLUSIVE:** what moves the cap. `restricted_device_performance` was measured inert;
  `low_power=0`; the movement is not correlated with anything this lab has changed. The
  series will answer that if it runs long enough.
- **NOT DONE:** supervision, and any statistical claim about the cap — 3 rows is not a
  distribution.
