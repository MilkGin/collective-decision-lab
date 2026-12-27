# -*- coding: utf-8 -*-
"""
方向 A 一周门独立复算（只读现有文件，不引用他人推导）。
- 枚举 2k 的正部分 graphical 分拆，Erdős–Gallai 与 Havel–Hakimi 双判定互校。
- D(L) = Q_B(L) - Q_A(L), Q_F(L) = sum_{v in F} (L^{deg(v)} - 1)。
- 精确判根：有理系数 Sturm 链；L=1 处重数先剥离；重因子按 gcd 塔分解，
  奇重数因子乘积上再做 Sturm，区间 (1, inf) 的实根数即变号数 sw1；
  sb = L=1 处零点重数是否为奇数。
仅用标准库。
"""
from fractions import Fraction
from itertools import combinations

# ---------------- 分拆枚举 ----------------

def partitions(total, max_part):
    res = []
    def gen(rem, maxp, cur):
        if rem == 0:
            res.append(tuple(cur)); return
        for p in range(min(maxp, rem), 0, -1):
            cur.append(p)
            gen(rem - p, p, cur)
            cur.pop()
    gen(total, max_part, [])
    return res

# ---------------- 两种 graphical 判定（各自独立实现） ----------------

def eg_graphical(d):
    """Erdős–Gallai 判定。"""
    n = len(d)
    if any(x < 0 for x in d): return False
    if any(x > n - 1 for x in d): return False
    if sum(d) % 2 != 0: return False
    s = sorted(d, reverse=True)
    for r in range(1, n + 1):
        lhs = sum(s[:r])
        rhs = r * (r - 1) + sum(min(x, r) for x in s[r:])
        if lhs > rhs:
            return False
    return True

def hh_graphical(d):
    """Havel–Hakimi 判定。"""
    if sum(d) % 2 != 0: return False
    a = sorted(d, reverse=True)
    while a:
        if a[0] == 0:
            return all(x == 0 for x in a)
        k = a[0]
        if k > len(a) - 1:
            return False
        a = a[1:]
        for i in range(k):
            a[i] -= 1
            if a[i] < 0:
                return False
        a = sorted(a, reverse=True)
    return True

# ---------------- 多项式工具（系数按次数下标，Fraction 精确） ----------------

def ptrim(p):
    p = list(p)
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p

def pto_frac(p):
    return ptrim([Fraction(x) for x in p])

def padd(a, b):
    n = max(len(a), len(b))
    return ptrim([(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0)
                  for i in range(n)])

def psub(a, b):
    n = max(len(a), len(b))
    return ptrim([(a[i] if i < len(a) else 0) - (b[i] if i < len(b) else 0)
                  for i in range(n)])

def pmul(a, b):
    if (len(a) == 1 and a[0] == 0) or (len(b) == 1 and b[0] == 0):
        return [Fraction(0)]
    r = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            r[i + j] += x * y
    return ptrim(r)

def pderiv(a):
    if len(a) <= 1:
        return [Fraction(0)]
    return ptrim([Fraction(i) * a[i] for i in range(1, len(a))])

def pdivmod(a, b):
    a = pto_frac(a); b = pto_frac(b)
    if len(b) == 1 and b[0] == 0:
        raise ZeroDivisionError
    q = [Fraction(0)] * max(1, len(a) - len(b) + 1)
    rem = list(a)
    lb = b[-1]
    while len(rem) >= len(b) and not (len(rem) == 1 and rem[0] == 0):
        d = len(rem) - len(b)
        coef = rem[-1] / lb
        q[d] = coef
        for i in range(len(b)):
            rem[i + d] -= coef * b[i]
        rem = ptrim(rem)
    return ptrim(q), ptrim(rem)

def pgcd(a, b):
    a = pto_frac(a); b = pto_frac(b)
    while not (len(b) == 1 and b[0] == 0):
        _, r = pdivmod(a, b)
        a, b = b, r
    return a

def eval_at(p, x):
    x = Fraction(x)
    return sum(c * x ** i for i, c in enumerate(p))

# ---------------- L=1 根剥离与重因子分解 ----------------

def strip_one(p):
    """剥离 (L-1) 因子，返回 (剩余多项式, 重数 m)。"""
    cur = pto_frac(p)
    m = 0
    while True:
        if eval_at(cur, 1) != 0:
            break
        n = len(cur) - 1
        if n == 0:  # 零多项式
            return [Fraction(0)], m
        q = [Fraction(0)] * n
        b = cur[-1]
        q[n - 1] = b
        for i in range(n - 1, 0, -1):
            b = cur[i] + b
            q[i - 1] = b
        cur = ptrim(q)
        m += 1
    return cur, m

def gcd_tower(P):
    """返回 F[i] = 恰含 i+1 重因子的乘积（无平方因子式）。"""
    G = [pto_frac(P)]
    while True:
        g = pgcd(G[-1], pderiv(G[-1]))
        if len(g) == 1 and g[0] == 0:
            break
        G.append(g)
        if len(g) == 1:
            break
    F = []
    for i in range(len(G)):
        nxt = G[i + 1] if i + 1 < len(G) else [Fraction(0)]
        if len(nxt) == 1 and nxt[0] == 0:
            F.append(G[i])
        else:
            q, _ = pdivmod(G[i], nxt)
            F.append(q)
    return F

# ---------------- Sturm 链 ----------------

def sturm_chain(P):
    P = pto_frac(P)
    if len(P) == 1 and P[0] == 0:
        return [P]
    chain = [P, pderiv(P)]
    while not (len(chain[-1]) == 1 and chain[-1][0] == 0):
        _, r = pdivmod(chain[-2], chain[-1])
        r = ptrim([-x for x in r])
        chain.append(r)
    chain.pop()
    return chain

def _sign(v):
    return 1 if v > 0 else (-1 if v < 0 else 0)

def variations(chain, x):
    signs = [_sign(eval_at(p, x)) for p in chain]
    signs = [s for s in signs if s != 0]
    return sum(1 for i in range(1, len(signs)) if signs[i] != signs[i - 1])

def variations_inf(chain):
    signs = [_sign(p[-1]) for p in chain
             if not (len(p) == 1 and p[0] == 0)]
    return sum(1 for i in range(1, len(signs)) if signs[i] != signs[i - 1])

# ---------------- D 多项式与分析 ----------------

def q_poly(seq):
    n = len(seq)
    c = {0: -n}
    for d in seq:
        c[d] = c.get(d, 0) + 1
    maxd = max(c)
    p = [Fraction(0)] * (maxd + 1)
    for k, v in c.items():
        p[k] = v
    return ptrim(p)

def d_poly(A, B):
    return psub(q_poly(B), q_poly(A))

def analyze(D):
    P, m = strip_one(D)
    if len(P) == 1 and P[0] == 0:
        return dict(m=m, sb=0, sw1=0, sw01=0, Podd=[Fraction(0)])
    F = gcd_tower(P)
    Podd = [Fraction(1)]
    for i, f in enumerate(F):
        if (i + 1) % 2 == 1:  # 奇重数因子
            Podd = pmul(Podd, f)
    chain = sturm_chain(Podd)
    v1 = variations(chain, 1)
    vinf = variations_inf(chain)
    v0 = variations(chain, 0)
    return dict(m=m, sb=m % 2, sw1=v1 - vinf, sw01=v0 - v1, Podd=Podd)

def poly_str(p):
    p = ptrim(p)
    terms = []
    for i in range(len(p) - 1, -1, -1):
        c = p[i]
        if c == 0: continue
        if i == 0: terms.append(f"{c}")
        elif i == 1: terms.append(f"{c}L")
        else: terms.append(f"{c}L^{i}")
    return " + ".join(terms).replace("+ -", "- ")

# ---------------- 主流程 ----------------

def main():
    expected_counts = [1, 2, 5, 9, 17, 31, 54, 90]
    expected_sw1 = [0, 0, 0, 1, 1, 1, 1, 1]
    expected_m4v = [0, 0, 1, 1, 1, 1, 1, 1]

    all_seqs = {}
    counts = []
    for k in range(1, 9):
        seqs = []
        for part in partitions(2 * k, k):
            eg = eg_graphical(part)
            hh = hh_graphical(part)
            assert eg == hh, f"EG/HH 分歧: {part} EG={eg} HH={hh}"
            if eg:
                seqs.append(part)
        all_seqs[k] = seqs
        counts.append(len(seqs))

    print("== 度序列个数 ==")
    print("k        :", list(range(1, 9)))
    print("count    :", counts)
    print("expected :", expected_counts)
    print("match    :", counts == expected_counts)

    rows = []
    max_sw1, max_sum, max_sw01 = [], [], []
    for k in range(1, 9):
        seqs = all_seqs[k]
        m_sw1 = m_sum = m_sw01 = 0
        top = None
        for i in range(len(seqs)):
            for j in range(i + 1, len(seqs)):
                D = d_poly(seqs[i], seqs[j])
                r = analyze(D)
                if r["sw1"] > m_sw1: m_sw1 = r["sw1"]
                if r["sw1"] + r["sb"] > m_sum:
                    m_sum = r["sw1"] + r["sb"]
                    top = (seqs[i], seqs[j], D, r)
                if r["sw01"] > m_sw01: m_sw01 = r["sw01"]
        max_sw1.append(m_sw1); max_sum.append(m_sum); max_sw01.append(m_sw01)
        rows.append((k, len(seqs), m_sw1, m_sum, m_sw01, top))

    print("\n== 汇总表 ==")
    print(f"{'k':>2} {'#seq':>4} {'max_sw1':>8} {'max(sw1+sb)':>11} {'max_swL(0,1)':>13}")
    for k, n, a, b, c, _ in rows:
        print(f"{k:>2} {n:>4} {a:>8} {b:>11} {c:>13}")
    print("\nmax sw1 expected:", expected_sw1, "match:", max_sw1 == expected_sw1)
    print("max sw1+sb expected:", expected_m4v, "match:", max_sum == expected_m4v)
    print("max sw01 (代理 swL) all zero:", max_sw01)

    # 达到 max(sw1+sb) 的代表对
    print("\n== 达到 max(sw1+sb) 的代表对 ==")
    for k, n, a, b, c, top in rows:
        if top:
            A, B, D, r = top
            print(f"k={k} A={list(A)} B={list(B)}")
            print(f"   D={poly_str(D)}")
            print(f"   m(1)={r['m']} sb={r['sb']} sw1={r['sw1']} sw01={r['sw01']}")

    # ---------------- 三见证独立核验 ----------------
    print("\n== 见证核验 ==")
    witnesses = [
        ("k=4", [3, 1, 1, 1, 1, 1], [2, 2, 2, 2]),
        ("k=3", [3, 1, 1, 1], [2, 2, 2]),
        ("k=9", [5, 3, 2, 2, 2, 2, 2], [4, 4, 4, 1, 1, 1, 1, 1, 1]),
    ]
    for tag, A, B in witnesses:
        egA, hhA = eg_graphical(A), hh_graphical(A)
        egB, hhB = eg_graphical(B), hh_graphical(B)
        D = d_poly(A, B)
        r = analyze(D)
        print(f"\n{tag}: A={A} B={B}")
        print(f"  A graphical: EG={egA} HH={hhA}; B graphical: EG={egB} HH={hhB}")
        print(f"  D={poly_str(D)}")
        print(f"  m(L=1)={r['m']} sb={r['sb']} sw1={r['sw1']} sw01(0,1)={r['sw01']}")

if __name__ == "__main__":
    main()
