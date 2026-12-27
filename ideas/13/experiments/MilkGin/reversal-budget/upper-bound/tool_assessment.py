#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""候选工具路线评估：逐条给出「可证 / 有反例 / 只是启发」+ 可复算数值。

复用 r_k_enum.py 的精确 Sturm 链（(0,∞) 正根计数）。只用标准库。

路线：
(i)   「f∈Z[x] 有 m 个互异正实根 ⇒ ‖f‖_1 ≥ 2^m」——小规模穷举检验。
(ii)  Mahler 测度 / 根积：M(H) ≤ ‖H‖_2 ≤ ‖H‖_1；根贴近 1 时根积为何失效。
(iii) 判别式 / 根分离：disc 为非零整数，给出的界的量级。
(iv)  结构 P=(L−1)²G：Q(t)=P(1+t)/t² 的系数 b_j 与 cost(P) 的高度关系。
(v)   Descartes：换元后系数变号数作为 sw1 上界的强度。
"""
import sys
from fractions import Fraction as Fr
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import r_k_enum as R


def l1(p):
    return sum(abs(x) for x in p)


def l2sq(p):
    return sum(x * x for x in p)


# ---------- (i) 小规模穷举：m 个正实根 vs ℓ1 ----------

def enum_l1_bounded(L, maxdeg=4):
    """生成所有 ‖f‖_1 ≤ L、次数 ≤ maxdeg 的整系数多项式（规范化首项>0）。"""
    out = set()
    # 递归填系数
    def rec(d, deg, cur, rem):
        if d > deg:
            if cur[-1] == 0:
                return
            if cur[-1] < 0:
                cur = [-x for x in cur]
            out.add(tuple(cur))
            return
        for a in range(-rem, rem + 1):
            cur[d] = a
            rec(d + 1, deg, cur, rem - abs(a))
        cur[d] = 0

    for deg in range(1, maxdeg + 1):
        for rem in range(0, L + 1):
            cur = [0] * (deg + 1)
            rec(0, deg, cur, rem)
    return [list(t) for t in out]


def positive_roots(p):
    return R.sign_changes_on_positive([Fr(x) for x in p])


def assess_i(Lmax=10, maxdeg=4):
    """返回 m -> 达到 m 个互异正实根的最小 ‖f‖_1；并与 2^m 比较。"""
    best = {}
    polys = enum_l1_bounded(Lmax, maxdeg=maxdeg)
    for p in polys:
        m = positive_roots(p)
        if m == 0:
            continue
        lp = l1(p)
        if m not in best or lp < best[m][0]:
            best[m] = (lp, p)
    rows = []
    for m in sorted(best):
        lp, p = best[m]
        rows.append({"m": m, "min_l1": lp, "two_to_m": 2 ** m,
                     "holds": lp >= 2 ** m, "poly": p})
    return rows


# ---------- (ii) Mahler / 根积 ----------

def assess_ii(examples):
    """对每个例子算 ‖f‖_1、‖f‖_2、M 的上界 ‖f‖_2；说明根积 ∏max(1,|α|)。"""
    rows = []
    for name, p in examples:
        rows.append({
            "name": name,
            "deg": len(p) - 1,
            "l1": l1(p),
            "l2": l2sq(p) ** 0.5,
            "M_le_l2": True,
            "note": "M(f)=|a_d|∏max(1,|α_i|) ≤ ‖f‖_2 ≤ ‖f‖_1（Mahler 不等式）",
        })
    return rows


# ---------- (iv) 二项式变换高度 ----------

def shift_P(P):
    """S(t)=P(1+t) 系数（低->高，Fraction）。"""
    n = len(P) - 1
    out = [Fr(0)] * (n + 1)
    for k in range(len(P)):
        a = P[k]
        if a == 0:
            continue
        bk = Fr(1)
        for j in range(k + 1):
            out[j] += a * bk
            bk = bk * (k - j) / (j + 1)
    return out


def binomial_transform(P):
    """Q(t)=P(1+t)/t² ∈ Z[t]；返回去掉前两个零系数后的 b_j（Fraction）。"""
    S = shift_P(P)
    # P(1)=P'(1)=0 ⇒ S 的前两个系数为 0；保险起见按实际前导零去掉 2 个
    lead = 0
    while lead < len(S) and S[lead] == 0:
        lead += 1
    Q = S[lead:] if lead >= 2 else S
    return [float(x) for x in Q]


def assess_iv(examples):
    rows = []
    for name, P in examples:
        S = shift_P([Fr(x) for x in P])
        b = binomial_transform([Fr(x) for x in P])
        cost = sum(d * abs(x) for d, x in enumerate(P) if d >= 1)
        rows.append({
            "name": name,
            "cost_P": cost,
            "height_S": max((abs(x) for x in S), default=0),
            "height_Q": max((abs(x) for x in b), default=0),
            "nzb_Q": sum(1 for x in b if abs(x) > 1e-12),
            "b": [round(x, 3) for x in b],
        })
    return rows


# ---------- (v) Descartes 变号数 ----------

def variations(seq):
    s = [1 if x > 0 else (-1 if x < 0 else 0) for x in seq]
    s = [x for x in s if x != 0]
    return sum(1 for i in range(len(s) - 1) if s[i] != s[i + 1])


def assess_v(examples):
    rows = []
    for name, P in examples:
        S = shift_P([Fr(x) for x in P])
        m = R.sign_changes_above_one([Fr(x) for x in P])
        rows.append({"name": name, "m_sw1": m, "V_S": variations(S),
                     "nzb_S": sum(1 for x in S if abs(x) > 1e-12),
                     "V_bounds_m": variations(S) >= m})
    return rows


def main():
    import json
    print("=== (i) 正实根 vs ℓ1（穷举 ‖f‖1≤10, deg≤4）===")
    rows_i = assess_i()
    for r in rows_i:
        print(f"m={r['m']} min_l1={r['min_l1']} 2^m={r['two_to_m']} "
              f"命题成立={r['holds']} poly={r['poly']}")

    # 自然族 P_m=(L−1)²∏_{j=2}^{m+1}(L−j)
    def pmul(a, b):
        o = [0] * (len(a) + len(b) - 1)
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                o[i + j] += x * y
        return o

    natural = []
    base = [1, -2, 1]
    for m in range(1, 5):
        H = [1]
        for j in range(2, m + 2):
            H = pmul(H, [-j, 1])
        natural.append((f"natural m={m}", pmul(base, H)))

    witnesses = [
        ("k=4 witness [2,-5,4,-1]", [2, -5, 4, -1]),
        ("k=12 witness [-4,9,-4,-2,-1,3,-1]", [-4, 9, -4, -2, -1, 3, -1]),
        ("heuristic m=3 [9,-13,0,0,3,2,1,-1,0,0,-4,4,-1]",
         [9, -13, 0, 0, 3, 2, 1, -1, 0, 0, -4, 4, -1]),
    ]
    examples = natural + witnesses

    print("\n=== (ii) Mahler / 系数范数 ===")
    for r in assess_ii(examples):
        print(f"{r['name']:32s} l1={r['l1']:6d} l2={r['l2']:10.2f}")

    print("\n=== (iv) 二项式变换 Q(t)=P(1+t)/t² 高度 ===")
    for r in assess_iv(examples):
        print(f"{r['name']:32s} cost={r['cost_P']:6d} H(Q)={r['height_Q']:10.2f} nzb={r['nzb_Q']}")

    print("\n=== (v) Descartes V(Q) vs sw1 ===")
    for r in assess_v(examples):
        print(f"{r['name']:32s} sw1={r['m_sw1']} V(S)={r['V_S']} nzb={r['nzb_S']}")

    (HERE / "tool_assessment.json").write_text(json.dumps({
        "i": rows_i,
        "ii": assess_ii(examples),
        "iv": assess_iv(examples),
        "v": assess_v(examples),
    }, ensure_ascii=False, indent=1, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
