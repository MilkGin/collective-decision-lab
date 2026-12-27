#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""方向 A 任务 3：系数空间穷举 R(k)。

定义（与 REPORT.md / r_k_valid.py 口径一致）：
  P(L) = Q_{F_B}(L) - Q_{F_A}(L) = Σ_{d≥0} c_d L^d。
  r(k) := max sw1 over 可实现 k 边 pair（真值）；
  R(k) := max sw1 over 所有 cost(P) ≤ 4k 的整系数 P（放松可图性，r(k) 的上界）。
  sw1(P) = P 在 L∈(1,∞) 的变号数（精确 Sturm 链，复用 ..\\r_k_enum.py）。

枚举口径（与 upper-bound\\dp_count.py / enum_search.py 对齐）：
  - 自由系数 c_d（d≥1）；c_0 = -Σ_{d≥1} c_d 由 P(1)=0 自动定出，不参与 cost。
  - 约束仅一条：Σ_{d≥1} d c_d = 0（P'(1)=0）；cost(P)=Σ_{d≥1} d|c_d| ≤ C；deg ≤ C。
    （任务书曾写 Σ_{d≥1} c_d=0，已更正：该条与见证 P=[2,-5,4,-1] 矛盾，
    其 Σ_{d≥1} c_d = -2，故不施加。）
  - 规范化：最高次非零系数 > 0（P 与 -P 的 sw1 相同，互为镜像）。

快筛：Descartes 上界 V。R(t)=P(1+t) 的系数 b_j = P^{(j)}(1)/j! = S_j，
  S_j = Σ_{d≥j} c_d binom(d,j)；S_0=S_1=0 已由约束保证。
  b_2..b_D 非零项的符号变号数 V 是 (0,∞) 正根数（因而也是 sw1）的上界。
  V ≤ 当前最好则跳过 Sturm。

只用 Python 3.12 标准库。用法：
  python enum_cost.py --selftest
  python enum_cost.py --compare
  python enum_cost.py --crosscheck
  python enum_cost.py --run 13,14,15,16
"""
import argparse
import csv
import json
import sys
import time
from fractions import Fraction as Fr
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent
sys.path.insert(0, str(PARENT))
import r_k_enum as R  # noqa: E402  复用 Sturm 链 / EG 判定

MAXC = 80

# ---------- 组合数表 ----------

_BINOM = [[1]]
for _n in range(1, MAXC + 1):
    _prev = _BINOM[-1]
    _row = [1] * (_n + 1)
    for _k in range(1, _n):
        _row[_k] = _prev[_k - 1] + _prev[_k]
    _BINOM.append(_row)


def binom(n, k):
    if k < 0 or k > n:
        return 0
    return _BINOM[n][k]


# ---------- 多项式层面的量 ----------

def cost_of(P):
    return sum(d * abs(x) for d, x in enumerate(P) if d >= 1)


def trim(P):
    P = list(P)
    while len(P) > 1 and P[-1] == 0:
        P.pop()
    return P


def descartes_V(P):
    """R(t)=P(1+t) 系数 b_j=S_j 的 Descartes 变号上界（j=2..D，跳过零）。"""
    D = len(P) - 1
    prev = 0
    V = 0
    for j in range(2, D + 1):
        s = 0
        for d in range(j, D + 1):
            if P[d]:
                s += P[d] * binom(d, j)
        if s == 0:
            continue
        sg = 1 if s > 0 else -1
        if prev != 0 and sg != prev:
            V += 1
        prev = sg
    return V


def sw1_exact(P):
    return R.sign_changes_above_one([Fr(x) for x in P])


# ---------- DFS 枚举 ----------

def enumerate_C(C, best_hint=0, witness_cap=20, time_budget=None):
    """枚举 cost≤C 的多项式（约束仅 Σ d c_d=0），求 max sw1。返回结果 dict。

    不落地全量多项式：叶子只算便宜的 Descartes 上界 V，V>best 才跑 Sturm。
    规范化：最高次非零系数 > 0（P 与 -P 镜像，sw1 相同）。
    """
    coeff = [0] * (C + 1)  # index 1..C
    n_sturm = 0
    best = best_hint
    witnesses = []
    V_dist = {}
    t0 = time.time()
    timed_out = False
    nodes = 0

    def leaf_eval():
        nonlocal n_sturm, best, timed_out
        # 找最高次非零项（body = coeff[1..C]）
        deg = 0
        sbody = 0
        has = False
        for d in range(C, 0, -1):
            x = coeff[d]
            if x:
                if deg == 0:
                    deg = d
                sbody += x
                has = True
        if not has:
            return
        # sw1 ≤ deg-2（(L-1)^2 已占两根）
        if deg - 2 <= best:
            return
        body = coeff[1:]
        P = [-sbody] + body
        V = descartes_V(P)
        V_dist[V] = V_dist.get(V, 0) + 1
        if V <= best:
            return
        n_sturm += 1
        sw1 = sw1_exact(P)
        if sw1 > best:
            best = sw1
            witnesses.clear()
            witnesses.append({"P": P, "cost": cost_of(P), "V": V, "sw1": sw1})
        elif sw1 == best and len(witnesses) < witness_cap:
            witnesses.append({"P": P, "cost": cost_of(P), "V": V, "sw1": sw1})

    def dfs(d, s1, spent):
        nonlocal timed_out, nodes
        nodes += 1
        if nodes & 255 == 0 and time_budget is not None and not timed_out \
                and time.time() - t0 > time_budget:
            timed_out = True
            return
        if d > C:
            if s1 == 0:
                leaf_eval()
            return
        rem = C - spent
        if abs(s1) > rem:
            return
        maxc = rem // d
        for c in range(-maxc, maxc + 1):
            coeff[d] = c
            dfs(d + 1, s1 + d * c, spent + d * abs(c))
        coeff[d] = 0

    dfs(1, 0, 0)

    return {
        "C": C,
        "n_sturm": n_sturm,
        "R": best,
        "V_dist": dict(sorted(V_dist.items())),
        "witnesses": witnesses,
        "timed_out": timed_out,
        "nodes": nodes,
        "secs": round(time.time() - t0, 3),
    }


# ---------- 可图性（Erdős–Gallai）检查 ----------

def forced_seqs(P):
    """引理 3 强制度序列：A=正系数侧，B=负系数侧（非增 tuple，不含叶子）。"""
    A, B = [], []
    for d in range(len(P) - 1, 0, -1):
        if P[d] > 0:
            A += [d] * P[d]
        elif P[d] < 0:
            B += [d] * (-P[d])
    return tuple(sorted(A, reverse=True)), tuple(sorted(B, reverse=True))


def min_T(seqA, seqB, Tmax):
    """找最小偶数 T（两边各加 T 个叶子）使两序列都可图；找不到返回 None。"""
    for T in range(0, Tmax + 1, 2):
        AA = tuple(sorted(list(seqA) + [1] * T, reverse=True))
        BB = tuple(sorted(list(seqB) + [1] * T, reverse=True))
        if R.is_graphical(AA) and R.is_graphical(BB):
            return T
    return None


def realizability(P, k_budget):
    """对给定 P 做可图性判定。返回 dict。k_budget 为预算 k。"""
    cost = cost_of(P)
    seqA, seqB = forced_seqs(P)
    T0 = min_T(seqA, seqB, 0)
    T_min = min_T(seqA, seqB, 4 * k_budget + 2)
    k_cost4 = cost // 4
    if T_min is None:
        k_actual = None
        realizable = False
    else:
        k_actual = k_cost4 + T_min // 2
        realizable = k_actual <= k_budget
    return {
        "cost": cost,
        "k_cost4": k_cost4,
        "T0_graphical": T0 == 0,
        "T_min": T_min,
        "k_actual": k_actual,
        "realizable_in_budget": realizable,
        "seqA": list(seqA),
        "seqB": list(seqB),
    }


# ---------- 小例核对 ----------

def check_small():
    cases = [
        ([2, -5, 4, -1], 1, "k=4 见证 P=[2,-5,4,-1]"),
        ([-4, 9, -4, -2, -1, 3, -1], 2, "k=12 见证 P=[-4,9,-4,-2,-1,3,-1]"),
        ([1, -3, 3, -1], 0, "k=3 M4v 见证 P=[1,-3,3,-1]"),
    ]
    ok = True
    for poly, expect, name in cases:
        got = sw1_exact(trim(poly))
        flag = "OK" if got == expect else "FAIL"
        if got != expect:
            ok = False
        print(f"  [{flag}] {name} -> {got} (expect {expect})")
    for poly, _, name in cases:
        s1 = sum(d * poly[d] for d in range(1, len(poly)))
        p1 = poly[0] + sum(poly[d] for d in range(1, len(poly)))
        cost = cost_of(poly)
        flag = "OK" if s1 == 0 and p1 == 0 else "FAIL"
        if s1 != 0 or p1 != 0:
            ok = False
        print(f"  [{flag}] {name}: Σd c_d={s1}, P(1)={p1}, cost={cost}")
    return ok


# ---------- 与 r_k_valid.json 对照 ----------

def load_valid():
    return json.loads((PARENT / "r_k_valid.json").read_text(encoding="utf-8"))["rows"]


def compare_valid(kmax=12, verbose=True):
    rows = load_valid()
    out = []
    for row in rows:
        k = row["k"]
        if k > kmax:
            break
        C = 4 * k
        t0 = time.time()
        res = enumerate_C(C, best_hint=row["max_sw1"])
        secs = time.time() - t0
        rk = row["max_sw1"]
        Rk = res["R"]
        rec = {
            "k": k, "C": C, "r(k)": rk, "R(k)": Rk,
            "n_sturm": res["n_sturm"],
            "secs": round(secs, 3), "gap": Rk - rk,
            "witnesses": res["witnesses"],
        }
        if Rk > rk:
            extra = []
            for w in res["witnesses"]:
                if w["sw1"] > rk:
                    extra.append({"witness": w, **realizability(w["P"], k)})
            rec["gap_cases"] = extra
        out.append(rec)
        if verbose:
            print(f"k={k:2d} C={C:2d} r={rk} R={Rk} sturm={res['n_sturm']:5d} "
                  f"{secs:6.2f}s gap={rec['gap']}", flush=True)
    return out


# ---------- pair 穷举子集交叉核对（k≤8） ----------

def crosscheck_pair_subset(kmax=8):
    """度序列 pair 穷举出现过的每个 P，核对约束（仅 Σd c_d=0）与成本预算。"""
    problems = []
    checked = 0
    for k in range(1, kmax + 1):
        seqs = R.graphical_sequences(k)
        qs = [R.q_poly(s) for s in seqs]
        for i in range(len(seqs)):
            for j in range(i, len(seqs)):
                D = R.poly_sub([Fr(x) for x in qs[j]], [Fr(x) for x in qs[i]])
                if not D:
                    continue
                P = tuple(int(x) for x in trim(D))
                s1 = sum(d * P[d] for d in range(1, len(P)))
                p1 = P[0] + sum(P[d] for d in range(1, len(P)))
                cost = cost_of(P)
                seqA, seqB = forced_seqs(P)
                WA, WB = sum(seqA), sum(seqB)
                sw1 = sw1_exact(P)
                checked += 1
                ok = (s1 == 0 and p1 == 0 and cost <= 4 * k and WA == WB)
                if not ok:
                    problems.append({"k": k, "P": list(P), "s1": s1, "p1": p1,
                                     "cost": cost, "WA": WA, "WB": WB, "sw1": sw1})
    return {"checked": checked, "problems": problems}


# ---------- CLI ----------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--compare", action="store_true")
    ap.add_argument("--crosscheck", action="store_true")
    ap.add_argument("--run", help="k 列表，逗号分隔，如 13,14,15,16")
    ap.add_argument("--kmax", type=int, default=12)
    ap.add_argument("--time-budget", type=float, default=None, help="单 C 秒数上限")
    ap.add_argument("--out", default=str(HERE))
    args = ap.parse_args()

    outdir = Path(args.out)
    outdir.mkdir(parents=True, exist_ok=True)

    if args.selftest:
        print("小例核对：")
        ok = check_small()
        print("self-test", "OK" if ok else "FAIL")
        sys.exit(0 if ok else 1)

    if args.compare:
        res = compare_valid(args.kmax)
        (outdir / "compare_valid.json").write_text(
            json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        with open(outdir / "compare_valid.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["k", "C", "r(k)", "R(k)", "gap", "n_sturm", "secs"])
            for r in res:
                w.writerow([r["k"], r["C"], r["r(k)"], r["R(k)"], r["gap"],
                            r["n_sturm"], r["secs"]])
        print("wrote compare_valid.json / compare_valid.csv")

    if args.crosscheck:
        cc = crosscheck_pair_subset(8)
        (outdir / "crosscheck_subset.json").write_text(
            json.dumps(cc, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"crosscheck: checked={cc['checked']} problems={len(cc['problems'])}")

    if args.run:
        ks = [int(x) for x in args.run.split(",") if x.strip()]
        rows = []
        full = {}
        for k in ks:
            C = 4 * k
            res = enumerate_C(C, best_hint=2 if k >= 12 else 0,
                              time_budget=args.time_budget)
            for w in res["witnesses"]:
                w["realizability"] = realizability(w["P"], k)
            row = {"k": k, "C": C, "R(k)": res["R"],
                   "n_sturm": res["n_sturm"], "secs": res["secs"],
                   "timed_out": res["timed_out"],
                   "V_dist": res["V_dist"], "witnesses": res["witnesses"]}
            rows.append(row)
            full[k] = row
            print(f"k={k} C={C} R={res['R']} sturm={res['n_sturm']} "
                  f"{res['secs']:.2f}s timeout={res['timed_out']}", flush=True)
        (outdir / "enum_results.json").write_text(
            json.dumps(full, ensure_ascii=False, indent=1), encoding="utf-8")
        with open(outdir / "enum_results.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["k", "C", "R(k)", "n_sturm", "secs", "timed_out"])
            for r in rows:
                w.writerow([r["k"], r["C"], r["R(k)"], r["n_sturm"],
                            r["secs"], r["timed_out"]])
        print("wrote enum_results.json / enum_results.csv")


if __name__ == "__main__":
    main()
