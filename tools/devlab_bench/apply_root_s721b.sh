#!/bin/bash
trap '' 36
# apply_root_s721b.sh - the ROOT half of the SM-S721B tuning profile
#
# WHY SEPARATE: every knob that actually changes memory behaviour on this
# device is root-only. Verified 2026-11-11: /proc/sys/vm/swappiness,
# watermark_scale_factor, page-cluster, vfs_cache_pressure, min_free_kbytes,
# overcommit_memory and /sys/block/zram0/mem_limit all return "Permission
# denied" for BOTH the proot uid 0 and adb shell uid 2000. Only dirty_ratio and
# dirty_background_ratio are world-readable. There is no su on the phone
# (`su: inaccessible or not found`), so this file cannot run today - it is the
# staged applier for the moment root exists, and every value in it is derived
# from measurements in bench_*.md, not from generic advice.
#
# SAFETY
#   - refuses to run without uid 0
#   - backs up every current value before touching it
#   - writes one knob at a time and READS IT BACK; a write that does not stick
#     is reported as FAIL, never assumed
#   - changing comp_algorithm requires the zram device to have no active swap,
#     which is a stall; that step is opt-in via --with-zram-recompress
#
# usage: apply_root_s721b.sh [--dry-run] [--with-zram-recompress]
set -u

DRY=0
RECOMPRESS=0
for a in "$@"; do
    case "$a" in
        --dry-run) DRY=1 ;;
        --with-zram-recompress) RECOMPRESS=1 ;;
        *) echo "unknown arg: $a" >&2; exit 2 ;;
    esac
done

# ---------------------------------------------------------------- targets
# Values and the measurement each one is derived from. Keep this in sync with
# tune_s721b.sh RECOMMEND, which is the read-only view of the same table.
ZRAM_MEM_LIMIT=2147483648          # 2 GiB
VM_SWAPPINESS=100
VM_PAGE_CLUSTER=0
VM_WATERMARK_SCALE_FACTOR=50
ZRAM_ALGO=zstd

# zram mm_stat on 2026-11-11: orig 2.40 GiB / compr 683 MiB = 3.59x,
# mem_used 735 MiB, peak 898 MiB. At disksize 6 GiB the worst-case memory
# footprint is 6 GiB / 3.59 = 1.67 GiB, so a 2 GiB mem_limit is a RAIL ABOVE
# the natural ceiling, not a constraint. To actually reduce RAM spent on zram
# you lower disksize, not mem_limit.

if [ "$(id -u)" -ne 0 ]; then
    echo "REFUSING: uid $(id -u), needs 0. This device currently has no su." >&2
    echo "Stage it; run it when root exists:" >&2
    echo "  su -c 'bash $0'" >&2
    exit 2
fi

# uid 0 is NOT the test. Inside proot-distro every process is uid 0 with no real
# privilege, so `id -u` happily returns 0 while /proc/sys/vm stays unreadable -
# which is exactly what happened on 2026-11-11 and produced a "successful" run
# that wrote nothing. The only honest test is whether a representative root-only
# knob can actually be READ: if it cannot be read, it cannot be written either.
if ! cat /proc/sys/vm/swappiness >/dev/null 2>&1; then
    echo "REFUSING: uid 0 but /proc/sys/vm/swappiness is unreadable." >&2
    echo "  This is the proot (uid 0 without privilege) or SELinux denies the domain." >&2
    echo "  Nothing has been written. Run this from a real root shell." >&2
    exit 2
fi

TS=$(date -u +%Y%m%dT%H%M%SZ)
BACKUP=/root/devlab_bench/zram_backup_$TS.env
LOG=/tmp/apply_root_s721b_$TS.log
: > "$LOG"

say() { echo "$@" | tee -a "$LOG"; }

say "=== apply_root_s721b $(date -u +%FT%TZ) dry_run=$DRY ==="

# ---------------------------------------------------------------- backup
{
    echo "# SM-S721B tuning backup, taken before apply on $TS"
    for pair in \
        "/sys/block/zram0/mem_limit:zram0_mem_limit" \
        "/sys/block/zram0/comp_algorithm:zram0_comp_algorithm" \
        "/sys/block/zram0/disksize:zram0_disksize" \
        "/proc/sys/vm/swappiness:vm_swappiness" \
        "/proc/sys/vm/page-cluster:vm_page_cluster" \
        "/proc/sys/vm/watermark_scale_factor:vm_watermark_scale_factor" \
        "/proc/sys/vm/vfs_cache_pressure:vm_vfs_cache_pressure"
    do
        path=${pair%%:*}; name=${pair##*:}
        printf '%s=%s\n' "$name" "$(cat "$path" 2>/dev/null || echo UNREADABLE)"
    done
} > "$BACKUP"
chmod 0644 "$BACKUP"
say "backup -> $BACKUP"

# ---------------------------------------------------------------- helpers
set_knob() {                       # path want label
    local path="$1" want="$2" label="$3" before after
    before=$(cat "$path" 2>/dev/null || echo UNREADABLE)
    if [ "$before" = UNREADABLE ]; then
        say "FAIL  $label: cannot read $path (SELinux?), nothing written"
        return 1
    fi
    if [ "$before" = "$want" ]; then
        say "ok    $label: already $want"
        return 0
    fi
    if [ "$DRY" = 1 ]; then
        say "dry   $label: would set '$before' -> '$want'"
        return 0
    fi
    if ! printf '%s\n' "$want" > "$path" 2>/dev/null; then
        say "FAIL  $label: write to $path rejected (needs root + SELinux permissive/policy)"
        return 1
    fi
    after=$(cat "$path" 2>/dev/null || echo UNREADABLE)
    if [ "$after" = "$want" ]; then
        say "OK    $label: '$before' -> '$after'"
    else
        say "WARN  $label: wrote '$want' but reads back '$after'"
        return 1
    fi
    return 0
}

fails=0

# ---------------------------------------------------------------- vm knobs
say "--- vm tunables ---"
set_knob /proc/sys/vm/swappiness            "$VM_SWAPPINESS"            "vm.swappiness"            || fails=$((fails+1))
set_knob /proc/sys/vm/page-cluster          "$VM_PAGE_CLUSTER"          "vm.page-cluster"          || fails=$((fails+1))
set_knob /proc/sys/vm/watermark_scale_factor "$VM_WATERMARK_SCALE_FACTOR" "vm.watermark_scale_factor" || fails=$((fails+1))

# ---------------------------------------------------------------- zram
say "--- zram ---"
set_knob /sys/block/zram0/mem_limit "$ZRAM_MEM_LIMIT" "zram0.mem_limit" || fails=$((fails+1))

if [ "$RECOMPRESS" = 1 ]; then
    say "--- zram recompress to $ZRAM_ALGO (this stalls all swapping) ---"
    if [ "$DRY" = 1 ]; then
        say "dry   would: swapoff /dev/zram0; reset; echo $ZRAM_ALGO; swapon"
    else
        swapoff /dev/zram0 2>/dev/null || swapoff zram0 2>/dev/null
        if ! printf '%s\n' "$ZRAM_ALGO" > /sys/block/zram0/comp_algorithm 2>/dev/null; then
            say "FAIL  comp_algorithm: could not set $ZRAM_ALGO (device busy? need swapoff first)"
            fails=$((fails+1))
        else
            cur=$(cat /sys/block/zram0/comp_algorithm 2>/dev/null)
            case "$cur" in
                *"[$ZRAM_ALGO]"*) say "OK    comp_algorithm: now $cur" ;;
                *) say "WARN  comp_algorithm: reads '$cur'"; fails=$((fails+1)) ;;
            esac
        fi
        swapon /dev/zram0 2>/dev/null || swapon zram0 2>/dev/null || \
            say "FAIL  could not re-enable swap on zram0 - SWAP IS OFF, fix this now"
    fi
else
    say "skip  comp_algorithm -> $ZRAM_ALGO (needs --with-zram-recompress; costs a swap stall)"
fi

# ---------------------------------------------------------------- verify
say "--- post state ---"
for pair in \
    "/sys/block/zram0/mem_limit:zram0.mem_limit" \
    "/sys/block/zram0/comp_algorithm:zram0.comp_algorithm" \
    "/proc/sys/vm/swappiness:vm.swappiness" \
    "/proc/sys/vm/page-cluster:vm.page-cluster" \
    "/proc/sys/vm/watermark_scale_factor:vm.watermark_scale_factor"
do
    path=${pair%%:*}; name=${pair##*:}
    say "  $name = $(cat "$path" 2>/dev/null || echo UNREADABLE)"
done
say "  zram0.mm_stat = $(cat /sys/block/zram0/mm_stat 2>/dev/null | head -1)"

if [ "$fails" -eq 0 ]; then
    say "RESULT: all requested knobs applied"
    exit 0
fi
say "RESULT: $fails knob(s) failed - see $LOG"
exit 1
