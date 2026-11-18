#!/data/data/com.termux/files/usr/bin/sh
# devlab_keeper_guard.sh - Termux-side watchdog for the outermost watcher.
#
# WHY: devlab_keepalive.sh is the only thing that revives the proot stack when
# the in-proot watchdog and all its services die. Nothing watched the keeper:
# on 2026-11-16 it went silent for 24h53m and nothing recovered until a manual
# start. This loop lives in Termux, OUTSIDE proot, checks the keeper's /proc
# cmdline every 60s and relaunches it once if it is gone. It cannot help if the
# whole Termux app is killed (only boot / opening Termux / manual start can).
#
# Started by ~/.termux/boot/10-devlab; pause with ~/devlab_keeper_guard.pause.
# Logs ONLY on restart events (rare): ~/devlab_keeper_guard.log
# Test one cycle: sh ~/devlab_keeper_guard.sh --once
trap '' 36
PREFIX=/data/data/com.termux/files/usr/bin
HOME_DIR=/data/data/com.termux/files/home
LOG="$HOME_DIR/devlab_keeper_guard.log"
PIDF="$HOME_DIR/devlab_keeper_guard.pid"
KEEPER="$HOME_DIR/devlab_keepalive.sh"
PAUSE="$HOME_DIR/devlab_keeper_guard.pause"
INTERVAL=${DEVLAB_KEEPER_GUARD_INTERVAL:-60}

keeper_alive() {
  for p in $($PREFIX/pgrep -f 'devlab_keepalive[.]sh' 2>/dev/null); do
    [ "$p" = "$$" ] && continue
    grep -aq 'devlab_keepalive.sh' "/proc/$p/cmdline" 2>/dev/null && return 0
  done
  return 1
}

check() {
  [ -e "$PAUSE" ] && return 0
  "$PREFIX/termux-wake-lock" >/dev/null 2>&1
  if ! keeper_alive; then
    echo "$(date -Is) keeper absent - restarting devlab_keepalive.sh" >>"$LOG"
    setsid nohup "$PREFIX/sh" "$KEEPER" >>"$LOG" 2>&1 &
    echo "$(date -Is) keeper relaunched (pid $!)" >>"$LOG"
  fi
}

if [ "${1:-}" = "--once" ]; then
  check
  exit 0
fi

# duplicate guard: verify the pidfile pid still names THIS script in /proc,
# which also survives pid reuse; a fixed-string grep cannot self-match.
p=$(cat "$PIDF" 2>/dev/null)
if [ -n "$p" ] && [ "$p" != "$$" ] && grep -aq devlab_keeper_guard "/proc/$p/cmdline" 2>/dev/null; then
  exit 0
fi
printf '%s\n' "$$" >"$PIDF.tmp" && mv "$PIDF.tmp" "$PIDF"

while true; do
  check
  sleep "$INTERVAL"
done
