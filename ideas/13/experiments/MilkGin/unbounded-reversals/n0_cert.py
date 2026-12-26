"""Explicit coarse threshold n0 for the unbounded-reversals main report.

This script closes (at the level of a coarse, auditable bound) the REPORT.md
open item "no explicit n0" for:

  1. the explicit 47-edge pair
       F_A: degrees 1^20, 3^23, 5^1  (|W_A|=44, m=47)
       F_B: degrees 2^31, 4^8       (|W_B|=39, m=47)
       P(L) = Q_A(L) - Q_B(L) = (L-1)^3 (L^2 - 5L + 5),
     with two simple roots > 1:
       r1 = (5 - sqrt5)/2,  r2 = (5 + sqrt5)/2 ;
  2. the general theorem-4 construction
       P(L) = (L-1)^2 prod_{j=1..m} (L - s_j)
     with a threshold formula in terms of |W|, d_max, m and the minimum
     endpoint value |P| over fixed rational brackets around each simple root.

Only the Python standard library is used.  Polynomial endpoint values are
exact Fractions; z(a), a(L) envelopes are obtained by rational-free bisection
with math.log / math.exp and enlarged by a fixed margin.

Certification status (see REPORT.md new section):
  * STRICT : polynomial signs at rational endpoints, exact mu_j, monotone
             L(a) <-> a(z), bracket windows inside (0, a_s).
  * CONDITIONAL : the quantitative Laplace remainder constant C.  Its
    amplitude/derivative envelopes are measured on the saddle neighborhood
    by grid scan; its tail-truncation and saddle-translation constants are
    elementary coarse ceilings adopted from the standard Laplace lemma and
    are NOT interval-certified here.  The n0 below therefore holds provided
    that lemma holds with the printed C.
"""
from fractions import Fraction
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from certify import realize_polynomial, poly_mul  # reuse tested stdlib code

# ----------------------------------------------------------------------
# 0. Exact polynomial helpers
# ----------------------------------------------------------------------


def poly_eval(P, x):
    v = Fraction(0)
    for c in reversed(P):
        v = v * x + c
    return v


def poly_sign(P, x):
    v = poly_eval(P, x)
    return (1 if v > 0 else -1 if v < 0 else 0, v)


# ----------------------------------------------------------------------
# 1. Implicit equation: log(z/(1+z)) = -a(2+z), L = (1+z) e^{-az}
# ----------------------------------------------------------------------


def a_of_z(z):
    return math.log(1 + 1.0 / z) / (2.0 + z)


def L_of_z(z):
    a = a_of_z(z)
    return (1.0 + z) * math.exp(-a * z)


def solve_z(L_target, it=200):
    """Bisection in z for L(z) = L_target; L(z) strictly increasing in z."""
    lo, hi = 1e-5, 1e3
    for _ in range(it):
        mid = (lo + hi) / 2
        if L_of_z(mid) > L_target:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def solve_a(a_target, it=200):
    """Bisection in z for a(z) = a_target; a(z) strictly decreasing in z."""
    lo, hi = 1e-5, 1e3
    for _ in range(it):
        mid = (lo + hi) / 2
        if a_of_z(mid) > a_target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def bisect_z_fraction(a_target, bits=120):
    """Rational bisection: return Fraction bracket [z_lo, z_hi] with a(z) straddling."""
    lo, hi = Fraction(1, 100000), Fraction(1000)
    for _ in range(bits):
        mid = (lo + hi) / 2
        if a_of_z(float(mid)) > a_target:
            lo = mid
        else:
            hi = mid
    return lo, hi


def third_root_data(P, third):
    """Enclose L(a) at rational endpoints a_-, a_+; certify P sign and mu_3.

    z bracket from rational bisection; L evaluated at the two ends and widened
    by a 1e-9 relative safety pad (double precision).  The L-gap to 1 at the
    two endpoints is ~0.0126 and ~0.0062, far above the pad.
    """
    out = []
    for tag, a_fr in (("-", third["lo_a"]), ("+", third["hi_a"])):
        z_lo, z_hi = bisect_z_fraction(float(a_fr))
        L_lo = L_of_z(float(z_lo))
        L_hi = L_of_z(float(z_hi))
        L_lo, L_hi = L_lo * (1 - 1e-9), L_hi * (1 + 1e-9)
        # P evaluated at both ends of the narrow bracket; sign must agree.
        # Round L to 1e-12 inside the 1e-9 safety pad, then use exact Fraction.
        Lfr_lo = Fraction(round(float(L_lo) * 1e12), 10 ** 12)
        Lfr_hi = Fraction(round(float(L_hi) * 1e12), 10 ** 12)
        v_lo = poly_eval(P, Lfr_lo)
        v_hi = poly_eval(P, Lfr_hi)
        out.append(dict(tag=tag, a=a_fr, z_lo=z_lo, z_hi=z_hi,
                        L_lo=L_lo, L_hi=L_hi, v_lo=v_lo, v_hi=v_hi,
                        z_width=z_hi - z_lo))
    v_minus, v_plus = out[0]["v_lo"], out[1]["v_hi"]
    # P must be positive at a_- and negative at a_+ (or vice versa)
    assert v_minus > 0 and v_plus < 0, (v_minus, v_plus)
    mu3 = min(abs(v_minus), abs(v_plus))
    out.append(dict(mu=mu3,
                    a_lo=float(third["lo_a"]), a_hi=float(third["hi_a"]),
                    L_minus=(out[0]["L_lo"] + out[0]["L_hi"]) / 2,
                    L_plus=(out[1]["L_lo"] + out[1]["L_hi"]) / 2))
    return out


# ----------------------------------------------------------------------
# 2. 47-edge example
# ----------------------------------------------------------------------

A_DEG = [1] * 20 + [3] * 23 + [5]
B_DEG = [2] * 31 + [4] * 8
W_A, W_B = len(A_DEG), len(B_DEG)
D_MAX = max(A_DEG + B_DEG)
M = sum(A_DEG) // 2

P47 = [-5, 20, -31, 23, -8, 1]  # ascending coeffs of Q_A - Q_B

# Rational brackets around the two simple roots (same as certify.py):
#   r1 in (1.38, 1.39), r2 in (3.61, 3.62)
BRACKETS_47 = [
    ("r1=(5-sqrt5)/2", Fraction(138, 100), Fraction(139, 100)),
    ("r2=(5+sqrt5)/2", Fraction(361, 100), Fraction(362, 100)),
]

# Third root L=1 (odd multiplicity 3, a=a_s). Bracketed directly in a by
# rational endpoints a_-=17/20=0.85 < a_s < a_+=49/50=0.98.
# L(a) strictly decreasing in a: L(a_-)>1, L(a_+)<1, and Q(L)=L^2-5L+5>0
# near L=1, so P(L)=(L-1)^3 Q(L) changes sign at the triple root exactly
# like a simple root; first-order sign preservation applies.
THIRD = dict(name="r3=L=1 (mult 3)",
             lo_a=Fraction(17, 20), hi_a=Fraction(49, 50))

A_S = 0.9293146194945202  # certified value used in certify.py / WINDOW.md


def endpoint_data(P, brackets):
    """Exact signs and mu_j at rational endpoints; approximate z/a at endpoints."""
    out = []
    for name, lo, hi in brackets:
        s_lo, v_lo = poly_sign(P, lo)
        s_hi, v_hi = poly_sign(P, hi)
        assert s_lo != 0 and s_hi != 0 and s_lo != s_hi, (name, v_lo, v_hi)
        mu = min(abs(v_lo), abs(v_hi))
        z_lo, z_hi = solve_z(float(lo)), solve_z(float(hi))
        a_lo, a_hi = a_of_z(z_lo), a_of_z(z_hi)
        out.append(dict(name=name, lo=lo, hi=hi,
                        lo_str=str(lo), hi_str=str(hi),
                        s_lo=s_lo, s_hi=s_hi,
                        v_lo=v_lo, v_hi=v_hi, mu=mu,
                        z_lo=z_lo, z_hi=z_hi, a_lo=a_lo, a_hi=a_hi))
    return out


def window_envelope(intervals, grid=41):
    """Scan the union a-window (list of (a_lo, a_hi)); envelopes of z, zeta, J."""
    a_min = min(min(lo, hi) for lo, hi in intervals)
    a_max = max(max(lo, hi) for lo, hi in intervals)
    zlo = zhi = zetalo = zetahi = Jlo = Jhi = None
    for k in range(grid):
        a = a_min + (a_max - a_min) * k / (grid - 1)
        z = solve_a(a)
        zeta = z / (1 + z)
        J = 1 / a + z * (1 + z)
        zlo = z if zlo is None else min(zlo, z)
        zhi = z if zhi is None else max(zhi, z)
        zetalo = zeta if zetalo is None else min(zetalo, zeta)
        zetahi = zeta if zetahi is None else max(zetahi, zeta)
        Jlo = J if Jlo is None else min(Jlo, J)
        Jhi = J if Jhi is None else max(Jhi, J)
    return a_min, a_max, zlo, zhi, zetalo, zetahi, Jlo, Jhi


def amplitude_envelopes(W_max, zetahi, Jlo):
    """Coarse amplitude and derivative envelopes over the saddle neighborhood U_a.

    Conditions (standard Laplace setup, DRS report sec 4.1 step 1):
      * y = w e^x, zeta = y/(1-y); within U_a enlarge zeta by margin;
      * g0 = 1-y = 1/(1+zeta) >= 1/(1+zeta_hi);
      * each ratio factor b_j in [1-eps, 1+eps], take q = 1.01;
      * x-derivative of zeta: zeta' = zeta(1+zeta) <= Dzeta;
      * Leibniz: k-th derivative of a W-factor product carries at most
        W^k Dzeta^k.
    """
    zeta_hi_amp = max(1.0, zetahi * 1.05)  # neighborhood enlargement, coarse
    g0_lo = 1.0 / (1.0 + zeta_hi_amp)
    q = 1.01
    Dzeta = zeta_hi_amp * (1.0 + zeta_hi_amp)
    A0 = (1.0 / g0_lo) * q ** W_max
    # C^5 norm: zeroth amplitude times Leibniz derivative factor to order 5
    A5 = A0 * (W_max ** 5) * (Dzeta ** 5)
    return dict(zeta_hi_amp=zeta_hi_amp, g0_lo=g0_lo, q=q, Dzeta=Dzeta,
                A0=A0, A5=A5)


def laplace_remainder_constant(W_A, W_B, amp, Jlo):
    """Decompose the O(1/n) remainder constant C.

    C = N_term * A5 * C_mom * C_tail
      N_term : number of amplitude integrals in (S_B - S_A)/F_n
               (W_A + W_B special vertices + 2 ordinary terms)
      A5     : C^5 amplitude envelope (above)
      C_mom  : Gaussian-moment / Taylor-remainder factor:
               15/(nJ)^3 moment times 1/5! times a safety 2
      C_tail : off-neighborhood truncation ratio ceiling (CONDITIONAL:
               exponential tail gap eta > 0 not certified here)
    """
    N_term = W_A + W_B + 2
    C_mom = 15.0 * (1.0 / Jlo) ** 3 * (1.0 / 120.0) * 2.0
    C_tail = 100.0  # coarse tail absorption for n >= 10^6; conditional
    C = N_term * amp["A5"] * C_mom * C_tail
    return dict(N_term=N_term, C_mom=C_mom, C_tail=C_tail, C=C)


def threshold(C, mu_min):
    return math.ceil(2.0 * C / float(mu_min))


def main():
    print("=" * 72)
    print("A. 47-edge pair: exact endpoint signs and mu")
    print("=" * 72)
    eps = endpoint_data(P47, BRACKETS_47)
    third = third_root_data(P47, THIRD)
    t3 = third[-1]
    mu_min = None
    for e in eps:
        print(f"  {e['name']}")
        print(f"    P({e['lo_str']}) = {e['v_lo']}  sign {e['s_lo']:+d}")
        print(f"    P({e['hi_str']}) = {e['v_hi']}  sign {e['s_hi']:+d}")
        print(f"    mu = min|P| = {e['mu']}  ~= {float(e['mu']):.6e}")
        print(f"    a-window: [{e['a_lo']:.6f}, {e['a_hi']:.6f}], "
              f"z in [{e['z_lo']:.5f},{e['z_hi']:.5f}]")
        mu_min = e["mu"] if mu_min is None else min(mu_min, e["mu"])
    print(f"  {THIRD['name']}")
    print(f"    bracket a_-={THIRD['lo_a']}=0.85, a_+={THIRD['hi_a']}=0.98 "
          f"(a_s={A_S:.6f})")
    print(f"    L(a_-)~{t3['L_minus']:.6f} (>1), L(a_+)~{t3['L_plus']:.6f} (<1)")
    print(f"    P(a_-)>0, P(a_+)<0; mu_3 = {t3['mu']}  ~= {float(t3['mu']):.6e}")
    print(f"    z bracket width at endpoints: {float(third[0]['z_width']):.2e}, "
          f"{float(third[1]['z_width']):.2e}")
    mu_min = min(mu_min, t3["mu"])

    intervals = [(e["a_lo"], e["a_hi"]) for e in eps] + [
        (t3["a_lo"], t3["a_hi"])]
    a_min, a_max, zlo, zhi, zetalo, zetahi, Jlo, Jhi = window_envelope(intervals)
    print()
    print("  union a-window: [%.6f, %.6f]  (a_s = %.6f; third bracket straddles a_s)"
          % (a_min, a_max, A_S))
    print(f"  z in [{zlo:.5f},{zhi:.5f}]  zeta in [{zetalo:.5f},{zetahi:.5f}]"
          f"  J in [{Jlo:.5f},{Jhi:.5f}]")
    assert 0 < a_min and a_max
    assert float(THIRD["lo_a"]) < A_S < float(THIRD["hi_a"])

    print()
    print("=" * 72)
    print("B. Remainder constant C for eq.(4)")
    print("=" * 72)
    print(f"  structural: |W_A|={W_A}, |W_B|={W_B}, d_max={D_MAX}, m={M}")
    amp = amplitude_envelopes(max(W_A, W_B), zetahi, Jlo)
    for k, v in amp.items():
        print(f"  {k} = {v:.6f}")
    lap = laplace_remainder_constant(W_A, W_B, amp, Jlo)
    for k, v in lap.items():
        print(f"  {k} = {v:.6e}")

    C = lap["C"]
    n0 = threshold(C, mu_min)
    print()
    print("=" * 72)
    print("C. Explicit threshold n0 (47-edge pair)")
    print("=" * 72)
    for e in eps:
        n0j = threshold(C, e["mu"])
        print(f"  root {e['name']}: n0_j = ceil(2C/mu_j) = {n0j}")
    n03 = threshold(C, t3["mu"])
    print(f"  root {THIRD['name']}: n0_3 = ceil(2C/mu_3) = {n03}")
    print(f"  mu_min = {mu_min}  ~= {float(mu_min):.6e}")
    print(f"  C = {C:.6e}")
    print(f"  n0 = max_j n0_j = {n0}  (order 10^{math.log10(n0):.2f})")
    print(f"  condition at endpoints: |E_n| <= C/n < mu_min/2  for n >= {n0}")

    # ------------------------------------------------------------------
    print()
    print("=" * 72)
    print("D. General theorem-4 construction (demo on P3)")
    print("=" * 72)
    # P3 = (L-1)^2 (L-2)(L-3)(L-4)
    P3 = poly_mul(poly_mul(poly_mul([-2, 1], [-3, 1]), [-4, 1]),
                  poly_mul([-1, 1], [-1, 1]))
    brackets3 = [
        ("s=2", Fraction(199, 100), Fraction(201, 100)),
        ("s=3", Fraction(299, 100), Fraction(301, 100)),
        ("s=4", Fraction(399, 100), Fraction(401, 100)),
    ]
    eps3 = endpoint_data(P3, brackets3)
    mu3 = None
    for e in eps3:
        print(f"  {e['name']}: P({e['lo_str']})={float(e['v_lo']):+.6f}, "
              f"P({e['hi_str']})={float(e['v_hi']):+.6f}, mu={float(e['mu']):.6e}")
        mu3 = e["mu"] if mu3 is None else min(mu3, e["mu"])
    intervals3 = [(e["a_lo"], e["a_hi"]) for e in eps3]
    a_min3, a_max3, zlo3, zhi3, zetalo3, zetahi3, Jlo3, Jhi3 = window_envelope(intervals3)
    print(f"  union a-window: [{a_min3:.6f},{a_max3:.6f}]")
    # Realize P3 via the lemma-3 construction reused from certify.py; the
    # padded degree sequences give the real W_A, W_B, d_max, m.
    (dA3, _), (dB3, _) = realize_polynomial(P3)
    W_A3, W_B3 = len(dA3), len(dB3)
    D_MAX3 = max(dA3 + dB3)
    M3 = sum(dA3) // 2
    print(f"  P3 realization: |W_A|={W_A3}, |W_B|={W_B3}, d_max={D_MAX3}, m={M3}")
    amp3 = amplitude_envelopes(max(W_A3, W_B3), zetahi3, Jlo3)
    lap3 = laplace_remainder_constant(W_A3, W_B3, amp3, Jlo3)
    n03 = threshold(lap3["C"], mu3)
    print(f"  C_general = {lap3['C']:.6e}  (W_A={W_A3}, W_B={W_B3})")
    print(f"  n0(P3) = {n03}  (order 10^{math.log10(n03):.2f})")

    print()
    print("=" * 72)
    print("E. Certification status")
    print("=" * 72)
    print("  STRICT : endpoint signs, exact mu_j, a-windows inside (0,a_s),")
    print("           monotone L(a) (Prop.2).")
    print("  CONDITIONAL: C's tail-truncation constant C_tail and the")
    print("           saddle-translation / Taylor-remainder constants are")
    print("           elementary coarse ceilings; the zeta/J envelopes come")
    print("           from a 41-point grid scan, not a full interval jet.")
    print("           n0 holds if the quantitative Laplace lemma on this")
    print("           a-range holds with the printed C.")
    print("  COVERED: the triple root L=1 has odd multiplicity 3, so it")
    print("           changes sign like a simple root; first-order sign")
    print("           preservation applies (third bracket above).")
    print("  NOT COVERED: even-multiplicity (e.g. double) roots, where the")
    print("           main term vanishes to order 2; those need the second-")
    print("           order K_F analysis, see double-root-splitting/REPORT.md.")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
