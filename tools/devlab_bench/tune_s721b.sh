#!/bin/bash
trap '' 36
# tune_s721b.sh - read-only tuning inspector for the SM-S721B memory profile
#
# WHY: every value below is derived from a measurement in
# /root/devlab_bench/results/LATEST.md, not from a blog post. This script only
# READS. It never writes a knob, so it is safe to run at any time, with or
# without root. Applying is a separate, root-only file (apply_root_s721b.sh)
# because this device has no su at all.
#
# A value it cannot read is reported as UNREADABLE, never as "default" and
# never as "absent" - on this Samsung kernel most of /proc/sys/vm is SELinux
# restricted even for uid 0 inside the proot.
#
# usage:
#   tune_s721b.sh --check     human table (default)
#   tune_s721b.sh --json      machine readable
#   tune_s721b.sh --apply     delegate to the root applier (will refuse, no su)
#   tune_s721b.sh --emit P    copy the root applier to P for later use
set -u

SELF_DIR=/root/devlab_bench
APPLIER="$SELF_DIR/apply_root_s721b.sh"
ADB=/root/adb_main.sh
MODE=--check
EMIT_PATH=""

while [ "$#" -gt 0 ]; do
    case "$1" in
        --check|--json|--apply) MODE="$1"; shift ;;
        --emit) MODE=--emit; EMIT_PATH="${2:-$SELF_DIR/apply_root_s721b_root_copy.sh}"; shift 2 2>/dev/null || shift ;;
        -h|--help) sed -n '2,22p' "$0"; exit 0 ;;
        *) echo "unknown arg: $1" >&2; exit 2 ;;
    esac
done

case "$MODE" in
    --apply) exec bash "$APPLIER" ;;
    --emit)
        [ -f "$APPLIER" ] || { echo "missing $APPLIER" >&2; exit 1; }
        cp "$APPLIER" "$EMIT_PATH" && chmod 0755 "$EMIT_PATH" && echo "emitted -> $EMIT_PATH"
        echo "run with root:  su -c 'bash $EMIT_PATH --dry-run'"
        exit 0 ;;
esac

# ---------------------------------------------------------------- collect
# One local read pass, one adb read pass. Nothing here spawns per knob: signal
# 36 exposure is process COUNT, so a 10-knob loop of `cat` calls is a real risk
# on this host.
declare -A CUR

read_local() {              # name path
    local v
    if v=$(cat "$2" 2>/dev/null); then CUR[$1]="$v"; else CUR[$1]="UNREADABLE"; fi
}

read_local vm_swappiness            /proc/sys/vm/swappiness
read_local vm_page_cluster          /proc/sys/vm/page-cluster
read_local vm_watermark              /proc/sys/vm/watermark_scale_factor
read_local vm_vfs_cache_pressure     /proc/sys/vm/vfs_cache_pressure
read_local vm_dirty_ratio            /proc/sys/vm/dirty_ratio
read_local vm_dirty_bg_ratio         /proc/sys/vm/dirty_background_ratio
read_local zram_mem_limit            /sys/block/zram0/mem_limit
read_local zram_comp_algorithm       /sys/block/zram0/comp_algorithm
read_local zram_disksize             /sys/block/zram0/disksize
read_local zram_mm_stat              /sys/block/zram0/mm_stat

ADB_OK=0
ADB_OUT=$(timeout 45 "$ADB" shell '
printf "uptime=%s\n" "$(cut -d" " -f1 /proc/uptime)"
printf "memtotal_kb=%s\n" "$(awk "/^MemTotal:/{print \$2}" /proc/meminfo)"
printf "swaptotal_kb=%s\n" "$(awk "/^SwapTotal:/{print \$2}" /proc/meminfo)"
printf "pswpin=%s\n"  "$(awk "/^pswpin/{print \$2}" /proc/vmstat)"
printf "pswpout=%s\n" "$(awk "/^pswpout/{print \$2}" /proc/vmstat)"
printf "majfault=%s\n" "$(awk "/^pgmajfault/{print \$2}" /proc/vmstat)"
for k in swappiness page-cluster watermark_scale_factor vfs_cache_pressure dirty_ratio dirty_background_ratio; do
  printf "vmfile:%s=%s\n" "$k" "$(cat /proc/sys/vm/$k 2>/dev/null)"
done
' 2>/dev/null | tr -d '\r')
[ -n "$ADB_OUT" ] && printf '%s' "$ADB_OUT" | grep -q '^uptime=' && ADB_OK=1

adbv() { printf '%s\n' "$ADB_OUT" | awk -F= -v k="$1" '$1==k{sub(/^[^=]*=/,"");print;exit}'; }

# The adb domain (uid 2000) is not the proot domain: a few knobs the proot
# cannot open are readable over adb. Try the device before declaring UNREADABLE,
# but only accept a purely numeric answer - "Permission denied" must never be
# mistaken for a value.
adb_fallback() {            # key vmfile_name
    [ "${CUR[$1]}" = UNREADABLE ] || return 0
    local v
    v=$(adbv "vmfile:$2")
    case "${v:-x}" in
        ''|*[!0-9]*) return 0 ;;
    esac
    CUR[$1]="$v"
}

if [ "$ADB_OK" = 1 ]; then
    adb_fallback vm_swappiness          swappiness
    adb_fallback vm_page_cluster        page-cluster
    adb_fallback vm_watermark           watermark_scale_factor
    adb_fallback vm_vfs_cache_pressure  vfs_cache_pressure
    adb_fallback vm_dirty_ratio         dirty_ratio
    adb_fallback vm_dirty_bg_ratio      dirty_background_ratio
fi

MEMTOTAL_KB=$( [ "$ADB_OK" = 1 ] && adbv memtotal_kb || awk '/^MemTotal:/{print $2}' /proc/meminfo )
SWAPTOTAL_KB=$( [ "$ADB_OK" = 1 ] && adbv swaptotal_kb || awk '/^SwapTotal:/{print $2}' /proc/meminfo )

# ---------------------------------------------------------------- recommendations
# name|label|recommended|rationale
REC=$(cat <<'EOF'
vm_swappiness|vm.swappiness|100|zram is RAM-speed compressed swap, so the classic 60 over-protects file cache on a device whose swap is cheaper than its storage. Gate: only keep this if the pgmajfault rate does not climb - the idle sample already showed ~452/s while services were cold-starting.
vm_page_cluster|vm.page-cluster|0|zram has no seek cost. The default 2^3 means every swap-in fault decompresses 8 pages; 0 reads exactly the one page it needs. Standard zram tuning; not measurable here without root.
vm_watermark|vm.watermark_scale_factor|50|default 10 reserves 0.1% of 7.2 GiB (~7 MB), too thin for 17 supervised services plus a 6 GiB zram. 50 reserves ~37 MB, which keeps kswapd ahead of an allocation burst instead of dropping into direct reclaim.
zram_mem_limit|zram0.mem_limit|2147483648|rail, not a constraint: measured peak use is 898 MiB and the worst case at disksize 6 GiB with a 3.59x ratio is ~1.67 GiB. It never binds in normal operation - lower DISKSIZE to actually save RAM.
zram_disksize|zram0.disksize|6442450944|KEEP. 6 GiB of swap at a measured 3.59x ratio costs at most 1.67 GiB of RAM, which already fits a 2 GiB budget. Cutting disksize below swap demand would push pages to storage-backed swap instead.
zram_comp_algorithm|zram0.comp_algorithm|zstd|measured 2026-11-11 on 8 MiB of real lab bytes: zstd -1 = 3.991x vs gzip -1 = 3.549x, against the kernel's own lzo-rle 3.59x on swapped pages. ~10% fewer bytes held per page. Costs CPU on compress; CPU has headroom (505 Mops single, 3567 Mops all-core).
vm_vfs_cache_pressure|vm.vfs_cache_pressure|100|KEEP the default. No measurement here justifies moving it, and dentry/inode pressure matters for a 461 MiB SQLite file.
vm_dirty_ratio|vm.dirty_ratio|0|KEEP. Measured 0 on this Samsung f2fs kernel; that is the OEM configuration and there is no evidence to change it.
vm_dirty_bg_ratio|vm.dirty_background_ratio|0|KEEP. Same as above.
EOF
)

verdict() {                 # cur want
    local cur="$1" want="$2"
    if [ "$cur" = UNREADABLE ] || [ -z "$cur" ]; then echo UNREADABLE; return; fi
    if [ "$cur" = "$want" ]; then echo OK; return; fi
    # zram comp_algorithm is a space-separated list with the active one in []
    case "$cur" in
        \[*) : ;;
    esac
    echo DIFF
}

# ---------------------------------------------------------------- build rows
ROWS=()
while IFS='|' read -r key label want why; do
    [ -z "$key" ] && continue
    cur="${CUR[$key]:-UNREADABLE}"

    # "[lzo-rle] lz4 zstd" -> the active algorithm is the bracketed one
    cmp_cur="$cur"
    if [ "$key" = zram_comp_algorithm ]; then
        active=$(printf '%s' "$cur" | tr ' ' '\n' | sed -n 's/^\[\(.*\)\]$/\1/p')
        cmp_cur="${active:-$cur}"
    fi

    v=$(verdict "$cmp_cur" "$want")
    # show the ACTIVE algorithm, not the truncated candidate list
    disp="$cur"
    [ "$key" = zram_comp_algorithm ] && disp="$cmp_cur"
    ROWS+=("$label"$'\t'"$disp"$'\t'"$want"$'\t'"$v"$'\t'"$why")
done <<EOF
$REC
EOF

# ---------------------------------------------------------------- output
if [ "$MODE" = --json ]; then
    JSON_PROG='
import sys, json, datetime
mem, swap, adbok = sys.argv[1], sys.argv[2], sys.argv[3]
rows = []
for line in sys.stdin:
    line = line.rstrip("\n")
    if not line:
        continue
    parts = (line.split("\t") + [""] * 5)[:5]
    label, cur, want, verdict, why = parts
    rows.append({"knob": label, "current": cur, "recommended": want,
                 "verdict": verdict, "rationale": why})
def i(x):
    try: return int(x)
    except Exception: return None
print(json.dumps({
    "generated_utc": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
    "device": "SM-S721B",
    "memtotal_kb": i(mem),
    "swaptotal_kb": i(swap),
    "adb": adbok == "1",
    "knobs": rows,
}, indent=2))
'
    printf '%s\n' "${ROWS[@]}" | /root/bin/python3 -c "$JSON_PROG" \
        "${MEMTOTAL_KB:-0}" "${SWAPTOTAL_KB:-0}" "$ADB_OK"
    exit 0
fi

printf 'SM-S721B memory tuning - %s\n' "$(date -u +%FT%TZ)"
printf 'MemTotal %s kB · SwapTotal %s kB · adb %s\n\n' \
    "${MEMTOTAL_KB:-?}" "${SWAPTOTAL_KB:-?}" \
    "$([ "$ADB_OK" = 1 ] && echo OK || echo INCONCLUSIVE)"

printf '%-26s %-16s %-16s %s\n' "KNOB" "CURRENT" "RECOMMENDED" "VERDICT"
printf '%-26s %-16s %-16s %s\n' "--------------------------" "----------------" "----------------" "-------"
for r in "${ROWS[@]}"; do
    IFS=$'\t' read -r label cur want v why <<< "$r"
    printf '%-26s %-16s %-16s %s\n' "$label" "${cur:0:16}" "$want" "$v"
done

echo
echo "=== why each recommendation ==="
for r in "${ROWS[@]}"; do
    IFS=$'\t' read -r label cur want v why <<< "$r"
    echo
    printf '%s -> %s\n' "$label" "$want"
    printf '   %s\n' "$why"
done

# ---------------------------------------------------------------- userspace
echo
echo "=== userspace (no root needed) ==="
DB=/root/.local/share/opencode/opencode.db
LOG=/root/.local/share/opencode/log/opencode.log
[ -f "$DB" ]  && printf '  opencode.db        %6.0f MiB  (startup cost grows with this)\n' "$(awk -v s="$(stat -c %s "$DB")" 'BEGIN{print s/1048576}')"
[ -f "$LOG" ] && printf '  opencode.log       %6.2f MiB\n' "$(awk -v s="$(stat -c %s "$LOG")" 'BEGIN{print s/1048576}')"
if grep -q 'MALLOC_ARENA_MAX' /root/loop_watchdog.sh 2>/dev/null; then
    echo "  MALLOC_ARENA_MAX   exported by loop_watchdog.sh"
else
    echo "  MALLOC_ARENA_MAX   NOT set - glibc caps at 8*ncpu arenas; the python services are multi-threaded"
fi
n=$(pgrep -f -c 'python3 /root/' 2>/dev/null)
[ -z "${n:-}" ] && n=0
echo "  python services matched: $n"

echo
echo "apply with root:  su -c 'bash $APPLIER --dry-run'"
echo "stage a copy:     $0 --emit /sdcard/Download/apply_root_s721b.sh"
