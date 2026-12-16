"""Supplement finite-size disclosure costs: summary-known vs from-scratch.

Reuses the definition functions in study/theory13/verify.py and bounds.py
without modifying shared files. All counts are exact integers.
"""
from __future__ import annotations

import argparse
import csv
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "study" / "theory13"))
import verify as V  # noqa: E402
from bounds import bits  # noqa: E402

ARCHIVED_COLS = (
    "family backbone_n r p eps layouts summaries coverage_vectors_by_summary "
    "duplicate_histogram_classes requiring_message_classes requiring_message_layouts "
    "worst_messages worst_bits worst_no_message_regret lower_bits upper_bits"
).split()

OUT_COLS = [
    "family", "backbone_n", "r", "p", "eps", "layouts", "summaries", "curves",
    "duplicate_histogram_classes", "requiring_message_classes",
    "requiring_message_layouts", "worst_messages", "worst_bits",
    "worst_no_message_regret", "summary_bits", "curve_bits", "layout_bits",
    "two_stage_bits", "save_vs_curve_bits", "save_vs_layout_bits",
    "bound_low", "bound_high", "bound_width",
]


def build_rows(min_n, max_n):
    rows = []
    for n in range(min_n, max_n + 1):
        for r in range(1, 4):
            if 2 * r + 1 >= n:
                continue
            t0 = time.perf_counter()
            for t in V.check(n, r):
                d = dict(zip(ARCHIVED_COLS, t))
                layouts = int(d["layouts"])
                summaries = int(d["summaries"])
                curves = int(d["coverage_vectors_by_summary"])
                worst = int(d["worst_bits"])
                sb = bits(summaries)
                cb = bits(curves)
                lb = bits(layouts)
                lo, hi = d["lower_bits"], d["upper_bits"]
                rows.append({
                    "family": d["family"], "backbone_n": n, "r": r,
                    "p": d["p"], "eps": d["eps"],
                    "layouts": layouts, "summaries": summaries, "curves": curves,
                    "duplicate_histogram_classes": d["duplicate_histogram_classes"],
                    "requiring_message_classes": d["requiring_message_classes"],
                    "requiring_message_layouts": d["requiring_message_layouts"],
                    "worst_messages": int(d["worst_messages"]),
                    "worst_bits": worst,
                    "worst_no_message_regret": d["worst_no_message_regret"],
                    "summary_bits": sb, "curve_bits": cb, "layout_bits": lb,
                    "two_stage_bits": sb + worst,
                    "save_vs_curve_bits": cb - (sb + worst),
                    "save_vs_layout_bits": lb - (sb + worst),
                    "bound_low": lo, "bound_high": hi,
                    "bound_width": (int(hi) - int(lo)) if lo != "" and hi != "" else "",
                })
            print(f"n={n} r={r} done in {time.perf_counter() - t0:.1f}s", flush=True)
    return rows


def compare_small(rows):
    path = ROOT / "study" / "theory13" / "small.csv"
    with open(path, encoding="utf-8") as f:
        arch = {(r["family"], int(r["backbone_n"]), int(r["r"]), r["p"], r["eps"]): r
                for r in csv.DictReader(f)}
    checked = 0
    bad = 0
    for row in rows:
        if row["backbone_n"] > 14:
            continue
        key = (row["family"], row["backbone_n"], row["r"], row["p"], row["eps"])
        a = arch.get(key)
        if a is None:
            bad += 1
            print("MISSING IN ARCHIVE", key)
            continue
        checked += 1
        fields = (("worst_bits", int(a["worst_bits"])),
                  ("worst_messages", int(a["worst_messages"])),
                  ("summaries", int(a["summaries"])),
                  ("curves", int(a["coverage_vectors_by_summary"])),
                  ("layouts", int(a["layouts"])))
        for name, expected in fields:
            if row[name] != expected:
                bad += 1
                print("MISMATCH", key, name, expected, row[name])
    print(f"archive rows checked: {checked}, mismatches: {bad}")
    if bad or checked == 0:
        raise SystemExit("Archive comparison failed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-n", type=int, default=5)
    ap.add_argument("--max-n", type=int, default=14)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--no-check", action="store_true")
    args = ap.parse_args()
    rows = build_rows(args.min_n, args.max_n)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=OUT_COLS)
        w.writeheader()
        w.writerows(rows)
    print("rows written:", len(rows), "->", args.out)
    if not args.no_check and args.min_n == 5 and args.max_n >= 14:
        compare_small(rows)
    return 0


if __name__ == "__main__":
    sys.exit(main())
