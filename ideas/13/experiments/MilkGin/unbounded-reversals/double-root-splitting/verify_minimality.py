#!/usr/bin/env python3
"""Exact verification of the exhaustive 14-edge minimality certificate.

Steps:
 1. compile and run minimality_search.cpp (budget <= 52, i.e. m <= 13 edges
    on each side) and check the enumerated-vector count;
 2. deduplicate surviving primitive polynomials;
 3. use SymPy over Q to test every survivor for a multiple real root > 1;
 4. confirm the unique hit is P13(L) = (L-1)^2 (L^2+1) (L^3-L-1)^2 and that
    neither of its two degree sequences is graphical;
 5. confirm the 14-edge degree sequences of the F_A^0 / F_B example are
    graphical, so the lower bound 14 is attained.

Run:  python3 verify_minimality.py
"""
import math
import os
import re
import subprocess
import sys
import tempfile
import time

import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "minimality_search.cpp")
EXPECTED_TOTAL = 1428634
EXPECTED_DEGREE = 10
P13_ASC = [1, 0, -1, -2, 1, 0, 2, 0, 0, -2, 1]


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


def normalize(coeffs):
    """Primitive integer vector with positive leading coefficient."""
    g = 0
    for a in coeffs:
        g = math.gcd(g, abs(a))
    v = [a // g for a in coeffs]
    if v[-1] < 0:
        v = [-a for a in v]
    return tuple(v)


def main():
    t0 = time.time()
    with tempfile.TemporaryDirectory() as td:
        exe = os.path.join(td, "minimality_search")
        subprocess.run(["g++", "-O2", "-std=c++17", SRC, "-o", exe], check=True)
        proc = subprocess.run([exe], capture_output=True, text=True, check=True)
    m = re.search(r"DONE total=(\d+) surv2=(\d+) finalists=(\d+)", proc.stderr)
    assert m, proc.stderr[-500:]
    total, surv2, finalists = map(int, m.groups())
    print(f"enumeration: {total} vectors, mod-2 survivors {surv2}, "
          f"multi-prime survivors {finalists}")
    assert total == EXPECTED_TOTAL, (total, EXPECTED_TOTAL)

    prim = {}
    for line in proc.stdout.splitlines():
        if not line.startswith("SURV "):
            continue
        body = line.split("c1..=")[1].rstrip(",")
        c1 = [int(x) for x in body.split(",")]
        D = len(c1)
        c1 = c1 + [0] * (D - len(c1))
        # reconstruct c0 from P(1)=0; P'(1)=0 is imposed by the weighted sum = 0
        c0 = -sum(c1)
        coeffs = [c0] + c1
        while coeffs and coeffs[-1] == 0:
            coeffs.pop()
        prim.setdefault(normalize(coeffs), None)
    print(f"distinct primitive survivors: {len(prim)}")

    x = sp.symbols("x")
    lin = sp.Poly(x - 1, x, domain=sp.ZZ)
    hits = []
    for coeffs in sorted(prim):
        P = sp.Poly.from_list(list(coeffs[::-1]), gens=x, domain=sp.ZZ)
        assert P.eval(1) == 0 and P.diff().eval(1) == 0
        R = sp.div(P, lin * lin)[0]
        while R.eval(1) == 0:
            R = sp.div(R, lin)[0]
        g = sp.gcd(R, R.diff())
        if g.degree() > 0 and g.count_roots(1, sp.oo) > 0:
            hits.append(coeffs)
    print(f"exact candidates with a multiple real root > 1: {len(hits)}")
    for h in hits:
        print("  hit:", list(h))

    assert len(hits) == 1
    hit = sp.Poly.from_list(list(hits[0][::-1]), gens=x, domain=sp.ZZ)
    target = sp.Poly.from_list(P13_ASC[::-1], gens=x, domain=sp.ZZ)
    assert hit == target
    print("unique hit = P13 =", sp.factor(hit.as_expr()))
    assert sp.expand(hit.as_expr() - (x - 1) ** 2 * (x ** 2 + 1) * (x ** 3 - x - 1) ** 2) == 0

    # For d >= 1, c_d is a multiplicity: |c_d| vertices of F_B (resp. F_A)
    # have degree d.  The constant term is only the difference |W_A|-|W_B|.
    deg_pos = sorted([i for i, a in enumerate(P13_ASC) if i >= 1 and a > 0 for _ in range(a)], reverse=True)
    deg_neg = sorted([i for i, a in enumerate(P13_ASC) if i >= 1 and a < 0 for _ in range(-a)], reverse=True)
    print("P13 positive-degree side:", deg_pos, "n =", len(deg_pos),
          "max =", max(deg_pos), "graphical:", is_graphical(deg_pos))
    print("P13 negative-degree side:", deg_neg, "n =", len(deg_neg),
          "max =", max(deg_neg), "graphical:", is_graphical(deg_neg))
    assert not is_graphical(deg_pos) and not is_graphical(deg_neg)
    assert max(deg_pos) > len(deg_pos) - 1 and max(deg_neg) > len(deg_neg) - 1
    assert P13_ASC[0] == len(deg_neg) - len(deg_pos)

    A_deg = [4] * 5 + [1] * 8
    B_deg = [5] + [3] * 7 + [2]
    assert sum(A_deg) // 2 == 14 and sum(B_deg) // 2 == 14
    assert is_graphical(A_deg) and is_graphical(B_deg)
    print("14-edge witness sides graphical:", A_deg, "|", B_deg)
    print("Conclusion: no realizable double-root pair has m <= 13; "
          "m = 14 is globally minimal.")
    print(f"elapsed {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()