#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""V(1) 路线的对照族 W_m：W_m(t)=sum_{k=0}^m (-1)^k t^k，G(L)=W_m(L-1)，P=(L-1)^2 G。

性质：S_j=P^{(j)}(1)/j! 即 G 在 t=0 的 Taylor 系数，交错 ⇒ V(1)=m；
实测 sw1 只取 0/1。cost 序列与主控补充事实 C 一致。
"""
import sys
from fractions import Fraction as Fr
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import r_k_enum as R


def pmul(a, b):
    o = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            o[i + j] += x * y
    return o


def main():
    rows = []
    for m in range(1, 9):
        W = [(-1) ** k for k in range(m + 1)]
        G = [0]
        for c in reversed(W):
            G = pmul(G, [-1, 1])
            G[0] += c
        P = pmul([1, -2, 1], G)
        cost = sum(d * abs(x) for d, x in enumerate(P) if d >= 1)
        sw = R.sign_changes_above_one([Fr(x) for x in P])
        rows.append({"m": m, "cost": cost, "sw1": sw, "V1": m, "P": P})
        print(f"m={m} cost={cost:5d} sw1={sw} V(1)={m}")
    import json
    (HERE / "wm_family.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
