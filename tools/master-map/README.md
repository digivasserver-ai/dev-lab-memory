# master-map generators (mirrored 2026-11-18)

`/root/MASTER_MAP.md`, `/root/STORAGE_MAP.md` and `/root/sessions/LATEST.md`
are auto-generated — never hand-edit them. These are byte-for-byte copies of
the generators (`cmp`-verified at mirror time), kept here so the map can be
rebuilt after a wipe.

| repo file | live path | role |
|---|---|---|
| `master_map.sh` | `/root/master_map.sh` | writes MASTER_MAP.md (system map) atomically |
| `map_storage.sh` | `/root/map_storage.sh` | the local/mega scan that feeds it: df/ps/who/history → storage_map.db → STORAGE_MAP.md + sessions/*.md atomically |
| `master_map_probe.py` | `/root/master_map_probe.py` | live data probe behind it (DB counts, SVC_TABLE, git state, ref repos) |

Change the generator, then regenerate with `/root/master_map.sh` — do not patch
the generated page.

2026-11-18 fix mirrored here: the SUPERVISION paragraph's stale "checks every
5 min" now reads `${DEVLAB_KEEPALIVE_INTERVAL:-60}s`, and it records the new
Termux-side `~/devlab_keeper_guard.sh`. The service count is derived live from
`loop_watchdog.sh` SVC_TABLE (22 at last check); never hard-code it in prose
(F-036). Related scripts + install paths: `tools/devlab-process-hold/`.
