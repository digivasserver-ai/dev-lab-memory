#!/bin/bash
trap '' 36
# run_bench.sh - device benchmark suite for the SM-S721B (Exynos 2400 / s5e9945)
#
# WHY THIS EXISTS
#   Tuning zram and the vm.* knobs needs three things about THIS device, not the
#   internet's generic advice: its real cache hierarchy, its real achievable
#   bandwidth, and the real cost of one extra anonymous MiB once RAM is full.
#   The third number is the one that decides whether a zram cap is right.
#
# WHAT IT MEASURES
#   bw <M>    sequential read / write / copy ladder, 4 KiB .. M MiB
#   lat <M>   dependent-load pointer chase (Fisher-Yates permutation, so the
#             hardware prefetcher cannot help - true miss latency)
#   anon <M>  dirty M MiB of anonymous memory; past MemAvailable every page
#             costs a zram compress + eviction, which is the thrash price
#   cpu1      integer + double throughput, one thread, pinned to the X3
#   cpumax    integer throughput on every core, UNPINNED
#   + swap counters sampled over adb (proot's /proc/vmstat is a FAKE static
#     file from proot-distro, so it always reads pswpin 0 - never trust it)
#   + codec ratios on real lab bytes (zstd only; lzo/lz4 have no userspace tool
#     here, so the kernel's own mm_stat ratio is the only lzo-rle evidence)
#
# CORRECTNESS RULES BAKED IN
#   - timed loops use a volatile sink + asm barrier, else -O3 deletes the work
#   - the all-core test is never run under taskset: affinity is inherited by
#     pthreads, so `taskset -c 9 ./bench_mem cpumax` silently becomes 1 core
#   - a failed adb probe is INCONCLUSIVE, never "0"
#   - every generated file is written tmp+mv, chmod 0644
#
# usage: run_bench.sh [--quick|--full] [--skip-anon]
set -u

BIN=/root/devlab_bench/bench_mem
OUT=/root/devlab_bench/results
ADB=/root/adb_main.sh
PIN=9                       # X3 prime core
MODE=--quick
SKIP_ANON=0
REPS=0

for a in "$@"; do
    case "$a" in
        --quick|--full) MODE="$a" ;;
        --skip-anon)    SKIP_ANON=1 ;;
        --reps)         REPS=1 ;;   # placeholder, real value read below
        *[0-9]*)        REPS="$a" ;;
        *) echo "unknown arg: $a" >&2; exit 2 ;;
    esac
done

# WHY repeats: a microbenchmark on a live phone shares the CPU with 17 supervised
# services. A single sample is a sample of the CONTENTION, not of the hardware -
# measured 2026-11-11: single-thread integer read 505 Mops/s on a quiet pass and
# 475 Mops/s during a service restart storm; 4 KiB read bandwidth swung 33 -> 47
# GB/s. Neither sample was "wrong", one was just noisier.
# Aggregation is deliberate and directional:
#   bandwidth -> MAX  (noise only ever steals bandwidth, so the best run is the
#                      closest to capability)
#   latency   -> MIN  (noise only ever inflates latency, so the fastest run is
#                      the closest to the true miss cost)
#   cpu       -> MAX
if [ "$REPS" = 0 ]; then
    if [ "$MODE" = "--full" ]; then REPS=5; else REPS=3; fi
fi

[ -x "$BIN" ] || { echo "FATAL: $BIN missing - run: gcc -O3 -mcpu=native -o $BIN $BIN.c -lpthread" >&2; exit 1; }
mkdir -p "$OUT"
TS=$(date -u +%Y%m%dT%H%M%SZ)
RAW="$OUT/raw_$TS.jsonl"
META="$OUT/meta_$TS.env"
LOG="/tmp/run_bench_$TS.log"
: > "$LOG"

say() { echo "$@" | tee -a "$LOG"; }

if [ "$MODE" = "--full" ]; then
    BWMAX=256; LATMAX=256; ANON_LIST="256 512 1024"; SWAP_SECS=30
else
    BWMAX=64;  LATMAX=64;  ANON_LIST="256 512";      SWAP_SECS=15
fi

say "=== run_bench $(date -u +%FT%TZ) mode=$MODE ==="

# ---------------------------------------------------------------- metadata
# One adb round trip; a failure marks ADB_OK=0 and every adb-derived field is
# reported as INCONCLUSIVE rather than invented.
ADB_OK=0
ADB_DUMP=$(timeout 60 "$ADB" shell '
echo "dev_uptime_s=$(cut -d" " -f1 /proc/uptime)"
echo "dev_model=$(getprop ro.product.model)"
echo "dev_soc=$(getprop ro.soc.model)"
echo "dev_android=$(getprop ro.build.version.release)"
echo "dev_cpu_possible=$(cat /sys/devices/system/cpu/possible)"
for c in 0 4 7 9; do d=/sys/devices/system/cpu/cpu$c/cpufreq;
  [ -d "$d" ] && {
    printf "dev_cpu%s_max_khz=%s\n" "$c" "$(cat $d/cpuinfo_max_freq 2>/dev/null)";
    printf "dev_cpu%s_cur_khz=%s\n" "$c" "$(cat $d/scaling_cur_freq 2>/dev/null)";
    printf "dev_cpu%s_gov=%s\n" "$c" "$(cat $d/scaling_governor 2>/dev/null)"; }
done
echo "dev_swap_total_kb=$(awk "/^SwapTotal:/{print \$2}" /proc/meminfo)"
echo "dev_mem_total_kb=$(awk "/^MemTotal:/{print \$2}" /proc/meminfo)"
echo "dev_zram_disksize=$(cat /sys/block/zram0/disksize 2>/dev/null)"
echo "dev_zram_algo=$(cat /sys/block/zram0/comp_algorithm 2>/dev/null)"
echo "dev_zram_backing=$(cat /sys/block/zram0/backing_dev 2>/dev/null)"
echo "dev_zram_mmstat=$(cat /sys/block/zram0/mm_stat 2>/dev/null)"
' 2>&1)
if printf '%s' "$ADB_DUMP" | grep -q '^dev_uptime_s='; then
    ADB_OK=1
else
    say "WARN: adb probe failed - device-side fields will read INCONCLUSIVE"
    say "  detail: $(printf '%s' "$ADB_DUMP" | head -2 | tr '\n' ' ')"
fi
printf '%s\n' "$ADB_DUMP" > "$META"

{
  echo "bench_ts=$TS"
  echo "bench_mode=$MODE"
  echo "host_cpu_online=$(nproc 2>/dev/null)"
  echo "host_mem_total_kb=$(awk '/^MemTotal:/{print $2}' /proc/meminfo)"
  echo "host_mem_available_kb=$(awk '/^MemAvailable:/{print $2}' /proc/meminfo)"
  echo "host_swap_total_kb=$(awk '/^SwapTotal:/{print $2}' /proc/meminfo)"
  echo "host_swap_free_kb=$(awk '/^SwapFree:/{print $2}' /proc/meminfo)"
} >> "$META"

# ---------------------------------------------------------------- swap sample
# Sampled on the DEVICE, one shell, so we are not paying 155 ms per adb call.
if [ "$ADB_OK" = 1 ]; then
    SW=$(timeout $((SWAP_SECS + 45)) "$ADB" shell "
        a_in=\$(awk '/^pswpin/{print \$2}' /proc/vmstat)
        a_out=\$(awk '/^pswpout/{print \$2}' /proc/vmstat)
        a_maj=\$(awk '/^pgmajfault/{print \$2}' /proc/vmstat)
        sleep $SWAP_SECS
        b_in=\$(awk '/^pswpin/{print \$2}' /proc/vmstat)
        b_out=\$(awk '/^pswpout/{print \$2}' /proc/vmstat)
        b_maj=\$(awk '/^pgmajfault/{print \$2}' /proc/vmstat)
        echo \"\$a_in \$a_out \$a_maj \$b_in \$b_out \$b_maj\"
    " 2>&1 | tr -d '\r' | tail -1)
    set -- $SW
    if [ "$#" -eq 6 ]; then
        awk -v ain="$1" -v aout="$2" -v amaj="$3" -v bin="$4" -v bout="$5" -v bmaj="$6" \
            -v secs="$SWAP_SECS" \
            'BEGIN{printf "{\"bench\":\"swap\",\"secs\":%d,\"pswpin_delta\":%.0f,\"pswpout_delta\":%.0f,\"pgmajfault_delta\":%.0f,\"swapin_pages_per_s\":%.2f,\"swapout_pages_per_s\":%.2f,\"majfault_per_s\":%.2f}\n", secs, bin-ain, bout-aout, bmaj-amaj, (bin-ain)/secs, (bout-aout)/secs, (bmaj-amaj)/secs}' \
            >> "$RAW"
    else
        say "WARN: swap sample unusable (got '$SW') - INCONCLUSIVE"
        echo '{"bench":"swap","inconclusive":true}' >> "$RAW"
    fi
fi

# ---------------------------------------------------------------- bw / lat
say "--- bandwidth ladder (<= ${BWMAX} MiB, pinned cpu$PIN, ${REPS} passes, max taken) ---"
for i in $(seq 1 "$REPS"); do
    timeout 600 taskset -c $PIN "$BIN" bw "$BWMAX" 2>>"$LOG" >> "$RAW"
done

say "--- latency ladder (<= ${LATMAX} MiB, pinned cpu$PIN, ${REPS} passes, min taken) ---"
for i in $(seq 1 "$REPS"); do
    timeout 600 taskset -c $PIN "$BIN" lat "$LATMAX" 2>>"$LOG" >> "$RAW"
done

# ---------------------------------------------------------------- cpu
say "--- cpu single thread (cpu$PIN, ${REPS} passes) ---"
for i in $(seq 1 "$REPS"); do
    timeout 300 taskset -c $PIN "$BIN" cpu1 2>>"$LOG" >> "$RAW"
done

say "--- cpu all cores (unpinned, ${REPS} passes) ---"
for i in $(seq 1 "$REPS"); do
    timeout 300 "$BIN" cpumax 2>>"$LOG" >> "$RAW"
done

# ---------------------------------------------------------------- anon / swap cost
if [ "$SKIP_ANON" = 0 ]; then
    for m in $ANON_LIST; do
        say "--- anon $m MiB (guarded) ---"
        timeout 300 "$BIN" anon "$m" 2>>"$LOG" | tee -a "$LOG" >> "$RAW"
        rc=$?
        # 3 = the guard refused; anything else non-zero is a real failure
        [ "$rc" -eq 0 ] || [ "$rc" -eq 3 ] || say "  WARN: anon $m rc=$rc (INCONCLUSIVE)"
        sleep 2
    done
else
    say "--- anon skipped by request ---"
fi

# ---------------------------------------------------------------- codecs
# Only zstd has a userspace binary here; the kernel's own lzo-rle ratio comes
# from zram mm_stat. xz is included purely as a ratio ceiling, not a candidate.
SAMPLE=/tmp/bench_codec_sample.bin
if head -c 8388608 /root/.local/share/opencode/opencode.db > "$SAMPLE" 2>/dev/null && [ -s "$SAMPLE" ]; then
    SB=$(stat -c %s "$SAMPLE")
    say "--- codec ratios on ${SB} bytes of real lab data ---"
    for spec in "zstd-l1:zstd -1 -c" "zstd-l3:zstd -3 -c" "gzip-l1:gzip -1 -c" "xz-l1:xz -1 -c"; do
        name=${spec%%:*}; cmd=${spec#*:}
        t0=$(date +%s%N)
        out=$(sh -c "$cmd < $SAMPLE 2>/dev/null" | wc -c)
        t1=$(date +%s%N)
        ms=$(( (t1 - t0) / 1000000 ))
        if [ "$out" -gt 0 ] 2>/dev/null; then
            awk -v n="$SB" -v o="$out" -v ms="$ms" -v nm="$name" \
                'BEGIN{printf "{\"bench\":\"codec\",\"name\":\"%s\",\"in_bytes\":%d,\"out_bytes\":%d,\"ratio\":%.3f,\"enc_ms\":%d,\"enc_mbs\":%.1f}\n", nm, n, o, n/o, ms, (n/1048576.0)/(ms/1000.0)}' \
                >> "$RAW"
        else
            say "  $name produced no output - INCONCLUSIVE"
        fi
    done
    rm -f "$SAMPLE"
else
    say "WARN: no codec sample - INCONCLUSIVE"
fi

# ---------------------------------------------------------------- report
/root/bin/python3 - "$RAW" "$META" "$OUT" "$TS" "$LOG" <<'PYEOF'
import json, sys, os, tempfile, datetime, collections

raw, meta, outdir, ts, logpath = sys.argv[1:6]

rows = []
bad = 0
with open(raw) as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except Exception:
            bad += 1

md = {}
with open(meta) as f:
    for line in f:
        line = line.rstrip("\n")
        if "=" in line:
            k, v = line.split("=", 1)
            md[k] = v

def num(v):
    try:
        return float(v)
    except Exception:
        return None

def has(key):
    return key in md and md[key] not in ("", "null", "None")

by = collections.defaultdict(list)
for r in rows:
    by[r.get("bench", "?")].append(r)

# --- aggregation. Noise from co-tenant services is directional, so the
# estimator is chosen per metric instead of averaging everything:
#   bandwidth -> max (noise only steals throughput)
#   latency   -> min (noise only inflates latency)
#   cpu       -> max
def agg_bw(rs):
    out = {}
    for r in rs:
        b = r["bytes"]
        d = out.setdefault(b, {"bench": "bw", "bytes": b,
                               "read_gbs": 0.0, "write_gbs": 0.0, "copy_gbs": 0.0})
        for k in ("read_gbs", "write_gbs", "copy_gbs"):
            if r.get(k) is not None:
                d[k] = max(d[k], r[k])
    return [out[k] for k in sorted(out)]

def agg_lat(rs):
    out = {}
    for r in rs:
        v = r.get("ns")
        if v is None or v < 0:
            continue
        b = r["bytes"]
        if b not in out or v < out[b]:
            out[b] = v
    return [{"bench": "lat", "bytes": k, "ns": out[k]} for k in sorted(out)]

bw  = agg_bw(by["bw"])
lat = agg_lat(by["lat"])
cpu = by["cpu"]
anon = by["anon"]
swap = by["swap"]
codec = by["codec"]
reps_cpu1 = sum(1 for r in cpu if r.get("threads") == 1)
reps_cpun = sum(1 for r in cpu if r.get("threads", 1) > 1)

def fmt_bytes(n):
    if n >= 1 << 20:
        return f"{n >> 20} MiB"
    return f"{n >> 10} KiB"

# ---- classify the latency curve into the memory hierarchy
def classify(ns):
    if ns is None:
        return "?"
    if ns < 4.0:  return "L1"
    if ns < 12.0: return "L2"
    if ns < 45.0: return "L3"
    return "DRAM"

# ---- derive the knee: the working set where latency leaves L2/L3
knee_mib = None
for r in lat:
    if r.get("ns", 0) >= 45.0:
        knee_mib = r["bytes"] >> 20
        break

peak_read = max((r["read_gbs"] for r in bw if "read_gbs" in r), default=None)
peak_copy = max((r["copy_gbs"] for r in bw if "copy_gbs" in r), default=None)
dram_read = next((r["read_gbs"] for r in reversed(bw) if r["bytes"] >= (64 << 20)), None)
dram_copy = next((r["copy_gbs"] for r in reversed(bw) if r["bytes"] >= (64 << 20)), None)

cpu1 = None
for r in cpu:
    if r.get("threads") == 1:
        if cpu1 is None or r.get("int_mops", 0) > cpu1.get("int_mops", 0):
            cpu1 = r
cpun = None
for r in cpu:
    if r.get("threads", 1) > 1:
        if cpun is None or r.get("int_mops_total", 0) > cpun.get("int_mops_total", 0):
            cpun = r

# ---- zram summary from mm_stat
zram = None
if has("dev_zram_disksize"):
    try:
        fields = (md.get("dev_zram_mmstat") or "").split()
        if len(fields) >= 5:
            orig, compr, memused, limit, peak = (int(x) for x in fields[:5])
            zram = {
                "disksize_bytes": int(md["dev_zram_disksize"]),
                "algorithm": (md.get("dev_zram_algo") or "").strip(),
                "backing_dev": has("dev_zram_backing") and md["dev_zram_backing"] or None,
                "orig_bytes": orig, "compr_bytes": compr,
                "mem_used_bytes": memused, "mem_limit_bytes": limit,
                "mem_used_peak_bytes": peak,
                "ratio": (orig / compr) if compr else None,
            }
    except Exception:
        zram = None

report = {
    "generated_utc": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
    "mode": md.get("bench_mode"),
    "device": {
        "model": md.get("dev_model") if has("dev_model") else "INCONCLUSIVE",
        "soc": md.get("dev_soc") if has("dev_soc") else "INCONCLUSIVE",
        "android": md.get("dev_android") if has("dev_android") else "INCONCLUSIVE",
        "uptime_s": num(md.get("dev_uptime_s")),
        "mem_total_kb": num(md.get("dev_mem_total_kb")),
        "swap_total_kb": num(md.get("dev_swap_total_kb")),
    },
    "cpu": {
        "online": num(md.get("host_cpu_online")),
        "single_int_mops": cpu1 and cpu1.get("int_mops"),
        "single_fp_mflops": cpu1 and cpu1.get("fp_mflops"),
        "all_int_mops_total": cpun and cpun.get("int_mops_total"),
        "all_threads": cpun and cpun.get("threads"),
        "scaling": (cpun.get("int_mops_total") / cpu1.get("int_mops"))
                   if (cpun and cpu1 and cpu1.get("int_mops")) else None,
        "clusters": {k: v for k, v in md.items() if k.startswith("dev_cpu") and k.endswith(("_max_khz", "_gov"))},
    },
    "memory": {
        "bandwidth": bw,
        "latency": lat,
        "reps": reps_cpu1,
        "aggregation": "bandwidth=max, latency=min, cpu=max over repetitions",
        "peak_read_gbs": peak_read,
        "peak_copy_gbs": peak_copy,
        "dram_read_gbs": dram_read,
        "dram_copy_gbs": dram_copy,
        "l3_knee_mib": knee_mib,
    },
    "anon_swap_cost": anon,
    "swap_activity": swap,
    "codecs": codec,
    "zram": zram,
    "raw_jsonl": raw,
    "log": logpath,
    "parse_errors": bad,
}
report["parse_errors"] = bad

# ---------------------------------------------------------------- markdown
L = []
A = L.append
A(f"# SM-S721B benchmark - {report['generated_utc']}  (mode `{report['mode']}`)")
A("")
A(f"Device: **{report['device']['model']}** / {report['device']['soc']} / Android {report['device']['android']}")
if report["device"]["uptime_s"] is not None:
    A(f"Device uptime at run: **{report['device']['uptime_s']:.0f} s** ({report['device']['uptime_s']/3600:.1f} h) - this is the real uptime via adb, not proot's fake `/proc/uptime`.")
A("")
A("## CPU")
A("")
A(f"_Aggregated over **{reps_cpu1}** passes, best run taken: on a live phone a microbenchmark samples contention as much as silicon (measured 505 vs 475 Mops/s on quiet vs busy passes)._")
A("")
A("| metric | value |")
A("|---|---|")
if cpu1:
    A(f"| single-thread integer (X3 cpu9) | **{cpu1['int_mops']:.0f} Mops/s** |")
    A(f"| single-thread FP (mul+add) | **{cpu1['fp_mflops']:.0f} MFLOPS** |")
if cpun:
    A(f"| {cpun.get('threads')} threads integer | **{cpun['int_mops_total']:.0f} Mops/s** |")
A(f"| scaling 1 -> all | **{report['cpu']['scaling']:.2f}x** |" if report["cpu"]["scaling"] else "| scaling | INCONCLUSIVE |")
A("")
A("Cluster table comes from the device (`cpufreq`), so it reflects the governor now, not the marketing spec:")
A("")
for k in sorted(report["cpu"]["clusters"]):
    A(f"- `{k}` = {report['cpu']['clusters'][k]}")
A("")
A("## Memory bandwidth")
A("")
A("| working set | read GB/s | write GB/s | copy GB/s |")
A("|---|---|---|---|")
for r in bw:
    A(f"| {fmt_bytes(r['bytes'])} | {r.get('read_gbs', 0):.2f} | {r.get('write_gbs', 0):.2f} | {r.get('copy_gbs', 0):.2f} |")
A("")
A("## Memory latency (true miss latency)")
A("")
A("Dependent-load pointer chase over a Fisher-Yates permutation. A small coprime stride (the first version used 3) is prefetcher-friendly and reported a fake 5 ns for DRAM - these numbers do not have that problem.")
A("")
A("| working set | latency | tier |")
A("|---|---|---|")
for r in lat:
    A(f"| {fmt_bytes(r['bytes'])} | {r['ns']:.2f} ns | {classify(r['ns'])} |")
A("")
if knee_mib:
    A(f"**Spatial knee:** latency leaves cache at roughly **{knee_mib} MiB** of working set.")
    A("")
A("## Cost of anonymous memory (the zram question)")
A("")
if anon:
    A("| dirty MiB | sec | GB/s | ns/page | MemAvailable before |")
    A("|---|---|---|---|---|")
    for r in anon:
        if r.get("skipped"):
            A(f"| {r['mib']} | - | - | - | {r.get('memavailable_mib')} MiB (refused: OOM risk) |")
        else:
            A(f"| {r['mib']} | {r['sec']:.3f} | {r['dirty_gbs']:.2f} | {r['ns_per_page']:.0f} | {r.get('memavailable_before_mib')} MiB |")
    A("")
    A("This is the number that prices a zram cap: below MemAvailable it is page allocation, above it every new page costs a compress plus an eviction.")
else:
    A("_skipped / INCONCLUSIVE_")
    A("")
A("## Swap activity (sampled on the device over adb)")
A("")
if swap and not swap[0].get("inconclusive"):
    s = swap[0]
    A(f"Over {s['secs']} s: swapin **{s['swapin_pages_per_s']:.2f} pages/s**, swapout **{s['swapout_pages_per_s']:.2f} pages/s**, major faults **{s['majfault_per_s']:.2f}/s**.")
    A("")
    A("Counter deltas: pswpin {:.0f}, pswpout {:.0f}, pgmajfault {:.0f}.".format(
        s["pswpin_delta"], s["pswpout_delta"], s["pgmajfault_delta"]))
else:
    A("**INCONCLUSIVE** - adb unavailable or the sample was unreadable. proot's own `/proc/vmstat` is a proot-distro fake and always reports zeros, so it cannot substitute.")
A("")
A("## Codec ratios (real lab bytes, userspace)")
A("")
if codec:
    A("| codec | ratio | encode MB/s |")
    A("|---|---|---|")
    for c in codec:
        A(f"| {c['name']} | {c['ratio']:.3f}x | {c['enc_mbs']:.1f} |")
    A("")
    A("Only `zstd` has a userspace binary in this proot, so **lzo / lzo-rle / lz4 are not measurable here**. The authoritative lzo-rle figure is the kernel's own `mm_stat` ratio below, which is measured on real swapped pages, not on a file.")
else:
    A("_INCONCLUSIVE_")
A("")
A("## zram as configured right now")
A("")
if zram:
    A("| field | value |")
    A("|---|---|")
    A(f"| disksize | {zram['disksize_bytes']/2**30:.2f} GiB |")
    A(f"| mem_limit | {zram['mem_limit_bytes'] if zram['mem_limit_bytes'] else '0 = **unlimited**'} |")
    A(f"| algorithm | `{zram['algorithm']}` |")
    A(f"| backing device | {zram['backing_dev'] or 'none'} |")
    A(f"| orig / compressed | {zram['orig_bytes']/2**30:.2f} GiB / {zram['compr_bytes']/2**20:.0f} MiB |")
    A(f"| measured ratio | **{zram['ratio']:.2f}x** |")
    A(f"| mem_used / peak | {zram['mem_used_bytes']/2**20:.0f} MiB / {zram['mem_used_peak_bytes']/2**20:.0f} MiB |")
    A("")
else:
    A("_zram state INCONCLUSIVE (adb unavailable)_")
A("")
A(f"Raw JSONL: `{raw}`  ·  log: `{logpath}`  ·  parse errors: {bad}")
A("")

def atomic(path, text):
    d = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".tmp_", suffix=".part")
    try:
        with os.fdopen(fd, "w") as f:
            f.write(text)
        os.chmod(tmp, 0o644)
        os.replace(tmp, path)
    except Exception:
        try: os.unlink(tmp)
        except Exception: pass
        raise

jpath = os.path.join(outdir, f"bench_{ts}.json")
mpath = os.path.join(outdir, f"bench_{ts}.md")
atomic(jpath, json.dumps(report, indent=2) + "\n")
atomic(mpath, "\n".join(L))
atomic(os.path.join(outdir, "LATEST.json"), json.dumps(report, indent=2) + "\n")
atomic(os.path.join(outdir, "LATEST.md"), "\n".join(L))

print()
print("\n".join(L))
print(f"\n[written] {jpath}")
print(f"[written] {mpath}")
print(f"[written] {outdir}/LATEST.json, LATEST.md")
PYEOF

rc=$?
say "=== run_bench done rc=$rc ($(date -u +%FT%TZ)) ==="
exit $rc
