"""One-deadline counts, late boundary signals and rational digits.

All polynomials are dictionaries of integer coefficients. The independent
whole-path oracle from frontiers never assumes the mixed difference formula.
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import comb
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "frontiers"))
from comb_check import increments, subsets  # noqa: E402


def clean(poly):
    return {degree: coefficient for degree, coefficient in poly.items() if coefficient}


def expected(power, closed):
    return {power+j: (-1)**j*comb(closed, j) for j in range(closed+1)}


def contrast(t, ell, fixed, guard):
    n = 2*guard+ell+1
    totals = [Counter() for _ in range(n+2)]
    for w, polarity in ((t-2, 1), (t-1, -1)):
        for ends in subsets((0, ell)):
            marks = tuple(x+guard for x in fixed+(w,)+ends)
            data = increments(n, (0, n-1), marks)
            for target, row in zip(totals, data):
                for degree, coefficient in row.items():
                    target[degree] += polarity*(-1)**len(ends)*coefficient
    cumulative = Counter()
    out = {}
    for j, row in enumerate(totals):
        cumulative.update(row)
        if clean(cumulative):
            out[j] = clean(cumulative)
    return out


def windows():
    cases = horizons = 0
    for t in range(4, 9):
        deadline = t+4
        for ell in range(t, 2*t-3):
            available = tuple(x for x in range(1, ell) if x not in (t-2, t-1))
            for size in range(min(4, len(available))+1):
                # Exercise both ends and a middle mask in each cardinality.
                choices = list(combinations(available, size))
                for fixed in sorted({choices[0], choices[-1], choices[len(choices)//2]}):
                    obs = contrast(t, ell, fixed, deadline+1)
                    assert {j: v for j, v in obs.items() if j <= deadline} == {
                        t: expected(ell+3, 1+size)}, (t, ell, fixed, obs)
                    cases += 1
                    horizons += deadline+1
    late = contrast(4, 4, (), 7)
    assert {j: v for j, v in late.items() if j <= 9} == {
        4: expected(7, 1), 9: expected(14, 1)}
    return dict(pairs=cases, cumulative_coordinates=horizons,
                short_guard={str(k): sorted(v.items()) for k, v in late.items()})


def rational():
    checks = []
    for u, v, m in ((1, 2, 5), (1, 3, 3), (2, 3, 3), (3, 4, 2),
                    (2, 5, 2), (5, 6, 2)):
        weights = []
        for h in range(1, 3*m+1):
            i, j = min(h, m), max(h-m, 0)
            assert 0 <= j <= m+i
            weights.append(u**i*(v-u)**j*v**(3*m-h))
        # All residue classes must be present, including for composite v.
        seen = {0}
        for w in weights:
            seen = {s+d*w for s in seen for d in range(v)}
        modulus = v**(3*m)
        assert len(seen) == len({s % modulus for s in seen}) == modulus
        checks.append(dict(p=str(Fraction(u, v)), m=m, classes=modulus))
    return checks


def exact_prefix():
    layouts = residuals = 0
    for n in range(1, 6):
        masks = list(subsets(range(n)))
        for spine, leaves in product(masks, repeat=2):
            layouts += 1
            data = increments(n, spine, leaves)
            for u, v in ((1, 2), (2, 3), (3, 5)):
                prev = len(spine)+len(leaves)
                for t in range(1, n+2):
                    # Scale the normalized increment by v**(3*t).
                    assert all(t <= h <= 4*t for h in data[t])
                    now = sum(c*u**(h-t)*v**(4*t-h) for h, c in data[t].items())
                    z = now-v**3*prev
                    assert abs(z) <= 16*n*v**(3*t)
                    residuals += 1
                    prev = now
    return dict(layouts=layouts, scaled_residuals=residuals)


def check():
    if not __debug__:
        raise RuntimeError("Keep assertions enabled.")
    return dict(windows=windows(), digits=rational(), prefix=exact_prefix())


if __name__ == "__main__":
    import json
    print(json.dumps(check(), indent=2, sort_keys=True))
