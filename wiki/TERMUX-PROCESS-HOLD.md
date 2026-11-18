# TERMUX-PROCESS-HOLD — keeping the lab's processes alive (2026-11-18)

Owner asked for a "stable hold on processes". This doc records the *verified*
supervision chain, the real failure modes, the hardening applied on 2026-11-18,
and the Samsung/Termux community guidance that was checked. Read
`WATCHDOG-FLAP-KILL-ON-EXIT.md` first for the `--kill-on-exit` incident that
explains why the revive command looks the way it does.

## 1. The chain (VERIFIED 2026-11-18, device `ps -A -o pid,ppid,args`)

```
Termux app (pid 22002, uid 10386)
  └─ bash -l (22072)
       └─ sh /data/data/com.termux/files/home/devlab_keepalive.sh (22076, sleep 300 at check time)
            └─ proot 22122  (--no-kill-on-exit)
                 └─ /root/devlab_ensure_stack.sh
                      └─ bash /root/loop_watchdog.sh --daemon (22172)
                           └─ all supervised services (same TracerPid 22122)
```

The service count is **derived, never remembered** (F-036): read it from
`loop_watchdog.sh --status`. It was 22 at the time of writing; any number in
prose is a snapshot, not a fact.

- All supervised services are children of ONE watchdog under ONE proot — F-055.
  If proot 22122 dies SIGKILL, the whole stack goes with it.
- A second proot (22210, with `--kill-on-exit`) hosts the owner's other
  OpenCode session; it does not carry lab services.
- Loop heartbeat 6 s old at check time; `loop_watchdog.sh --health` rc 0 and
  the writer pid was alive. `--status` restarted the nostr bus at 08:43Z.
- `devlab_keepalive.log` last revive: 2026-11-18T07:03:40Z, verified heartbeat
  advance `1794985420 -> 1794985496` after the first service-restart pass.

## 2. Android-side layers (VERIFIED 2026-11-18, read-only)

| layer | observed state |
|---|---|
| wake lock | `termux:service-wakelock`, held ~1h39m, `mHoldingWakeLockSuspendBlocker=true` |
| Doze whitelist | `user,com.termux,10386` present in `dumpsys deviceidle whitelist` |
| phantom process killer | `settings_enable_monitor_phantom_procs=false`, `max_phantom_processes=2147483647` |
| proot revive | `--no-kill-on-exit` present in the keepalive's `proot-distro login` command |
| Android version | `ro.build.version.release=17`, SDK 37 (VERIFIED 2026-11-18 `getprop`); MEMORY-CORE F-001 corrected same day; undated "16" claims in older docs are historic |

`run-as com.termux` fails ("package not debuggable"), so no process can be
started *into* the Termux app from adb or from proot. Runtime changes that must
survive the session therefore need one command typed in an interactive Termux
shell; only the boot entry takes effect automatically at next boot.

## 3. Failure modes, honestly ranked

1. **Unwatched keeper (unbounded).** If `devlab_keepalive.sh` dies, nothing
   revives it: observed 24 h 53 m silence 2026-11-15/16, cause INCONCLUSIVE.
   Only OS boot, opening Termux, or a manual start recovered. Fixed 2026-11-18
   by `devlab_keeper_guard.sh` (below).
2. **Whole Termux app killed (unbounded).** Same recovery story. Samsung
   "lock app in Recents" and the background-limit lists reduce the chance but
   cannot prevent a forced stop. Owner-side UI steps in §5.
3. **proot/watchdog dies (bounded).** Keeper notices within its interval and
   `devlab_ensure_stack.sh` restarts the stack, proving success only after a
   fresh heartbeat survives the first service-restart pass (3 attempts).
4. **signal 36 kills individual spawns.** Retry in the parent; exposure is
   spawn count, not lifetime. Already handled by the watchdog and ensure-stack.

## 4. Hardening applied 2026-11-18 (all files under the Termux home)

Backups: `devlab_keepalive.sh.bak-20261118-hardening`,
`.termux/boot/10-devlab.bak-20261118-hardening`.

- `devlab_keepalive.sh`: `trap '' 36` added; `DEVLAB_KEEPALIVE_INTERVAL`
  default 300 s -> 60 s (faster detection). All four scripts pass `sh -n`.
- NEW `devlab_keeper_guard.sh` (0755): Termux-side loop, 60 s default
  (`DEVLAB_KEEPER_GUARD_INTERVAL`), checks the keeper via `/proc/<pid>/cmdline`
  (never pidfile `-s`), relaunches it with `setsid nohup` if gone, re-arms the
  wake lock, logs only restart events to `devlab_keeper_guard.log`, has a
  duplicate guard verified against `/proc`, and honours a pause file
  `~/devlab_keeper_guard.pause`. `sh ~/devlab_keeper_guard.sh --once` tests one pass.
- `.termux/boot/10-devlab`: added a boot entry launching the guard.
- NEW `.termux/boot/20-devlab-ensure` (0755, installed 2026-11-18 10:01Z):
  idempotent boot-time self-heal that runs AFTER `10-devlab`, waits 20 s for its
  launches to settle, then starts only what is missing (keeper, then guard). It
  never kills anything, so boot order cannot break it, and it is safe to run by
  hand — `sh ~/.termux/boot/20-devlab-ensure` is also the no-reboot path.
  Liveness is decided by `/proc/<pid>/cmdline` with a `$$` self-skip and
  bracketed pgrep patterns (VERIFIED 2026-11-18: reports keeper ALIVE, guard
  ABSENT against the pre-applier state, and an absent control correctly ABSENT).
  Logs to `~/devlab_ensure_boot.log`.
- NEW `devlab_apply_hardening.sh` (0755): one-shot applier — verifies the
  interval patch, restarts the keeper using its pidfile verified by `/proc`
  cmdline, then launches the guard (skipping it if already alive). Owner runs
  `sh ~/devlab_apply_hardening.sh` in Termux; the running keeper cannot pick up
  the file change by itself.
- All five files are mirrored in `tools/devlab-process-hold/` in this repo
  (byte-for-byte, `cmp`-verified), with install paths in that directory's
  README. The Termux private home is not in any mirror.

**Status at time of writing (2026-11-18 ~10:02Z):** files staged and
syntax-checked; `20-devlab-ensure` installed into the boot dir (VERIFIED
byte-identical, `cmp`). Runtime apply still PENDING: the live keeper is the
pre-patch instance (its pidfile was written 07:03:38, before the 09:02 patch),
and no guard exists — no pidfile, no log, no matching process (VERIFIED
2026-11-18 09:58Z). Two ways to close it: run `sh ~/devlab_apply_hardening.sh`
in Termux now, or simply reboot — at boot `10-devlab` starts the patched keeper
and the guard, and `20-devlab-ensure` re-checks both 20 s later. Verify afterwards from proot with
`ps -A -o pid,ppid,args | grep -E 'devlab_keepalive|keeper_guard' | grep -v grep`
(device-side) and `loop_watchdog.sh --health`.

## 5. Samsung steps still to be done by the owner (NOT yet applied)

From `dontkillmyapp.com/samsung` (RECORDED 2026-11-18, external source — treat
as guidance, not verified on this device):

1. Open Recent apps -> find Termux -> long-press the app icon -> **Lock app**.
   (On Android 13 that option is absent; on Android 14+ the site calls it
   "Keep open". This phone is Android 17, so check the actual menu.)
2. Settings -> Apps -> Termux -> Battery -> set **Unrestricted**.
3. Device care -> Battery -> three-dot -> Settings: turn **OFF** "Put unused
   apps to sleep" and "Auto-disable unused apps"; empty "Sleeping apps" and
   "Deep sleeping apps"; add Termux to "Never sleeping apps".
4. Before locking the screen, leave Termux in the foreground rather than
   going Home first — Samsung is reported to kill backgrounded apps on
   screen-off.
5. Re-check after firmware updates: Samsung is reported to re-add apps to the
   restricted lists.

## 6. Community research (RECORDED 2026-11-18, external)

- Termux wiki pages are behind an Anubis anti-bot wall; raw wiki fetch 404'd.
- `termux/termux-app` latest release is **v0.118.3** (2025-05-22): fixes an
  Android 16 QPR1 crash via hiddenapibypass 6.1 and declares
  `MANAGE_EXTERNAL_STORAGE` because Termux:API 0.51 was revoking storage
  permission. No newer release was returned by the GitHub API.
- Phantom-process issue `termux/termux-app#2366` is closed with a linked
  solution comment; the device already has the equivalent settings applied
  (§2), so no new action from that thread.
- The generic Google result the owner pasted (wake lock / battery / phantom
  processes / tmux) is already covered here except tmux, which is deliberately
  NOT installed: it would add a second, unmonitored supervision layer.
- The decisive lab-specific lesson remains F-039b/`WATCHDOG-FLAP-KILL-ON-EXIT`:
  `proot-distro login` appends `--kill-on-exit` by default, which killed the
  watchdog 1-3 s after each revive (232 starts logged). No generic Termux
  advice would have found that.
