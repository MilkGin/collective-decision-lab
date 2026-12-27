# -*- coding: utf-8 -*-
"""定位 (0,1) 内根的精确位置，判断是否在 (L_min,1) 内，L_min≈0.97479756。"""
from fractions import Fraction
from decimal import Decimal, getcontext
import w5_verify as W

getcontext().prec = 30
L_MIN = Decimal("0.97479756")
GRID = [Fraction(i, 200) for i in range(0, 201)]

def isolate_root(P):
    """返回 (Decimal 近似根, 所在网格区间端点)。处理 0 边界根。"""
    signs = [W._sign(W.eval_at(P, x)) for x in GRID]
    for i in range(1, len(GRID)):
        a, b = GRID[i - 1], GRID[i]
        sa, sb = signs[i - 1], signs[i]
        if sa == 0 and sb == 0:
            continue
        if sa == 0:  # 根在左端点
            return Decimal(a.numerator) / Decimal(a.denominator), (a, b)
        if sa * sb < 0:
            lo, hi, slo, shi = a, b, sa, sb
            for _ in range(60):
                mid = (lo + hi) / 2
                sm = W._sign(W.eval_at(P, mid))
                if sm == 0:
                    return Decimal(mid.numerator) / Decimal(mid.denominator), (lo, hi)
                if slo * sm < 0:
                    hi, shi = mid, sm
                else:
                    lo, slo = mid, sm
            dec = (Decimal(lo.numerator) / Decimal(lo.denominator) +
                   Decimal(hi.numerator) / Decimal(hi.denominator)) / 2
            return dec, (lo, hi)
    return None, (None, None)

def main():
    overall_max = Decimal("0")
    for k in range(1, 9):
        seqs = [p for p in W.partitions(2 * k, k) if W.eg_graphical(p)]
        hits = []
        for i in range(len(seqs)):
            for j in range(i + 1, len(seqs)):
                D = W.d_poly(seqs[i], seqs[j])
                r = W.analyze(D)
                if r["sw01"] > 0:
                    dec, iv = isolate_root(r["Podd"])
                    hits.append((seqs[i], seqs[j], D, r, dec, iv))
                    if dec is not None and dec > overall_max:
                        overall_max = dec
        maxr = max((h[4] for h in hits if h[4] is not None), default=None)
        near = [h for h in hits if h[4] is not None and h[4] > Decimal("0.9")]
        print(f"\nk={k}: (0,1) 内有根的对数 = {len(hits)}，区间内最大根 ≈ {maxr}")
        for A, B, D, r, dec, iv in near:
            where = "在 (L_min,1) 内 -> swL=1" if dec > L_MIN else "在 (0,L_min) -> 不计 swL"
            print(f"  接近 1: A={list(A)} B={list(B)} D={W.poly_str(D)} root≈{dec}  {where}")
    print(f"\n全部 (0,1) 根的最大值 ≈ {overall_max} ；L_min ≈ {L_MIN}")
    print("结论:", "存在根 > L_min" if overall_max > L_MIN else "所有根均 < L_min，swL=0")

if __name__ == "__main__":
    main()
