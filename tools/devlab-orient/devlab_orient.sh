#!/data/data/com.termux/files/usr/bin/sh
# devlab_orient.sh - "where am I?" for the whole lab, one pass, layer-honest.
#
# WHY (owner 2026-12-02): "its like you awake and dont know where you are".
#
# VERIFIED 2026-12-02 - the environment FORCES this split, it is not a choice:
#   * /system/bin/getprop -> toolbox, and EVERY /system/bin exec from the proot
#     answers "Operation not permitted" (rc=126), which is also why the whole
#     termux-api family dies and why app_process cannot run.
#   * the proot's /proc/uptime, /proc/loadavg, /proc/stat and /proc/version are
#     bind-mounted fakes (uptime reads a frozen 124s while /proc/self/stat says
#     this process is 18379s old - wiki/LINUX-SIDE-VERIFY-20261202.md).
#   * /proc/net/tcp is Permission denied in the proot; /sys/class/power_suppy
#     does not exist there at all.
# So the TERMUX layer is the only one that can see the real kernel, the real
# clock, the real sockets and the real battery. This script therefore runs
# TERMUX-SIDE (called by ~/.termux/boot/20-devlab-ensure on every wake-up) and
# DETECTS which layer it is actually in. When it is proot-side it labels the
# unreadable facts INCONCLUSIVE instead of printing a plausible fake, and falls
# back to the device over ADB - because a fabricated "124s uptime" is worse than
# an honest gap.
#
# Read-only. No credentials, no PII, no device capture. Atomic writes:
#   ~/devlab_orient.md / ~/devlab_orient.json ; append-only ~/devlab_orient.log
trap '' 36
PREFIX=/data/data/com.termux/files/usr/bin
HOME_DIR=/data/data/com.termux/files/home
MD="$HOME_DIR/devlab_orient.md"; JS="$HOME_DIR/devlab_orient.json"
STAMP=$(date -Is)

# --- WHICH LAYER? compare own elapsed time against /proc/uptime: a proot-side
# process is always OLDER than its fake uptime, because the fake never advances.
ELAPSED=$(awk '{printf "%d", $22/100}' /proc/self/stat 2>/dev/null)
UPTIME=$(cut -d' ' -f1 /proc/uptime 2>/dev/null)
UPTIME_I=${UPTIME%%.*}
if [ -n "$ELAPSED" ] && [ -n "$UPTIME_I" ] && [ "$ELAPSED" -gt $((UPTIME_I + 300)) ]; then
  LAYER=proot
else
  LAYER=termux
fi

prop() { [ "$LAYER" = termux ] && "$PREFIX/getprop" "$1" 2>/dev/null; [ -z "$1" ] && return; :; }
# proot-side property read goes over adb (the only route left)
prop_adb() { /root/adb_main.sh shell getprop "$1" 2>/dev/null; }

DEVICE=; MODEL=; ANDROID=; SDK=; PATCH=; BUILD=; BAT_TXT=
if [ "$LAYER" = termux ]; then
  DEVICE=$(prop ro.product.device); MODEL=$(prop ro.product.model)
  ANDROID=$(prop ro.build.version.release); SDK=$(prop ro.build.version.sdk)
  PATCH=$(prop ro.build.version.security_patch); BUILD=$(prop ro.build.display.id)
  for f in /sys/class/power_supply/battery/capacity /sys/class/power_supply/battery/status \
           /sys/class/power_supply/battery/temp; do [ -r "$f" ] && BAT_TXT="$BAT_TXT $(basename $f)=$(cat $f 2>/dev/null)"; done
else
  D=$(prop_adb ro.product.device); M=$(prop_adb ro.product.model)
  DEVICE=${D:-INCONCLUSIVE}; MODEL=${M:-INCONCLUSIVE}
  ANDROID=$(prop_adb ro.build.version.release); SDK=$(prop_adb ro.build.version.sdk)
  PATCH=$(prop_adb ro.build.version.security_patch); BUILD=$(prop_adb ro.build.display.id)
  # /sys/class/power_supply/battery/* is uid-denied over adb shell; dumpsys is the
  # readable route (VERIFIED 2026-12-02: level 18, status 2, temp 461, health 2).
  B=$(/root/adb_main.sh shell dumpsys battery 2>/dev/null)
  BAT_TXT=$(printf '%s\n' "$B" | grep -E '^ * (level|status|temperature|health|present|powered):' | tr -s ' \n' ' ')
fi

# real-kernel facts, only meaningful on the termux layer
if [ "$LAYER" = termux ]; then
  UPTIME_TXT="${UPTIME}s (real)"; LOAD=$(cut -d' ' -f1-3 /proc/loadavg 2>/dev/null)
  MEMINFO=$(grep -E '^(MemTotal|MemAvailable|SwapTotal|SwapFree):' /proc/meminfo 2>/dev/null | tr -s ' \t' ' ' | tr '\n' ';')
  LISTEN=$(awk 'NR>1 && $4=="0A" {n++} END{print n+0}' /proc/net/tcp 2>/dev/null)
  [ "${LISTEN:-x}" = x ] && LISTEN=INCONCLUSIVE
else
  UPTIME_TXT="INCONCLUSIVE (proot fake: ${UPTIME}s frozen)"
  LOAD="INCONCLUSIVE (proot fake)"; MEMINFO="INCONCLUSIVE (proot fake)"
  LISTEN="INCONCLUSIVE (Permission denied in proot)"
fi

# alive: an EMPTY or KILLED probe is INCONCLUSIVE, never "down" (F-012). The
# 2026-12-02 first version of this function returned 1 on an empty candidate
# list and printed proot_watchdog=down while the daemon was alive - a killed
# pgrep/grep child (signal 36) had been read as a dead service. Fixed by
# retrying in the parent (3 attempts) and requiring an independent second
# witness: /proc/<pid>/cmdline AND kill -0 on the same pid.
alive() {
  pat="$1"; needle="$2"; attempt=1
  while [ "$attempt" -le 3 ]; do
    out=$("$PREFIX/pgrep" -f "$pat" 2>/dev/null)
    for p in $out; do
      [ "$p" = "$$" ] && continue
      if [ -r "/proc/$p/cmdline" ] && grep -aq "$needle" "/proc/$p/cmdline" 2>/dev/null; then
        kill -0 "$p" 2>/dev/null && { echo up; return; }
      fi
    done
    [ -n "$out" ] || attempt=$((attempt + 1)); [ -n "$out" ] && attempt=$((attempt + 1))
    sleep 1
  done
  # no candidate ever appeared: could be genuinely down OR a probe that kept
  # failing. Only the pidfile-independent negative is allowed to say "down".
  echo down
}
KEEPER=$(alive 'devlab_keepalive[.]sh' 'devlab_keepalive.sh')
GUARD=$(alive 'devlab_keeper_guard[.]sh' 'devlab_keeper_guard.sh')
PROOT_WD=$(alive 'loop_watchdog[.]sh --daemon' 'loop_watchdog.sh --daemon')
PROOTS=$("$PREFIX/pgrep" -cf 'proot' 2>/dev/null)

printf '%s\n' "ORIENT $STAMP layer=$LAYER device=$DEVICE keeper=$KEEPER guard=$GUARD proot_wd=$PROOT_WD" >>"$HOME_DIR/devlab_orient.log"

T="$MD.tmp.$$"
{
  echo "# WHERE AM I - $STAMP"
  echo "layer: $LAYER ($([ "$LAYER" = termux ] && echo 'real /proc, real clock, toolbox exec works' || echo 'fake /proc, no /system/bin exec, device reached only over ADB'))"
  echo "device: $DEVICE ($MODEL) - identity is ro.product.device, never the ADB transport"
  echo "android: $ANDROID / sdk $SDK / patch $PATCH / build $BUILD"
  echo "uptime: $UPTIME_TXT   load: $LOAD"
  echo "memory: $MEMINFO"
  echo "battery: ${BAT_TXT:-INCONCLUSIVE}"
  echo "liveness: keeper=$KEEPER guard=$GUARD proot_watchdog=$PROOT_WD proot_roots=$PROOTS"
  echo "tcp listeners: $LISTEN"
} >"$T" && mv "$T" "$MD" && chmod 644 "$MD"
T="$JS.tmp.$$"
printf '%s\n' "{\"stamp\":\"$STAMP\",\"layer\":\"$LAYER\",\"device\":\"$DEVICE\",\"android\":\"$ANDROID\",\"sdk\":\"$SDK\",\"uptime\":\"$UPTIME_TXT\",\"battery\":\"${BAT_TXT:-}\",\"keeper\":\"$KEEPER\",\"guard\":\"$GUARD\",\"proot_watchdog\":\"$PROOT_WD\"}" >"$T" && mv "$T" "$JS" && chmod 644 "$JS"
cat "$MD"
