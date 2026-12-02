# Process census, device layer (2026-12-02)

Owner token: *"proccese"*. Read as a request for the process surface. Census taken with
`ps -A -o PID,PPID,USER,RSS,ARGS` **on the device layer**, not from the proot — because
the proot's `/proc` is fake and its view is a fraction of the truth (see
`LINUX-SIDE-VERIFY-20261202.md` and `PROCESS-VISIBILITY-IN-PROOT.md`). Read-only; nothing
changed.

## 1. The two populations, and why the number depends on where you stand

| layer | processes visible | why |
|---|---|---|
| proot (`/proc` walk) | ~115, **all one uid** (Termux) | `hidepid=invisible` + per-app mount namespace; the device's table is structurally invisible |
| **device layer (`ps -A` via adb)** | **976** | authoritative — this is the kernel's table |

**976** processes, against the 115 the proot can see. The earlier doc's figure is correct
*for its layer* and must never be quoted as "the device has 115 processes". Same rule as
the kernel identity and the CPU caps: the layer is part of the measurement.

By user (top 12): `root` **672**, `u0_a386` (Termux — the whole lab) **113**, `system` 75,
`wifi` 7, `radio` 5, `shell` 5, `audioserver` 4, `media` 4, `mediacodec` 4, `u0_a559` 4,
`cameraserver` 3, `nobody` 3.

The lab is **113 processes inside one Android app uid** (`u0_a386`, Termux). Everything
this session ran is in that 113.

## 2. Top RSS consumers

| process | RSS |
|---|---|
| `opencode serve --service` | **533,772 KB (~521 MB)** |
| `com.samsung.android.app.smartcapture` | 346,764 KB |
| `system_server` | 314,032 KB |
| `com.android.systemui` | 211,172 KB |
| `com.samsung.android.scs:text` | 190,368 KB |
| `python3` | 175,328 KB |
| `com.samsung.android.app.shealth:remote` | 160,408 KB |
| `com.google.android.gms` | 158,696 KB |
| `com.osp.app.signin` | 120,476 KB |
| `com.samsung.android.honeyboard` | 115,428 KB |
| `com.termux` | 105,164 KB |
| `openclaw-gateway` | 93,564 KB |

`opencode` at ~521 MB is the single largest consumer on the device — ahead of
`system_server`. With `opencode serve --port 49375` at 36 MB and the session's `opencode`
at 222 MB, the OpenCode fleet is well over half a gigabyte, on a device whose load average
was ~22 the same hour.

## 3. The lab's fleet, by parent

Two distinct parents organise the 113:

- **`ppid=1`** (direct children of init): `opencode serve --service` (26272),
  `loop_watchdog.sh --daemon` (25703), `openclaw-gateway` (29888), `library-base/server.py`
  (14915), `nostr_bus/relay.mjs` (29418), `webhook-runner/server.py` (31668).
- **`ppid=25703`** (children of the watchdog daemon): ~40 supervised services —
  `map_storage_loop.sh`, `relay_watch.sh`, `admin_loop_daemon.sh`, the five MCP servers
  (`device_control_mcp.py 8790`, `kazang_mcp.py 8791`, `social_mcp.py 8792`,
  `meta_business_mcp.py 8793`), `ai_memory_layer_v2.py` (51 MB),
  `sentinel_t10/heartbeat.py` (18 MB), `whatsapp serve` (13 MB), `tailscaled`,
  `pybridge.py`, `endpoint_sync.py`, `salesbot.py`, `inhouse_relay.py`, `inhouse_feed.py`,
  `inhouse_alert.py`, `token_watchdog.py`, `apkvision_mail_watch.sh`, `android_settings_sync.sh`,
  and the `--stdio` MCP children of `opencode serve` (26924-26953).

Also present: `devicediagnostics`, `dev.lab.pureshell` (launched during this session), and
three proot processes — 25653 (the lab proot, ppid 25585), 25736 and 27360 (`--kill-on-exit`,
the session proots), and 11145 (`libproot.so` inside the Horus app, a *third-party* proot).

**All four proot processes report `TracerPid=0`** — consistent with `F-055`'s correction
that proot roots are not necessarily traced by a surviving parent.

## 4. A false alarm I raised, then killed — recorded so nobody repeats it

`ps` showed **three** `loop_watchdog.sh --daemon` entries nested
(`25703` ppid 1 -> `29206` ppid 25703 -> `29207` ppid 29206) and **two**
`token_watchdog_loop.sh` entries nested the same way. I read that as a watchdog recursively
spawning itself, and started reporting a defect.

It is **not** a defect. Three independent checks:

1. **The child PIDs changed between reads** (27206 -> 29206 -> 29515 -> 29686, then empty).
   A self-respawning daemon would show a stable chain; this is churn.
2. **The daemon's own `comm` is `loop_watchdog.s`** — bash names a script process after the
   script basename truncated to 15 chars. So the comm name proves nothing about which entry
   is the daemon, which is what fooled me.
3. **One chain terminated in `pgrep -f -- /data/data/com.termux/files/usr/bin/puls...`**
   (pid 27208, ppid 27207) — a pattern check, exactly what a daemon supervising 39 services
   spawns per pass.

So the extra entries are the daemon's **own short-lived subshells and their `pgrep`
children, inheriting the script's argv**. At any instant the count is ~3: one daemon plus
one or two subshells.

Corroborating health evidence, all read: `--status` reports `RUNNING pid=25703` with every
service `up`; the heartbeat is fresh (`1796237261 25703`) and its pid is alive, which is
`F-039`'s actual test — a pidfile alone would have proved nothing.

**The error class matters more than the finding.** A `ps` listing showed me a duplicated
command line and I attributed it to a process rather than to how bash names its subshells.
Same failure as `enabled=0` read as "disabled", `58` read as a count, and the `enabled`/`fake`
confusions earlier today: **a probe's presentation of a thing read as a property of the
thing.** The correct move was exactly what settled it — several reads with a time gap, plus
reading the kernel's own view (`comm`) rather than the shell's (`ps`).

## Evidence tags

- **VERIFIED** (2026-12-02, read-only): 976 processes and the full user histogram; the RSS
  table; the parent topology; `TracerPid=0` on all four proots; the transient-child
  behaviour across three reads 6 s apart; the daemon's `comm`; the terminating `pgrep`; the
  watchdog's `RUNNING pid=25703` status and its fresh heartbeat.
- **REFUTED (my own claim):** "the watchdog recursively spawns itself." Subshells and
  pgrep children, not copies.
- **RECORDED:** the two-layer visibility split, with the proot's 115 explicitly scoped to
  its layer.
- **NOT CHECKED:** which of the 672 `root` processes are kernel threads versus real
  processes (the census counted `ps -A` rows including threads); whether the churn rate in
  the subshells is abnormal (no baseline exists — this is the first census, so "churn" is
  described, not judged).
- **INCONCLUSIVE:** nothing.
