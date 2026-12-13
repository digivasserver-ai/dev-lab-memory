# Thermal alarm relay (2026-12-13)

Owner ask: "keep a alarm to warn in relay temp" — after a gaming session warmed
the phone (battery 43–46 °C, Thermal Status 2 MODERATE).

**Built:** `/root/bin/thermal_alarm.py` — reads `/root/metrics/device.csv`
(already written every ~60 s by the supervised `device_metrics.py`), so the
alarm costs **zero extra ADB spawns**. It sends via `/root/inhouse-send`
(channel `ops`, source `thermal-alarm`) only on transitions:

- **ARMED** — once at startup, stating current status (proves the relay path).
- **WARN** — thermal status enters 2 (MODERATE) from below.
- **CRITICAL** — thermal status reaches 3 (SEVERE).
- **INCONCLUSIVE** — newest CSV row older than 300 s (collector down); reported
  as inconclusive, never as all-clear. Empty/unparseable = silent per-loop.

Re-arms after 2 consecutive samples below each threshold. State in
`/root/metrics/thermal_alarm_state.json` (atomic tmp+replace).

**Supervised:** SVC_TABLE entry `thermal alarm relay` in `loop_watchdog.sh`;
daemon restarted after the edit (a running daemon keeps its old table).
Verified: `--health` rc 0, service `up (pid 13717)`, pid alive via `kill -0`,
ARMED message in `/root/inhouse/queue.jsonl` rowid 2102 at 2026-12-13T19:18:50Z
with thermal status=2 at arm time.

**Disable:** remove the SVC_TABLE line and restart the watchdog daemon, or
`kill` the pid — the watchdog will restart it within ~120 s if the line stays.
Ignore file for the alarm: none (no `/tmp/ai_memory_pause`-style switch);
removing supervision is the off switch.
