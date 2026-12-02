# TERMUX LAYER FOCUS — performance & system-level work belongs on the Android side

**Owner directive 2026-12-02:** *"i need to focus all the performance and system level into termux."*
**Status: ACTED ON (VERIFIED fixes shipped) / RECORDED (directive + evidence).**

## 1. Why this is not a preference — the environment forces it (VERIFIED 2026-12-02)

Read live, one probe at a time, inside the proot:

| what | proot layer | Termux layer |
|---|---|---|
| `/proc/uptime`, `/proc/loadavg`, `/proc/stat`, `/proc/version` | **bind-mounted fakes** — uptime reads a frozen `124.08` s while `/proc/self/stat` says this process is `18379` s old (impossible) | real |
| `/proc/net/tcp` | `Permission denied` | readable |
| `/sys/class/power_suppy` | **does not exist** | real (battery) |
| `/system/bin/toolbox` (→ `getprop`) | `exec` → **`Operation not permitted`, rc=126** | works |
| `app_process` (→ all of `termux-api`, `am`, `dumpsys`) | same rc=126 — this is why termux-api dies here | works |
| CPU/memory tuning knobs | none without root | Samsung-capped, human-only |

Conclusion, stated plainly: **the proot is a blind layer.** It cannot read the real
kernel, the real clock, the real sockets, the real battery, or exec a single
system binary. Every performance or system-level fact that is *true* lives on the
Termux side, and the only route the proot has to the device is an **ADB hop**
(`adb_main.sh shell getprop/dumpsys` — verified working). A lab that does its
system-level thinking in the proot is reading fakes and calling them measurements.

## 2. What was actually broken (DEFECT-60, found and fixed 2026-12-02)

`~/devlab_keeper_guard.sh` is the outermost watcher: it revives the Termux keeper,
which revives the proot stack, which restores all 38 services. On 2026-11-18 the
lab recorded "a Termux-side guard also watches the keeper" and treated the chain
as closed. It was not — **nothing watched the guard.**

Verified state on discovery:

- pidfile `~/devlab_keeper_guard.pid` named **pid 31829**, and `kill -0 31829`
  answered **DEAD** (the documented DEFECT-16 hazard: a stale pidfile is non-empty
  while its process is dead);
- `~/devlab_keeper_guard.log` **did not exist** — a guard that never logged a
  single restart, i.e. it died silently;
- boot-log sightings bound the window: **guard alive at 11:50:21 (+02:00), dead by
  14:22 UTC ⇒ ~5 hours unguarded**;
- the keeper kept working the whole time (2788 revives logged, no outage), so this
  was a **latent hole, not a realised outage**;
- **cause of death: INCONCLUSIVE** — no log line, no exit record, phantom-process
  killer is effectively unlimited (`max_phantom_processes=2147483647`), Termux is
  Doze-whitelisted and `RUN_ANY_IN_BACKGROUND: allow`. Do not guess it.

### Fix (shipped, VERIFIED)

1. **Cross-layer supervision.** A 38th entry in `loop_watchdog.sh`'s `SVC_TABLE`,
   `"termux keeper guard|devlab_keeper_guard[.]sh|<Termux sh> <guard>|termux_keeper_guard|60"`,
   so the in-proot watchdog now pattern-supervises the Termux guard — the chain is
   now keeper → proot watchdog → guard → keeper, closed in both directions.
2. Guard relaunched **Termux-side** with Termux's own `sh` + `setsid`, verified
   **PPid=1** (orphan-safe, escapes the session proot's `--kill-on-exit`) and
   **exactly 1 live process** (the guard's own pid-aware duplicate check makes a
   second start a no-op).
3. Watchdog daemon restarted (old 13175 → new 3080) because a running daemon keeps
   its old in-memory table; **38/38 up, supervision gap: none.**

Backups: `/root/loop_watchdog.sh.bak-20261202-termuxguard`,
`~/devlab_keeper_guard.sh.bak-20261202-deadguard`.

## 3. DEFECT-61 — the probe that read a killed child as a dead service (mine, fixed)

The first version of `devlab_orient.sh`'s `alive()` returned "down" when its
`pgrep`/`grep` child produced no output. It printed `proot_watchdog=down` while
the daemon (pid 3080) was **alive** and the same `pgrep` pattern matched it one
command later. Cause: signal 36 killed a probe child, and the empty result was
read as absence — the exact anti-pattern F-012 forbids.

Fixed: **retry in the parent (3 attempts)** + an **independent second witness**
(`/proc/<pid>/cmdline` AND `kill -0` on the same pid). Re-ran twice: both passes
report `keeper=up guard=up proot_watchdog=up`. An empty probe must never again
surface as a service state.

## 4. The orientation probe — "where am I" in one call

`~/devlab_orient.sh` (mirror: `tools/devlab-orient/`), called by
`~/.termux/boot/20-devlab-ensure` on every wake-up. Writes atomically
(`~/devlab_orient.md` + `.json`, append-only `~/devlab_orient.log`).

It **detects its own layer** (own elapsed time vs `/proc/uptime`: a proot-side
process is always older than its fake uptime) and then:

- on the Termux layer: real uptime/load/meminfo, `/proc/net/tcp` listener count,
  `getprop` identity, `/sys/class/power_suppy` battery;
- on the proot layer: labels the unreadable facts **INCONCLUSIVE** rather than
  printing a plausible fake, and fills device facts **over ADB**.

Live output (proot-side run, VERIFIED):

```
layer: proot (fake /proc, no /system/bin exec, device reached only over ADB)
device: r12s (SM-S721B) - identity is ro.product.device, never the ADB transport
android: 17 / sdk 37 / patch 2026-10-05 / build CP2A.260605.016.S721BXXUFEZJ6
uptime: INCONCLUSIVE (proot fake: 124.08s frozen)   load: INCONCLUSIVE (proot fake)
battery:  status: 3 health: 2 present: true level: 11 temperature: 444
liveness: keeper=up guard=up proot_watchdog=up proot_roots=3
tcp listeners: INCONCLUSIVE (Permission denied in proot)
```

## 5. Measured device state this session (read-only, all VERIFIED)

- CPU caps: `cpu0/scaling_max_freq=1728000`, `cpu4=2208000`, `cpu7=2208000`.
  **This differs from the "all three clusters capped at 1.44 GHz" line in MEMORY-CORE
  and wiki/SM-S721B-TUNING.md** — treat 1.44 GHz as a *past* sample and re-read the
  live sysfs before quoting a cap. Samsung's policy still governs; the Device care
  UI is still the only human-usable lever.
- Power: `dumpsys battery` → `AC/USB/Wireless/Dock powered: false`, `status: 3`
  (discharging), `health: 2`, level **18% → 12% → 11%** across the session,
  temperature ~44.4 °C. **This is the live risk to the whole lab**: Android will
  start reaping background processes as it falls. Nothing in the lab can charge
  the phone; the honest action is to surface it, not to paper over it.
- `cached_apps_freezer = device_default` (not forced off) — worth revisiting if a
  supervised service is ever frozen mid-write.
- Termux posture (already good): Doze whitelist includes `com.termux` (uid 10386),
  `com.termux.api`, `com.termux.x11`; `cmd appops get com.termux RUN_ANY_IN_BACKGROUND`
  → `allow`.

## 6. Carry-forward rules

1. **System-level and performance facts are read on the Termux layer** (or over
   ADB from it). A proot-side number for uptime/load/cpu/memory is a fake until
   proven otherwise.
2. **An empty probe is INCONCLUSIVE.** No probe result may be written as a service
   state, a count, or an absence without a second witness.
3. **Supervise the supervisors.** The guard being dead for 5 h is the class of
   defect this lab keeps finding in itself (DEFECT-15/16, 41, 45, 47, 48, 58);
   the fix is always the same shape — an independent pattern-based watcher with a
   heartbeat, never a pidfile.
4. Keep `~/devlab_orient.log` append-only and bounded; it is the boot narrative.