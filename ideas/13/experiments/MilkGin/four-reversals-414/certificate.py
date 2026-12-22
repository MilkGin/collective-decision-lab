"""Exact integer/interval certificate: under equal total shock strength, the
two-edge-deleted complete graphs already admit at least four strict reversals
at n = 414 (previously certified at n = 500 in raederhans PR #7).

Method (identical to ideas/13/experiments/raederhans/adjacent-edge-shocks/
reversals/four.py, only N and the three near-1 rational parameters change):

  * p = 2^-5000: A wins.  Only the tree-union bound of FOUR.md section 2 is
    used; every inequality it needs is asserted below for n = 414.
  * p_A = 1/2 (p_B > 1/2): B wins.  Same section-2 tree proof; inequalities
    asserted below.
  * three rational p near 1: exact isolated-point polynomials S_A, S_B and
    the empty-cut bound U give strict two-sided rational bounds on
    Delta(p) = R_A(p) - R_B(p^(1-1/v)).

No third-party libraries; requires Python 3.10+.  Run with assertions on:

    python -I -B certificate.py
"""
from fractions import Fraction as Q
from math import comb
from collections import Counter
from functools import cache

N = 414
SCALE = 10**350


def isolated(d, ones, twos):
    """Polynomial (powers of p) for isolating a vertex of degree d.

    Of its neighbours, `ones` lack one edge and `twos` lack two edges.
    """
    out = Counter()
    ordinary = d - ones - twos
    for i in range(ones + 1):
        for j in range(twos + 1):
            for k in range(ordinary + 1):
                size = i + j + k
                power = size * (d + N - 3) - i - 2 * j - comb(size, 2)
                assert power >= 0
                out[power] += ((-1) ** size * comb(ordinary, k)
                               * comb(ones, i) * comb(twos, j))
    assert out[0] == 1 and sum(out.values()) == 0
    return out


def total(*classes):
    out = Counter()
    assert sum(c[0] for c in classes) == N
    for count, d, ones, twos in classes:
        for exponent, coeff in isolated(d, ones, twos).items():
            out[exponent] += count * coeff
    return out


A = total((N - 4, N - 1, 4, 0), (4, N - 2, 2, 0))
B = total((N - 3, N - 1, 2, 1), (2, N - 2, 1, 0), (1, N - 3, 0, 0))


def enclose(poly, p):
    """Exact rational interval containing poly(p), with termwise error bounds.

    M*p^k is computed by recursive integer lower floors; each rounded power
    has error < 2k units (four.py section 3).
    """
    assert 0 < p < 1

    @cache
    def low(k):
        if k == 0:
            return SCALE
        if k == 1:
            return p.numerator * SCALE // p.denominator
        h = k // 2
        return low(h) * low(k - h) // SCALE

    x = sum(c * low(k) for k, c in poly.items())
    error = sum(2 * k * abs(c) for k, c in poly.items())
    low.cache_clear()
    return Q(x - error, SCALE), Q(x + error, SCALE)


def beta_exact(p):
    z = p ** (2 * N - 4)
    return 1 - z + (N - 2) * (1 - p) * z * z / (2 * p * (1 - z))


def cuts(p, cap):
    """Common upper bound on all non-singleton empty-cut probabilities."""
    b = beta_exact(p)
    assert 0 < b < cap < 1
    poly = {k * (N - k) - 2: comb(N, k) for k in range(2, N // 2 + 1)}
    return enclose(poly, cap)[1]


def point(p, winner):
    """Certify the sign of Delta(p) at a rational p near 1."""
    assert 0 < p < 1 and winner in (+1, -1)
    u = N * comb(N - 1, 2) - 4 * (N - 2)
    v = u + 1
    # p_B = p^(1-1/v) is bracketed by lo and hi (FOUR.md section 3).
    lo = p * (1 + (1 - p) / v)
    hi = p + (1 - p) / v
    assert p < lo < hi < 1
    b = beta_exact(p)
    cap = Q(int(b * 10**9) + 2, 10**9)
    assert b < cap < 1
    err = 2 * cuts(p, cap)
    sa0, sa1 = enclose(A, p)
    sb0 = enclose(B, hi)[0]
    sb1 = enclose(B, lo)[1]
    lower = sb0 - sa1 - err
    upper = sb1 - sa0 + err
    if winner > 0:
        assert lower > 0
    else:
        assert upper < 0
    # Compact decimal scientific output for the report table.
    def sci(q):
        x = float(q)
        return f"{x:.3e}"
    print(f"p = {p} = {float(p):.7f}")
    print(f"    winner {'A' if winner > 0 else 'B'};  "
          f"Delta in [{sci(lower)}, {sci(upper)}];  cut error 2U <= {sci(err)}")
    assert winner * (lower + upper) > 0


def trees():
    """Assert every inequality used by the two tree-union bounds at N=414."""
    n, L = N, N - 2
    e0 = 3 * comb(n - 1, 2) - 4
    v = n * comb(n - 1, 2) - 4 * (n - 2) + 1
    assert n**L < 2 ** (5000 * (v - e0) // v)   # p = 2^-5000: A wins
    assert n**3 < 2 ** (L - 2)
    assert n**2 * 2**3 <= 2 ** (L // 2)
    assert 2 * n**5 * 2**4 <= 2**L
    assert n**6 <= 2**L and L >= 12
    assert 2 * n**2 <= 2 ** (2 * n - 8)
    assert (n - 3) * (n - 4) > 20 * n
    print("p = 2^-5000: A (tree union bound; all asserts hold)")
    print("p = 1/2:     B (tree bounds; all asserts hold)")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions must be enabled.")
    u = N * comb(N - 1, 2) - 4 * (N - 2)
    print(f"n={N}, shock counts {u} and {u + 1}")
    trees()
    # Increasing p order (p = 2^-5000 < 1/2 < p1 < p2 < p3 < 1).
    point(Q(4982759, 5000000), +1)
    point(Q(4987937, 5000000), -1)
    point(Q(4991553, 5000000), +1)
    assert Q(1, 2) < Q(4982759, 5000000) < Q(4987937, 5000000) < Q(4991553, 5000000) < 1
    print("Equal total rate: winners at increasing p are A, B, A, B, A "
          "-> at least four strict reversals.")