#!/usr/bin/env python3
"""Measure the drift constants. This is the test that rejected pi-3.

Run: python3 test_rosette.py
Exit 0 = all invariants hold, 1 = something broke.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rosette as R

FAILS = []


def check(name, cond, detail=""):
    tag = "PASS" if cond else "FAIL"
    print(f"  [{tag}] {name}{('  ' + detail) if detail else ''}")
    if not cond:
        FAILS.append(name)


def main():
    print("=" * 74)
    print("V3 rosette — drift constant selection")
    print("=" * 74)

    candidates = [
        ("phi^-1", R.PHI_INV),
        ("pi-3", R.PI_DRIFT),
        ("sqrt2-1", R.SQRT2_INV),
    ]

    print("\n1. Continued fractions (all-ones is optimal)")
    for name, a in candidates:
        cf = R.continued_fraction(a, 9)
        print(f"   {name:9s} {cf}")
        check(f"{name}: continued fraction computed", len(cf) >= 3)

    print("\n2. Worst rational approximation within q<=500")
    print("   (larger minimum ||q*alpha|| = harder to approximate = better spread)")
    qual = {}
    for name, a in candidates:
        d, q = R.worst_approximation_quality(a)
        qual[name] = d
        print(f"   {name:9s} min||q*alpha|| = {d:.6f}  at q={q}")
    check("phi^-1 is the worst-approximable of the three",
          qual["phi^-1"] >= max(qual.values()) - 1e-12,
          f"phi={qual['phi^-1']:.6f} vs max={max(qual.values()):.6f}")

    print("\n3. Starvation over 4096 cycles, 4 lanes, 32 buckets")
    print(f"   {'alpha':9s} {'max':>5s} {'mean':>6s} {'p95':>5s} {'ratio':>6s} {'starved':>8s} {'D*':>8s}")
    results = {}
    N = 4096
    for name, a in candidates:
        s = R.stats(R.sequence(N, alpha=a), R.SLOTS)
        pts = [R.phase(n, a) for n in range(N)]
        D = R.discrepancy(pts)
        results[name] = s
        print(f"   {name:9s} {s['max']:5d} {s['mean']:6.2f} {s['p95']:5d} "
              f"{s['ratio']:6.2f} {s['starved']:8d} {D:8.5f}")

    check("no bucket starved under phi^-1", results["phi^-1"]["starved"] == 0)
    check("phi^-1 max gap <= 2x mean",
          results["phi^-1"]["ratio"] <= 2.0,
          f"ratio={results['phi^-1']['ratio']:.2f}")
    check("phi^-1 beats pi-3 on max gap",
          results["phi^-1"]["max"] <= results["pi-3"]["max"],
          f"{results['phi^-1']['max']} vs {results['pi-3']['max']}")
    check("phi^-1 beats pi-3 on discrepancy",
          R.discrepancy([R.phase(n, R.PHI_INV) for n in range(N)])
          <= R.discrepancy([R.phase(n, R.PI_DRIFT) for n in range(N)]))

    print("\n4. Three-gap theorem (<=3 distinct gap lengths at any N)")
    for name, a in candidates:
        worst = 0
        for N2 in (16, 32, 64, 128, 256, 512, 1024):
            pts = sorted(R.phase(n, a) for n in range(N2))
            gaps = [pts[i + 1] - pts[i] for i in range(N2 - 1)]
            gaps.append(1.0 - pts[-1] + pts[0])
            uniq = []
            for g in sorted(gaps):
                if not uniq or abs(g - uniq[-1]) > 1e-9:
                    uniq.append(g)
            worst = max(worst, len(uniq))
        check(f"{name}: <=3 distinct gaps at every N", worst <= 3, f"worst={worst}")

    print("\n5. Rational aliasing — the failure mode the drift exists to prevent")
    # A rational sweep with period 32 locks to buckets; simulate round-robin.
    rr = [[n % R.SLOTS] for n in range(N)]
    s_rr = R.stats(rr, R.SLOTS)
    print(f"   {'round-robin':9s} {s_rr['max']:5d} {s_rr['mean']:6.2f} "
          f"{s_rr['p95']:5d} {s_rr['ratio']:6.2f} {s_rr['starved']:8d}")
    print("   (round-robin is uniform here — its failure is aliasing against a")
    print("    periodic arrival pattern, which this metric cannot show. See README.)")

    print("\n6. Lane spread — 4 lanes must not collide on one cycle")
    coll = 0
    for n in range(0, 512):
        s = R.sweep_set(n)
        if len(set(s)) != len(s):
            coll += 1
    check("no lane collisions in 512 cycles", coll == 0, f"collisions={coll}")

    print("\n" + "=" * 74)
    if FAILS:
        print(f"FAILED: {len(FAILS)} -> {FAILS}")
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
