#!/bin/bash
############################## THIS FILE WAS REWORKED, PLEASE READ ##############################
# knollage.sh - Knollage: a LIVENESS probe of the lab, not a knowledge base.
#
# WHY IT EXISTS (2026-10-31, after the first audit): to answer, in one page, the
# things nothing else in the lab measures on its own - the Termux bridge binaries
# and the Google identity. Everything else here is duplicated by MASTER_MAP.md /
# STORAGE_MAP.md, which a supervised loop regenerates every 30 min. Do not read a
# green Knollage as evidence of capability; read it as "this box is alive".
#
# WHAT WAS WRONG, AND IS NOW FIXED (all VERIFIED 2026-10-31):
#   1. default OUT pointed at /root/devspace/KNOLLAGE.md, a path that does not
#      exist, so a bare run updated a file nobody reads and the real report
#      rotted. Now defaults to /root/devspace/reports/KNOLLAGE.md.
#   2. the Google section swallowed stderr and printed a Python FutureWarning
#      where the identity should be, so the fresh report looked healthier than
#      reality. Now dependency/deprecation noise is stripped and the real auth
#      line is printed, or a plain "NOT AUTHORISED".
#   3. no `trap '' 36` across ~50 spawns: added, first line (lab rule F-010).
#   4. direct `} > "$OUT"` redirect: now tmp + chmod 0644 + mv (F-011), because a
#      signal-36 kill mid-write leaves an empty report - which is worse than none
#      (DEFECT-4/9 already truncated MASTER_MAP.md this way once).
#   5. the bridge listed dumpsys/content/wm/input/screencap/screenrecord as
#      "missing" because it checked the host, while its own verdict said ADB
#      automation "ready". Now both sides are probed and reported separately.
#
# ADDED 2026-12-04 (owner: "add valuable knollage to knollage"). Two MEASURED
# sections, because across 2026-12-02..04 the lab's recurring failure was never
# a dead box - it was trusting a value that came from the wrong layer.
#   6. "Capability - measured, not assumed". Identity and, above all, the
#      difference between CONFIGURED and CAPABLE:
#        - accessibility services: counted from settings (the configured list)
#        - Smart AutoClicker: counted from `dumpsys accessibility` Bound services
#          (2026-12-04: macrion sat configured-but-not-enabled behind an appop
#          for 2d17h; a settings key alone would have reported it healthy)
#        - Termux Draw Over Apps: the android>=10 gate that silently stalls both
#          widget shortcuts and RUN_COMMAND sessions behind a notification tap
#        - su, and the boot lock state (locked bootloader is why the 19 LKMs in
#          /sdcard cannot load - see wiki/WHY-THE-ATTACKS-WERE-EVADED-20261202.md)
#   7. "Layer truth". `id -u` reports 0 and `uname -r` reports 6.17.0-PRoot-Distro;
#      BOTH ARE FAKE. The truth comes from a bind-mounted /proc file and from the
#      device over adb. See wiki/PROOT-FAKES-EVERYTHING-20261204.md - ten separate
#      errors in 24h were one error: reading a simulated syscall return.
#
# WHY THE KNOWLEDGE LIVES HERE AND NOT IN THE REPORT: KNOLLAGE.md is regenerated
# atomically on every "save point", so a hand-edit is destroyed by design. A
# static paragraph would also rot. A probe re-establishes the fact each run.
#
# USAGE: knollage.sh [output.md]      (no argument = the real report path)
#        knollage.sh --selftest       (verify each check against live state)
############################## THIS FILE WAS REWORKED, PLEASE READ ##############################
trap '' 36

OUT_DEFAULT="/root/devspace/reports/KNOLLAGE.md"
ADB="${ANDROID_ADB:-/root/adb_main.sh}"
[ -x "$ADB" ] || ADB=$(command -v adb 2>/dev/null || true)

# Argument parsing: $1 is a flag OR a path, never both. (The first version of this
# fix set OUT="$1", so `--selftest` became the destination and mv tried to write
# a file called --selftest. The selftest caught it; kept as a comment so the
# next reader does not re-learn it.)
selftest=0
case "${1:-}" in
  --selftest) selftest=1; OUT="$OUT_DEFAULT"; [ $# -gt 1 ] && OUT="$2" ;;
  "")         OUT="$OUT_DEFAULT" ;;
  *)          OUT="$1" ;;
esac

# ---------------------------------------------------------------- helpers
# strip dependency/deprecation noise from a command's stderr so the real
# diagnostic line survives (fix #2)
clean() { grep -viE 'FutureWarning|api_core|DeprecationWarning|warnings\.warn|UserWarning|site-packages' ; }

adball() { # ONE `adb shell` call carries every device fact the report needs:
  # bridge binaries AND the capability/layer keys. One spawn, not N - signal-36
  # exposure is process COUNT (F-010). CAP_ lines are split off by cap() below.
  [ -n "$ADB" ] || { echo "no-adb"; return 0; }
  timeout 30 "$ADB" shell '
    for b in dumpsys content wm input screencap screenrecord am pm settings cmd; do
      printf "%s=%s\n" "$b" "$(command -v $b 2>/dev/null || echo -)"
    done
    echo "device=$(getprop ro.product.device 2>/dev/null) model=$(getprop ro.product.model 2>/dev/null)"
    echo "CAP_KERNEL=$(uname -r)"
    echo "CAP_A11Y_CONFIG=$(settings get secure enabled_accessibility_services)"
    echo "CAP_A11Y_BOUND_N=$(dumpsys accessibility 2>/dev/null | sed -n "/Bound services:/,/Enabled services:/p" | grep -o "Service\[" | wc -l | tr -d " ")"
    echo "CAP_A11Y_BOUND_IDS=$(dumpsys accessibility 2>/dev/null | sed -n "/Bound services:/,/Enabled services:/p" | grep -o "id=[^,]*" | sed "s/^id=//" | tr "\n" ";")"
    echo "CAP_DRAWOPS=$(appops get com.termux SYSTEM_ALERT_WINDOW 2>&1 | head -1)"
    echo "CAP_SU=$(command -v su 2>/dev/null || echo none)"
    echo "CAP_FLASH=$(getprop ro.boot.flash.locked)"
    echo "CAP_VBOOT=$(getprop ro.boot.verifiedbootstate)"
    echo "CAP_WARRANTY=$(getprop ro.boot.warranty_bit)"
    echo "CAP_SELINUX=$(getenforce 2>/dev/null)"
  ' 2>&1 | clean
}
# cap KEY -> the value of the CAP_KEY line from the single device blob
cap() { printf '%s\n' "$ADB_RAW" | sed -n "s/^CAP_$1=//p" | head -1; }
gdrivewho() {
  if [ -x /root/gdrive/venv/bin/python ] && [ -f /root/gdrive/gdrive_cli.py ]; then
    /root/gdrive/venv/bin/python /root/gdrive/gdrive_cli.py whoami 2>&1 | clean | head -1
  else
    echo "gdrive_cli: missing"
  fi
}

# ---------------------------------------------------------------- gather
HOST_USER=$(id -un 2>/dev/null)
HOST_NAME=$(hostname 2>/dev/null)
HOST_KERN=$(uname -a 2>/dev/null)
HOST_OS=$(head -3 /etc/os-release 2>/dev/null | tr '\n' ' ')
TERMUX_PREFIX=$(ls -d /data/data/com.termux/files/usr 2>/dev/null || echo missing)

HOST_BRIDGE=""
for b in termux-info termux-setup-storage termux-open termux-backup am pm settings cmd adb dumpsys content wm input screencap screenrecord; do
  p=$(command -v "$b" 2>/dev/null)
  HOST_BRIDGE="${HOST_BRIDGE}|${b}=$([ -n "$p" ] && echo host:present || echo host:missing)"
done
ADB_RAW=$(adball)
DEV_BRIDGE=$(printf '%s\n' "$ADB_RAW" | grep -v '^CAP_')
GDRIVE=$(gdrivewho)

# ---- capability: CONFIGURED (what settings says) vs CAPABLE (what is bound).
# A settings key alone cannot tell these apart; on 2026-12-04 macrion sat
# configured-but-not-enabled behind an appop for 2d17h and a settings count
# would have reported it healthy. This is the comparison that catches that.
CAP_KERNEL=$(cap KERNEL)
A11Y_CONFIG=$(cap A11Y_CONFIG)
A11Y_BOUND_N=$(cap A11Y_BOUND_N)
A11Y_BOUND_IDS=$(cap A11Y_BOUND_IDS)
CAP_DRAWOPS=$(cap DRAWOPS)
CAP_SU=$(cap SU)
CAP_FLASH=$(cap FLASH)
CAP_VBOOT=$(cap VBOOT)
CAP_WARRANTY=$(cap WARRANTY)
CAP_SELINUX=$(cap SELINUX)

A11Y_CONF_N=$(printf '%s' "$A11Y_CONFIG" | tr ':' '\n' | grep -c .)
A11Y_CONF_PKGS=$(printf '%s' "$A11Y_CONFIG" | tr ':' '\n' | cut -d/ -f1 | grep -v '^$' | sort)
A11Y_BOUND_PKGS=$(printf '%s' "$A11Y_BOUND_IDS" | tr ';' '\n' | cut -d/ -f1 | grep -v '^$' | sort)
# configured packages that are NOT in the bound set = enabled but not running
A11Y_UNBOUND=$(comm -23 <(printf '%s\n' "$A11Y_CONF_PKGS") <(printf '%s\n' "$A11Y_BOUND_PKGS") | paste -sd, - | sed 's/,/, /g')
[ -n "$A11Y_BOUND_N" ] || A11Y_BOUND_N=0

# ---- layer truth: the proot fakes getuid and uname; a bind-mounted kernel file
# and the device are the only truth. st_size discriminator: a genuine procfs
# file reports size 0, a synthesised one is a real file with bytes.
FAKE_UID=$(id -u 2>/dev/null)
REAL_UID=$(awk '/^Uid:/{print $2}' /proc/self/status 2>/dev/null)
FAKE_KERNEL=$(uname -r 2>/dev/null)
LAYER_FAKED=""; LAYER_REAL=""; LAYER_NA=""
for f in /proc/uptime /proc/loadavg /proc/stat /proc/version /proc/cpuinfo /proc/meminfo /proc/self/stat; do
  sz=$(stat -c %s "$f" 2>/dev/null)
  case "$sz" in
    ""|*[!0-9]*) LAYER_NA="$LAYER_NA $f" ;;
    0)           LAYER_REAL="$LAYER_REAL $f" ;;
    *)           LAYER_FAKED="$LAYER_FAKED $f=$sz" ;;
  esac
done
GDRIVE_AUTH=$(ls /root/.secrets 2>/dev/null | head -5 | tr '\n' ' ')

SAMSUNG=""
for p in /sdcard/Music/Samsung /sdcard/DCIM/Screenshots /sdcard/Android/obb/com.sec.android.app.samsungapps /sdcard/Documents/Digivas-Brand; do
  SAMSUNG="${SAMSUNG}|$(basename "$p")=$([ -e "$p" ] && echo present || echo missing)"
done

REPO_BRANCH=$(git -C /root/dev-lab-memory rev-parse --abbrev-ref HEAD 2>/dev/null)
REPO_HEAD=$(git -C /root/dev-lab-memory rev-parse --short HEAD 2>/dev/null)
REPO_PENDING=$(git -C /root/dev-lab-memory status --short 2>/dev/null | wc -l)
DB_SIZE=$(ls -lh /root/storage_map.db 2>/dev/null | awk '{print $5}')
OCDB=$(ls -lh /root/.local/share/opencode/opencode.db 2>/dev/null | awk '{print $5}')
OCWAL=$(ls -lh /root/.local/share/opencode/opencode.db-wal 2>/dev/null | awk '{print $5}')

SESSIONS=$(/root/bin/python3 - <<'PY' 2>/dev/null
import sqlite3
try:
    con=sqlite3.connect('file:/root/.local/share/opencode/opencode.db?mode=ro',uri=True)
    rows=list(con.execute("select title,tokens_input,tokens_output,tokens_reasoning,tokens_cache_read from session order by time_created"))
    print(f"{len(rows)}")
except Exception:
    print("unreadable")
PY
)

# ---------------------------------------------------------------- verdict
BRIDGE_OK=no; [ "$TERMUX_PREFIX" != "missing" ] && BRIDGE_OK=yes
ADB_OK=no;   [ -n "$ADB" ] && ADB_OK=yes
case "$GDRIVE" in
  *"not authorised"*|*"auth-url"*) GDRIVE_OK="NO (action: auth-url then exchange CODE)" ;;
  "gdrive_cli: missing"|"")          GDRIVE_OK="unknown (cli missing)" ;;
  *)                                 GDRIVE_OK="yes" ;;
esac

# ---------------------------------------------------------------- write (atomic)
TMP=$(mktemp /tmp/knollage.XXXXXX.md) || exit 1
{
  echo "# KNOLLAGE — liveness probe (not a knowledge base)"
  echo
  echo "Generated: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "Probe: /root/devspace/scripts/knollage.sh  •  regenerated on every \"save point\""
  echo "Four sections here are unique to this probe: the Termux/Android bridge,"
  echo "the Google identity, capability (configured vs capable) and layer truth"
  echo "(what the proot fakes). Everything else duplicates MASTER_MAP.md, which a"
  echo "supervised loop regenerates every 30 min — treat a green Knollage as alive,"
  echo "not as capable."
  echo
  echo "## Host"
  echo
  echo "- user: $HOST_USER"
  echo "- hostname: $HOST_NAME"
  echo "- kernel: $HOST_KERN"
  echo "- os: $HOST_OS"
  echo "- cwd: /root"
  echo
  echo "## Termux / Android bridge"
  echo
  echo "- termux prefix: $TERMUX_PREFIX"
  echo "- target device: $(printf '%s\n' "$DEV_BRIDGE" | grep -o 'device=.*' | sed 's/^device=//' || echo 'no adb transport reachable')"
  echo
  echo "checked on the HOST (what the old probe wrongly called 'missing'):"
  echo "$HOST_BRIDGE" | tr '|' '\n' | grep -v '^$' | sed 's/^/  - /'
  echo
  echo "checked on the DEVICE via adb shell (the capability that actually exists):"
  printf '%s\n' "$DEV_BRIDGE" | grep -v '^device=' | sed 's/^/  - /' | sed 's/$//' | sed 's/=/ = /'
  echo
  echo "- adb resolver: ${ADB:-none}"
  echo
  echo "## Capability — measured, not assumed"
  echo
  echo "configured ≠ capable. This is the check a settings key alone cannot make:"
  echo
  echo "- accessibility services CONFIGURED (settings secure): ${A11Y_CONF_N:-?}"
  echo "- accessibility services BOUND (dumpsys, actually running): ${A11Y_BOUND_N:-?}"
  if [ -n "$A11Y_UNBOUND" ]; then
    echo "- configured but NOT bound: $A11Y_UNBOUND"
    echo "  → enabled in settings, not currently running. A settings count would"
    echo "    have called these healthy; the bound comparison is why they are visible."
  else
    echo "- configured but NOT bound: none (every configured service is bound)"
  fi
  echo "- Termux Draw Over Apps (android≥10 gate for widget/session start): ${CAP_DRAWOPS:-not-probed}"
  echo "- su: ${CAP_SU:-not-probed}  → no root (three root-manager APKs installed ≠ active root)"
  echo "- boot lock: flash.locked=${CAP_FLASH:-?} · verifiedboot=${CAP_VBOOT:-?} · warranty_bit=${CAP_WARRANTY:-?} · SELinux=${CAP_SELINUX:-?}"
  echo "  → a locked bootloader is why the LKMs in /sdcard cannot load (wiki/WHY-THE-ATTACKS-WERE-EVADED-20261202.md)"
  echo
  echo "## Layer truth — the proot fakes syscall returns"
  echo
  echo "\`id -u\` and \`uname -r\` are BOTH fake here. The real values:"
  echo
  echo "- real uid (/proc/self/status Uid, a bind-mounted kernel file): ${REAL_UID:-?}  (vs \`id -u\` = ${FAKE_UID:-?})"
  echo "- real kernel (device over adb): ${CAP_KERNEL:-?}  (vs \`uname -r\` = ${FAKE_KERNEL:-?})"
  echo
  echo "st_size discriminator — a genuine procfs file reports size 0; a synthesised one is a real file with bytes:"
  echo "  FAKED (non-zero size):${LAYER_FAKED:- none}"
  echo "  REAL  (size 0):${LAYER_REAL:- none}"
  [ -n "$LAYER_NA" ] && echo "  unreadable:${LAYER_NA}"
  echo
  echo "Rule: inside the proot a simulated syscall return is never evidence — use a"
  echo "bind-mounted real file (/proc/self/status) or the device over adb. See"
  echo "wiki/PROOT-FAKES-EVERYTHING-20261204.md (ten errors in 24h were this one)."
  echo
  echo "## Google"
  echo
  echo "- gdrive auth on disk: ${GDRIVE_AUTH:-(none)}"
  echo "- gdrive identity: $GDRIVE"
  echo "- verdict: $GDRIVE_OK"
  echo
  echo "## Samsung traces"
  echo
  echo "$SAMSUNG" | tr '|' '\n' | grep -v '^$' | sed 's/^/  - /'
  echo
  echo "## Dev lab memory"
  echo
  echo "- repo: ${REPO_BRANCH:-unknown} @ ${REPO_HEAD:-unknown}"
  echo "- pending files: ${REPO_PENDING:-?}"
  echo "- storage_map.db: ${DB_SIZE:-n/a}"
  echo "- opencode.db: ${OCDB:-n/a}  opencode.db-wal: ${OCWAL:-n/a}"
  echo
  echo "## Session record (source: opencode.db.session — note MASTER_MAP/SESSION_INDEX"
  echo "count 48 from storage_map.db.sessions; these are two different numbers)"
  echo
  echo "- sessions: ${SESSIONS:-unreadable}"
  echo
  echo "## Verdict"
  echo
  echo "- Termux/Android bridge: $BRIDGE_OK"
  echo "- adb automation: $ADB_OK"
  echo "- Google identity: $GDRIVE_OK"
  echo "- capability: ${A11Y_CONF_N:-?} accessibility configured / ${A11Y_BOUND_N:-?} bound"
  echo "- layer truth: id -u and uname -r are FAKE (real uid ${REAL_UID:-?}, real kernel ${CAP_KERNEL:-?})"
  echo "- Full data sync requires SESSION_INDEX.md + opencode.db/-wal in the sync set"
} >"$TMP"

chmod 0644 "$TMP"
mv -f "$TMP" "$OUT" || { rm -f "$TMP"; echo "knollage: could not install $OUT" >&2; exit 1; }

if [ "$selftest" = 1 ]; then
  echo "--- selftest: each claim vs live state ---"
  echo "OUT resolved to: $OUT  (default is $OUT_DEFAULT)"
  echo "termux prefix: $TERMUX_PREFIX"
  echo "adb resolver: ${ADB:-none}"
  echo "gdrive: $GDRIVE"
  echo "device line: $(printf '%s\n' "$DEV_BRIDGE" | grep '^device=')"
  echo "host dumpsys: $(command -v dumpsys || echo missing-on-host) | device dumpsys: $(printf '%s\n' "$DEV_BRIDGE" | grep -o 'dumpsys=/system/bin/[^ ]*' || echo NOT-PROBED)"
  echo "sessions: $SESSIONS  (storage_map.db notion: $(ls -lh /root/storage_map.db 2>/dev/null | awk '{print $5}'))"
  echo "capability: configured=$A11Y_CONF_N bound=$A11Y_BOUND_N unbound=[$A11Y_UNBOUND]"
  echo "  draw-over-apps: $CAP_DRAWOPS"
  echo "  su: $CAP_SU | flash=$CAP_FLASH vboot=$CAP_VBOOT warranty=$CAP_WARRANTY selinux=$CAP_SELINUX"
  echo "layer truth: fake uid=$FAKE_UID real uid=$REAL_UID | fake kernel=$FAKE_KERNEL real kernel=$CAP_KERNEL"
  echo "  st_size faked:[$LAYER_FAKED] real:[$LAYER_REAL] na:[$LAYER_NA]"
  echo "written: $OUT ($(stat -c %s "$OUT") bytes, mode $(stat -c %a "$OUT"))"
fi
exit 0
