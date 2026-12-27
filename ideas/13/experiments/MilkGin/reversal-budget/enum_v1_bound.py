#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""V(1)（Taylor 系数变号数，Budan–Fourier/Descartes 上界）随 cost 上界 C 的最大值。

P = (L−1)² G，写 P(1+t) = t² G(1+t) = t² Σ g_k t^k；
V(1) = #k 使 g_k 序列变号 = G(1+t) 系数序列的变号数；
sw1(P) ≤ V(1)（Budan–Fourier，因 P^{(j)}(1) 的符号 = g 的符号 且 ∞ 处 V=0）。

问题：V(1) 本身是否 ≤ O(log C)？（若是，上界只需证 V(1)；比 sw1 容易）
枚举所有 P：c_1..c_C ∈ Z，Σ d c_d = 0，Σ d|c_d| ≤ C，c_0 = −Σ c_d。
"""
import sys
from fractions import Fraction as Fr
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def taylor_variations(P):
    """P low->high 整数列表；返回 V(1) = P(1+t)/t² 的系数序列（去掉前导零）变号数。"""
    # P(1+t) coefficients b_j = sum_{d>=j} C(d,j) p_d
    D = len(P) - 1
    b = [0] * (D + 1)
    # Horner shift: compute via repeated synthetic division by t: b_j = sum_{d>=j} C(d,j) p_d
    for j in range(D + 1):
        s = 0
        binom = 1
        for d in range(j, D + 1):
            s += P[d] * binom
            # C(d+1,j) = C(d,j)*(d+1)/(d+1-j)
            binom = binom * (d + 1) // (d + 1 - j)
        b[j] = s
    # assert b[0]==0 and b[1]==0 for P(1)=P'(1)=0
    seq = [x for x in b[2:] if x != 0]
    var = sum(1 for i in range(len(seq) - 1) if (seq[i] > 0) != (seq[i + 1] > 0))
    return var


def enum_maxV(C, depth_limit=None):
    maxV = 0
    arg = None
    cnt = 0
    # DFS over d from C down to 1: c_d range limited by budget
    def rec(d, w, s1, cur):
        nonlocal maxV, arg, cnt
        if d == 0:
            if w > 0 and s1 == 0:
                cnt += 1
                P = [-sum(cur) + 0] + cur  # c_0 = -sum
                # careful: cur low->high for c_1..c_C
                v = taylor_variations(P)
                if v > maxV:
                    maxV = v
                    arg = list(P)
            return
        m = (C - w) // d
        for k in range(-m, m + 1):
            # remaining constraint: |s1 + d*k| <= remaining weight budget (crude prune)
            rem = C - w - d * abs(k)
            if abs(s1 + d * k) > rem * 1:  # loose; but s1 must be cancelable within remaining weights (each <= d-1)
                pass
            cur.append(k)
            rec(d - 1, w + d * abs(k), s1 + d * k, cur)
            cur.pop()

    # full brute force DFS is too slow naive; use DP over d descending? simpler: ascend with
    # budget and enumerate via generating states...
    return None


def main():
    print("placeholder")


if __name__ == "__main__":
    main()