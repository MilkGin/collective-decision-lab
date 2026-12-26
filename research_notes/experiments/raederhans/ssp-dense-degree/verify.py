"""Exact certificates of sharp SSP dense-output thresholds. Python 3.10+."""
import json
from fractions import Fraction as F
from math import comb, lcm
from pathlib import Path


def require(condition, problem):
    if not condition:
        raise ValueError(problem)


def ints(seq):
    return all(type(i) is int for i in seq)


def times_x(p):
    require(p[-1] == 0, "degree overflow")
    return [0] + p[:-1]


def linear(*terms):
    weights, polys = zip(*terms)
    return [sum(a*t for a, t in zip(weights, col)) for col in zip(*polys, strict=True)]


def cheb_basis(d):
    """T_k(2x-1), 0 <= k <= d-3, in a padded integer power basis."""
    basis = [[1] + [0] * d]
    if d > 3:
        basis.append([-1, 2] + [0] * (d-1))
    while len(basis) < d - 2:
        t = basis[-1]
        basis.append(linear((4, times_x(t)), (-2, t), (-1, basis[-2])))
    return basis


def nonnegative(p, limit=36):
    """Dyadic Bernstein subdivision on [0,1]. Return the largest depth used."""
    d = len(p) - 1
    b = [sum(F(comb(i, k), comb(d, k)) * p[k] for k in range(i+1))
         for i in range(d+1)]
    denominator = lcm(*(a.denominator for a in b))
    todo = [([int(denominator*a) for a in b], 0)]
    deepest = 0
    while todo:
        c, depth = todo.pop()
        deepest = max(deepest, depth)
        if min(c) >= 0:
            continue
        require(min(c[0], c[-1]) >= 0, f"negative endpoint at depth {depth}")
        require(depth < limit, "subdivision inconclusive")
        left, right = [], []
        for k in range(d+1):
            left.append(c[0] << (d-k))
            right.append(c[-1] << (d-k))
            c = [a + b for a, b in zip(c, c[1:])]
        todo.extend([(left, depth+1), (right[::-1], depth+1)])
    return deepest


def upper(record):
    """Recover c_j and certify c_j, A, B and p0 on the entire interval."""
    n, d, scale = (record[k] for k in ("n", "d", "scale"))
    rows = record["upper"]
    require(type(scale) is int and scale > 0 and len(rows) == n-1, "upper size")
    t = cheb_basis(d)
    one, x, xx = t[0], times_x(t[0]), times_x(times_x(t[0]))
    a, b = [scale] + [0]*d, [scale] + [0]*d
    p = linear((scale, one), (-scale*n, x), (F(scale*n*n, n+1), xx))
    depths = []
    for j, row in enumerate(rows, 1):
        require(ints(row) and len(row) == d-2, "upper coefficients")
        c = linear(*zip(row, t))
        depths.append(nonnegative(c))
        xc = times_x(c)
        mc = linear((1, c), (-1, xc))
        a = linear((1, a), (-F(n-j, n), xc))
        b = linear((1, b), (-F(j, n), mc))
        p = linear((1, p), (F(n*j*(n-j), (n+1)*(j+1)), times_x(times_x(mc))))
    return max(depths + [nonnegative(v) for v in [a, b, p]])


def lower(record):
    """A positive combination of necessary inequalities is strictly negative."""
    n, d, den = (record[k] for k in ("n", "d", "den"))
    require(type(den) is int and den > 0, "lower denominator")
    coeff = [[F(0)] * (d-2) for _ in range(n-1)]
    constant = F(0)
    for r, num, weight in record["lower"]:
        require(ints([r, num, weight]) and 1 <= r <= n+2 and
                0 <= num <= den and weight > 0, "invalid test or weight")
        x = F(num, den)
        z = 2*x - 1
        t = [F(1), z]
        while len(t) < d-2:
            t.append(2*z*t[-1]-t[-2])
        if r in (n, n+1):
            constant += weight
        if r == n+2:
            constant += weight * (1 - n*x + n*n*x*x/(n+1))
        for j in ([r] if r < n else range(1, n)):
            if r < n:
                f = F(1)
            elif r == n:
                f = -(n-j)*x/n
            elif r == n+1:
                f = -j*(1-x)/n
            else:
                f = F(n*j*(n-j), (n+1)*(j+1)) * x*x*(1-x)
            for k in range(d-2):
                coeff[j-1][k] += weight*f*t[k]
    error = sum(F(2*n*n, j*(n-j))*sum(map(abs, row))
                for j, row in enumerate(coeff, 1))
    require(constant + error < 0, "dual residual too large")
    return -constant // error if error else "infinite"


def verify(records):
    require(len(records) > 0 and len(records) % 2 == 0, "incomplete table")
    previous = 3  # Analytic quadratic classification.
    print("D= 2  s= 2.. 4  analytic")
    for d, (yes, no) in enumerate(zip(records[::2], records[1::2]), 3):
        n = yes["n"]
        require(ints([n, no["n"], yes["d"], no["d"]]) and previous < n and
                no["n"] == n+1 and yes["d"] == no["d"] == d, "table gap")
        depth = upper(yes)
        ratio = lower(no)
        print(f"D={d:2}  s={previous+2:2}..{n+1:2}  depth={depth:2}  "
              f"dual_ratio_floor={ratio}")
        previous = n


if __name__ == "__main__":
    verify(json.loads(Path(__file__).with_name("certificates.json").read_text("utf-8")))
