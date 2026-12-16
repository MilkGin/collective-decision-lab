"""Print the aggregate tables used in REPORT.md from costs.csv (exact integers)."""
from __future__ import annotations

import collections
import csv
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def cmp(a, b):
    return "<" if a < b else ("=" if a == b else ">")


def main():
    rows = list(csv.DictReader(open(HERE / "costs.csv", encoding="utf-8")))
    keys = ("backbone_n", "r", "layouts", "summaries", "curves", "worst_messages",
            "worst_bits", "summary_bits", "curve_bits", "layout_bits",
            "two_stage_bits", "save_vs_curve_bits", "save_vs_layout_bits")
    for r in rows:
        for k in keys:
            r[k] = int(r[k])
    print("rows", len(rows), "n", min(r["backbone_n"] for r in rows),
          max(r["backbone_n"] for r in rows))

    print("\nQ2 overall")
    print("S==C", sum(r["summary_bits"] == r["curve_bits"] for r in rows),
          "S<C", sum(r["summary_bits"] < r["curve_bits"] for r in rows),
          "S>C", sum(r["summary_bits"] > r["curve_bits"] for r in rows))
    print("two_stage vs curve", dict(collections.Counter(cmp(r["two_stage_bits"], r["curve_bits"]) for r in rows)))
    print("two_stage vs layout", dict(collections.Counter(cmp(r["two_stage_bits"], r["layout_bits"]) for r in rows)))
    print("save_vs_curve range", min(r["save_vs_curve_bits"] for r in rows),
          max(r["save_vs_curve_bits"] for r in rows))
    print("save_vs_layout range", min(r["save_vs_layout_bits"] for r in rows),
          max(r["save_vs_layout_bits"] for r in rows))

    print("\nQ2 by family x eps (n<=14): two_stage vs curve | vs layout")
    for fam in ("path", "cycle", "comb"):
        for eps in ("0", "1/100", "3/100", "1/10"):
            rs = [r for r in rows if r["family"] == fam and r["eps"] == eps and r["backbone_n"] <= 14]
            c = collections.Counter(cmp(r["two_stage_bits"], r["curve_bits"]) for r in rs)
            l = collections.Counter(cmp(r["two_stage_bits"], r["layout_bits"]) for r in rs)
            print(f"{fam:5s} {eps:5s} n={len(rs)} "
                  f"vsC <{c['<']} ={c['=']} >{c['>']} | vsL <{l['<']} ={l['=']} >{l['>']}")

    print("\nQ2 n=15 subset")
    rs15 = [r for r in rows if r["backbone_n"] == 15]
    print("vsC", dict(collections.Counter(cmp(r["two_stage_bits"], r["curve_bits"]) for r in rs15)))
    print("vsL", dict(collections.Counter(cmp(r["two_stage_bits"], r["layout_bits"]) for r in rs15)))

    print("\nQ3 bounds vs exact (eps>0, n<=14)")
    rs = [r for r in rows if r["eps"] != "0" and r["backbone_n"] <= 14]
    widths = [int(r["bound_width"]) for r in rs]
    print("rows", len(rs),
          "low==exact", sum(int(r["bound_low"]) == r["worst_bits"] for r in rs),
          "high==exact", sum(int(r["bound_high"]) == r["worst_bits"] for r in rs),
          "both tight", sum(int(r["bound_low"]) == r["worst_bits"] == int(r["bound_high"]) for r in rs),
          "median width", st.median(widths), "mean", round(sum(widths) / len(widths), 2),
          "max", max(widths))
    print("width==0", sum(w == 0 for w in widths), "width<=2", sum(w <= 2 for w in widths),
          "width>=10", sum(w >= 10 for w in widths))
    for eps in ("1/100", "3/100", "1/10"):
        rs2 = [r for r in rs if r["eps"] == eps]
        w2 = [int(r["bound_width"]) for r in rs2]
        print(f"eps {eps}: low==exact {sum(int(r['bound_low'])==r['worst_bits'] for r in rs2)} "
              f"high==exact {sum(int(r['bound_high'])==r['worst_bits'] for r in rs2)} "
              f"both {sum(int(r['bound_low'])==r['worst_bits']==int(r['bound_high']) for r in rs2)} "
              f"median width {st.median(w2)} max {max(w2)}")
    for fam in ("path", "cycle", "comb"):
        rs2 = [r for r in rs if r["family"] == fam]
        w2 = [int(r["bound_width"]) for r in rs2]
        print(f"{fam}: median width {st.median(w2)} max {max(w2)} "
              f"low==exact {sum(int(r['bound_low'])==r['worst_bits'] for r in rs2)} "
              f"high==exact {sum(int(r['bound_high'])==r['worst_bits'] for r in rs2)} of {len(rs2)}")

    print("\nQ3 n=15 eps>0")
    rs = [r for r in rows if r["eps"] != "0" and r["backbone_n"] == 15]
    w = [int(r["bound_width"]) for r in rs]
    print("rows", len(rs),
          "low==exact", sum(int(r["bound_low"]) == r["worst_bits"] for r in rs),
          "high==exact", sum(int(r["bound_high"]) == r["worst_bits"] for r in rs),
          "median width", st.median(w), "max", max(w), "mean", round(sum(w) / len(w), 2))

    print("\nQ1/Q4 sample rows (r=1, p=4/5)")
    for r in rows:
        if r["backbone_n"] in (14, 15) and r["r"] == 1 and r["p"] == "4/5" and r["eps"] in ("0", "3/100"):
            print(f"n={r['backbone_n']} {r['family']:5s} eps={r['eps']:5s} "
                  f"S={r['summary_bits']} C={r['curve_bits']} L={r['layout_bits']} "
                  f"B={r['worst_bits']} two={r['two_stage_bits']} "
                  f"bounds={r['bound_low']}-{r['bound_high']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
