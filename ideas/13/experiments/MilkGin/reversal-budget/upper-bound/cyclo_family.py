#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""验证实分圆平移反例族（复写自 read-only 仓库 check_cyclo_family.py，未改原文件）。

族：M_n(x) = 2cos(2πk/n)（gcd(k,n)=1, k<=n/2）的极小多项式（次数 m=φ(n)/2）；
u_n(L) = M_n(3 − L)，根 = 3 − 2cos(2πk/n) ∈ (1,5)，全为 >1 的单根；
P_n(L) = (L−1)²·u_n(L) ∈ Z[L]。

核验项：
1. P_n 系数全为整数；
2. P_n(1)=P_n'(1)=0（即 (L−1)² | P_n）；
3. sw1(P_n) = m = φ(n)/2（精确 Sturm 链）；
4. cost(P_n) 与 cost^{1/m}；
5. k=cost/4 是否整数；正部系数序列是否 Erdős–Gallai 可图（不强求）。

只用 Python 3.12 标准库。
"""
import sys
from fractions import Fraction as Fr
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import r_k_enum as R  # 只读复用 Sturm 链


# ---------- 多项式工具（整数系数） ----------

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


def phi(n):
    t, x = n, n
    p = 2
    while p * p <= x:
        if x % p == 0:
            t = t // p * (p - 1)
            while x % p == 0:
                x //= p
        p += 1
    if x > 1:
        t = t // x * (x - 1)
    return t


def real_cyclo(n):
    """monic 整系数多项式，根为 2cos(2πk/n)（gcd(k,n)=1, k<=n/2），次数 φ(n)/2。"""
    ph = cyclo_poly(n)
    deg = len(ph) - 1
    h = deg // 2
    s = [[2], [0, 1]]
    for k in range(2, h + 1):
        s.append(padd(pmul(s[k - 1], [0, 1]), [-c for c in s[k - 2]]))
    out = [ph[h]]
    for j in range(h):
        sk = s[h - j]
        if len(out) < len(sk):
            out = out + [0] * (len(sk) - len(out))
        c = ph[j]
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


def is_graphical_counts(counts, pcap=20000):
    """Erdős–Gallai，按频次表 counts: degree -> 出现次数。p 为顶点数。

    序列过长（p > pcap）时不展开，返回 'unchecked'（可图性对本上界问题非必需）。
    """
    p = sum(counts.values())
    if p == 0:
        return False
    if p > pcap:
        return "unchecked"
    seq = sorted((d for d, n in counts.items() for _ in range(n)), reverse=True)
    if any(x < 1 for x in seq):
        return False
    if seq[0] > p - 1:
        return False
    if sum(seq) % 2:
        return False
    pref = [0]
    for x in seq:
        pref.append(pref[-1] + x)
    for t in range(1, p + 1):
        lhs = pref[t]
        rhs = t * (t - 1)
        for i in range(t, p):
            rhs += min(seq[i], t)
        if lhs > rhs:
            return False
    return True


def check(n):
    M = real_cyclo(n)
    if len(M) < 2:
        return None
    u = affine(M, 3, -1)
    P = pmul([1, -2, 1], u)
    # 1. 整数系数
    int_ok = all(isinstance(c, int) for c in P)
    # 2. P(1), P'(1)
    P1 = sum(P)
    Pd1 = sum(d * c for d, c in enumerate(P))
    # 3. sw1
    sw = R.sign_changes_above_one([Fr(x) for x in P])
    m = len(M) - 1
    cost = sum(d * abs(c) for d, c in enumerate(P) if d >= 1)
    # 5. 可图性：正部系数序列（度 d 出现 c_d 次，c_d>0）；只记频次，不展开巨表
    counts = {}
    for d, c in enumerate(P):
        if d >= 1 and c > 0:
            counts[d] = counts.get(d, 0) + c
    graf = is_graphical_counts(counts)
    return {
        "n": n,
        "m": m,
        "phi_n": phi(n),
        "sw1": sw,
        "cost": cost,
        "cost_per_m_root": cost ** (1.0 / m) if m else None,
        "k_cost_over_4": cost / 4,
        "k_integer": cost % 4 == 0,
        "P1": P1,
        "Pd1": Pd1,
        "integer_coeff": int_ok,
        "graphical": graf,
        "pos_degree_counts": counts,
        "pos_seq_len": sum(counts.values()),
        "deg_P": len(P) - 1,
    }


def main():
    ns = [5, 7, 9, 11, 13, 15, 17, 19, 21, 23, 25, 27, 31, 33, 35, 37,
          41, 43, 45, 47, 49, 51, 53, 55, 57, 59, 61, 63, 65, 67, 69, 71]
    rows = []
    for n in ns:
        r = check(n)
        if r is None:
            continue
        rows.append(r)
        print(f"n={n:3d} m={r['m']:2d} sw1={r['sw1']:2d} cost={r['cost']:12d} "
              f"cost^(1/m)={r['cost_per_m_root']:.3f} k={r['k_cost_over_4']} "
              f"k_int={r['k_integer']} graf={r['graphical']} "
              f"P1={r['P1']} Pd1={r['Pd1']} deg={r['deg_P']}")
        sys.stdout.flush()

    import json
    (HERE / "cyclo_family.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(HERE / "cyclo_family.csv", "w", encoding="utf-8") as f:
        f.write("n,m,phi_n,sw1,cost,cost_per_m_root,k_cost_over_4,k_integer,graphical,pos_seq_len,deg_P\n")
        for r in rows:
            f.write(f"{r['n']},{r['m']},{r['phi_n']},{r['sw1']},{r['cost']},"
                    f"{r['cost_per_m_root']:.4f},{r['k_cost_over_4']},{r['k_integer']},"
                    f"{r['graphical']},{r['pos_seq_len']},{r['deg_P']}\n")


if __name__ == "__main__":
    main()
