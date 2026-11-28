#!/usr/bin/env bash
# sweep.sh — AI Memory V3 parallel pipeline.
#
# Four lanes sweep one bucket each, concurrently, then a single join commits.
# No lane writes to the database: each writes its own result file atomically,
# and the parent folds all four into one transaction. That keeps SQLite out of
# the concurrency argument entirely.
#
#   ./sweep.sh 1        one cycle
#   ./sweep.sh 64       64 cycles
#   ./sweep.sh 0        forever (until killed)
#
# signal 36 first (F-010). Exposure is spawn COUNT, so a failed lane is retried
# in the parent up to 3 times instead of killing the whole pipeline -- a
# SIGRTMIN+2 hit kills ~10-15% of processes living >20 ms, and at 5 spawns per
# minute that matters. See V3-BLUEPRINT.md G3.
#
# V3_STRATEGY   roundrobin (default) | rosette
# V3_INTERVAL  seconds between cycles in forever mode (default 60)

trap '' 36
set -uo pipefail

V3_DIR="${V3_DIR:-/root/ai_memory_v3}"
PY="${PY:-/root/bin/python3}"
CYCLES="${1:-1}"
INTERVAL="${V3_INTERVAL:-60}"
LANES=4
OUT="$V3_DIR/lanes"
CLI="$V3_DIR/memory_v3.py"

mkdir -p "$OUT" || exit 1

run_cycle() {
  local n="$1" k p fail rc tries

  n=$("$PY" "$CLI" next) || { echo "next failed" >&2; return 1; }

  for ((k = 0; k < LANES; k++)); do
    rc=1; tries=0
    while [ "$rc" -ne 0 ] && [ "$tries" -lt 3 ]; do
      tries=$((tries + 1))
      "$PY" "$CLI" touch --cycle "$n" --lane "$k" --out "$OUT/lane.$k.json" \
        >/dev/null 2>&1
      rc=$?
    done
    if [ "$rc" -ne 0 ]; then
      echo "LANE FAILED at cycle $n lane $k after $tries tries (signal 36?)" >&2
      return 1
    fi
  done

  rc=1; tries=0
  while [ "$rc" -ne 0 ] && [ "$tries" -lt 3 ]; do
    tries=$((tries + 1))
    "$PY" "$CLI" commit --cycle "$n" --results "$OUT" >/dev/null
    rc=$?
  done
  if [ "$rc" -ne 0 ]; then
    echo "COMMIT FAILED at cycle $n after $tries tries" >&2
    return 1
  fi
  echo "cycle $n ok (strategy=${V3_STRATEGY:-roundrobin})"
}

if [ "$CYCLES" = "0" ]; then
  while :; do run_cycle 0 || exit 1; sleep "$INTERVAL"; done
else
  for ((i = 0; i < CYCLES; i++)); do
    run_cycle 0 || exit 1
  done
fi
