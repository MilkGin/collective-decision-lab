#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""方向 A 第 2 步：PR#12 引理 3 的“成本”结构 + 缺 k 条边约束下的下界与上界猜想。

读法（把引理 3 的证明写成成本恒等式）：
  对任意 P(L) = Q_{F_A}(L) - Q_{F_B}(L)（m(F_A)=m(F_B)=k 的简单二图，无孤立点），
  记 c_d 为 P 的 L^d 系数，则
      P(1) = 0  =>  sum_d c_d = 0
      P'(1) = 0 =>  sum_d d c_d = 0
      cost(P) := sum_{d>=1} d |c_d| <= 4k        （因为 sum_d d n_{F}(d) = 2k，对 F_A、F_B 各一次）
  引理 3 的构造（a_d = max(c_d,0) 个度为 d 的星心 + 叶子 + K_2 补齐）给出
      k = cost(P)/4 + T/2,  T 为偶数（补齐叶子用）。T 可以取 0，只要两条“强制”度序列
      A = (d^{a_d})_{d>=2} ∪ 1^{a_1} 与 B = (d^{b_d})_{d>=2} ∪ 1^{b_1} 都可图（Erdős–Gallai）。
  所以“缺 k 条边的可实现性”= 整数极值问题：
      r(k) <= max { sc(P) : P in Z[L], (L-1)^2 | P, cost(P) <= 4k }
      r(k) >= max { sc(P) : 同上且序列 A、B 对 k 可图 }

本脚本：
  1. 复核引理 3：给定 P，算 cost、k=cost/4、强制度序列的可图性（EG 判定）、最小 T、实际 k；
  2. 下界族 P_m = (L-1)^2 prod_{j=2}^{m+1}(L-j)（m 个 >1 的整数根）：m=1..5 的表；
  3. 复算 k=12 见证（cost=48，r(12)>=2），核对它落在 cost/4=12 上；
  4. 启发式反例/改进：m=3 的 cost=144 多项式（deg 12），T=16 => k=44 替代自然族 k=107；
  5. 输出 step2_lemma3.json + lower_bound.csv。

只用标准库。用法： python step2_lemma3.py
"""
import csv
import json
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


def cost(P):
    return sum(d * abs(c) for d, c in enumerate(P) if d >= 1)


def forced_sequences(P):
    """给定 P（P(1)=P'(1)=0），返回引理 3 的两条强制度序列（非增 tuple）。"""
    c = list(P)
    A, B = [], []
    for d in range(len(c) - 1, 0, -1):
        if c[d] > 0:
            A += [d] * c[d]
        elif c[d] < 0:
            B += [d] * (-c[d])
    return tuple(sorted(A, reverse=True)), tuple(sorted(B, reverse=True))


def realize(P, Tmax=400):
    """给 P 找最小的 T（偶数, 加 T 个叶子到两边）使两条度序列都可图。返回 dict。"""
    A, B = forced_sequences(P)
    s = sum(A)
    assert s == sum(B), (s, sum(B))
    k_target = s // 2
    costP = cost(P)
    assert costP == 2 * s, (costP, s)  # cost = 4*k_target
    for T in range(0, Tmax + 1, 2):
        AA = tuple(sorted(list(A) + [1] * T, reverse=True))
        BB = tuple(sorted(list(B) + [1] * T, reverse=True))
        if R.is_graphical(AA) and R.is_graphical(BB):
            return {"cost": costP, "k_cost4": k_target, "T": T, "k_actual": k_target + T // 2,
                    "graphical_at_T0": (T == 0), "seqA": list(AA), "seqB": list(BB)}
    raise RuntimeError("no graphical T found")


def main():
    report = {}

    # ---------- 1. 下界族 ----------
    rows = []
    for m in range(1, 6):
        P = [1, -2, 1]
        for j in range(2, m + 2):
            P = pmul(P, [-j, 1])
        Pf = R._trim([Fr(x) for x in P])
        sc = R.sign_changes_above_one(Pf)
        r = realize(P)
        rows.append({"m": m, "poly": P, "deg": len(P) - 1, "sc": sc, **{kk: r[kk] for kk in
                     ("cost", "k_cost4", "T", "k_actual", "graphical_at_T0")},
                     "seqA": r["seqA"], "seqB": r["seqB"]})
        print(f"[lower] m={m} deg={len(P)-1} sc={sc} cost={r['cost']} k=cost/4={r['k_cost4']} "
              f"T={r['T']} k_actual={r['k_actual']} graphicalT0={r['graphical_T0'] if False else r['graphical_at_T0']}")
    report["lower_family"] = rows

    # ---------- 2. k=12 见证（穷举最优，r(12)>=2）----------
    wit = {"seq_A": [6, 4, 3, 3, 2, 2, 2, 2],
           "seq_B": [5, 5, 5, 1, 1, 1, 1, 1, 1, 1, 1, 1]}
    qa = R.q_poly(wit["seq_A"])
    qb = R.q_poly(wit["seq_B"])
    D = R.poly_sub([Fr(x) for x in qb], [Fr(x) for x in qa])
    Di = [int(x) for x in D]
    sw1 = R.sign_changes_above_one(D)
    ok_graph = R.is_graphical(tuple(wit["seq_A"])) and R.is_graphical(tuple(wit["seq_B"]))
    in_enum = (tuple(wit["seq_A"]) in set(R.graphical_sequences(12))
               and tuple(wit["seq_B"]) in set(R.graphical_sequences(12)))
    r12 = realize(Di if Di[-1] > 0 else [-x for x in Di])
    print(f"[k=12 witness] sw1={sw1} cost={cost(Di)} k_cost4={cost(Di)//4} "
          f"T={r12['T']} k_actual={r12['k_actual']} graphical={ok_graph} in_enum_k12={in_enum}")
    report["k12_witness"] = {"poly": Di, "sw1": sw1, "cost": cost(Di), "k_cost4": cost(Di) // 4,
                             "T": r12["T"], "k_actual_lemma3": r12["k_actual"],
                             "graphical": ok_graph, "in_enum_k12": in_enum,
                             "seq_A": wit["seq_A"], "seq_B": wit["seq_B"]}

    # ---------- 3. 启发式改进：m=3 的 cost=144 多项式 ----------
    P3h = [9, -13, 0, 0, 3, 2, 1, -1, 0, 0, -4, 4, -1]
    sc3h = R.sign_changes_above_one([Fr(x) for x in P3h])
    r3h = realize(P3h)
    print(f"[m=3 heuristic] sc={sc3h} cost={r3h['cost']} k_cost4={r3h['k_cost4']} "
          f"T={r3h['T']} k_actual={r3h['k_actual']} graphicalT0={r3h['graphical_at_T0']}")
    report["m3_heuristic"] = {"poly": P3h, "sc": sc3h, "cost": r3h["cost"], "k_cost4": r3h["k_cost4"],
                              "T": r3h["T"], "k_actual": r3h["k_actual"],
                              "seqA": r3h["seqA"], "seqB": r3h["seqB"]}

    # ---------- 4. 下界汇总 ----------
    lb = [
        {"k": 4, "r_ge": 1, "witness": "穷举 k=4 最优 A=[3,1^5], B=[2^4]  poly=-(L-1)^2(L-2)"},
        {"k": 12, "r_ge": 2, "witness": "穷举 k=12 最优 A=[6,4,3,3,2,2,2,2], B=[5,5,5,1^9] (cost 48=4*12)"},
        {"k": 44, "r_ge": 3, "witness": "启发式 P=(L-1)^2*(deg12 多项式) cost 144, T=16"},
        {"k": 107, "r_ge": 3, "witness": "自然族 P_3 强制执行 (T=0) k=cost/4=107"},
        {"k": 702, "r_ge": 4, "witness": "自然族 P_4 k=cost/4=702"},
        {"k": 5274, "r_ge": 5, "witness": "自然族 P_5 k=cost/4=5274"},
    ]
    report["lower_bound_table"] = lb
    with open(HERE / "lower_bound.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["k", "r(k)_ge", "witness"])
        for row in lb:
            w.writerow([row["k"], row["r_ge"], row["witness"]])

    (HERE / "step2_lemma3.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print("wrote step2_lemma3.json, lower_bound.csv")


if __name__ == "__main__":
    main()