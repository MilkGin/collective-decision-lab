#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DP 计数：满足 P(1)=P'(1)=0、cost(P) <= C 的整系数多项式个数（不含零多项式）。

口径（与主任务及已核验见证一致）：
- P(L) = sum_{d>=0} c_d L^d，c_0 = -sum_{d>=1} c_d（由 P(1)=0 决定，不计入 cost）。
- cost(P) = sum_{d>=1} d |c_d|。
- 约束：P'(1)=sum_{d>=1} d c_d = 0；P(1)=0 由 c0 的定义自动满足。
  （任务书“sum_{d>=1} c_d=0”一条与见证 P=[2,-5,4,-1] 矛盾：该见证
   sum_{d>=1} c_d = -2，故实际只施加两个求值条件。）
- deg <= C（cost 自动蕴含 d <= C）。
- 规范化：固定最高次非零系数 > 0（P 与 -P 的 sw1 相同，互为镜像）；
  计数口径同时给“含镜像”和“规范化后”两列。

只用标准库。用法：
    python dp_count.py --Cs 8 16 24 32 40 48 56 64
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def dp_counts(C: int):
    """返回 dict: exact_cost -> 满足约束的多项式个数（未规范化，含镜像，含零多项式）。

    DP 状态: (s2, cost) -> 个数；s2=sum d c_d。
    """
    state = {(0, 0): 1}
    for d in range(1, C + 1):
        new = defaultdict(int)
        maxc = C // d
        for (s2, cost), n in state.items():
            # c=0
            new[(s2, cost)] += n
            for c in range(1, maxc + 1):
                w = d * c
                if cost + w > C:
                    break
                for sign in (1, -1):
                    new[(s2 + sign * d * c, cost + w)] += n
        state = new
    exact = defaultdict(int)
    for (s2, cost), n in state.items():
        if s2 == 0:
            exact[cost] += n
    return exact


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--Cs", type=int, nargs="+", default=[8, 16, 24, 32, 40, 48, 56, 64])
    args = ap.parse_args()

    rows = []
    detail = {}
    for C in args.Cs:
        exact = dp_counts(C)
        # 含零多项式：cost=0 那一项（零向量）
        total_with_zero = sum(exact.values())
        total = total_with_zero - 1  # 去掉零多项式
        # 规范化后（最高次系数 > 0）：每个非零类 P, -P 各算一次，故 /2
        rows.append({
            "C": C,
            "n_polynomials_signed": total,
            "n_polynomials_normalized": total // 2,
            "min_nonzero_cost": min((c for c in exact if c > 0), default=None),
        })
        detail[C] = {str(k): v for k, v in sorted(exact.items())}
        print(f"C={C:3d}  signed={total:10d}  normalized={total//2:10d}  "
              f"min_cost={rows[-1]['min_nonzero_cost']}")

    out_csv = HERE / "enum_count.csv"
    with open(out_csv, "w", encoding="utf-8") as f:
        f.write("C,n_polynomials_signed,n_polynomials_normalized,min_nonzero_cost\n")
        for r in rows:
            f.write(f"{r['C']},{r['n_polynomials_signed']},{r['n_polynomials_normalized']},"
                    f"{r['min_nonzero_cost']}\n")
    (HERE / "enum_count_exact.json").write_text(
        json.dumps(detail, ensure_ascii=False, indent=1), encoding="utf-8")
    print("written:", out_csv)


if __name__ == "__main__":
    main()
