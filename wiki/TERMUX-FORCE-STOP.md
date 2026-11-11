# TERMUX-FORCE-STOP — why opencode "restarts": Termux is force-stopped from Settings

**VERIFIED 2026-11-11 21:20Z** while diagnosing "opencode restarting frequently".

## Symptom
opencode dies and comes back, taking the whole proot with it. On arrival the
supervision stack was **0/17 services** with `loop_watchdog` heartbeat STALE
275 s and pidfile pid 28457 DEAD.

## Root cause (VERIFIED)
`com.android.settings` force-stops the Termux package. Once force-stopped, the
proot tree, opencode, the watchdog and the Termux-side keepalive are all gone,
and **nothing can restart them** — Android refuses to launch a force-stopped app
until a human opens it. That is why the lab comes back "restarted".

```
$ adb shell dumpsys activity exit-info com.termux
  timestamp=2026-11-11 23:13:58.361 pid=28489
  reason=10 (USER REQUESTED) subreason=21 (FORCE STOP)
  description=stop com.termux due to from pid 24822 (com.android.settings)

$ adb shell logcat -d -v time | grep "Force stopping com.termux"
  11-11 23:13:58.360 I/ActivityManager: Force stopping com.termux appid=10386
                                        user=0: from pid 24822 (com.android.settings)
```

Caller identified (VERIFIED): `logcat` shows `Zygote: Process 24822 created for
com.android.settings` at 23:12:09, then `HBD onStartInput - caller pid : 24822`
(active keyboard input) 23:12:10-23:13:05, then the force-stop at 23:13:58.
A foreground Settings process receiving input immediately before the stop is
consistent with a **person tapping Force stop**; no UI-automation app is
installed (no Tasker/MacroDroid/Automate). The "who tapped" part is inference,
the force-stop itself and its caller are VERIFIED.

## Frequency (VERIFIED)
16 recorded exits, **13 of them FORCE STOP from com.android.settings**:
2026-11-07 11:08 · 11-08 11:24 · 11-09 22:36 · 11-10 07:36, 07:54, 12:28,
12:33, 14:22, 16:18, 16:33, 16:50, 17:26, 18:12 · 11-11 23:13.
The other 3 are `reason=3 (LOW_MEMORY)` on 2026-11-07 (18:00, 22:29).

## Ruled out (each VERIFIED)
- **Phone reboot** — no. Real device uptime 56 497 s (15.7 h) via
  `adb shell cat /proc/uptime`. The proot's own `/proc/uptime` is a *fake static
  file* bind-mounted by proot-distro (`sysdata/uptime`), so "up 0 days 00:02" is
  an artifact and must never be read as a reboot.
- **Battery optimisation / Doze** — no. Termux IS whitelisted:
  `dumpsys deviceidle whitelist` → `user,com.termux,10386`.
- **Phantom process killer** — no. `settings_enable_monitor_phantom_procs=false`.
- **Ice Box / Thor freezer** — no. Termux is not in `pm list packages -d`
  (50 packages are disabled; Termux is not one of them).
- **"TracerPid: 9362" on every process** — that is **proot** (pid 9362 ran the
  proot command line), not a stray debugger. Normal proot ptrace, not DEFECT-41.
- **Memory** — a secondary contributor only: 4.4G/7.2G used, ~3.1G swap used,
  and 2 LOW_MEMORY exits, both on 11-07.

## Recovery (VERIFIED)
`/root/devlab_ensure_stack.sh` → `VERIFIED - heartbeat 1794432183 after 2s`,
then `loop_watchdog.sh --status` → **17/17 up, supervision gap: none**.

## Rules this reinforces
1. A force-stop is unrecoverable from inside. Outer watchdogs (Termux keepalive,
   boot script) are Termux processes and die with it — recovery needs a human.
2. **Do not force-stop Termux from Settings to "restart opencode."** That one
   action is the only one that guarantees nothing self-heals. Restarting just
   opencode, or running `devlab_ensure_stack.sh`, leaves the 17 services alive.
3. Never read proot's `/proc/uptime` as device uptime; ask the device over adb.


## Second incident set - 2026-11-11 22:20Z (VERIFIED)

The restart after 22:00Z was **not** an app kill. Four separate events, all timed:

| time (UTC) | event | evidence |
|---|---|---|
| 21:13:58 | Termux **force-stopped** by `com.android.settings` (caller pid 24822) | `dumpsys activity exit-info com.termux`, ExitInfo #0 `reason=10 (USER REQUESTED) subreason=21 (FORCE STOP)` |
| 21:39:49 | **device rebooted**, reason `reboot,rampluschanged` | `/proc/stat` `btime 1794433189`; `ro.boot.bootreason`, `sys.boot.reason`, `sys.boot.reason.last`, `persist.sys.boot.reason.history` all agree |
| 22:03:52 | **all 17 supervised services found dead inside 13 s**, then restarted | `/tmp/loop_watchdog.log` |
| 22:15:17 | watchdog daemon pid 24175 dead; new daemon pid 510 took over | same log; `--status` -> 18/18 up |
| 22:16:38 | openclaw supervisor **double-started** (7472 under the daemon + orphan 28133) | `/proc/*/cmdline` scan |

- **A RAM Plus change forces a full reboot.** The boot reason is literally
  `reboot,rampluschanged`, and the setting does not even shrink zram on this build
  (measured in `SM-S721B-TUNING.md` section 14).
- **The 22:03:52 mass death is UNEXPLAINED.** No `am_kill` and no `am_proc_died` for
  com.termux in that window, no reboot (Termux pid 9332 has been alive since boot), no
  force-stop, no `traced_perf`/`perfetto` line in logcat. The daemon survived; only its
  children died. Candidates with no evidence either way: a signal-36 storm, a manual
  `pkill` (nothing in audit.jsonl), or an LMK sweep (`dmesg` is denied for uid 2000).
  Do not read it as "the watchdog failed" - it detected and repaired the loss in 13 s.
- **Single point of failure (VERIFIED).** Every service, the daemon, opencode and the
  interactive session all carry `TracerPid: 10007` - one proot instance launched with
  `--kill-on-exit`. If that proot exits, the kernel SIGKILLs the whole lab at once.
  proot 14961 is only an idle Termux login shell (parent: com.termux pid 9332).

### Rules added

4. **Changing RAM Plus on this phone always reboots it.** Treat it as a reboot button,
   not a memory knob.
5. Read `btime` from `/proc/stat` over adb **before** blaming the app or the watchdog:
   a reboot resets every other explanation.
6. Duplicate services cannot be counted with `pgrep -f` (it self-matches); scan
   `/proc/*/cmdline` from a single python process instead.
