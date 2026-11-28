#!/usr/bin/env python3
"""Phase-rosette scheduler maths for AI Memory V3.

Pure functions. No I/O, no state, no side effects. Everything here is
testable in isolation.

The scheduler is a Kronecker sequence on the circle:

    phase(n) = { n * alpha }

with alpha irrational. Buckets are the circle cut into SLOTS bins. Because
alpha is irrational the sequence is equidistributed (Weyl) and, by the
three-gap theorem, the first N points leave at most three distinct gap
lengths -- so no bucket can be permanently starved.

alpha = 1/phi is chosen deliberately. Its continued fraction is
[0;1,1,1,1,...] -- all ones, the slowest-converging rational approximation,
i.e. the worst-approximable irrational. That minimises star-discrepancy.

pi-3 = [0;7,15,1,292,...] is NOT used. The 292 (the Milue fraction, pi~355/113)
makes it near-resonant at N ~ 113: it measures well at exactly that sample
size and worse than every alternative either side of it. See test_rosette.py
for the measurement that rejected it.
"""

import math

# --- drift constants -------------------------------------------------------
PHI_INV = (math.sqrt(5.0) - 1.0) / 2.0     # 0.6180339887498949  <-- default
SQRT2_INV = math.sqrt(2.0) - 1.0            # 0.4142135623730951
PI_DRIFT = math.pi - 3.0                    # 0.1415926535897931  <-- rejected

# --- geometry --------------------------------------------------------------
SLOTS = 32          # buckets on the ring
LANES = 4           # parallel workers (quadrants)
REVS_PER_DIGEST = 8  # revolutions per anchored super-cycle


def frac(x):
    """Fractional part, always in [0, 1)."""
    return x - math.floor(x)


def phase(n, alpha=PHI_INV):
    """Global phase after n cycles."""
    return frac(n * alpha)


def point_index(n, lane, lanes=LANES):
    """Global position in the single Kronecker sequence."""
    return lanes * n + lane


def lane_phase(n, lane, lanes=LANES, alpha=PHI_INV):
    """Phase for lane `lane` on cycle `n`.

    The lanes are NOT quadrants of the circle. They are consecutive
    positions of one Kronecker sequence, consumed four at a time:

        lane k on cycle n  ->  point index  lanes*n + k

    so the union over all cycles is exactly {m*alpha : m >= 0} -- the
    optimal sequence. An earlier version offset each lane by k/lanes,
    which is commensurate with SLOTS=32 and collapsed the effective drift
    to {4*alpha} on an 8-ring. Measured: ratio 2.13 and WORSE than pi-3.
    Interleaving restores the intended alpha. See test_rosette.py.
    """
    return frac(point_index(n, lane, lanes) * alpha)


def bucket_of(p, slots=SLOTS):
    """Map a phase in [0,1) to a bucket index."""
    return int(p * slots) % slots


def bucket(n, lane, lanes=LANES, slots=SLOTS, alpha=PHI_INV):
    """The bucket lane `lane` touches on cycle n."""
    return bucket_of(lane_phase(n, lane, lanes, alpha), slots)


def sweep_set(n, lanes=LANES, slots=SLOTS, alpha=PHI_INV):
    """All buckets touched on cycle n, one per lane."""
    return [bucket(n, k, lanes, slots, alpha) for k in range(lanes)]


def sequence(n_cycles, lanes=LANES, slots=SLOTS, alpha=PHI_INV):
    """Yield the sweep set for each cycle 0..n_cycles-1."""
    for n in range(n_cycles):
        yield sweep_set(n, lanes, slots, alpha)


# --- measurement -----------------------------------------------------------

def coverage(seq, slots=SLOTS):
    """Per-bucket list of gaps (in cycles) between consecutive visits.

    `seq` is an iterable of cycles, each an iterable of bucket indices.
    Returns a list of `slots` lists.
    """
    last = [None] * slots
    gaps = [[] for _ in range(slots)]
    cycle = 0
    for s in seq:
        for b in set(s):
            if last[b] is not None:
                gaps[b].append(cycle - last[b])
            last[b] = cycle
        cycle += 1
    return gaps


def stats(seq, slots=SLOTS):
    """Starvation statistics over a whole run."""
    # `seq` may be a generator; coverage() consumes it, so materialise once.
    seq = list(seq)
    g = coverage(seq, slots)
    flat = sorted(x for row in g for x in row)
    # Starvation is about VISITS, not gaps. Counting empty gap-rows marks a
    # bucket seen exactly once as starved -- wrong, and it made a short (8-cycle)
    # round-robin run fail T3 while touchlog showed 32/32 buckets.
    visited = {b for s in seq for b in set(s)}
    starved = slots - len(visited)
    if not flat:
        return {"gaps": 0, "max": 0, "mean": 0.0, "ratio": 0.0,
                "starved": starved, "visited": len(visited)}
    total = sum(flat)
    mean = total / len(flat)
    return {
        "gaps": len(flat),
        "max": max(flat),
        "mean": mean,
        "p50": flat[len(flat) // 2],
        "p95": flat[int(len(flat) * 0.95)],
        "ratio": max(flat) / mean if mean else 0.0,
        "starved": starved,
        "visited": len(visited),
    }


def stats_by_run(seq, strategies, slots=SLOTS):
    """Stats for each CONTIGUOUS strategy run.

    T3's 2.5x bound is calibrated for one scheduler. Switching schedulers
    mid-chain leaves a one-off transition gap that neither scheduler would
    produce alone (VERIFIED: rosette->roundrobin left bucket 13 uncovered from
    cycle 47 to 67). Evaluating the whole mixed chain therefore reports a
    false starvation failure. Runs are checked separately; cross-run gaps are
    returned by cross_run_gaps() and reported, never silently discarded.
    """
    seq = list(seq)
    strategies = list(strategies)
    runs = []
    i = 0
    while i < len(seq):
        s = strategies[i]
        j = i
        while j + 1 < len(seq) and strategies[j + 1] == s:
            j += 1
        runs.append({"strategy": s, "start": i, "end": j,
                     "stats": stats(seq[i:j + 1], slots)})
        i = j + 1
    return runs


def cross_run_gaps(seq, strategies, slots=SLOTS):
    """(bucket, from_cycle, to_cycle, length) for gaps that cross a strategy change."""
    last = [None] * slots  # bucket -> (cycle, strategy)
    out = []
    for cycle, (s, strategy) in enumerate(zip(seq, strategies)):
        for b in set(s):
            if last[b] is not None:
                seen_cycle, seen_strategy = last[b]
                if seen_strategy != strategy:
                    out.append((b, seen_cycle, cycle, cycle - seen_cycle))
            last[b] = (cycle, strategy)
    return out


def discrepancy(points):
    """Star-discrepancy D* of a point set in [0,1)."""
    pts = sorted(points)
    n = len(pts)
    if n == 0:
        return 0.0
    d = 0.0
    for i, x in enumerate(pts):
        d = max(d, abs((i + 1) / n - x), abs(i / n - x))
    return d


def continued_fraction(x, terms=12):
    """Partial quotients of x -- the thing that decides approximation quality."""
    out = []
    for _ in range(terms):
        i = int(math.floor(x))
        out.append(i)
        x -= i
        if x < 1e-15:
            break
        x = 1.0 / x
    return out


def worst_approximation_quality(x, qmax=500):
    """Smallest ||q*x|| for q <= qmax -- lower means more 'rational-like'."""
    best = 1.0
    best_q = 0
    for q in range(1, qmax + 1):
        d = abs(frac(q * x))
        d = min(d, 1.0 - d)
        if d < best:
            best, best_q = d, q
    return best, best_q
