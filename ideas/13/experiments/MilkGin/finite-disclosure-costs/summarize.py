"""Print the aggregate tables used in REPORT.md from costs.csv (exact integers).

The first-stage sections use n<=15 (1044 rows); the extension section uses n=16,17.
"""
from __future__ import annotations

import collections
import csv
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def cmp(a, b):
    return "<" if a < b else ("=" if a == b else ">")


def bound_stats(rs):
    w = [int(r["bound_width"]) for r in rs]
    return (len(rs),
            sum(int(r["bound_low"]) == r["worst_bits"] for r in rs),
            sum(int(r["bound_high"]) == r["worst_bits"] for r in rs),
            sum(int(r["bound_low"]) == r["worst_bits"] == int(r["bound_high"]) for r in rs),
            st.median(w) if w else 0, max(w) if w else 0,
            round(sum(w) / len(w), 2) if w else 0)


def main():
    rows = list(csv.DictReader(open(HERE / "costs.csv", encoding="utf-8")))
    keys = ("backbone_n", "r", "layouts", "summaries", "curves", "worst_messages",
            "worst_bits", "summary_bits", "curve_bits", "layout_bits",
            "two_stage_bits", "save_vs_curve_bits", "save_vs_layout_bits")
    for r in rows:
        for k in keys:
            r[k] = int(r[k])
    base = [r for r in rows if r["backbone_n"] <= 15]
    print("rows total", len(rows), "n", min(r["backbone_n"] for r in rows),
          max(r["backbone_n"] for r in rows), "| first-stage n<=15:", len(base))

    print("\nQ2 overall (n<=15)")
    print("S==C", sum(r["summary_bits"] == r["curve_bits"] for r in base),
          "S<C", sum(r["summary_bits"] < r["curve_bits"] for r in base),
          "S>C", sum(r["summary_bits"] > r["curve_bits"] for r in base))
    print("two_stage vs curve", dict(collections.Counter(cmp(r["two_stage_bits"], r["curve_bits"]) for r in base)))
    print("two_stage vs layout", dict(collections.Counter(cmp(r["two_stage_bits"], r["layout_bits"]) for r in base)))
    print("save_vs_curve range", min(r["save_vs_curve_bits"] for r in base),
          max(r["save_vs_curve_bits"] for r in base))
    print("save_vs_layout range", min(r["save_vs_layout_bits"] for r in base),
          max(r["save_vs_layout_bits"] for r in base))

    print("\nQ2 by family x eps (n<=14): two_stage vs curve | vs layout")
    for fam in ("path", "cycle", "comb"):
        for eps in ("0", "1/100", "3/100", "1/10"):
            rs = [r for r in base if r["family"] == fam and r["eps"] == eps and r["backbone_n"] <= 14]
            c = collections.Counter(cmp(r["two_stage_bits"], r["curve_bits"]) for r in rs)
            l = collections.Counter(cmp(r["two_stage_bits"], r["layout_bits"]) for r in rs)
            print(f"{fam:5s} {eps:5s} n={len(rs)} "
                  f"vsC <{c['<']} ={c['=']} >{c['>']} | vsL <{l['<']} ={l['=']} >{l['>']}")

    print("\nQ2 n=15 subset")
    rs15 = [r for r in base if r["backbone_n"] == 15]
    print("vsC", dict(collections.Counter(cmp(r["two_stage_bits"], r["curve_bits"]) for r in rs15)))
    print("vsL", dict(collections.Counter(cmp(r["two_stage_bits"], r["layout_bits"]) for r in rs15)))

    print("\nQ3 bounds vs exact (eps>0, n<=14)")
    rs = [r for r in base if r["eps"] != "0" and r["backbone_n"] <= 14]
    print("rows/low==exact/high==exact/both/median/mean/max:",
          bound_stats(rs))
    for eps in ("1/100", "3/100", "1/10"):
        rs2 = [r for r in rs if r["eps"] == eps]
        print(f"eps {eps}:", bound_stats(rs2))
    for fam in ("path", "cycle", "comb"):
        rs2 = [r for r in rs if r["family"] == fam]
        print(f"{fam}:", bound_stats(rs2))

    print("\nQ3 n=15 eps>0")
    print(bound_stats([r for r in base if r["eps"] != "0" and r["backbone_n"] == 15]))

    print("\nQ1/Q4 sample rows (r=1, p=4/5)")
    for r in base:
        if r["backbone_n"] in (14, 15) and r["r"] == 1 and r["p"] == "4/5" and r["eps"] in ("0", "3/100"):
            print(f"n={r['backbone_n']} {r['family']:5s} eps={r['eps']:5s} "
                  f"S={r['summary_bits']} C={r['curve_bits']} L={r['layout_bits']} "
                  f"B={r['worst_bits']} two={r['two_stage_bits']} "
                  f"bounds={r['bound_low']}-{r['bound_high']}")

    print("\nQ5 extension n=16,17")
    ext = [r for r in rows if r["backbone_n"] >= 16]
    for n in (16, 17):
        rs_n = [r for r in ext if r["backbone_n"] == n]
        print(f"n={n} rows={len(rs_n)} "
              f"vsC {dict(collections.Counter(cmp(r['two_stage_bits'], r['curve_bits']) for r in rs_n))} "
              f"vsL {dict(collections.Counter(cmp(r['two_stage_bits'], r['layout_bits']) for r in rs_n))}")
        for fam in ("path", "cycle", "comb"):
            rs2 = [r for r in rs_n if r["family"] == fam and r["eps"] == "3/100" and r["r"] == 1 and r["p"] == "4/5"]
            if rs2:
                r = rs2[0]
                print(f"  {fam:5s} r=1 p=4/5 eps=3/100: S={r['summary_bits']} C={r['curve_bits']} "
                      f"L={r['layout_bits']} B={r['worst_bits']} two={r['two_stage_bits']} "
                      f"bounds={r['bound_low']}-{r['bound_high']}")
        rs_e = [r for r in rs_n if r["eps"] != "0"]
        print(f"  eps>0 rows={len(rs_e)} low==exact/high==exact/both/median/mean/max:",
              bound_stats(rs_e))
        rs0 = [r for r in rs_n if r["eps"] == "0"]
        print(f"  eps=0 rows={len(rs0)} vsC "
              f"{dict(collections.Counter(cmp(r['two_stage_bits'], r['curve_bits']) for r in rs0))} vsL "
              f"{dict(collections.Counter(cmp(r['two_stage_bits'], r['layout_bits']) for r in rs0))}")
        print(f"  eps>0 rows={len(rs_e)} vsC "
              f"{dict(collections.Counter(cmp(r['two_stage_bits'], r['curve_bits']) for r in rs_e))} vsL "
              f"{dict(collections.Counter(cmp(r['two_stage_bits'], r['layout_bits']) for r in rs_e))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
