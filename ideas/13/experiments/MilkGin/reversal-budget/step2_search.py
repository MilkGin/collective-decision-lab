#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""方向 A 第 2 步附图：启发式搜索“m 次变号所需的最小 cost(P)”。

P(L) = (L-1)^2 H(L), H in Z[L]; cost(P) = sum_d d |c_d|; k_minus = cost/4。
对 m=1,2,3（也许 4）做随机爬山/模拟退火，报告找到的最小 cost 与多项式。
仅为启发式（非穷举），用来判断 cost_min(m) 的增长是多项式、指数还是阶乘级。
用法： python step2_search.py --m 3 --secs 40
"""
import argparse
import json
import random
import sys
import time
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


def sc_of_H(H):
    P = R._trim([Fr(x) for x in pmul([1, -2, 1], H)])
    if not P:
        return 0
    if P[-1] == 0:
        return 0
    return R.sign_changes_above_one(P)


def search(m, secs, seed, maxdeg=8):
    rng = random.Random(seed)
    best = None  # (cost, H)
    t0 = time.time()
    while time.time() - t0 < secs:
        # 起始：自然族 (L-1)^2 prod(L-j) 或随机
        if rng.random() < 0.4:
            H = [1]
            for j in rng.sample(range(2, 2 + m + 2), m):
                H = pmul(H, [-j, 1])
        else:
            deg = rng.randint(max(1, m), maxdeg)
            H = [rng.randint(-6, 6) for _ in range(deg + 1)]
            if H[-1] == 0:
                H[-1] = rng.choice([-1, 1])
        cur_sc = sc_of_H(H)
        cur_cost = cost(pmul([1, -2, 1], H))
        cur_score = (cur_sc == m, -cur_cost if cur_sc >= m else cur_sc)
        for _ in range(4000):
            if time.time() - t0 > secs:
                break
            cand = list(H)
            op = rng.random()
            if op < 0.5:
                i = rng.randrange(len(cand))
                cand[i] += rng.choice([-2, -1, 1, 2])
            elif op < 0.8:
                if len(cand) < maxdeg + 1:
                    cand.append(rng.choice([-2, -1, 1, 2]))
                else:
                    continue
            else:
                if len(cand) > 2:
                    cand.pop(0)
                else:
                    continue
            if not any(cand):
                continue
            s = sc_of_H(cand)
            c = cost(pmul([1, -2, 1], cand))
            accept = False
            if s > cur_sc:
                accept = True
            elif s == cur_sc:
                if s == m:
                    accept = c <= cur_cost or rng.random() < 0.05
                else:
                    accept = c <= cur_cost or rng.random() < 0.2
            elif rng.random() < 0.01:
                accept = True
            if accept:
                H, cur_sc, cur_cost = cand, s, c
                if s == m and (best is None or c < best[0]):
                    best = (c, list(H))
        # end inner
    if best:
        c, H = best
        P = pmul([1, -2, 1], H)
        return {"m": m, "min_cost": c, "k_minus": c // 4, "H": H, "P": P,
                "sc": sc_of_H(H), "deg_P": len(P) - 1}
    return {"m": m, "min_cost": None}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--m", type=int, default=3)
    ap.add_argument("--secs", type=float, default=30)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--maxdeg", type=int, default=8)
    a = ap.parse_args()
    res = search(a.m, a.secs, a.seed, a.maxdeg)
    print(json.dumps(res, ensure_ascii=False))
    out = HERE / f"step2_search_m{a.m}.json"
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()