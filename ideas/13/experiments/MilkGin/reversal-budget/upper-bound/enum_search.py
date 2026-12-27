#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""穷举/剪枝枚举：P in Z[L], (L-1)^2 | P, cost(P) <= C，统计 sw1(P)。

口径：
- 系数 c_d（d>=1），c_0 = -sum_{d>=1} c_d；cost = sum_{d>=1} d |c_d|。
- 约束 P'(1)=sum d c_d = 0（P(1)=0 由 c0 定义满足）。
- sw1 = P 在 (1, inf) 的奇重实根个数（精确 Sturm 链，复用 r_k_enum.py）。
- 规范化：最高次非零系数 > 0（P 与 -P 等价）。

剪枝：
- Descartes 上界：Q(t)=P(1+t)/t^2 的系数变号数 V；sw1 <= V。
- 度数上界：sw1 <= deg(P)-2。
- 原始倍数：P=k P' (k>=2) 与 P' 同 sw1、cost 更小，枚举时跳过非原始多项式。

用法：
    python enum_search.py --Cs 8 16 24 32
"""
import argparse
import json
import sys
from collections import defaultdict
from fractions import Fraction as Fr
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import r_k_enum as R  # 只读复用：Sturm 链

# ---------------- 基础工具 ----------------

def poly_cost(c):
    return sum(d * abs(x) for d, x in enumerate(c) if d >= 1)


def is_primitive(c):
    g = 0
    for x in c:
        g = math_gcd(g, abs(x))
    return g <= 1


def math_gcd(a, b):
    while b:
        a, b = b, a % b
    return a


def shift_to_t_coeffs(c):
    """P(L)=sum c_d L^d -> Q(t)=P(1+t) 系数（低->高），Fraction。"""
    n = len(c) - 1
    out = [Fr(0)] * (n + 1)
    for k in range(len(c)):
        a = c[k]
        if a == 0:
            continue
        bk = Fr(1)
        for j in range(k + 1):
            out[j] += a * bk
            bk = bk * (k - j) / (j + 1)
    return out


def variations(seq):
    s = [1 if x > 0 else (-1 if x < 0 else 0) for x in seq]
    s = [x for x in s if x != 0]
    return sum(1 for i in range(len(s) - 1) if s[i] != s[i + 1])


def descartes_upper(P):
    """sw1 的 Descartes 上界：Q(t)=P(1+t) 的正根数（去掉 t=0 根不影响变号数）。"""
    Q = shift_to_t_coeffs(P)
    return variations(Q)


# ---------------- DFS 枚举 ----------------

def enumerate_polynomials(C, primitive_only=True):
    """DFS 生成所有满足约束、cost<=C 的规范化多项式（低->高，含 c0）。

    规范化：按最高次 D 逐层枚举，固定 c_D > 0，P 与 -P 不重复进入。
    """
    results = set()

    for D in range(1, C + 1):
        coeff = [0] * (D + 1)  # index 0..D

        def dfs(d, s2, spent):
            if d == D:
                # 最高次系数 > 0，且必须抵消当前 s2
                rem = C - spent
                for c in range(1, rem // D + 1):
                    if s2 + D * c == 0:
                        body = coeff[1:D] + [c]
                        c0 = -sum(body)
                        P = [c0] + body
                        if primitive_only and not is_primitive(P):
                            continue
                        results.add(tuple(P))
                return
            if abs(s2) > C - spent:
                return
            maxc = (C - spent) // d
            for c in range(-maxc, maxc + 1):
                coeff[d] = c
                dfs(d + 1, s2 + d * c, spent + d * abs(c))
            coeff[d] = 0

        dfs(1, 0, 0)

    return [list(t) for t in results]


def evaluate(C, primitive_only=True, gen_only=False):
    polys = enumerate_polynomials(C, primitive_only=primitive_only)
    if gen_only:
        return {"C": C, "n_generated": len(polys), "n_eval": 0,
                "n_pruned_descartes": 0, "max_sw1": None, "witnesses": []}
    best = -1
    witnesses = []
    n_eval = 0
    n_pruned_desc = 0
    for P in polys:
        cost = poly_cost(P)
        deg = len(P) - 1
        v = descartes_upper(P)
        if v <= best:
            n_pruned_desc += 1
            continue
        if deg - 2 <= best:
            continue
        sw1 = R.sign_changes_above_one([Fr(x) for x in P])
        n_eval += 1
        if sw1 > best:
            best = sw1
            witnesses = [{"P": P, "cost": cost, "deg": deg, "descartes_V": v}]
        elif sw1 == best and len(witnesses) < 20:
            witnesses.append({"P": P, "cost": cost, "deg": deg, "descartes_V": v})
    return {
        "C": C,
        "n_generated": len(polys),
        "n_eval": n_eval,
        "n_pruned_descartes": n_pruned_desc,
        "max_sw1": best,
        "witnesses": witnesses,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--Cs", type=int, nargs="+", default=[8, 16, 24, 32])
    ap.add_argument("--all-multiples", action="store_true",
                    help="不跳过非原始多项式（计数口径对齐 DP）")
    ap.add_argument("--gen-only", action="store_true")
    args = ap.parse_args()

    rows = []
    for C in args.Cs:
        r = evaluate(C, primitive_only=not args.all_multiples, gen_only=args.gen_only)
        rows.append(r)
        print(f"C={C:3d}  generated={r['n_generated']:8d}  eval={r['n_eval']:8d}  "
              f"max_sw1={r['max_sw1']}")
        for w in r["witnesses"][:5]:
            print(f"      cost={w['cost']:4d} deg={w['deg']:2d} V={w['descartes_V']:2d} P={w['P']}")

    (HERE / "enum_search.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(HERE / "enum_search.csv", "w", encoding="utf-8") as f:
        f.write("C,n_generated,n_eval,max_sw1\n")
        for r in rows:
            f.write(f"{r['C']},{r['n_generated']},{r['n_eval']},{r['max_sw1']}\n")


if __name__ == "__main__":
    main()
