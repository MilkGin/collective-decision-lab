"""Independent exact recheck. Python 3.10+, no imports from the search or checker.

Run from any directory. Read only the adjacent certificate data, or pass a file.
Ascending integer coefficients are used throughout, including for Sturm chains.
"""
import json
import sys
from functools import lru_cache
from math import comb, gcd, isqrt, lcm
from pathlib import Path


def check(condition, message):
    if not condition:
        raise ArithmeticError(message)


def reduce_poly(p):
    # Divide only by positive factors, including when the leading term is negative.
    while p and not p[-1]:
        p.pop()
    if not p:
        return []
    g = gcd(*p)
    return [a // g for a in p]


def opposite_remainder(p, q):
    # A positive multiple of the negative Euclidean remainder.
    a = p[:]
    while len(a) >= len(q):
        v = abs(q[-1])
        u = a[-1] if q[-1] > 0 else -a[-1]
        offset = len(a) - len(q)
        a = [v*t for t in a]
        for i, b in enumerate(q):
            a[offset+i] -= u*b
        a = reduce_poly(a)
    return [-b for b in a]


def variations(values):
    nonzero = [v > 0 for v in values if v]
    return sum(a != b for a, b in zip(nonzero, nonzero[1:]))


def sturm_positive(coeff):
    # Remove exact factors x and 1-x and certify strict positivity inside (0,1).
    f = reduce_poly(list(coeff))
    check(f, "identically zero: strict interior test failed")
    while f[0] == 0:
        f.pop(0)
    while sum(f) == 0:
        for i in range(1, len(f)):
            f[i] += f[i-1]
        f.pop()
    check(f[0] > 0 and sum(f) > 0, "bad endpoint sign after deflation")
    left, right = [], []
    g = reduce_poly([i*f[i] for i in range(1, len(f))])
    while f:
        left.append(f[0])
        right.append(sum(f))
        f, g = g, opposite_remainder(f, g) if g else []
    check(variations(left) == variations(right), "interior root detected")


@lru_cache(maxsize=None)
def shifted(k):
    # Real part of (sqrt(x)+i sqrt(1-x))^(2k). No three-term recurrence.
    a = [0]*(k+1)
    for h in range(k+1):
        for r in range(k-h+1):
            a[h+r] += (-1)**(k-h+r)*comb(2*k, 2*h)*comb(k-h, r)
    return tuple(a)


def primal(rec):
    n, d, scale = rec["n"], rec["d"], rec["scale"]
    rows = rec["upper"]
    check(len(rows) == n-1 and scale > 0 and type(scale) is int, "bad shape")
    # Construct q at the common scale n*scale. Solve the two moments directly.
    q = [[0]*d for _ in range(n+1)]
    for j, row in enumerate(rows, 1):
        check(len(row) == d-2 and all(type(a) is int for a in row), "bad row")
        for k, t in enumerate(row):
            for i, c in enumerate(shifted(k)):
                a = n*t*c
                q[j][i+1] += a
                q[j][i+2] -= a
    for k in range(d):
        moment = (n*n*scale if k == 1 else 0) - sum(j*q[j][k] for j in range(1, n))
        check(moment % n == 0, "denominator")
        q[n][k] = moment // n
        q[0][k] = (n*scale if k == 0 else 0) - sum(row[k] for row in q[1:])
    multiple = lcm(*range(1, n+2))
    den = n*scale*multiple
    b = [[0]*(d+1) for _ in range(n+2)]
    for j in reversed(range(n+1)):
        for k in range(d):
            b[j][k+1] = b[j+1][k+1] + q[j][k]*(multiple//(j+1))
        check((n+1)*sum(b[j]) == den, "bad final step")
        sturm_positive([a-z for a, z in zip(b[j], b[j+1])])
    sturm_positive([den]+[-n*a for a in b[0][1:]])
    for k in range(d+1):
        check(sum(row[k] for row in b) == den*(k == 1), "first order")
        check(2*sum(j*row[k] for j, row in enumerate(b)) == n*den*(k == 2),
              "second order")
    check(any(row[d] for row in b), "degree drops")
    return n+2


def dual(rec):
    n, d, h = rec["n"], rec["d"], rec["den"]
    check(type(h) is int and h > 0, "bad grid")
    m = d-3
    factor = n*lcm(*range(1, n+2))
    # Coefficients are at common positive scale factor*h^d.
    res = [[0]*(m+1) for _ in range(n)]
    constant = 0
    powers = [h**i for i in range(d+1)]
    transforms = {}
    for r, u, w in rec["lower"]:
        check(all(type(t) is int for t in (r, u, w)) and 0 <= u <= h
              and w > 0 and 1 <= r <= n+2, "illegal multiplier")
        if u not in transforms:
            values = []
            for k in range(m+1):
                values.append(sum(c*u**i*powers[m-i] for i, c in enumerate(shifted(k))))
            transforms[u] = values
        if r >= n:
            constant += w*factor*powers[d]
        if r == n+2:
            # Baseline law has masses 1-x, x at 0,n.
            constant -= w*n*u*(factor*(h-u) + (factor//(n+1))*u)*powers[d-2]
        for j in ([r] if r < n else range(1, n)):
            if r < n:
                response = factor*h**3
            elif r == n:
                response = -(factor//n)*(n-j)*u*h*h
            elif r == n+1:
                response = -(factor//n)*j*(h-u)*h*h
            else:
                # Insert mass at j and remove mean-preserving endpoint masses.
                change = factor//(j+1) - (n-j)*(factor//n) - j*(factor//(n*(n+1)))
                response = -n*u*u*(h-u)*change
            for k, value in enumerate(transforms[u]):
                res[j][k] += w*response*value
    # Parseval bounds a0^2 + (a1^2+...)/2 by ||c||_infinity^2.
    # Integer ceilings make the final test conservative even for tiny residuals.
    cap = 0
    for j, row in enumerate(res[1:], 1):
        radius = isqrt(row[0]**2 + 2*sum(z*z for z in row[1:]))+1
        div = j*(n-j)
        cap += (n*n*radius+div-1)//div
    check(constant+cap < 0, "Parseval bound does not prove infeasibility")
    return (-constant)//cap


def run(path):
    records = json.loads(path.read_text(encoding="utf8"))
    maxima = [4, 6, 9, 11, 14, 18, 21, 25, 29, 33, 38, 43, 48, 53, 59,
              64, 71, 77, 83, 90, 96, 103]
    check(len(records) == 2*len(maxima), "truncated or extended table")
    tests, margins = 0, []
    for i, expected in enumerate(maxima):
        a, b = records[2*i:2*i+2]
        check((a["d"], b["d"], a["n"], b["n"]) ==
              (i+3, i+3, expected, expected+1), "incorrect boundary")
        count = primal(a)
        ratio = dual(b)
        tests += count
        margins.append(ratio)
        print(f"d={i+3:2}  last_s={expected+1:3}  Sturm={count:3}  "
              f"Parseval ratio floor={ratio}")
    print(f"All {len(maxima)} pairs checked. {tests} interval tests. "
          f"Smallest ratio floor {min(margins)}.")


if __name__ == "__main__":
    # Deliberate counterexamples: a negative valley and a repeated interior root.
    for trial in ([1, -9, 9], [1, -4, 4], [-1, 1]):
        try:
            sturm_positive(trial)
        except ArithmeticError:
            continue
        raise ArithmeticError("Sturm negative test failed")
    sturm_positive([0, 1, -2, 1])
    run(Path(sys.argv[1]) if len(sys.argv) > 1
        else Path(__file__).resolve().parents[1]/"certificates.json")
