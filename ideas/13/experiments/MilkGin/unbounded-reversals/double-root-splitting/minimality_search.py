#!/usr/bin/env python3
"""Python port of minimality_search.cpp (no compiler required on this machine).

Reproduces the exhaustive enumeration and squarefree filters of the C++
original, then runs the exact SymPy verification used in verify_minimality.py.

Budget: sum_{d>=1} d |c_d| <= B (default B=52, i.e. m <= 13 edges per side).
Constraints on the integer vector c_1..c_D:
  * c_D != 0, D <= B
  * sum d |c_d| <= B
  * sum d c_d = 0  (so P'(1)=0); c_1 is then forced
  * c_0 = -sum_{d>=1} c_d  (so P(1)=0)

Filters (same semantics as the C++ original, conservative / necessary only):
  1. divide P exactly by (L-1)^2, strip any further (L-1) factors -> R;
  2. mod-2 polynomial gcd(R, R') over GF(2): constant gcd -> reject;
  3. for primes p in {3,5,...,47}, if lc(R) not 0 mod p, compute
     gcd(R mod p, R' mod p) degree; constant gcd -> reject.

Outputs:
  * finalists.txt: one SURV line per record surviving the prime filter
  * stdout: counts (total, mod-2 survivors, multi-prime survivors,
    distinct primitive survivors) and the exact-verification result.

Usage:
  python -B minimality_search.py            # full B=52 run
  python -B minimality_search.py --B 12    # small cross-check (expect 82 vectors)
  python -B minimality_search.py --no-exact # skip SymPy exact verification
"""
import argparse
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))

PRIMES = [3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]


# ----------------------------------------------------------------------
# Polynomial helpers (low-to-high coefficient lists)
# ----------------------------------------------------------------------

def trim(v):
    while v and v[-1] == 0:
        v.pop()


def div_by_L1_squared(P):
    """Divide P (low-to-high, length D+1) exactly by (L-1)^2 = L^2-2L+1.

    Returns (R, DR). Raises if the remainder at L=1 is not zero.
    Mirrors minimality_search.cpp checkvec().
    """
    rem = P[:]
    D = len(P) - 1
    R = [0] * (D - 1)
    for k in range(D, 1, -1):
        coef = rem[k]
        R[k - 2] = coef
        rem[k] -= coef
        rem[k - 1] += 2 * coef
        rem[k - 2] -= coef
    if rem[1] != 0 or rem[0] != 0:
        raise ValueError(f"division by (L-1)^2 failed: rem={rem[1]}, {rem[0]}")
    DR = D - 2
    return R, DR


def strip_L1(R, DR):
    """Remove all further factors (L-1) from R. Returns (R, DR)."""
    while DR >= 1:
        ssum = sum(R[:DR + 1])
        if ssum != 0:
            break
        Q = [0] * DR
        Q[DR - 1] = R[DR]
        for k in range(DR - 1, 0, -1):
            Q[k - 1] = R[k] + Q[k]
        if R[0] + Q[0] != 0:
            raise ValueError("factor (L-1) division failed")
        R = Q
        DR -= 1
    return R, DR


# ----------------------------------------------------------------------
# GF(2) polynomial gcd (integer bitmask, low-to-high bits)
# ----------------------------------------------------------------------

def _deg2(x):
    return x.bit_length() - 1


def _mod2(a, b):
    db = _deg2(b)
    while a and _deg2(a) >= db:
        a ^= b << (_deg2(a) - db)
    return a


def gcd2(a, b):
    while b:
        a, b = b, _mod2(a, b)
    return a


# ----------------------------------------------------------------------
# F_p polynomial gcd degree (coefficient lists low-to-high)
# ----------------------------------------------------------------------

def gcd_mod_degree(A, B, p):
    A = [x % p for x in A]
    B = [x % p for x in B]
    trim(A)
    trim(B)
    while B:
        db = len(B) - 1
        lead = B[-1]
        inv = pow(lead, p - 2, p)
        while A and len(A) - 1 >= db:
            sh = len(A) - 1 - db
            fac = A[-1] * inv % p
            if fac:
                for i in range(db + 1):
                    idx = i + sh
                    A[idx] = (A[idx] - fac * B[i]) % p
            trim(A)
        A, B = B, A
    return len(A) - 1


# ----------------------------------------------------------------------
# Enumeration
# ----------------------------------------------------------------------

class Search:
    def __init__(self, budget):
        self.B = budget
        self.c = [0] * (budget + 2)
        self.total = 0
        self.surv2 = 0
        self.finalists = 0
        self.lines = []

    def checkvec(self, D):
        self.total += 1
        if self.c[D] == 0:
            return

        P = [0] * (D + 1)
        s = 0
        for i in range(1, D + 1):
            s += self.c[i]
            P[i] = self.c[i]
        P[0] = -s

        R, DR = div_by_L1_squared(P)
        if DR < 1:
            return
        R, DR = strip_L1(R, DR)
        if DR < 1:
            return

        # mod-2 filter (only when leading coefficient is odd)
        if (R[DR] & 1) != 0:
            Q = 0
            dQ = 0
            for i in range(DR + 1):
                ci = R[i] & 1
                if ci:
                    Q |= 1 << i
                    if i >= 1 and (i & 1):
                        dQ |= 1 << (i - 1)
            g = gcd2(Q, dQ)
            if _deg2(g) == 0:
                return
        self.surv2 += 1

        # prime-set filter
        dR = [0] * DR
        for p in PRIMES:
            lead = R[DR] % p
            if lead == 0:
                continue  # conservative: do not reject on degree drop
            for i in range(DR):
                dR[i] = (i + 1) * R[i + 1]
            if gcd_mod_degree(R, dR, p) == 0:
                return  # squarefree mod p -> squarefree over Q
        self.finalists += 1

        bud = 0
        for i in range(1, D + 1):
            bud += i * abs(self.c[i])
        body = ",".join(str(self.c[i]) for i in range(1, D + 1))
        self.lines.append(f"SURV D={D} budget={bud} c1..={body},")

    def rec(self, d, D, rem, s):
        if abs(s) > rem:
            return
        if d == 1:
            if abs(s) <= rem:
                self.c[1] = -s
                self.checkvec(D)
                self.c[1] = 0
            return
        m = rem // d
        for val in range(-m, m + 1):
            cost = d * abs(val)
            if cost > rem:
                continue
            self.c[d] = val
            self.rec(d - 1, D, rem - cost, s + d * val)
            self.c[d] = 0

    def run(self):
        for D in range(2, self.B + 1):
            m = self.B // D
            for lead in range(-m, m + 1):
                if lead == 0:
                    continue
                cost = D * abs(lead)
                if cost > self.B:
                    continue
                self.c[D] = lead
                self.rec(D - 1, D, self.B - cost, D * lead)
                self.c[D] = 0
        return self


# ----------------------------------------------------------------------
# Exact verification (mirror of verify_minimality.py)
# ----------------------------------------------------------------------

def normalize(coeffs):
    g = 0
    for a in coeffs:
        g = math.gcd(g, abs(a))
    v = [a // g for a in coeffs]
    if v[-1] < 0:
        v = [-a for a in v]
    return tuple(v)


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


def exact_verify(lines):
    import sympy as sp

    prim = {}
    for line in lines:
        body = line.split("c1..=")[1].rstrip(",")
        c1 = [int(x) for x in body.split(",")]
        D = len(c1)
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

    P13_ASC = [1, 0, -1, -2, 1, 0, 2, 0, 0, -2, 1]
    assert len(hits) == 1, hits
    hit = sp.Poly.from_list(list(hits[0][::-1]), gens=x, domain=sp.ZZ)
    target = sp.Poly.from_list(P13_ASC[::-1], gens=x, domain=sp.ZZ)
    assert hit == target
    print("unique hit = P13 =", sp.factor(hit.as_expr()))
    assert sp.expand(
        hit.as_expr() - (x - 1) ** 2 * (x ** 2 + 1) * (x ** 3 - x - 1) ** 2
    ) == 0

    deg_pos = sorted(
        [i for i, a in enumerate(P13_ASC) if i >= 1 and a > 0 for _ in range(a)],
        reverse=True,
    )
    deg_neg = sorted(
        [i for i, a in enumerate(P13_ASC) if i >= 1 and a < 0 for _ in range(-a)],
        reverse=True,
    )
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
    return hits[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--B", type=int, default=52)
    ap.add_argument("--no-exact", action="store_true")
    ap.add_argument("--out", default=os.path.join(HERE, "finalists.txt"))
    ap.add_argument("--verify-only", action="store_true",
                    help="load records from --out and skip enumeration")
    args = ap.parse_args()

    t0 = time.time()
    if args.verify_only:
        with open(args.out, encoding="utf-8") as fh:
            lines = [ln for ln in fh.read().splitlines() if ln.startswith("SURV")]
        print(f"loaded {len(lines)} records from {args.out}")
        exact_verify(lines)
        print(f"elapsed {time.time() - t0:.2f}s")
        return

    search = Search(args.B).run()
    print(f"enumeration: {search.total} vectors, mod-2 survivors {search.surv2}, "
          f"multi-prime survivors {search.finalists}")

    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(search.lines) + ("\n" if search.lines else ""))
    print(f"wrote {len(search.lines)} records -> {args.out}")

    if not args.no_exact:
        exact_verify(search.lines)
    print(f"elapsed {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
