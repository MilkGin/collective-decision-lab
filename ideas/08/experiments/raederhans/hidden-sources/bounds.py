"""Outward integer bounds at both transitions, q=7/10, exact copies.

Only Python's standard library is needed. These bounds do not use asymptotic
normal approximations. The fixed weights and forecasts are feasible witnesses.
"""
from fractions import Fraction as F
from math import comb

Q, R = F(7, 10), F(3, 10)
S = 10**24


def up(a, b):
    return -(-a // b)


def binom(m):
    """Enclose Bin(m,7/10) in units of 1/S, starting at a mode.

    First normalize the mode to S and enclose both recurrences by directed
    rounding. For the lower pmf use the upper total and conversely.
    """
    k = 7 * (m + 1) // 10
    lo = [0] * (m + 1)
    hi = [0] * (m + 1)
    lo[k] = hi[k] = S
    for i in range(k, m):
        a, b = 7 * (m - i), 3 * (i + 1)
        lo[i + 1] = lo[i] * a // b
        hi[i + 1] = up(hi[i] * a, b)
    for i in range(k, 0, -1):
        a, b = 3 * i, 7 * (m - i + 1)
        lo[i - 1] = lo[i] * a // b
        hi[i - 1] = up(hi[i] * a, b)
    left, right = sum(lo), sum(hi)
    lo = [p * S // right for p in lo]
    hi = [up(p * S, left) for p in hi]
    assert sum(lo) <= S <= sum(hi) and all(a <= b for a, b in zip(lo, hi))
    return lo, hi


def at(row, k):
    return row[k] if 0 <= k < len(row) else 0


def overlap(a, b):
    """Lower bound for a*b/(a+b) in the same units as its arguments."""
    return a * b // (a + b) if a + b else 0


def oracle_and_tail(m, threshold):
    # A fully informed decision maker can always follow source majority.
    _, hi = binom(m)
    oracle = F(sum(hi[:m // 2 + 1]), S)
    # The good event is X >= threshold, including equality.
    count = up(threshold.numerator, threshold.denominator)
    tail = F(sum(hi[:count]), S)
    return oracle, tail


def first(m):
    """One giant, with its correctness revealed, versus the central band."""
    assert m % 10 == 0
    n = 7 * m // 5
    e = n - m
    halfwidth = e // 4 - 1
    assert 0 < 2 * halfwidth < e / 2
    oracle, tail = oracle_and_tail(m, Q * m - halfwidth)
    p, _ = binom(m - 1)
    lower = R * F(sum(overlap(a, at(p, n - k)) for k, a in enumerate(p)), 2 * S)
    return lower - oracle, R / 4 + tail


def second(m):
    """Two-configuration lower bound, with the same m,n in both."""
    assert m % 10 == 0
    n = 9 * m // 5
    e = n - m
    u = (e + 2) // 2
    assert 2 * u + m - 2 == n
    delta = F(1, 50)
    assert 0 < delta < min(F(1, 10), Q - F(1, 2))
    assert 2 * delta * Q < (Q - F(1, 2) - delta)**2
    oracle, tail = oracle_and_tail(m, Q * m - e * delta / 2)
    one, _ = binom(m - 1)
    two, _ = binom(m - 2)
    # Prior weight w on two equal large groups. For the low-labelled
    # cluster retain state 1 with all large groups wrong, or state 0
    # with a split pair. The high-labelled cluster is the reflection.
    # The two labels together cancel the equal-prior factor 1/2.
    w = F(59173366, 10**8)
    coeff = ((1 - w) * R, w * R**2, 2 * w * Q * R)
    scale = 10**10
    assert 0 < w < 1 and all((c * scale).denominator == 1 for c in coeff)
    a, b, c = [int(z * scale) for z in coeff]
    num = 0
    for k, p in enumerate(one):
        num += overlap(a * p + b * at(two, k), c * at(two, n - u - k))
    lower = F(num, scale * S) - oracle
    # Rational upper proxies for the two rules on the second plateau.
    x, y = F(585786438, 10**9), F(646446610, 10**9)
    assert F(1, 2) < x < y < 1 and 2 * (1 - x)**2 <= x**2
    assert (1 - y)**2 <= F(1, 8)
    hidden = R * x**2 + tail
    public = R / 4 + (y**2 - F(1, 4)) * R**2 + tail
    assert 0 < lower < hidden and public < lower
    return lower, hidden, public, lower - public


def fmt(p, upper):
    f = up if upper else int.__floordiv__
    return '0.' + str(f(p.numerator * 10**8, p.denominator)).zfill(8)


def verify():
    # Cross-check mode recurrences against direct integer mass numerators.
    for m in range(1, 81):
        lo, hi = binom(m)
        for k in range(m + 1):
            z = comb(m, k) * 7**k * 3**(m - k) * S
            assert lo[k] * 10**m <= z <= hi[k] * 10**m
    print("m n hidden_lower hidden_upper sizes_upper guaranteed_gain")
    for m in (1000, 20000, 100000):
        a, b = first(m)
        assert 0 < a <= b < F(1, 4)
        print(m, 7*m//5, fmt(a, False), fmt(b, True), fmt(b, True), "-")
    for m in (20000, 100000):
        a, b, c, d = second(m)
        print(m, 9*m//5, fmt(a, False), fmt(b, True), fmt(c, True), fmt(d, False))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    verify()
