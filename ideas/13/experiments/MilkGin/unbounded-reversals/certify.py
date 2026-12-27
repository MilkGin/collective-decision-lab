"""Certificates for unbounded reliability reversals under adjacent-edge shocks.

Explicit 47-edge missing patterns:
    A (positive part of P): degree sequence 1^20, 3^23, 5^1
    B (negative part of P): degree sequence 2^31, 4^8

Their deficit polynomial difference is
    Q_A(L) - Q_B(L) = P(L) = (L - 1)^3 (L^2 - 5L + 5),
whose sign changes at L = 1 (multiplicity 3) and at the two simple roots
(5 - sqrt(5))/2, (5 + sqrt(5))/2, all in (1, infinity).

Also demonstrates the general realization lemma on
    P_3(L) = (L - 1)^2 (L - 2)(L - 3)(L - 4),
whose three simple roots 2,3,4 are > 1, and runs a parity regression
on P_odd(L) = (L - 1)^2 (L + 1), whose positive-side degree sum is odd.
"""
from fractions import Fraction
from math import gcd

# ---------- exact polynomial utilities: coefficients ascending ----------

def poly_mul(a, b):
    c = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            c[i + j] += x * y
    return c


def poly_eval(p, x):
    v = Fraction(0)
    for c in reversed(p):
        v = v * x + c
    return v


def poly_trim(p):
    p = list(p)
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p


def poly_deriv(p):
    return poly_trim([Fraction(i * p[i]) for i in range(1, len(p))])


def poly_rem(a, b):
    a = [Fraction(x) for x in poly_trim(a)]
    b = [Fraction(x) for x in poly_trim(b)]
    if len(a) < len(b):
        return poly_trim(a)
    for i in range(len(a) - len(b), -1, -1):
        c = a[i + len(b) - 1] / b[-1]
        if c:
            for j in range(len(b)):
                a[i + j] -= c * b[j]
    return poly_trim(a)


def sturm_chain(p):
    p = poly_trim([Fraction(x) for x in p])
    chain = [p, poly_deriv(p)]
    while len(chain[-1]) > 1:
        r = poly_rem(chain[-2], chain[-1])
        if all(x == 0 for x in r):
            break
        chain.append(poly_trim([-x for x in r]))
    return chain


def sign_variations_at(chain, x):
    signs = []
    for p in chain:
        v = Fraction(0)
        for c in reversed(p):
            v = v * x + c
        if v:
            signs.append(1 if v > 0 else -1)
    return sum(1 for a, b in zip(signs, signs[1:]) if a != b)


def distinct_roots_in_open(p, left, right):
    chain = sturm_chain(p)
    return sign_variations_at(chain, Fraction(left)) - sign_variations_at(chain, Fraction(right))


# ---------- exact Q-degree-defect polynomial ----------

def Q_from_degrees(deg_seq):
    """Q_F(L) = sum_{v in W} (L^{r_v} - 1), as ascending integer coeffs."""
    m = max(deg_seq) if deg_seq else 0
    c = [0] * (m + 1)
    c[0] = -len(deg_seq)
    for d in deg_seq:
        c[d] += 1
    return c


# ---------- deterministic Havel-Hakimi ----------

def havel_hakimi(deg_seq):
    """Return edge list of a simple graph with the given degree sequence."""
    n = len(deg_seq)
    deg = list(deg_seq)
    edges = []
    while True:
        active = [(d, i) for i, d in enumerate(deg) if d > 0]
        if not active:
            break
        active.sort(key=lambda t: (-t[0], t[1]))
        d, u = active[0]
        active = active[1:]
        if d > len(active):
            raise ValueError("non-graphical residual sequence")
        deg[u] = 0
        for idx in range(d):
            dv, v = active[idx]
            deg[v] -= 1
            edges.append((min(u, v), max(u, v)))
    assert len(set(edges)) == len(edges), "multi-edge"
    assert all(u != v for u, v in edges), "loop"
    return edges


def verify_graph(deg_seq, edges):
    got = [0] * len(deg_seq)
    for u, v in edges:
        got[u] += 1
        got[v] += 1
    assert got == list(deg_seq), (got[:20], list(deg_seq)[:20])
    assert len(edges) == sum(deg_seq) // 2


# ---------- general realization lemma demonstration ----------

def realize_polynomial(P):
    """Realize an integer P with P(1)=P'(1)=0 as Q_A-Q_B.

    Splits positive/negative degree coefficients, pads both sides by T
    degree-1 vertices with T congruent to S=sum d*a_d=sum d*b_d mod 2,
    then realizes each side as disjoint stars + K2.
    Returns the two padded degree sequences and stars/K2 realizations.
    """
    assert sum(P) == 0, "P(1) must be 0"
    assert sum(d * P[d] for d in range(len(P))) == 0, "P'(1) must be 0"
    counts_pos = [max(0, c) for c in P[1:]]
    counts_neg = [max(0, -c) for c in P[1:]]
    side_deg_pos = sum((d + 1) * counts_pos[d] for d in range(len(counts_pos)))
    side_deg_neg = sum((d + 1) * counts_neg[d] for d in range(len(counts_neg)))
    assert side_deg_pos == side_deg_neg
    # counts indexed by degree-1
    leaves_needed_pos = sum((d + 1) * counts_pos[d] for d in range(1, len(counts_pos)))
    leaves_needed_neg = sum((d + 1) * counts_neg[d] for d in range(1, len(counts_neg)))
    T = max(0, leaves_needed_pos - counts_pos[0], leaves_needed_neg - counts_neg[0])
    if T % 2 != side_deg_pos % 2:
        T += 1

    def build(counts, label):
        # counts[0] = number of degree-1 vertices, counts[d] = degree d+1
        leaf_total = counts[0] + T
        centers = []
        for d in range(1, len(counts)):
            centers += [d + 1] * counts[d]
        need = sum(centers)
        assert leaf_total >= need
        assert (leaf_total - need) % 2 == 0, (leaf_total, need)
        deg = [1] * leaf_total + centers
        edges = []
        center_start = leaf_total
        leaf_ptr = 0
        for ci, c in enumerate(centers):
            center_idx = center_start + ci
            for _ in range(c):
                edges.append((center_idx, leaf_ptr))
                leaf_ptr += 1
        # pair remaining degree-1 leaves as disjoint K2
        remaining = list(range(leaf_ptr, leaf_total))
        assert len(remaining) % 2 == 0
        for i in range(0, len(remaining), 2):
            edges.append((remaining[i], remaining[i + 1]))
        deg_seq = [0] * len(deg)
        for u, v in edges:
            deg_seq[u] += 1
            deg_seq[v] += 1
        assert deg_seq == deg, (label, len(deg_seq), len(deg))
        assert len(set(edges)) == len(edges)
        return deg_seq, edges

    return build(counts_pos, "A"), build(counts_neg, "B")


if __name__ == "__main__":
    # ---------- explicit 47-edge example ----------
    A_deg = [1] * 20 + [3] * 23 + [5]
    B_deg = [2] * 31 + [4] * 8
    assert len(A_deg) == 44 and sum(A_deg) == 94
    assert len(B_deg) == 39 and sum(B_deg) == 94
    EA = havel_hakimi(A_deg)
    EB = havel_hakimi(B_deg)
    verify_graph(A_deg, EA)
    verify_graph(B_deg, EB)
    assert len(EA) == len(EB) == 47
    print("47-edge example: two simple missing-edge graphs constructed")
    print("  |W_A|=44, |E_A|=47; |W_B|=39, |E_B|=47")

    QA = Q_from_degrees(A_deg)
    QB = Q_from_degrees(B_deg)
    m = max(len(QA), len(QB))
    P = poly_trim([
        (QA[i] if i < len(QA) else 0) - (QB[i] if i < len(QB) else 0)
        for i in range(m)
    ])
    expected = poly_mul(
        poly_mul([-1, 1], [-1, 1]),
        poly_mul([-1, 1], [5, -5, 1]),
    )
    assert P == expected == [-5, 20, -31, 23, -8, 1], P
    print("  Q_A(L)-Q_B(L) =", P)
    print("                = (L-1)^3 (L^2-5L+5)")

    # Sign-changing roots > 1: 1 (multiplicity 3), (5±sqrt5)/2.
    # Isolate the two simple roots with rational brackets and exact signs.
    Q = [5, -5, 1]
    assert poly_eval(P, Fraction(138, 100)) > 0 > poly_eval(P, Fraction(139, 100))
    assert poly_eval(P, Fraction(361, 100)) < 0 < poly_eval(P, Fraction(362, 100))
    assert poly_eval(P, Fraction(99, 100)) < 0 < poly_eval(P, Fraction(101, 100))
    assert distinct_roots_in_open(Q, 1, 100) == 2
    assert poly_eval(Q, Fraction(3, 2)) < 0  # between the two roots
    print("  root brackets: (1.38,1.39), (3.61,3.62); triple root at 1")

    # Approximate a-window locations via float bisection (illustrative only).
    import math

    def a_of_z(z):
        return math.log(1 + 1 / z) / (2 + z)

    def z_of_a(a):
        lo, hi = 1e-12, 1e12
        for _ in range(200):
            mid = (lo + hi) / 2
            if a_of_z(mid) > a:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    zs = 0.15588616666035532
    a_s = a_of_z(zs)
    for label, target in (("r1", 0.5 * (5 - math.sqrt(5))), ("r2", 0.5 * (5 + math.sqrt(5)))):
        lo, hi = 1e-9, 1e9
        for _ in range(200):
            mid = (lo + hi) / 2
            z = mid
            L = (1 + z) * math.exp(-a_of_z(z) * z)
            if L > target:
                hi = mid
            else:
                lo = mid
        z = (lo + hi) / 2
        a = a_of_z(z)
        print(f"  L={target:.6f} -> a={a:.6f} (p ~ exp(-{a:.4f}/n))")
        assert 0 < a < a_s
    print(f"  a_s={a_s:.6f}; three distinct a locations in (0,a_s)")

    # ---------- general realization lemma check on P_3 ----------
    P3 = poly_mul(poly_mul(poly_mul([-2, 1], [-3, 1]), [-4, 1]),
                  poly_mul([-1, 1], [-1, 1]))
    assert poly_trim(P3) == [-24, 74, -85, 45, -11, 1]
    (dA, eA), (dB, eB) = realize_polynomial(P3)
    verify_graph(dA, eA)
    verify_graph(dB, eB)
    assert len(eA) == len(eB), (len(eA), len(eB))
    QA3 = Q_from_degrees([d for d in dA if d] if False else dA)  # all degrees positive here
    QB3 = Q_from_degrees(dB)
    m = max(len(QA3), len(QB3))
    diff3 = poly_trim([
        (QA3[i] if i < len(QA3) else 0) - (QB3[i] if i < len(QB3) else 0)
        for i in range(m)
    ])
    assert diff3 == poly_trim(P3), (diff3, P3)
    print("general lemma check on P3=(L-1)^2(L-2)(L-3)(L-4):")
    print(f"  padded missing graphs have {len(eA)} edges each and Q_A-Q_B=P3")

    # ---------- parity regression: P_odd has odd degree sum on A side ----------
    P_odd = poly_mul(poly_mul([-1, 1], [-1, 1]), [1, 1])
    assert poly_trim(P_odd) == [1, -1, -1, 1]
    (dAo, eAo), (dBo, eBo) = realize_polynomial(P_odd)
    verify_graph(dAo, eAo)
    verify_graph(dBo, eBo)
    assert len(eAo) == len(eBo), (len(eAo), len(eBo))
    QAo = Q_from_degrees(dAo)
    QBo = Q_from_degrees(dBo)
    mo = max(len(QAo), len(QBo))
    diffo = poly_trim([
        (QAo[i] if i < len(QAo) else 0) - (QBo[i] if i < len(QBo) else 0)
        for i in range(mo)
    ])
    assert diffo == poly_trim(P_odd), (diffo, P_odd)
    print("parity regression on P_odd=(L-1)^2(L+1):")
    print(f"  padded missing graphs have {len(eAo)} edges each and Q_A-Q_B=P_odd")
    print("ALL CHECKS PASSED")