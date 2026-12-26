"""Descartes bound and rational enclosures for both stationary points of R_B/R_A."""

from fractions import Fraction
from itertools import pairwise
from pathlib import Path
import runpy
import json

verify = runpy.run_path(str(Path(__file__).with_name("verify_certificates.py")))

HERE = Path(__file__).resolve().parent
BITS = 46
SCALE = 1 << BITS


def dyadic(coeffs, k):
    """Return 2^(BITS*degree) times the polynomial at k/2^BITS."""
    result = coeffs[-1]
    for i, coefficient in enumerate(reversed(coeffs[:-1]), 1):
        result = k*result + (coefficient << (BITS*i))
    return result


def isolate(poly, left, right):
    s = dyadic(poly, left) > 0
    assert s != (dyadic(poly, right) > 0)
    while left+1 < right:
        mid = (left+right)//2
        v = dyadic(poly, mid)
        if not v:
            return mid, mid
        if (v > 0) == s:
            left = mid
        else:
            right = mid
    return left, right


def check(n):
    data = json.loads((HERE/f"n{n}.json").read_text(encoding="utf-8"))
    drop = data["p_factor"]
    a, b = (data[k][drop:] for k in ("matching", "adjacent"))
    assert a[0] == 8 and b[0] == 0 and len(b) == len(a)+1
    # W = A B' - A' B, after cancelling the common p^drop.
    poly = [0]*(len(a)+len(b)-2)
    for i, u in enumerate(a):
        for j, v in enumerate(b):
            if u and v and i != j:
                poly[i+j-1] += (j-i)*u*v
    transformed = verify["bernstein"](poly, len(poly)-1)
    nz = [k for k, v in enumerate(transformed) if v]
    flips = [j for i, j in pairwise(nz) if transformed[i]*transformed[j] < 0]
    assert len(flips) == 2 and transformed[0] > 0 and transformed[nz[-1]] > 0
    # Remove all endpoint zeros at 1 by synthetic division.
    while sum(poly) == 0:
        assert len(poly) > 1
        running = 0
        reduced = []
        for v in poly[:-1]:
            running += v
            reduced.append(running)
        poly = reduced
    # Find a negative witness close to the second crossing.
    pivot = int(Fraction(data["root_brackets"][1][0])*SCALE)
    assert poly[0] > 0 and dyadic(poly, pivot) < 0 and sum(poly) > 0
    intervals = [isolate(poly, 0, pivot), isolate(poly, pivot, SCALE)]
    bounds = []
    for lo, hi in intervals:
        # The original reliabilities are positive and nondecreasing.
        # To avoid spurious precision from shared p^drop, restore that power.
        assert lo > 0 and hi < SCALE
        below = Fraction(dyadic(b, lo)*lo**drop, SCALE*dyadic(a, hi)*hi**drop)
        above = Fraction(dyadic(b, hi)*hi**drop, SCALE*dyadic(a, lo)*lo**drop)
        assert 0 < below <= above and above-below < Fraction(1, 10**9)
        bounds.append((below, above))
    assert bounds[0][0] > 1 > bounds[1][1]
    print(f"n={n}, derivative variations at {flips}")
    for label, (lo, hi), (low, high) in zip(("max", "min on [p1,1]"), intervals, bounds):
        print(f"  {label}: p in [{lo},{hi}]/2^{BITS} ~ {lo/SCALE:.10f}"
              f"  ratio in [{float(low):.11f},{float(high):.11f}] (rounded)")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    for size in range(9, verify["LAST"]+1):
        check(size)
