# -*- coding: utf-8 -*-
"""独立交叉校验：Sturm sw1 vs 有理网格符号变号法（精确有理求值）。"""
from fractions import Fraction
import w5_verify as W

def grid_sign_changes(P, lo=Fraction(1), hi=Fraction(50), step=Fraction(1, 20)):
    """半偏移有理网格上的精确变号数；采样点避开整数/有理节点根。"""
    pts = []
    x = lo + step / 2
    while x <= hi:
        pts.append(x); x += step
    signs = [W._sign(W.eval_at(P, x)) for x in pts]
    cnt = 0
    for i in range(1, len(pts)):
        if signs[i-1] == 0 or signs[i] == 0:
            continue
        if signs[i-1] * signs[i] < 0:
            cnt += 1
    return cnt

def main():
    mism = 0
    total = 0
    for k in range(1, 9):
        seqs = [p for p in W.partitions(2*k, k) if W.eg_graphical(p)]
        for i in range(len(seqs)):
            for j in range(i+1, len(seqs)):
                D = W.d_poly(seqs[i], seqs[j])
                r = W.analyze(D)
                if len(r["Podd"]) == 1 and r["Podd"][0] == 0:
                    continue
                total += 1
                gc = grid_sign_changes(r["Podd"])
                if gc != r["sw1"]:
                    mism += 1
                    print(f"MISMATCH k={k} A={seqs[i]} B={seqs[j]} sturm={r['sw1']} grid={gc} D={W.poly_str(D)}")
    print(f"交叉校验完成：{total} 对，不一致 {mism} 对")

if __name__ == "__main__":
    main()
