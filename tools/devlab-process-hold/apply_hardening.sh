#!/data/data/com.termux/files/usr/bin/sh
# One-shot applier for the 2026-11-18 process-hold hardening.
# Run from an interactive Termux shell: sh ~/devlab_apply_hardening.sh
# Steps: verify the patched interval, restart the keeper, start the keeper guard.
trap '' 36
PREFIX=/data/data/com.termux/files/usr/bin
HOME_DIR=/data/data/com.termux/files/home
KEEP="$HOME_DIR/devlab_keepalive.sh"
GUARD="$HOME_DIR/devlab_keeper_guard.sh"

echo "== 1/3 verify patched keepalive interval =="
if grep -q 'DEVLAB_KEEPALIVE_INTERVAL:-60' "$KEEP"; then
  echo "OK: keeper default interval is 60s"
else
  echo "FAIL: keeper script is not patched - aborting"
  exit 1
fi

echo "== 2/3 restart keeper with new interval =="
p=$(cat "$HOME_DIR/devlab_keepalive.pid" 2>/dev/null)
if [ -n "$p" ] && grep -aq devlab_keepalive "/proc/$p/cmdline" 2>/dev/null; then
  kill "$p" && echo "stopped old keeper pid $p"
else
  echo "no live keeper found via pidfile (pattern check)"
fi
sleep 1
setsid nohup "$PREFIX/sh" "$KEEP" >>"$HOME_DIR/devlab_keepalive.log" 2>&1 &
echo "new keeper launched (pid $!)"

echo "== 3/3 start keeper guard =="
gp=$(cat "$HOME_DIR/devlab_keeper_guard.pid" 2>/dev/null)
if [ -n "$gp" ] && grep -aq devlab_keeper_guard "/proc/$gp/cmdline" 2>/dev/null; then
  echo "guard already alive (pid $gp)"
else
  setsid nohup "$PREFIX/sh" "$GUARD" >>"$HOME_DIR/devlab_keeper_guard.log" 2>&1 &
  echo "guard launched (pid $!)"
fi

echo "DONE. Verify from proot: ps -A -o pid,ppid,args | grep -E 'devlab_keepalive|keeper_guard' | grep -v grep"
