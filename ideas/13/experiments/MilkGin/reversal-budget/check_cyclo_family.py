#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""检验候选“便宜”族：实分圆多项式平移族。

M_n(x) = minimal polynomial of 2cos(2pi k/n)（gcd(k,n)=1，k<=n/2），
u_n(L) = M_n(3 - L)，根 = 3 - 2cos(2pi k/n) ∈ (1, 5)，全为 >1 的单根（个数 phi(n)/2）。
P_n(L) = (L-1)^2 * u_n(L) ∈ Z[L]，sw1(P_n) = phi(n)/2。
若 cost(P_n) 只按 c^{phi(n)/2} 增长，则 max sw1 至少 ~ log_{c'} C，会推翻 Θ(log C/log log C) 猜想。

输出：n, deg u, m=phi(n)/2, sw1, cost, k=cost/4，以及 cost^(1/m)。
"""
import sys
from fractions import Fraction as Fr
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import r_k_enum as R


def pmul(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def padd(a, b):
    n = max(len(a), len(b))
    o = [0] * n
    for i, v in enumerate(a):
        o[i] += v
    for i, v in enumerate(b):
        o[i] += v
    return o


def pdiv(a, b):
    a = list(a)
    while a and a[-1] == 0:
        a.pop()
    q = [0] * max(0, len(a) - len(b) + 1)
    while len(a) >= len(b):
        coef = a[-1] // b[-1]
        sh = len(a) - len(b)
        q[sh] = coef
        for i in range(len(b)):
            a[sh + i] -= coef * b[i]
        while a and a[-1] == 0:
            a.pop()
    return q


def cyclo_poly(n):
    memo = {}

    def Phi(m):
        if m in memo:
            return memo[m]
        p = [-1] + [0] * (m - 1) + [1]
        for d in range(1, m):
            if m % d == 0:
                p = pdiv(p, Phi(d))
        memo[m] = p
        return p

    return Phi(n)


def real_cyclo(n):
    """monic integer poly with roots 2cos(2pi k/n), gcd(k,n)=1, k<=n/2 (degree phi(n)/2)."""
    phi = cyclo_poly(n)
    deg = len(phi) - 1
    h = deg // 2
    # s_k(x) = z^k + z^-k with x = z + z^-1 : s_0=2, s_1=x, s_k = x s_{k-1} - s_{k-2}
    s = [[2], [0, 1]]
    for k in range(2, h + 1):
        s.append(padd(pmul(s[k - 1], [0, 1]), [-c for c in s[k - 2]]))
    out = [phi[h]]
    for j in range(h):
        sk = s[h - j]
        if len(out) < len(sk):
            out = out + [0] * (len(sk) - len(out))
        c = phi[j]
        for i, v in enumerate(sk):
            out[i] += c * v
    return out


def affine(p, c0, c1):
    """p(c0 + c1*L)"""
    res = [0]
    for coeff in reversed(p):
        res = pmul(res, [c0, c1])
        res[0] += coeff
    return res


def main():
    rows = []
    for n in (5, 7, 9, 11, 13, 15, 17, 19, 21, 23, 25, 27, 31, 33, 35, 37):
        M = real_cyclo(n)
        if len(M) < 2:
            continue
        u = affine(M, 3, -1)
        P = pmul([1, -2, 1], u)
        cost = sum(d * abs(c) for d, c in enumerate(P) if d >= 1)
        sw = R.sign_changes_above_one([Fr(x) for x in P])
        m = len(M) - 1
        rows.append((n, m, sw, cost, cost ** (1.0 / max(m, 1))))
        print(f"n={n} m={m} sw1={sw} cost={cost} k={cost/4} cost^(1/m)={cost**(1.0/max(m,1)):.3f}")
        sys.stdout.flush()
    return rows


if __name__ == "__main__":
    main()