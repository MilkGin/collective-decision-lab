#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""方向 A 一周门：r(k) 初表（窗口变号数）

模型（PR #12）：固定简单图 F（无孤立点），G_F = K_n - F，每对相邻边一项独立冲击，
冲击不触发的概率为 p。取 p = e^{-a/n}（固定 a>0），令 z=z(a) 为
    log(z/(1+z)) = -a(2+z)
的唯一正解，L(a) = (1+z) e^{-a z}，Q_F(L) = sum_v (L^{deg_F(v)} - 1)。
则 R_{G_F}(e^{-a/n}) 与 R_{G_{F'}}(e^{-a/n}) 之差（除以 F_n(a)）由
    D(L) = Q_{F'}(L) - Q_F(L) + O(n^{-1})
主导（PR #12 定理 1）。L: (0,a_s) -> (1, inf) 严格递减双射，a_s = 0.929314619...

本脚本枚举所有“两张同缺边数 k 的简单图（无孤立点）”的度序列对，
精确（整数/有理数 Sturm 链）统计 D(L) 在 L in (1, inf) 上的变号数：
    r(k) := max_{m(F_A)=m(F_B)=k} #sign changes of Q_{F_B} - Q_{F_A} on (1, inf)
并输出 r(k) 表与见证（witness）。

只用 Python 标准库。用法：
    python r_k_enum.py --kmax 8
"""
import argparse
import csv
import json
import sys
from fractions import Fraction as Fr
from itertools import combinations_with_replacement
from pathlib import Path

HERE = Path(__file__).resolve().parent


# ---------- 度序列枚举 ----------

def partitions(n, max_part=None):
    """n 的非增分拆（每部分 >=1）。"""
    if max_part is None or max_part > n:
        max_part = n
    if n == 0:
        yield ()
        return
    for first in range(min(max_part, n), 0, -1):
        for rest in partitions(n - first, first):
            yield (first,) + rest


def is_graphical(seq):
    """Erdős–Gallai 判定（seq 非增，全部 >=1）。"""
    d = list(seq)
    if not d:
        return False
    if any(x < 1 for x in d):
        return False
    p = len(d)
    if d[0] > p - 1:
        return False
    if sum(d) % 2:
        return False
    # EG: 对每个 t=1..p
    pref = [0]
    for x in d:
        pref.append(pref[-1] + x)
    # 后缀和用于 min(d_i, t)
    for t in range(1, p + 1):
        lhs = pref[t]
        rhs = t * (t - 1)
        for i in range(t, p):
            rhs += min(d[i], t)
        if lhs > rhs:
            return False
    return True


def graphical_sequences(k):
    """所有缺 k 条边、无孤立点的简单图的度序列（非增，取无序对去重）。"""
    out = []
    for seq in partitions(2 * k):
        if is_graphical(seq):
            out.append(seq)
    return out


# ---------- 多项式（低次 -> 高次 的 Fraction 列表） ----------

def _trim(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p


def poly_sub(a, b):
    n = max(len(a), len(b))
    out = [Fr(0)] * n
    for i in range(n):
        x = a[i] if i < len(a) else Fr(0)
        y = b[i] if i < len(b) else Fr(0)
        out[i] = x - y
    return _trim(out)


def poly_deriv(p):
    return _trim([p[i] * i for i in range(1, len(p))])


def poly_divmod(a, b):
    a = _trim(a)
    b = _trim(b)
    if not b:
        raise ZeroDivisionError
    if len(a) < len(b):
        return [], a
    q = [Fr(0)] * (len(a) - len(b) + 1)
    r = list(a)
    while len(r) >= len(b) and r:
        c = r[-1] / b[-1]
        shift = len(r) - len(b)
        q[shift] = c
        for i in range(len(b)):
            r[shift + i] -= c * b[i]
        r = _trim(r)
    return _trim(q), r


def poly_gcd(a, b):
    a = _trim(a)
    b = _trim(b)
    while b:
        _, r = poly_divmod(a, b)
        a, b = b, r
    if a:
        lead = a[-1]
        a = [c / lead for c in a]  # monic
    return a


def poly_eval(p, x):
    v = Fr(0)
    for c in reversed(p):
        v = v * x + c
    return v


def poly_div_exact(a, b):
    q, r = poly_divmod(a, b)
    assert not r, "非整除"
    return q


def sturm_chain(s):
    """s 为无平方因子多项式（Fraction 系数，monic 化）。返回链。"""
    chain = [s]
    d = poly_deriv(s)
    if d:
        chain.append(d)
    while len(chain) >= 2 and chain[-1]:
        _, r = poly_divmod(chain[-2], chain[-1])
        if not r:
            break
        r = [-c for c in r]
        # 归一化：只乘正数，保持 Sturm 链的符号要求（不能因 lead<0 而翻号）
        s = abs(r[-1])
        r = [c / s for c in r]
        chain.append(r)
    return chain


def variations(chain, x):
    vals = []
    for p in chain:
        if not p:
            continue
        v = poly_eval(p, x)
        if v != 0:
            vals.append(1 if v > 0 else -1)
    return sum(1 for i in range(len(vals) - 1) if vals[i] != vals[i + 1])


def shift_to_t(p):
    """把 P(L) 变为 P(1+t)（低次->高次，Fraction 系数）。"""
    n = len(p) - 1
    out = [Fr(0)] * (n + 1)
    for k in range(len(p)):
        c = p[k]
        if c == 0:
            continue
        # c * (1+t)^k
        bk = Fr(1)
        for j in range(k + 1):
            out[j] += c * bk
            bk = bk * (k - j) / (j + 1)
    return _trim(out)


def sign_changes_on_positive(R):
    """R 低次->高次，R(0) != 0。返回 R 在 (0, inf) 的变号数（精确）。"""
    # 无平方因子部分
    g = poly_gcd(R, poly_deriv(R))
    S = poly_div_exact(R, g)
    if len(S) <= 1:
        return 0  # 常值
    # 上界
    lead = S[-1]
    mx = max(abs(c) for c in S[:-1])
    B = Fr(int(abs(mx / lead)) + 3)
    chain = sturm_chain(S)
    # 若链在 B 处有根，则加大对 B 直到无零值
    while any(p and poly_eval(p, B) == 0 for p in chain):
        B += 1
    v0 = variations(chain, Fr(0))
    vB = variations(chain, B)
    total = v0 - vB
    if total <= 0:
        return 0
    # 隔离区间
    stack = [(Fr(0), B, total)]
    intervals = []
    while stack:
        lo, hi, cnt = stack.pop()
        if cnt == 0:
            continue
        if cnt == 1:
            intervals.append((lo, hi))
            continue
        mid = (lo + hi) / 2
        tries = 0
        while poly_eval(S, mid) == 0 or any(p and poly_eval(p, mid) == 0 for p in chain):
            mid = mid + (hi - lo) / 7
            tries += 1
            if tries > 20:
                raise RuntimeError("isolation failed")
        c1 = variations(chain, lo) - variations(chain, mid)
        c2 = variations(chain, mid) - variations(chain, hi)
        assert c1 + c2 == cnt, (c1, c2, cnt)
        stack.append((lo, mid, c1))
        stack.append((mid, hi, c2))
    intervals.sort()
    # 逐区间右侧取点判号
    pts = [Fr(0)] + [hi for _, hi in intervals]
    signs = []
    for x in pts:
        v = poly_eval(R, x)
        if v == 0:
            # 偶然踩到根：稍微挪一点（仍在区间右侧、下一区间之前）
            x2 = x + Fr(1, 10**6)
            v = poly_eval(R, x2)
            while v == 0:
                x2 += Fr(1, 10**6)
                v = poly_eval(R, x2)
        signs.append(1 if v > 0 else -1)
    return sum(1 for i in range(len(signs) - 1) if signs[i] != signs[i + 1])


def sign_changes_above_one(P):
    """P(L) 的系数（低次->高次，Fraction/int）。返回 P 在 L in (1, inf) 的变号数。"""
    P = _trim([Fr(c) for c in P])
    if not P:
        return 0
    R = shift_to_t(P)  # R(t) = P(1+t)
    # 去掉 t=0 处的根：除以 t^m
    m = 0
    while R and R[0] == 0:
        R = R[1:]
        m += 1
    if not R:
        return 0
    return sign_changes_on_positive(R)


# ---------- Q_F 与主流程 ----------

def q_poly(seq):
    """Q_F(L) = sum_v (L^{deg v} - 1)，低次->高次。"""
    mx = seq[0]
    c = [0] * (mx + 1)
    for d in seq:
        c[d] += 1
    c[0] = -len(seq)
    return c


def poly_str(c):
    terms = []
    for i in range(len(c) - 1, -1, -1):
        if c[i]:
            if i == 0:
                terms.append(f"{c[i]:+d}")
            elif i == 1:
                terms.append(f"{c[i]:+d}L")
            else:
                terms.append(f"{c[i]:+d}L^{i}")
    return "".join(terms) if terms else "0"


def run(kmax, outdir):
    rows = []
    for k in range(1, kmax + 1):
        seqs = graphical_sequences(k)
        qs = [q_poly(s) for s in seqs]
        best = -1
        best_pairs = []
        n_pairs = 0
        for i in range(len(seqs)):
            for j in range(i, len(seqs)):
                n_pairs += 1
                D = poly_sub([Fr(x) for x in qs[j]], [Fr(x) for x in qs[i]])
                sc = sign_changes_above_one(D)
                if sc > best:
                    best = sc
                    best_pairs = [(i, j, sc)]
                elif sc == best and len(best_pairs) < 25:
                    best_pairs.append((i, j, sc))
        rows.append({
            "k": k,
            "n_degseq": len(seqs),
            "n_pairs": n_pairs,
            "max_sign_changes": best,
            "witness": [
                {
                    "seq_A": "".join(f"{d}" for d in seqs[i]) if False else list(seqs[i]),
                    "seq_B": list(seqs[j]),
                    "sign_changes": sc,
                    "c1_A": sum(1 for x in seqs[i] if x == 1),
                    "c1_B": sum(1 for x in seqs[j] if x == 1),
                    "c2_A": sum(1 for x in seqs[i] if x == 2),
                    "c2_B": sum(1 for x in seqs[j] if x == 2),
                    "c3_A": sum(1 for x in seqs[i] if x == 3),
                    "c3_B": sum(1 for x in seqs[j] if x == 3),
                }
                for i, j, sc in best_pairs[:6]
            ],
            "n_degseq_list": None,
        })
        print(f"k={k}: 度序列 {len(seqs)} 个, 无序对 {n_pairs}, max sign changes = {best}")
        sys.stdout.flush()

    # csv
    csv_path = outdir / "r_k_table.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["k", "n_degseq", "n_pairs", "max_sign_changes"])
        w.writeheader()
        for r in rows:
            w.writerow({kk: r[kk] for kk in ["k", "n_degseq", "n_pairs", "max_sign_changes"]})

    js = outdir / "r_k_detail.json"
    js.write_text(json.dumps({
        "definition": "r_window(k) := max over pairs (F_A,F_B), m(A)=m(B)=k of #sign changes of Q_B(L)-Q_A(L) on L in (1,inf); Q_F(L)=sum_{v in W}(L^{deg_F(v)}-1), F simple with no isolated vertices",
        "kmax": kmax,
        "rows": [{kk: vv for kk, vv in r.items() if kk != "n_degseq_list"} for r in rows],
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    return rows, csv_path, js


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kmax", type=int, default=8)
    ap.add_argument("--outdir", default=str(HERE))
    args = ap.parse_args()
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    run(args.kmax, outdir)


if __name__ == "__main__":
    main()