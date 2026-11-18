#!/bin/bash
# devlab_restart_watchdog.sh — restart the watchdog daemon safely, detached.
#
# WHY THIS EXISTS (2026-11-18): restarting loop_watchdog.sh from inside an
# OpenCode shell once killed that shell mid-restart (exit 143) and left the lab
# with NO supervisor and no relay/feed for ~4 minutes. The restart must not
# depend on the survival of the shell that asked for it, and it must not report
# success until a heartbeat stamped by the NEW pid exists.
#
# Invariants honoured:
#   - trap '' 36 first (signal-36 exposure: this is a short-lived script)
#   - never trust the pidfile: `kill -0` decides, and a stale pidfile is taken
#     over (the daemon does this itself, but we must not kill a live pid either)
#   - success is a HEARTBEAT from the new pid, not "the process exists"
#     (DEFECT-41/45: a fresh stamp over a dead writer read "healthy")
#   - writes nothing to the memory repo; log is /tmp only
#
# Usage:  devlab_restart_watchdog.sh            # restart if needed
#         devlab_restart_watchdog.sh --check    # report only, change nothing
trap '' 36
set -u

PIDFILE="/tmp/loop_watchdog.pid"
HB="/tmp/loop_watchdog.heartbeat"
LOG="/tmp/watchdog_restart.log"
MAX_WAIT=90

log() { echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) $*" | tee -a "$LOG"; }

live_pid() {
  # A pid from the pidfile is only "live" if the process exists AND is the
  # watchdog (never kill a recycled pid belonging to something else).
  local p
  p=$(cat "$PIDFILE" 2>/dev/null) || return 1
  [ -n "${p:-}" ] || return 1
  kill -0 "$p" 2>/dev/null || return 1
  tr '\0' ' ' < "/proc/$p/cmdline" 2>/dev/null | grep -q 'loop_watchdog.sh' || return 1
  printf '%s' "$p"
}

hb_state() {
  # prints "age pid" or nothing
  read -r s p < "$HB" 2>/dev/null || return 1
  [ -n "${s:-}" ] && [ -n "${p:-}" ] || return 1
  echo "$(( $(date +%s) - s )) $p"
}

CHECK_ONLY=0
[ "${1:-}" = "--check" ] && CHECK_ONLY=1

OLD=$(live_pid) && log "watchdog currently live: pid $OLD" || log "no live watchdog (pidfile: $(cat "$PIDFILE" 2>/dev/null || echo none))"
if [ -n "${OLD:-}" ]; then
  if [ "$CHECK_ONLY" -eq 1 ]; then
    log "--check: not restarting"
    exit 0
  fi
  log "sending TERM to $OLD"
  kill "$OLD" 2>/dev/null
  for _ in $(seq 1 20); do
    kill -0 "$OLD" 2>/dev/null || break
    sleep 0.5
  done
  if kill -0 "$OLD" 2>/dev/null; then
    log "pid $OLD ignored TERM - sending KILL"
    kill -9 "$OLD" 2>/dev/null
    sleep 1
  fi
  log "old daemon gone"
elif [ "$CHECK_ONLY" -eq 1 ]; then
  log "--check: watchdog is DOWN"
  exit 1
fi

log "starting new daemon"
setsid setsid nohup /root/loop_watchdog.sh --daemon >/tmp/loop_watchdog.out 2>&1 </dev/null &
NEW_GUESS=$!

# Wait for a heartbeat whose writer pid is alive. The daemon may take over an
# old pid, so read the pid from the heartbeat rather than trusting $!.
for i in $(seq 1 "$MAX_WAIT"); do
  sleep 1
  if read -r st pid < "$HB" 2>/dev/null; then
    age=$(( $(date +%s) - st ))
    if [ "$age" -le 20 ] && kill -0 "$pid" 2>/dev/null; then
      log "OK: heartbeat ${age}s old, writer pid $pid alive (after ${i}s)"
      /root/loop_watchdog.sh --health 2>&1 | tee -a "$LOG"
      exit 0
    fi
  fi
done

log "FAILED: no fresh heartbeat from a live writer within ${MAX_WAIT}s"
log "launcher pid was $NEW_GUESS; daemon out tail:"
tail -5 /tmp/loop_watchdog.out 2>/dev/null | tee -a "$LOG"
exit 1
