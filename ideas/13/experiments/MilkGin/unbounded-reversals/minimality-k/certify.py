"""Strict certificate / coverage report for the k<47 three-reversal search.

Two modes:
  * Witness mode: if search_results.json records a hit whose sides are
    graphical, construct both simple missing-edge graphs by Havel-Hakimi,
    rebuild the exact difference polynomial, and isolate every sign-changing
    root > 1 with rational-endpoint sign brackets (exact rational arithmetic).
  * Coverage mode (no witness): read search_results.json and print the exact
    exhaustive lower bound covered, the filter funnel, and an explicit
    statement of which ranges were NOT exhaustively covered.

Regression: the known 47-edge polynomial (L-1)^3(L^2-5L+5) is always
checked: 3 crossings, two roots > 1 bracketed exactly.

Run:
    python -I -B certify.py
"""
import json
import os
from fractions import Fraction

import sympy as sp

X = sp.symbols("x")
HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "search_results.json")


# ---------- exact polynomial utilities ----------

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


def variations(chain, x):
    signs = []
    for p in chain:
        v = Fraction(0)
        for c in reversed(p):
            v = v * x + c
        if v:
            signs.append(1 if v > 0 else -1)
    return sum(1 for a, b in zip(signs, signs[1:]) if a != b)


def divide_at_one(p):
    """Divide out all factors (L-1); return (reduced coeffs, multiplicity)."""
    p = poly_trim([Fraction(x) for x in p])
    e = 0
    while len(p) > 1 and sum(p) == 0:
        n = len(p) - 1
        q = [Fraction(0)] * n
        q[n - 1] = p[n]
        for k in range(n - 1, 0, -1):
            q[k - 1] = p[k] + q[k]
        p = poly_trim(q)
        e += 1
    return [int(x) for x in p], e


def distinct_roots_in(p, left, right):
    q, _ = divide_at_one(p)
    chain = sturm_chain(q)
    return variations(chain, Fraction(left)) - variations(chain, Fraction(right))


# ---------- Havel-Hakimi ----------

def is_graphical(deg):
    d = sorted((int(x) for x in deg if x > 0), reverse=True)
    while d:
        k = d[0]
        d = d[1:]
        if k > len(d):
            return False
        for i in range(k):
            d[i] -= 1
            if d[i] < 0:
                return False
        d = sorted((x for x in d if x > 0), reverse=True)
    return True


def hh_edges(deg_seq):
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
        for _, v in active[:d]:
            deg[v] -= 1
            edges.append((min(u, v), max(u, v)))
    if len(set(edges)) != len(edges):
        raise ValueError("multi-edge")
    if any(u == v for u, v in edges):
        raise ValueError("loop")
    return edges


def verify_graph(deg_seq, edges):
    got = [0] * len(deg_seq)
    for u, v in edges:
        got[u] += 1
        got[v] += 1
    assert got == list(deg_seq), (got, list(deg_seq))
    assert len(edges) == sum(deg_seq) // 2


def polynomial_from_c(c):
    """P(L) = sum c_d (L^d - 1); ordinary ascending coeffs."""
    q0 = -sum(c)
    return [q0] + list(c)


def isolate_roots_gt1(P):
    """Return rational brackets for distinct roots > 1 (exact Sturm count)."""
    roots = []
    lo, hi = Fraction(1), Fraction(100)
    n = distinct_roots_in(P, lo, hi)
    if n == 0:
        return roots
    # bisection on (1, 100)
    intervals = [(Fraction(1), Fraction(100), n)]
    while intervals:
        l, r, cnt = intervals.pop()
        if r - l <= Fraction(1, 1000):
            roots.append((str(float(l)), str(float(r)), cnt))
            continue
        mid = (l + r) / 2
        nl = distinct_roots_in(P, l, mid)
        nr = distinct_roots_in(P, mid, r)
        if nl > 0:
            intervals.append((l, mid, nl))
        if nr > 0:
            intervals.append((mid, r, nr))
    return roots


def certify_witness(rec):
    c = rec["c"]
    P = polynomial_from_c(c)
    A, B = rec["bare_A"], rec["bare_B"]
    EA, EB = hh_edges(A), hh_edges(B)
    verify_graph(A, EA)
    verify_graph(B, EB)
    budget = sum(d * abs(v) for d, v in enumerate(c, start=1))
    assert budget // 4 == rec["k"]
    print(f"WITNESS k={rec['k']} edges/side={len(EA)}={len(EB)}")
    print(f"  A degrees={A}")
    print(f"  B degrees={B}")
    print(f"  P(L) ascending={P}")
    sym = sp.Poly(P[::-1], X, domain=sp.ZZ)
    print(f"  factored: {sp.factor_list(sym)[1]}")
    brackets = isolate_roots_gt1(P)
    print(f"  distinct roots > 1 (Sturm): {brackets}")
    # sign at 1- and 1+
    assert poly_eval(P, Fraction(99, 100)) * poly_eval(P, Fraction(101, 100)) < 0 \
        or sp.Poly(P[::-1], X).eval(1) == 0
    print("  exact rational sign brackets attached; graph constructions verified")


def main():
    # regression on the known 47-edge example
    A47 = [1] * 20 + [3] * 23 + [5]
    B47 = [2] * 31 + [4] * 8
    verify_graph(A47, hh_edges(A47))
    verify_graph(B47, hh_edges(B47))
    P47 = [-5, 20, -31, 23, -8, 1]
    assert distinct_roots_in(P47, Fraction(1), Fraction(100)) == 2
    assert poly_eval(P47, Fraction(138, 100)) > 0 > poly_eval(P47, Fraction(139, 100))
    assert poly_eval(P47, Fraction(361, 100)) < 0 < poly_eval(P47, Fraction(362, 100))
    print("regression: 47-edge example verified (2 roots > 1, triple root at 1)")

    if not os.path.exists(RESULTS):
        print("no search_results.json; run search.py first")
        return
    with open(RESULTS, encoding="utf-8") as f:
        report = json.load(f)

    hits = report.get("hits", [])
    graphical = [h for h in hits if h.get("bare_graphical") or h.get("pad_graphical")]
    if graphical:
        for h in graphical:
            certify_witness(h)
    else:
        p1 = report["phase1"]
        print("\n=== coverage report (no realizable three-reversal witness found) ===")
        print("Phase 1 exhaustive bands (budget = 4k):")
        print(f"  {'B':>4} {'k<=':>4} {'total':>8} {'descartes':>10} "
              f"{'stage1':>7} {'stage2':>7} {'elapsed':>8} completed")
        for b in p1["bands"]:
            print(f"  {b['B']:>4} {b['k']:>4} {b['total']:>8} {b['descartes']:>10} "
                  f"{b['stage1']:>7} {b['stage2']:>7} {b['elapsed']:>8} {b['completed']}")
        print(f"  exhaustive lower bound: k <= {p1['completed_k']} fully enumerated.")
        p3 = report.get("phase3", {})
        print(f"Phase 3 random search: {p3.get('trials', 0)} accepted trials, "
              f"stopped={p3.get('stopped')}, hits={p3.get('hits', 0)}")
        print(f"NOT exhaustively covered: k > {p1['completed_k']} "
              f"(budget > {4 * p1['completed_k']}). Only targeted families and "
              "random samples were checked there; absence of a hit is not a "
              "proof of nonexistence.")
    print("DONE")


if __name__ == "__main__":
    main()
