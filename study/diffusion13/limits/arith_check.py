"""Exact final-time rows, quadratic spacings and algebraic kernel rounding."""
from collections import Counter
from fractions import Fraction
from functools import cmp_to_key
from itertools import combinations
from math import comb, isqrt
import json


def enumerate_row(j, marks):
    """Group late-arrival counts by number of open edges, before assigning p."""
    n = j+1
    edges = [(i, i+1) for i in range(j)] + [(i, n+i) for i in range(n)]
    sources = {0, j, *(n+x for x in marks)}
    counts = Counter()
    for mask in range(1 << len(edges)):
        reached = sources.copy()
        wave = sources
        for t in range(1, 2*n):
            new = set()
            for bit, (a, b) in enumerate(edges):
                if mask & (1 << bit):
                    if a in wave:
                        new.add(b)
                    if b in wave:
                        new.add(a)
            new -= reached
            if not new:
                break
            assert t <= j
            if t == j:
                counts[mask.bit_count()] += len(new)
            reached |= new
            wave = new
    return [counts[i] for i in range(len(edges)+1)]


def last_time():
    rows = states = 0
    for j in range(3, 7):
        m = 2*j+1
        for k in range(j-2):
            for marks in combinations(range(2, j-1), k):
                counts = enumerate_row(j, marks)
                # The coefficient of p^i (1-p)^(m-i) in 2 p^j (1-p)^(k+1).
                free = m-j-k-1
                assert counts == [2*comb(free, i-j) if j <= i <= j+free else 0
                                  for i in range(m+1)]
                rows += 1
                states += 1 << m
    inside = enumerate_row(4, (2,))
    outside = enumerate_row(4, (1,))
    # A mark at position 1 ties an endpoint and removes a target.
    # At p=1/2 the absolute increment difference is 1/64.
    assert sum(outside)-sum(inside) == 2**9//64
    return dict(rows=rows, states=states, boundary_extra_states=2*2**9,
                boundary_mark_half=dict(inside=sum(inside), outside=sum(outside),
                                        denominator=2**9))


def compare(a, b):
    """Sign of (a0-b0)+(a1-b1)alpha for alpha=sqrt(2)-1."""
    y = a[1]-b[1]
    x = a[0]-b[0]-y
    if x*y < 0 and x*x < 2*y*y:
        return 1 if y > 0 else -1
    if x:
        return 1 if x > 0 else -1
    return (y > 0)-(y < 0)


def greater_gap(a, b, num, den):
    """Is the gap from b to a strictly greater than num/den?"""
    return compare((den*(a[0]-b[0])-num, den*(a[1]-b[1])), (0, 0)) > 0


def quadratic(m):
    m0 = 2*m
    points = sorted(((i, j) for i in range(m0+1) for j in range(m+1)),
                    key=cmp_to_key(compare))
    lo = (m0//4, m//2)
    hi = (3*m0//4, m//2)
    inside_pairs = 0
    for b, a in zip(points, points[1:]):
        x, y = a[0]-b[0], a[1]-b[1]
        # The norm is a nonzero integer, the conjugate factor is <=5m.
        assert abs(x*x-2*x*y-y*y) >= 1
        assert greater_gap(a, b, 1, 5*m+1)
        if compare(b, lo) >= 0 and compare(a, hi) <= 0:
            # Both endpoints of this translated interval are attainable.
            assert not greater_gap(a, b, 1, isqrt(m))
            inside_pairs += 1
    assert inside_pairs > 0
    thinned = []
    for den in (1, 8, 32, m*m):
        keep = [points[0]]
        for p in points[1:]:
            if greater_gap(p, keep[-1], 1, den):
                keep.append(p)
        # Each kept value deletes at most 1+floor((5m+1)/den) candidates.
        assert len(keep)*(1+(5*m+1)//den) >= len(points)
        thinned.append(dict(delta_denominator=den, kept=len(keep)))
    return dict(M0=m0, M=m, values=len(points), inside_pairs=inside_pairs, thinned=thinned)


def reduce_digits(digits, poly):
    """Expand by binomial coefficients and reduce in Q[X]/(poly)."""
    d = len(poly)-1
    f = [0] * (1+max(d, max(i+j for i, j in digits)))
    for (i, j), value in digits.items():
        for h in range(j+1):
            f[i+h] += value*(-1)**h*comb(j, h)
    while len(f) > d:
        v = Fraction(f.pop(), poly[d])
        if v:
            start = len(f)-d
            for i in range(d):
                f[start+i] -= v*poly[i]
    return tuple(map(Fraction, f))


def kernel_basis(m, poly):
    """Emit (pivot, relation) pairs in elimination order."""
    d = len(poly)-1
    for j in range(m, 0, -1):
        relation = Counter()
        if j >= d:
            for s, coeff in enumerate(poly):
                for h in range(s+1):
                    relation[0, j-d+h] += coeff*(-1)**h*comb(s, h)
        else:
            relation[0, j] = 1
            for s in range(j+1):
                relation[s, 0] -= (-1)**s*comb(j, s)
        yield (0, j), dict(relation)
    for degree in range(3*m, d-1, -1):
        relation = Counter()
        for s, coeff in enumerate(poly):
            if degree >= m+d:
                i, j, power = m, degree-m-d, s
            else:
                i, j = min(m, degree-d+s), 0
                power = degree-d+s-i
            for h in range(power+1):
                relation[i, j+h] += coeff*(-1)**h*comb(power, h)
        yield (min(m, degree), max(0, degree-m)), dict(relation)


def corner_representative(target, m, poly):
    """Average exact rational representations in four corner blocks.

    This tests rounding independently of the proof's real interpolation.
    In the quotient field divide the target by X^i(1-X)^j to change basis.
    """
    d = len(poly)-1
    digits = Counter()
    for i, j in [(0, 0), (m-d+1, 0), (0, m-d+1), (m, 2*m-d+1)]:
        f = list(target)
        for _ in range(i):
            q = f[0]/poly[0]
            f = [v-q*c for v, c in zip(f[1:]+[0], poly[1:])]
        for _ in range(j):
            q = sum(f)/sum(poly)
            g = [v-q*c for v, c in zip(f+[0], poly)]
            f = [sum(g[:s+1]) for s in range(d)]
        for s, v in enumerate(f):
            if j == 0:
                digits[i+s, j] += v/4
            else:
                for h in range(s+1):
                    digits[i, j+h] += v/4*(-1)**h*comb(s, h)
    assert reduce_digits(digits, poly) == target
    return digits


def kernel_rounding(m, poly):
    d = len(poly)-1
    grid = ({(i, 0) for i in range(m+1)} | {(0, j) for j in range(1, m+1)}
            | {(m, j) for j in range(1, 2*m+1)})
    assert len(grid) == 4*m+1 and all(0 <= j <= m+i for i, j in grid)
    basis = list(kernel_basis(m, poly))
    assert len(basis) == len(grid)-d
    eliminated = set()
    overlap = Counter()
    for pivot, row in basis:
        assert row[pivot] and row.keys() <= grid and eliminated.isdisjoint(row)
        assert not any(reduce_digits(row, poly))
        eliminated.add(pivot)
        for point, coeff in row.items():
            overlap[point] += abs(coeff)
    assert grid-eliminated == {(i, 0) for i in range(d)}
    # Ordinary shifts, two sets of shifted expansions and the transition
    # rows at both corners give an m-independent column bound.
    assert max(overlap.values()) <= 1+sum(map(abs, poly))*(1+(d+1)*2**d)
    rounded_nonintegral = 0
    for a in (1, 5, 13, 31):
        start = {(i, j): (a*(i*i+3*j+1)+i*j) % 43-21 for i, j in grid}
        target = reduce_digits(start, poly)
        sparse = corner_representative(target, m, poly)
        assert sparse.keys() <= grid and len(sparse) <= 4*d
        error = {x: start[x]-sparse.get(x, 0) for x in grid}
        out = start.copy()
        for pivot, row in basis:
            b = Fraction(error[pivot], row[pivot])
            r = round(b)
            rounded_nonintegral += int(b != r)
            for x, value in row.items():
                error[x] -= b*value
                out[x] -= r*value
        assert not any(error.values())
        assert all(isinstance(v, int) for v in out.values())
        assert reduce_digits(out, poly) == target
        assert all(2*abs(out[x]-sparse.get(x, 0)) <= overlap[x] for x in grid)
    return dict(m=m, digits=len(grid), rank=len(basis),
                max_column_l1=max(overlap.values()), trials=4,
                nonintegral_roundings=rounded_nonintegral)


def algebraic(poly):
    d, a = len(poly)-1, poly[-1]
    # Enumerate cosets modulo the power basis at m=d, checking every step.
    residues = {(Fraction(),)*d}
    for degree in range(d, 3*d+1):
        power = reduce_digits({(degree, 0): 1}, poly)
        residues = {tuple((x+k*y) % 1 for x, y in zip(r, power))
                    for r in residues for k in range(a)}
        assert len(residues) == a**(degree-d+1)
    runs = [kernel_rounding(m, poly) for m in (d, 2*d+1, 4*d+3)]
    assert sum(r["nonintegral_roundings"] for r in runs) > 0
    return dict(poly_ascending=list(poly), cosets_at_m_eq_d=len(residues), grids=runs)


def check():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    polynomials = [(-2, 3), (2, -4, 1), (-1, 2, 2), (1, -5, 5),
                   (-1, 1, 0, 1), (-1, 0, 0, 3), (-1, 0, 0, 0, 2)]
    return dict(last_time=last_time(), alpha="sqrt(2)-1",
                spacing=[quadratic(m) for m in (8, 16, 32, 64)],
                kernel=[algebraic(poly) for poly in polynomials])


if __name__ == "__main__":
    print(json.dumps(check(), indent=2, sort_keys=True))
