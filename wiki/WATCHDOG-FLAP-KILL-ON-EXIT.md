# Watchdog flap: the reviver was the killer (`--kill-on-exit`)

**DEFECT-47.** Found and fixed 2026-11-16. The lab had been running in ~5-minute
bursts for days, and had one total outage of 24 h 53 min that nothing repaired.

## Symptom (VERIFIED 2026-11-16 ~15:36Z)

```
/root/loop_watchdog.sh --health
  watchdog HEALTH: DEAD - heartbeat 40s old but its writer pid 3582 is gone
/root/loop_watchdog.sh --status
  0/18 up, supervision gap: 18 service(s) will be restarted within 30s
```

`kill -0 3582` → `No such process`, while `/tmp/loop_watchdog.pid` still named 3582.

## Evidence chain

### 1. The daemon and its children die together, ~200 times

From `/tmp/loop_watchdog.log` (4561 timestamped lines, 2026-11-06 → 2026-11-16):

| marker | count |
|---|---|
| `loop_watchdog started pid=` | **232** |
| `storage mapper loop: stale/DOWN` | 209 |
| `relay watcher: stale/DOWN` | 96 |
| `periodic init loop: stale/DOWN` | 94 |
| `token watchdog loop: stale/DOWN` | 94 |
| `android settings sync: stale/DOWN` | 86 |

Starts per day: 2026-11-12 **116**, 2026-11-13 30, 2026-11-14 16, 2026-11-15 37.
The inter-start interval is a near-constant **5.0–6.5 min** on those days — an
external timer's cadence, not a random crash.

### 2. The daemon dies 1–3 seconds after the reviver's own pass ends

`/data/data/com.termux/files/home/devlab_keepalive.log` around the outage:

```
2026-11-16T17:35:07+02:00 watchdog absent - reviving dev-lab stack
2026-11-16T15:35:07+00:00 devlab_ensure_stack: launch attempt 1/3
2026-11-16T15:36:25+00:00 devlab_ensure_stack: VERIFIED - heartbeat advanced
                        1794843307->1794843381 after first pass, daemon pid 3582 alive after 75s
2026-11-16T17:36:26+02:00 revive pass done (rc=0)
```

Daemon 3582 verified alive at **15:36:25Z**; the revive pass returned at
**15:36:26Z**; `kill -0 3582` failed at **15:36:28Z**. Same shape at 2026-11-15
14:41:50Z (pid 10375 verified, then gone before the next check).

### 3. The killer is proot-distro's default `--kill-on-exit` (VERIFIED in source)

`/data/data/com.termux/files/usr/lib/python3.14/site-packages/proot_distro/commands/login/proot_cmd.py`:

```python
def _add_proot_extensions(args, *, ..., no_kill_on_exit):
    if not IS_TERMUX:
        return
    if no_kill_on_exit:
        warn("option '--no-kill-on-exit' is enabled, after logout your "
             "session will be blocked until all processes are terminated.")
    else:
        args.append("--kill-on-exit")
```

`parser.py` defines the only escape hatch: `--no-kill-on-exit`
(`dest="no_kill_on_exit"`, `action="store_true"`).

So every `proot-distro login ... -- /root/devlab_ensure_stack.sh` tore down
every process it had just created the moment the login returned — including the
`setsid setsid nohup` watchdog, whose detachment is invisible to proot's
tracee-based cleanup. The reviver therefore produced a supervisor that was dead
seconds later, and all its services with it; the next keepalive pass found
"watchdog absent" and repeated the cycle forever.

**The lab was never stable for more than ~5 minutes while the keepalive was
working, and the keepalive's "success" (rc=0) was structurally meaningless.**

### 4. Nothing at all for 24 h 53 min (2026-11-15 14:41 → 2026-11-16 15:35)

Four *independent* service logs stop within 44 s of each other and resume
together — the whole-proot death pattern (F-055), not one daemon crashing:

| service log | last line before | first line after |
|---|---|---|
| `apkvision_mail_watch.log` | 2026-11-15 14:40:59 | 2026-11-16 15:35:28 |
| `salesbot.log` | 2026-11-15 14:41:18 | 2026-11-16 15:35:49 |
| `whatsapp_feed.log` | 2026-11-15 14:41:32 | 2026-11-16 15:35:46 |
| `android_settings_sync.log` | 2026-11-15 14:41:43 | 2026-11-16 15:36:11 |

`devlab_keepalive.log` itself is silent for exactly that window (last entry
14:41:50, next 15:35:07): the outer watcher was not running either, so nothing
could revive anything until it came back.

## Fix applied (2026-11-16)

`~/devlab_keepalive.sh`, revive branch:

```sh
# before
"$PREFIX/proot-distro" login tumbleweed -- /root/devlab_ensure_stack.sh >>"$LOG" 2>&1
rc=$?

# after
if "$PREFIX/pgrep" -f "devlab_ensure_stack.sh" >/dev/null 2>&1; then
  echo "$(date -Is) watchdog absent but a revive is already in flight - waiting" >>"$LOG"
else
  echo "$(date -Is) watchdog absent - reviving dev-lab stack (detached)" >>"$LOG"
  nohup "$PREFIX/proot-distro" login tumbleweed --no-kill-on-exit -- \
        /root/devlab_ensure_stack.sh >>"$LOG" 2>&1 &
  echo "$(date -Is) revive launched in background (pid $!)" >>"$LOG"
fi
```

Two changes, both required:

1. **`--no-kill-on-exit`** so the hosting proot does not execute its own
   descendants when `devlab_ensure_stack.sh` returns.
2. **Run the login detached (`&`)** because with the flag proot blocks until
   its children exit — a foreground revive would freeze the 5-minute keepalive
   loop forever. An in-flight guard prevents overlapping revives.

- backup: `~/devlab_keepalive.sh.bak-20261116-killonexit` (2506 bytes, Oct 11)
- patched: 3264 bytes, atomic write (tmp + `os.replace`), mode 0755 preserved
- syntax: `bash -n` → OK

### Activation status: INSTALLED BUT DORMANT (VERIFIED 2026-11-16 15:57Z)

The running keepalive (pid 2572, `sh .../devlab_keepalive.sh`, verified alive
after the edit) parsed the **old** `check()` into memory at start; editing the
file does not change a running shell's function body. The fix takes effect only
when that process restarts. Because its duplicate guard greps `/proc/<pid>/cmdline`,
the restart must kill the old instance first:

```sh
# in Termux (not proot)
pkill -f devlab_keepalive.sh
nohup sh ~/devlab_keepalive.sh >/dev/null 2>&1 &
tail -3 ~/devlab_keepalive.log
```

A fresh interactive Termux shell also re-arms it via `~/.bashrc`, but only after
the old instance is gone; an OS boot always does.

## Verification recipe (run after activation)

1. Confirm the flag reaches proot: next revive line must read
   `reviving dev-lab stack (detached)` and be followed by
   `revive launched in background (pid N)` — **not** `revive pass done (rc=0)`.
2. Confirm survival: the daemon pid from `loop_watchdog.sh --health` must still
   be alive **5+ minutes after** that revive line, i.e. after at least one more
   keepalive cycle.
3. Confirm stability over a day: count new `loop_watchdog started pid=` lines in
   `/tmp/loop_watchdog.log`. Before the fix this grew by dozens per day.

## Still unknown (INCONCLUSIVE, do not assume)

- **Why the keepalive itself went silent for 24 h 53 min.** Its log simply stops;
  there is no Termux-side death record, and the ADB transport was down when
  checked (`/root/adb_main.sh` → `no r12s (R5CY63RDARF) transport found within 8s`),
  so the device-side process/battery state could not be read. Prime suspect is
  Android killing or suspending the Termux app (phantom-process killer / battery
  optimisation), which is the long-standing pending mitigation in MASTER_MAP
  issue 6. **Not verified.**
- Whether `--no-kill-on-exit` leave-behind processes are ever reaped on this
  setup. The flag's own warning says the login waits for children; with the
  login detached that wait happens in the background, and a dead daemon means
  the next keepalive pass starts a new one. Watch for duplicate proot sessions
  (`proot-distro ps` from Termux).

## Method note

Counting `restarted OK` lines with `grep -c '\] (.+?): restarted OK'` returns 0
because restarts are logged as `"<service> restarted OK (pid N)"` — **no colon**.
That empty result is INCONCLUSIVE, not evidence of zero restarts; the DOWN-event
counts above come from a pattern that does match.
