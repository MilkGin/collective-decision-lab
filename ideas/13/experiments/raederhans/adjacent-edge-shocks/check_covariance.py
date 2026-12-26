"""Independent incidence counts and moment checks for COVARIANCE.md."""

import json
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from math import comb
from pathlib import Path
import runpy


def counts(n, missing):
    edges = sorted(set(combinations(range(n), 2)) - set(missing))
    bits = [1 << i for i in range(len(edges))]
    stars = [[] for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        stars[u].append(i)
        stars[v].append(i)
    shocks = [pair for row in stars for pair in combinations(row, 2)]
    exposure = Counter(i for pair in shocks for i in pair)
    edge = Counter(exposure[i] for i in range(len(edges)))
    pair = Counter(exposure[i]+exposure[j] for i, j in shocks)
    return edge, pair, tuple(bits[i] | bits[j] for i, j in shocks)


def evaluate(coeffs, p):
    return sum(v*p**k for k, v in coeffs.items())


def moments(data, p):
    edge, pair, _ = data
    mean = evaluate(edge, p)
    cov = evaluate(pair, p)*(1-p)/p
    return mean, cov, mean-evaluate(edge, p*p)+2*cov


def formulas(m, h):
    x = 1+h
    P = (1-(6*m+2)*h+(3*m*m-10*m-11)*h**2
         +(2*m*m-2*m-12)*h**3+F(m*m+m-8, 2)*h**4)
    V = x**(2*m+4)*((m-2)*h-2)-(x+1)*((m-2)*x*x-m)+2*P
    return P, V


def check(n, law):
    a = counts(n, [(0, 1), (2, 3)])
    b = counts(n, [(0, 1), (0, 2)])
    m = n-4
    for p in (F(1, 3), F(1, 2), F(4, 5), F(99, 100)):
        if n <= 5:
            for host in (a, b):
                shocks = host[-1]
                states = law((1 << (comb(n,2)-2))-1, shocks, p.numerator, p.denominator)
                denominator = p.denominator**len(shocks)
                first, second = [F(sum(h.bit_count()**k * v[0] for h, v in states.items()),
                                   denominator) for k in (1, 2)]
                mu, _, var = moments(host, p)
                assert first == mu and second-first**2 == var
        P, V = formulas(m, 1/p-1)
        factor = (1-p)*p**(4*n-9)
        delta = tuple(v-u for u, v in zip(moments(a, p), moments(b, p)))
        assert delta == (p**(2*n-6)*(1-p)*(m-2-m*p), factor*P, factor*V)
    if n >= 9:
        N = 2*m+4
        cov, var = formulas(m, F(2, m-2))
        assert cov == F(m*(m**3-12*m*m+28*m-24), (m-2)**4)
        assert var == F(-2*m*(m**3+2*m*m-12*m+16), (m-2)**4)
        assert var < 0 and (cov > 0) == (m >= 10)
        small, full = formulas(m, F(3, 16*m))
        assert small < 0 and full-2*small > 0
        if m <= 9:
            test = [F(5, 7), F(8, 15), F(7, 17), F(19, 56), F(15, 52)][m-5]
            cov, var = formulas(m, test)
            assert test > F(1, m) and cov*var < 0 and (cov > 0) == (m == 9)
        h = [F(4)] + [comb(N,j-1)*(m-F(4*m+10,j)) for j in range(1, N+2)]
        h[1] += -(4*m-10)-2*(6*m+2)
        h[2] += -4*(m-2)+2*(3*m*m-10*m-11)
        h[3] += -(m-2)+2*(2*m*m-2*m-12)
        h[4] += m*m+m-8
        assert h[1] == -19*m-4
        if m <= 9:
            assert max(h[2:5]) < 0
            print(f"m={m}: quadratic through quartic terms", *map(int, h[2:5]))
        else:
            assert all(h[j] > 0 for j in range(6, len(h)))
        assert sum(c*F(1,m)**j for j,c in enumerate(h)) < 0


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    shock_law = runpy.run_path(str(Path(__file__).with_name("check_window.py")))["law"]
    for n in range(4, 41):
        check(n, shock_law)
    root = Path(__file__).with_name("finite")
    last = runpy.run_path(str(root/"verify_certificates.py"))["LAST"]
    for n in range(9, last+1):
        record = json.loads((root/f"n{n}.json").read_text(encoding="utf-8"))
        m = n-4
        h = 1/F(record["root_brackets"][1][1])-1
        cov, var = formulas(m, h)
        assert h > F(2, m-2) and cov > 0 and var > 0
    print(f"Second crossing precedes all five moment crossings at n=9..{last} (in increasing p).")
    print("148 exact comparisons of means, covariance sums and variances; direct shock propagation also passed at n=4,5.")
