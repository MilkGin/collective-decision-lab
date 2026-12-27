#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""合并 DP 精确计数（enum_count_exact.json）与枚举结果（enum_search.json）成总表。

输出 enum_table.csv：
C | n_signed(DP) | n_normalized(DP) | n_generated(枚举, 原始多项式) | max_sw1 | 达到者
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    counts = json.loads((HERE / "enum_count_exact.json").read_text(encoding="utf-8"))
    enum = {r["C"]: r for r in json.loads(
        (HERE / "enum_search.json").read_text(encoding="utf-8"))}

    Cs = [8, 16, 24, 32, 40, 48, 56, 64]
    with open(HERE / "enum_table.csv", "w", encoding="utf-8") as f:
        f.write("C,n_signed_DP,n_normalized_DP,n_generated_enum,max_sw1,witness_cost,witness_P\n")
        for C in Cs:
            exact = counts.get(str(C), {})
            signed = sum(exact.values()) - 1  # 去零多项式
            norm = signed // 2
            r = enum.get(C)
            if r:
                w = r["witnesses"][0] if r["witnesses"] else None
                f.write(f"{C},{signed},{norm},{r['n_generated']},{r['max_sw1']},"
                        f"{w['cost'] if w else ''},\"{w['P'] if w else ''}\"\n")
            else:
                f.write(f"{C},{signed},{norm},,未枚举,,\n")
    print((HERE / "enum_table.csv").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
