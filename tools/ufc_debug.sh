#!/bin/bash
# WHY: first-pass UFC debug tool for the dev lab — discovers the phone's state,
# installed UFC-related packages, and the APKs in /sdcard/Download, in one
# batched process (signal-36 rule: exposure = process count, not length).
# Usage: ufc_debug.sh discover | trace <pkg> | rlog <pkg>
trap '' 36
set -u

ADB="/root/adb_main.sh"
DL="/sdcard/Download"
OUT="/tmp/ufc_debug_last.log"

log() { printf '%s\n' "$*" | tee -a "$OUT"; }

cmd="${1:-discover}"
pkg="${2:-}"

# Parent-side retry (lab rule: retry lives in the caller, and a killed probe
# is INCONCLUSIVE, never a match). Bounded: 3 attempts per call.
a() {
  local i out
  for i in 1 2 3; do
    out=$(timeout 90 $ADB "$@" 2>&1); local rc=$?
    [ -n "$out" ] && { printf '%s\n' "$out"; return 0; }
    sleep 2
  done
  return 1
}
getpid() { a shell pidof "$1" 2>/dev/null | tr -d '\r '; }
isnum() { case "${1:-}" in ''|*[!0-9]*) return 1;; *) return 0;; esac; }

case "$cmd" in
  discover)
    : > "$OUT"
    log "=== [1] ADB transport ==="
    timeout 25 $ADB devices -l 2>&1 | head -20
    log ""
    log "=== [2] installed packages matching ufc/mma/ea ==="
    timeout 40 $ADB shell pm list packages 2>/dev/null | tr -d '\r' \
      | grep -iE 'ufc|mma|ea\.|fighting|clash' || log "(no match or probe killed = INCONCLUSIVE)"
    log ""
    log "=== [3] APKs in $DL matching ufc/mma ==="
    ls -la "$DL" 2>/dev/null | grep -iE 'ufc|mma' || log "(none)"
    log ""
    log "=== [4] aapt2 location ==="
    command -v aapt2 || ls /data/data/com.termux/files/usr/bin/aapt2 2>/dev/null || log "aapt2 not on PATH"
    log ""
    log "=== [5] local builds/projects named ufc/mma ==="
    find /root /sdcard -maxdepth 3 -iname '*ufc*' -o -maxdepth 3 -iname '*ufcmobile*' 2>/dev/null | head -20 || true
    log "=== done: results in $OUT ==="
    ;;
  trace)
    # capture logcat crash/ANR evidence while launching $pkg
    [ -z "$pkg" ] && { echo "usage: ufc_debug.sh trace <pkg>"; exit 2; }
    : > "$OUT"
    log "=== clearing logcat ==="
    timeout 20 $ADB logcat -c 2>&1
    log "=== launching $pkg ==="
    monkey_out=$(timeout 30 $ADB shell monkey -p "$pkg" -c android.intent.category.LAUNCHER 1 2>&1 | tr -d '\r')
    log "$monkey_out"
    sleep 8
    log "=== crash/ANR/dalvik window (last 10 min) ==="
    timeout 60 $ADB logcat -d -t 3000 2>/dev/null | tr -d '\r' \
      | grep -iE 'FATAL|ANR in|beginning of crash|E AndroidRuntime|not responding|SIGSEGV|tombstone' \
      | tail -60 || log "(no crash lines matched — INCONCLUSIVE if output empty)"
    log "=== pid + version state ==="
    timeout 20 $ADB shell pidof "$pkg" 2>&1 | tr -d '\r'
    log "=== result in $OUT ==="
    ;;
  debug)
    : > "$OUT"
    PKGS="com.ea.gp.easportsufc2 com.ea.gp.easportsufc2beta com.sporty.mmaclash"
    log "=== [1] versions + install state (one dumpsys for all three) ==="
    timeout 60 $ADB shell dumpsys package $PKGS 2>/dev/null | tr -d '\r' \
      | grep -E 'Package \[|versionName|versionCode|pkgFlags|firstInstallTime|lastUpdateTime|codePath|primaryCpuAbi|minSdk|targetSdk' | head -60
    log ""
    log "=== [2] debuggable? (run-as succeeds iff DEBUGGABLE flag set) ==="
    for p in $PKGS; do
      r=$(timeout 15 $ADB shell run-as "$p" ls 2>&1 | tr -d '\r' | head -3)
      log "run-as $p => ${r:-EMPTY (INCONCLUSIVE, retry)}"
    done
    log ""
    log "=== [3] process state right now ==="
    for p in $PKGS; do
      log "$p pid=$(timeout 15 $ADB shell pidof "$p" 2>&1 | tr -d '\r')"
    done
    log ""
    log "=== [4] clear logcat, launch each, capture crash/ANR window ==="
    timeout 20 $ADB logcat -c 2>&1
    for p in $PKGS; do
      log "--- launching $p ---"
      timeout 30 $ADB shell monkey -p "$p" -c android.intent.category.LAUNCHER 1 2>&1 | tr -d '\r' | tail -2
      sleep 6
      log "pid after launch: $(timeout 15 $ADB shell pidof "$p" 2>&1 | tr -d '\r')"
    done
    sleep 4
    log ""
    log "=== [5] crash/ANR/jank evidence ==="
    timeout 90 $ADB logcat -d -t 4000 2>/dev/null | tr -d '\r' \
      | grep -iE 'FATAL EXCEPTION|ANR in|E AndroidRuntime|beginning of crash|SIGSEGV|tombstone|Force finishing|has died' \
      | tail -50 || log "(nothing matched — INCONCLUSIVE if dump empty, retry)"
    log "=== done: full log in $OUT ==="
    ;;
  deep)
    : > "$OUT"
    PKGS="com.ea.gp.easportsufc2 com.ea.gp.easportsufc2beta com.sporty.mmaclash"
    log "=== [1] install provenance (who installed each app) ==="
    timeout 60 $ADB shell dumpsys package $PKGS 2>/dev/null | tr -d '\r' \
      | grep -E 'Package \[|installerPackage|installInitiator|signatures|versionName' | head -40
    log ""
    log "=== [2] today's ANR traces: subject ==="
    timeout 25 $ADB shell "ls -lt /data/anr 2>/dev/null; head -c 1500 /data/anr/anr_2026-11-12-16-16-18-540" 2>&1 | tr -d '\r' | head -60
    log ""
    log "=== [3] mmaclash real behaviour (2 attempts, app-scoped log) ==="
    for attempt in 1 2; do
      timeout 20 $ADB logcat -c 2>/dev/null
      a shell monkey -p com.sporty.mmaclash -c android.intent.category.LAUNCHER 1 2>&1 | tr -d '\r' | tail -1
      sleep 14
      pid=$(getpid com.sporty.mmaclash)
      if isnum "$pid"; then
        log "attempt $attempt pid: $pid (ALIVE)"
        log "  Displayed + app exception lines:"
        a logcat -d 2>/dev/null | tr -d '\r' | grep -iE 'Displayed com.sporty.mmaclash|mmaclash.*(FATAL|Exception|ANR)' | tail -8
        break
      fi
      log "attempt $attempt pid: EMPTY (not alive — checking why)"
      d=$(a logcat -d 2>/dev/null | tr -d '\r' | grep -i 'mmaclash' | tail -15)
      log "${d:-  (no scoped log captured — INCONCLUSIVE, retried below)}"
    done
    log ""
    log "=== [4] working build health baseline (main EA UFC 2) ==="
    a shell monkey -p com.ea.gp.easportsufc2 -c android.intent.category.LAUNCHER 1 2>&1 | tr -d '\r' | tail -1
    sleep 18
    pid=$(getpid com.ea.gp.easportsufc2)
    if isnum "$pid"; then log "pid: $pid (ALIVE)"; else log "pid: EMPTY (not alive)"; fi
    a shell dumpsys gfxinfo com.ea.gp.easportsufc2 2>/dev/null | tr -d '\r' | grep -m3 -E 'Total frames rendered|Janky frames|percentile'
    log ""
    log "=== done: full log in $OUT ==="
    ;;
  *)
    echo "usage: ufc_debug.sh [discover | debug | deep | trace <pkg>]"; exit 2 ;;
esac
