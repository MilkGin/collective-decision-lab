"""Certificate for the minimal 14-edge double-root splitting example.

Main objects (all simple graphs, 14 missing edges each):
  F_A^0   (splitting realization): degrees 4^5, 1^8, K5 + 4 K2
  F_A^alt (non-splitting realization of the *same* degree sequence)
  F_B     (positive side): degrees 5^1, 3^7, 2^1

Their deficit polynomials satisfy
  Q_B(L) - Q_A(L) = (L-1)^2 (L-2)^2 (L+1) >= 0 for L > 1,
with a double root at L = 2 (a = a_2).

Certified by outward-rounded interval arithmetic (mpmath.iv):
  * K_B(a_2) - K_A^0(a_2)   < 0  (so the double root splits),
    K_B(a_2) - K_A^alt(a_2) > 0  (same degrees, no splitting);
  * for n = 160, 160*(S_B/F_n - S_A/F_n) has signs +, -, + at
    L = 6/5, 2, 5/2, therefore at least two zeros by continuity.
Minimality of 14 edges is certified separately by verify_minimality.py.

Run from this directory:
    python3 -B certify.py
Needs sympy and mpmath.
"""
import time
from fractions import Fraction

import mpmath as mp
import sympy as sp
from mpmath import iv

mp.mp.dps = 120

from interval_engine import (
    K_graph_interval,
    solve_z_interval,
    z_interval_for_L_exact,
    exact_ratio_interval,
)

# ----------------------------------------------------------------------
# Explicit 14-edge graphs
# ----------------------------------------------------------------------

# Negative side of P14: degrees 4^5, 1^8 (13 vertices)
A0_DEG = [4] * 5 + [1] * 8
A0_EDGES = [
    # K5 on 0..4
    (0, 1), (0, 2), (0, 3), (0, 4),
    (1, 2), (1, 3), (1, 4),
    (2, 3), (2, 4),
    (3, 4),
    # four isolated edges on 5..12
    (5, 6), (7, 8), (9, 10), (11, 12),
]

# Another realization of the same degrees 4^5, 1^8
AALT_EDGES = [
    (0, 1), (0, 3), (0, 4), (0, 12),
    (1, 3), (1, 4), (1, 7),
    (2, 3), (2, 8), (2, 9), (2, 11),
    (3, 4), (4, 5), (6, 10),
]

# Positive side of P14: degrees 5^1, 3^7, 2^1 (9 vertices)
B_DEG = [5] + [3] * 7 + [2]
B_EDGES = [
    (0, 3), (0, 4), (0, 5), (0, 6), (0, 7),
    (1, 2), (1, 5), (1, 6),
    (2, 3), (2, 4),
    (3, 4),
    (5, 8), (6, 7), (7, 8),
]


def validate_graph(deg, edges, expected_m=14):
    n = len(deg)
    got = [0] * n
    seen = set()
    for u, v in edges:
        assert 0 <= u < v < n, (u, v, n)
        e = (u, v)
        assert e not in seen, ("duplicate edge", e)
        seen.add(e)
        got[u] += 1
        got[v] += 1
    assert got == deg, (got, deg)
    assert len(edges) == expected_m == sum(deg) // 2


def Q_from_degrees(deg):
    """Q_F(L) = sum_v (L^{deg_v} - 1), ascending integer coefficients."""
    m = max(deg)
    c = [0] * (m + 1)
    c[0] = -len(deg)
    for d in deg:
        c[d] += 1
    return c


def main():
    t0 = time.time()
    print("=== 1. Graphs and deficit polynomial ===")
    validate_graph(A0_DEG, A0_EDGES)
    validate_graph(A0_DEG, AALT_EDGES)
    validate_graph(B_DEG, B_EDGES)
    print("F_A^0, F_A^alt: 13 vertices, degrees 4^5 1^8, 14 edges")
    print("F_B:             9 vertices, degrees 5^1 3^7 2^1, 14 edges")

    L = sp.Symbol('L')
    QA = sp.Poly(list(reversed(Q_from_degrees(A0_DEG))), L)
    QB = sp.Poly(list(reversed(Q_from_degrees(B_DEG))), L)
    P = sp.expand((QB - QA).as_expr())
    expected = sp.expand((L - 1) ** 2 * (L - 2) ** 2 * (L + 1))
    assert sp.expand(P - expected) == 0
    print("Q_B(L) - Q_A(L) =", P)
    print("                =", sp.factor(P))
    print("P(2)=P'(2)=0, P''(2)=6>0; P(L)>=0 for L>1.")

    print("\n=== 2. Interval certificate for a_2, z_2 and K_F(a_2) ===")
    iv.dps = 90
    Z2, A2 = solve_z_interval(2, bits=260)
    resid = (iv.mpf(1) + Z2) * iv.exp(-A2 * Z2) - iv.mpf(2)
    assert 0 in resid
    print("z_2 in [", mp.nstr(mp.mpf(Z2.a), 45), ",", mp.nstr(mp.mpf(Z2.b), 45), "]")
    print("a_2 in [", mp.nstr(mp.mpf(A2.a), 45), ",", mp.nstr(mp.mpf(A2.b), 45), "]")
    print("z_2 width", mp.nstr(mp.mpf(Z2.b - Z2.a), 6), " a_2 width", mp.nstr(mp.mpf(A2.b - A2.a), 6))
    print("L(a_2)-2 contains 0:", 0 in resid)

    # PR #7 calibration at L = 1
    a1 = iv.mpf('0.929314619494520156340668258575967354838')
    z1 = iv.mpf('0.1558861666603553234204809537427454870746')
    KAcal = K_graph_interval([1, 1, 1, 1], [(0, 1), (2, 3)], a1, z1)
    KBcal = K_graph_interval([1, 2, 1], [(0, 1), (1, 2)], a1, z1)
    cal = KBcal - KAcal
    assert cal.a > iv.mpf('0.2683479688635603') and cal.b < iv.mpf('0.2683479688635604')
    print("PR #7 calibration K_B-K_A at L=1 mid:", mp.nstr(mp.mpf(cal.mid), 30))

    KA0 = K_graph_interval(A0_DEG, A0_EDGES, A2, Z2)
    KAalt = K_graph_interval(A0_DEG, AALT_EDGES, A2, Z2)
    KB = K_graph_interval(B_DEG, B_EDGES, A2, Z2)
    d0 = KB - KA0
    dalt = KB - KAalt
    assert d0.b < 0, d0
    assert dalt.a > 0, dalt
    print("K_A^0   =", mp.nstr(mp.mpf(KA0.mid), 35))
    print("K_A^alt =", mp.nstr(mp.mpf(KAalt.mid), 35))
    print("K_B     =", mp.nstr(mp.mpf(KB.mid), 35))
    print("K_B - K_A^0   in [", mp.nstr(mp.mpf(d0.a), 30), ",", mp.nstr(mp.mpf(d0.b), 30),
          "] width", mp.nstr(mp.mpf(d0.b - d0.a), 6))
    print("K_B - K_A^alt in [", mp.nstr(mp.mpf(dalt.a), 30), ",", mp.nstr(mp.mpf(dalt.b), 30),
          "] width", mp.nstr(mp.mpf(dalt.b - dalt.a), 6))
    print("certified signs: splitting realization < 0 ; alternative > 0")

    print("\n=== 3. Exact finite-n interval certificate (n = 160) ===")
    iv.dps = 420
    Lvals = [sp.Rational(6, 5), sp.Rational(2, 1), sp.Rational(5, 2)]
    signs = []
    for Lq in Lvals:
        Lfr = Fraction(Lq.p, Lq.q)
        ZL, AL = z_interval_for_L_exact(Lfr, bits=900)
        rA, _ = exact_ratio_interval(A0_DEG, A0_EDGES, AL, 160)
        rB, _ = exact_ratio_interval(B_DEG, B_EDGES, AL, 160)
        val = (rB - rA) * 160
        if val.a > 0:
            signs.append(1)
        elif val.b < 0:
            signs.append(-1)
        else:
            raise AssertionError(("sign not certified", Lq, val))
        print(f"L={float(Lq):.4g}: 160*(S_B/F_n - S_A/F_n) mid "
              f"{mp.nstr(mp.mpf(val.mid), 22)} width {mp.nstr(mp.mpf(val.b - val.a), 6)} "
              f"sign {signs[-1]:+d}")
    assert signs == [1, -1, 1], signs
    print("Signs +, -, + certify at least two zeros for n = 160.")

    print("\n=== 4. Convergence of n*(S_B/F_n - S_A/F_n) at a_2 ===")
    iv.dps = 380
    Z2b, A2b = solve_z_interval(2, bits=900)
    for n in (40, 80, 160, 320):
        rA, _ = exact_ratio_interval(A0_DEG, A0_EDGES, A2b, n)
        rB, _ = exact_ratio_interval(B_DEG, B_EDGES, A2b, n)
        val = (rB - rA) * n
        print(f"n={n:3d}: mid {mp.nstr(mp.mpf(val.mid), 26)}  width {mp.nstr(mp.mpf(val.b - val.a), 6)}")
    print("Limit K_B - K_A^0 =", mp.nstr(mp.mpf(d0.mid), 30))

    print(f"\nALL CHECKS PASSED in {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()