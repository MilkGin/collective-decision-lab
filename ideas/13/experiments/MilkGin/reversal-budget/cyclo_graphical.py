#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""验证：实分圆平移族 P_n=(L-1)^2 * M_n(3-L) 的“强制度序列”是否可图（Erdős–Gallai，压缩计频，O(D^2)）。

背景（cost 恒等式）：
  P = Q_B - Q_A = sum_d c_d L^d，c_d = n_B(d) - n_A(d)（d>=1）的唯一约束是 sum_d d c_d = 0。
  给定 P 后最小代价实现（k = cost/4）是取 A 的度序列 a_d = max(-c_d,0)、B 的 b_d = max(c_d,0)，
  两边都 Erdős–Gallai 可图即可直接实现（无补叶 T=0）。
  本脚本只用来确认“下界族是否实时可图”，不修改 cyclo_family.csv（只读）。

用法： python cyclo_graphical.py [nmax]
输出： cyclo_graphical.csv（n,m,cost,k,sw1,graf_A,graf_B,直方图顶点数）
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "upper-bound"))

import r_k_enum as R
import cyclo_family as CF


def blocks_from_counts(counts):
    """counts: degree -> multiplicity（degree>=1）。返回 [(d, cnt)] 按 d 降序。"""
    return sorted(((d, n) for d, n in counts.items() if n > 0), key=lambda t: -t[0])


def eg_graphical_counts(counts):
    """Erdős–Gallai（按频次压缩）。counts: degree -> multiplicity（degree>=1）。"""
    bl = blocks_from_counts(counts)
    if not bl:
        return False, "empty"
    p = sum(c for _, c in bl)
    if any(d < 1 for d, _ in bl):
        return False, "zero_degree"
    if bl[0][0] > p - 1:
        return False, "maxdeg>p-1"
    tot = sum(d * c for d, c in bl)
    if tot % 2:
        return False, "odd_sum"
    # prefix: 前 i 个块（块内高度 d 重复 c 次）的度数和与顶点数
    # 对候选 k（块边界，Tripathi–Vijay 定理：只需查 k 使 d_k > d_{k+1}，含 k=p）
    # 计算：LHS(k)=sum_{i<=k} d_i，RHS(k)=k(k-1)+sum_{i>k} min(d_i,k)
    # 用逐块移动 k 的 O(D^2) 直接算。
    D = len(bl)
    for bi in range(D):
        d, c = bl[bi]
        # 块边界：k = 前 bi+1 个块的累计顶点数
        k = sum(cc for _, cc in bl[:bi + 1])
        lhs = sum(dd * cc for dd, cc in bl[:bi + 1])
        # sum_{i>k} min(d_i, k)
        rem = 0
        for dd, cc in bl[bi + 1:]:
            rem += min(dd, k) * cc
        rhs = k * (k - 1) + rem
        if lhs > rhs:
            return False, f"EG_fail_at_block{bi+1}(deg={d},k={k})"
    return True, "ok"


def check_n(n):
    M = CF.real_cyclo(n)
    u = CF.affine(M, 3, -1)
    P = CF.pmul([1, -2, 1], u)
    m = len(M) - 1
    cost = sum(d * abs(c) for d, c in enumerate(P) if d >= 1)
    # 强制度序列：A 取 max(-c_d,0)（c_d<0 时 A 有 -c_d 个度 d 顶点），B 取 max(c_d,0)
    a_counts = {d: -c for d, c in enumerate(P) if d >= 1 and c < 0}
    b_counts = {d: c for d, c in enumerate(P) if d >= 1 and c > 0}
    okA, whyA = eg_graphical_counts(a_counts)
    okB, whyB = eg_graphical_counts(b_counts)
    return dict(n=n, m=m, cost=cost, k=cost // 4, k_int=(cost % 4 == 0),
                sw1=m, graf_A=okA, graf_B=okB, whyA=whyA, whyB=whyB,
                nA=sum(a_counts.values()), nB=sum(b_counts.values()),
                degP=len(P) - 1)


def main(nmax=71):
    import json
    # 用与 cyclo_family.csv 相同的 n 列表（其中 <= nmax）
    rows = []
    for n in (5, 7, 9, 11, 13, 15, 17, 19, 21, 23, 25, 27, 29, 31, 33, 35, 37, 39, 41,
              43, 45, 47, 49, 51, 53, 55, 57, 59, 61, 63, 65, 67, 69, 71):
        if n > nmax:
            break
        r = check_n(n)
        rows.append(r)
        print(f"n={n:3d} m={r['m']:2d} cost={r['cost']} k={r['k']} k_int={r['k_int']} "
              f"grafA={r['graf_A']}({r['whyA']}) grafB={r['graf_B']}({r['whyB']}) "
              f"nA={r['nA']} nB={r['nB']}")
    out = Path(__file__).resolve().parent / "cyclo_graphical.csv"
    with open(out, "w", encoding="utf-8") as f:
        f.write("n,m,sw1,cost,k,k_int,graf_A,graf_B,whyA,whyB,nA,nB,degP\n")
        for r in rows:
            f.write(f"{r['n']},{r['m']},{r['sw1']},{r['cost']},{r['k']},{r['k_int']},"
                    f"{r['graf_A']},{r['graf_B']},{r['whyA']},{r['whyB']},"
                    f"{r['nA']},{r['nB']},{r['degP']}\n")
    print("wrote", out)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 71)