#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""方向 A 一周门（补充口径）：
对 k<=K 的所有度序列对，除窗口变号数 sw1（L in (1,inf)）外，还统计：
  sw0  = L in (0,1) 上的变号数
  sb   = L=1 处是否变号（D 在 L=1 处根的重数为奇数 -> 跨过 a=a_s 时变号）
  M4   = sw1 + 2*sw0 + sb  （= a in (0,inf) 上 D(L(a)) 的变号数；L(a) 在 a>a_s 时折返）
以便与 PR#12 的“反转点计数”口径对照（47 边例子 M4=3 与原文一致）。
"""
import argparse
import csv
import json
import sys
from fractions import Fraction as Fr
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import r_k_enum as R


def sign_changes_below_one(P):
    """P 低次->高次。返回 P 在 L in (0,1) 的变号数。用 u=1/L-1 in (0,inf) 变换。"""
    P = R._trim([Fr(c) for c in P])
    if not P:
        return 0
    d = len(P) - 1
    # Q(u) = (1+u)^d P(1/(1+u)) = sum_j c_j (1+u)^{d-j}
    Q = [Fr(0)] * (d + 1)
    for j, c in enumerate(P):
        if c == 0:
            continue
        e = d - j
        bk = Fr(1)
        for k in range(e + 1):
            Q[k] += c * bk
            bk = bk * (e - k) / (k + 1)
    Q = R._trim(Q)
    if not Q:
        return 0
    # 去掉 u=0 处的根
    while Q and Q[0] == 0:
        Q = Q[1:]
    if not Q:
        return 0
    return R.sign_changes_on_positive(Q)


def multiplicity_at_one(P):
    """P 在 L=1 处零点的重数（P 非零）。"""
    P = R._trim([Fr(c) for c in P])
    m = 0
    cur = list(P)
    while True:
        v = R.poly_eval(cur, Fr(1))
        if v != 0:
            return m
        m += 1
        cur = R.poly_deriv(cur)
        if not cur:
            return m


def run(kmax, outdir):
    rows = []
    for k in range(1, kmax + 1):
        seqs = R.graphical_sequences(k)
        qs = [R.q_poly(s) for s in seqs]
        best = {"sw1": -1, "sw0": -1, "M4": -1}
        wit = {"sw1": None, "sw0": None, "M4": None}
        for i in range(len(seqs)):
            for j in range(i, len(seqs)):
                D = R.poly_sub([Fr(x) for x in qs[j]], [Fr(x) for x in qs[i]])
                sw1 = R.sign_changes_above_one(D)
                sw0 = sign_changes_below_one(D)
                if D:
                    mm = multiplicity_at_one(D)
                    sb = 1 if mm % 2 == 1 else 0
                else:
                    mm, sb = 0, 0
                M4 = sw1 + 2 * sw0 + sb
                for key, val in (("sw1", sw1), ("sw0", sw0), ("M4", M4)):
                    if val > best[key]:
                        best[key] = val
                        wit[key] = {"seq_A": list(seqs[i]), "seq_B": list(seqs[j]),
                                    "sw1": sw1, "sw0": sw0, "sb": sb, "mult_at_1": mm,
                                    "poly": [int(x) for x in D] if all(x.denominator == 1 for x in D) else None}
        rows.append({"k": k, "n_degseq": len(seqs),
                     "max_sw1": best["sw1"], "max_sw0": best["sw0"], "max_M4": best["M4"],
                     "w_sw1": wit["sw1"], "w_sw0": wit["sw0"], "w_M4": wit["M4"]})
        print(f"k={k}: n={len(seqs)}  sw1={best['sw1']}  sw0={best['sw0']}  M4={best['M4']}")
        sys.stdout.flush()
    with open(outdir / "r_k_extra.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["k", "n_degseq", "max_sw1", "max_sw0", "max_M4"])
        w.writeheader()
        for r in rows:
            w.writerow({kk: r[kk] for kk in ["k", "n_degseq", "max_sw1", "max_sw0", "max_M4"]})
    (outdir / "r_k_extra.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    return rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--kmax", type=int, default=8)
    args = ap.parse_args()
    run(args.kmax, HERE)