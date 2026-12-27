#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""方向 A 一周门（修正口径）：
L(a) 在 a>a_s 时不是单射：它先降到 L_min≈0.97479756（a≈1.4487）再回到 1。
因此 a∈(0,∞) 能取到的 L 只有 [L_min, 1) ∪ {1} ∪ (1,∞)，且 (L_min,1) 被取两次。
定义：
  sw1  = D 在 L∈(1,∞) 的变号数            （PR#12 定理 4 的窗口）
  sb   = D 在 L=1 处根重数为奇数（跨 a_s 变号）
  swL  = D 在 L∈(L_min,1) 的变号数（只计真能取到的部分）
  M4v  = sw1 + sb + 2*swL                  （a∈(0,∞) 上 D(L(a)) 的变号数）
"""
import argparse
import json
import sys
from fractions import Fraction as Fr
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import r_k_enum as R

LMIN_NUM = 97479  # alpha = 0.97479（略低于真 L_min≈0.97479756，做敏感性时会检查）
LMIN_DEN = 100000


def mult_at_one(P):
    cur = R._trim([Fr(c) for c in P])
    m = 0
    while True:
        if R.poly_eval(cur, Fr(1)) != 0:
            return m
        m += 1
        cur = R.poly_deriv(cur)
        if not cur:
            return m


def div_by_Lm1_pow(P, m):
    """精确除以 (L-1)^m。"""
    cur = R._trim([Fr(c) for c in P])
    div = [Fr(-1), Fr(1)]
    for _ in range(m):
        cur, r = R.poly_divmod(cur, div)
        assert not r, "div failed"
    return cur


def sign_changes_on_alpha_to_one(P, alpha):
    """P (不含 (L-1) 因子) 在 L∈(alpha,1) 的变号数。Möbius: L=(alpha+u)/(1+u), u∈(0,inf)."""
    H = R._trim([Fr(c) for c in P])
    if not H:
        return 0
    d = len(H) - 1
    # Q(u) = sum_j h_j (alpha+u)^j (1+u)^{d-j}
    def pow_poly(c0, c1, deg):
        # (c0 + c1*u)^deg
        out = [Fr(1)]
        for _ in range(deg):
            nxt = [Fr(0)] * (len(out) + 1)
            for i, v in enumerate(out):
                nxt[i] += v * c0
                nxt[i + 1] += v * c1
            out = nxt
        return out
    def mul(a, b):
        out = [Fr(0)] * (len(a) + len(b) - 1)
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                out[i + j] += x * y
        return out
    Q = [Fr(0)] * (d + 1)
    for j, h in enumerate(H):
        if h == 0:
            continue
        term = mul(pow_poly(alpha, Fr(1), j), pow_poly(Fr(1), Fr(1), d - j))
        for i, v in enumerate(term):
            Q[i] += h * v
    Q = R._trim(Q)
    while Q and Q[0] == 0:
        Q = Q[1:]
    if not Q:
        return 0
    return R.sign_changes_on_positive(Q)


def run(kmax, alpha):
    rows = []
    for k in range(1, kmax + 1):
        seqs = R.graphical_sequences(k)
        qs = [R.q_poly(s) for s in seqs]
        best = {"sw1": -1, "M4v": -1, "swL": -1, "sb": -1}
        wit = {"sw1": None, "M4v": None, "swL": None, "sb": None}
        for i in range(len(seqs)):
            for j in range(i, len(seqs)):
                D = R.poly_sub([Fr(x) for x in qs[j]], [Fr(x) for x in qs[i]])
                if not D:
                    sw1 = swL = sb = M4v = 0
                else:
                    sw1 = R.sign_changes_above_one(D)
                    m = mult_at_one(D)
                    sb = 1 if m % 2 == 1 else 0
                    H = div_by_Lm1_pow(D, m)
                    swL = sign_changes_on_alpha_to_one(H, alpha)
                    M4v = sw1 + sb + 2 * swL
                rec = {"seq_A": list(seqs[i]), "seq_B": list(seqs[j]), "sw1": sw1, "sb": sb,
                       "swL": swL, "M4v": M4v, "mult1": m if D else 0,
                       "poly": [int(x) for x in D] if D and all(x.denominator == 1 for x in D) else None}
                for key, val in (("sw1", sw1), ("M4v", M4v), ("swL", swL), ("sb", sb)):
                    if val > best[key]:
                        best[key] = val
                        wit[key] = rec
        rows.append({"k": k, "n_degseq": len(seqs), "max_sw1": best["sw1"],
                     "max_swL": best["swL"], "max_sb": best["sb"], "max_M4v": best["M4v"],
                     "wit_sw1": wit["sw1"], "wit_M4v": wit["M4v"]})
        print(f"k={k}: n={len(seqs)}  sw1={best['sw1']}  sb<= {best['sb']}  swL={best['swL']}  M4v={best['M4v']}")
        sys.stdout.flush()
    (HERE / "r_k_valid.json").write_text(json.dumps({"alpha": str(alpha), "rows": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    return rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--kmax", type=int, default=8)
    ap.add_argument("--alpha", default=f"{LMIN_NUM}/{LMIN_DEN}")
    a = ap.parse_args()
    num, den = a.alpha.split("/")
    run(a.kmax, Fr(int(num), int(den)))