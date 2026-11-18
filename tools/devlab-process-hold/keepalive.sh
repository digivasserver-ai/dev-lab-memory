#!/data/data/com.termux/files/usr/bin/sh
trap '' 36
# devlab_keepalive.sh - outermost watcher for the dev-lab stack (Termux side).
#
# WHY this exists: 2026-10-11, every proot service AND the in-proot watchdog
# (loop_watchdog.sh) died silently overnight (~03:00). MASTER_MAP issue 6 said
# "nothing supervises the watchdog" - true for anything INSIDE proot, because
# one kill event takes the whole tree. This loop lives in Termux, OUTSIDE
# proot: proot processes are real children of the Termux app, so we can see
# them here without logging in, and if they all died we re-enter proot once
# and start the watchdog, which restores all 8 services itself.
#
# Started at OS boot by ~/.termux/boot/10-devlab; re-armed by ~/.bashrc
# whenever an interactive Termux shell opens. Honest limit: if the whole
# Termux app is killed, only an OS boot, opening Termux, or a manual start
# recovers - that layer needs device-side mitigation (phantom-process
# settings via adb), still pending because the adb transport was down
# 2026-10-11.
#
# Logs ONLY on revive events (rare): ~/devlab_keepalive.log
# Test one cycle: sh ~/devlab_keepalive.sh --once

PREFIX=/data/data/com.termux/files/usr/bin
LOG="$HOME/devlab_keepalive.log"
PIDF="$HOME/devlab_keepalive.pid"
INTERVAL=${DEVLAB_KEEPALIVE_INTERVAL:-60}

check() {
  # Re-arm the wake lock every cycle: 00-wakelock only runs at OS boot, and
  # if the Termux app ever restarted without a reboot the lock is gone.
  # Without it Android suspends the CPU overnight and nothing runs at all.
  # Fails silently when the Termux app itself is dead - nothing can be done
  # from here.
  "$PREFIX/termux-wake-lock" >/dev/null 2>&1
  if ! "$PREFIX/pgrep" -f "loop_watchdog.sh --daemon" >/dev/null 2>&1; then
    # 2026-11-16: proot-distro login appends --kill-on-exit BY DEFAULT
    # (lib/python3.14/site-packages/proot_distro/commands/login/proot_cmd.py),
    # so a foreground revive killed the daemon it had just started the instant
    # the login returned. VERIFIED: daemon 3582 verified alive 15:36:25Z,
    # "revive pass done" at 15:36:26Z, pid gone by 15:36:28Z; 232 such daemon
    # starts in loop_watchdog.log. --no-kill-on-exit keeps the hosting proot
    # alive exactly as long as the daemon, so it is run detached here.
    if "$PREFIX/pgrep" -f "devlab_ensure_stack.sh" >/dev/null 2>&1; then
      echo "$(date -Is) watchdog absent but a revive is already in flight - waiting" >>"$LOG"
    else
      echo "$(date -Is) watchdog absent - reviving dev-lab stack (detached)" >>"$LOG"
      nohup "$PREFIX/proot-distro" login tumbleweed --no-kill-on-exit -- /root/devlab_ensure_stack.sh >>"$LOG" 2>&1 &
      echo "$(date -Is) revive launched in background (pid $!)" >>"$LOG"
    fi
  fi
}

if [ "${1:-}" = "--once" ]; then
  check
  exit 0
fi

# duplicate guard: pattern-based, never [ -s pidfile ] (DEFECT-16 rule).
# We verify the pidfile's pid still names THIS script in its /proc cmdline,
# which also survives pid reuse; grep of a specific /proc/<pid>/cmdline
# cannot self-match.
p=$(cat "$PIDF" 2>/dev/null)
if [ -n "$p" ] && [ "$p" != "$$" ] && grep -aq devlab_keepalive "/proc/$p/cmdline" 2>/dev/null; then
  exit 0  # another instance is alive
fi
echo $$ >"$PIDF"

while true; do
  check
  sleep "$INTERVAL"
done
