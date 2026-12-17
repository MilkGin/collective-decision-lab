"""Build a unified finite-size cost table across three archived settings.

Sources:
  * costs.csv (this experiment; theory families path/cycle/comb)
  * study/decision13/exact_bits.csv (60 trees x 4 summaries; archived)
  * study/field13/certificates.csv (4 public graphs x 7 summaries; archived)
Only integer arithmetic on archived values; no simulations are re-run here.
"""
from __future__ import annotations

import csv
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]

N_VERTICES_FIELD = {"karate": 34, "florentine": 15, "davis": 32, "lesmis": 77}
COLS = ["setting", "scope", "summary", "n_vertices", "epsilon", "summary_bits",
        "message_bits", "two_stage_bits", "layout_bits", "side_free_bits",
        "curve_bits", "source", "note"]


def bits(n):
    return (int(n) - 1).bit_length()


def theory_rows():
    rows = []
    for r in csv.DictReader(open(HERE / "costs.csv", encoding="utf-8")):
        if r["eps"] not in ("0", "1/100"):
            continue
        n = int(r["backbone_n"])
        eps = "0" if r["eps"] == "0" else "1/100"
        note = "backbone n; comb total 2n" if r["family"] == "comb" else "backbone n"
        rows.append({
            "setting": "theory13", "scope": r["family"], "summary": f"r={r['r']}",
            "n_vertices": 2 * n if r["family"] == "comb" else n,
            "epsilon": eps,
            "summary_bits": int(r["summary_bits"]),
            "message_bits": int(r["worst_bits"]),
            "two_stage_bits": int(r["two_stage_bits"]),
            "layout_bits": int(r["layout_bits"]),
            "side_free_bits": "", "curve_bits": int(r["curve_bits"]),
            "source": "本次算得", "note": note,
        })
    return rows


def curve_maps():
    d13, f13 = {}, {}
    for r in csv.DictReader(open(HERE / "curve_ext.csv", encoding="utf-8")):
        if r["setting"] == "decision13":
            d13[r["id"]] = int(r["curve_bits"])
        else:
            f13[r["id"]] = int(r["curve_bits"])
    return d13, f13


def decision_rows(curve_d13):
    rows = []
    layout_bits = bits(math.comb(30, 3))  # 4060 layouts -> 12 bits
    for r in csv.DictReader(open(ROOT / "study/decision13/exact_bits.csv", encoding="utf-8")):
        base = int(r["basebits"])
        for eps, key in (("0", "exact_bits"), ("1/100", "bits_e01")):
            msg = int(r[key])
            rows.append({
                "setting": "decision13", "scope": r["family"], "summary": r["summary"],
                "n_vertices": 30, "epsilon": eps,
                "summary_bits": base, "message_bits": msg,
                "two_stage_bits": base + msg, "layout_bits": layout_bits,
                "side_free_bits": "", "curve_bits": curve_d13[r["graph"]],
                "source": "引用存档",
                "note": f"graph {r['graph']}; curve_bits p=3/4 all t",
            })
    return rows


def field_rows(curve_f13):
    rows = []
    for r in csv.DictReader(open(ROOT / "study/field13/certificates.csv", encoding="utf-8")):
        n = N_VERTICES_FIELD[r["graph"]]
        rows.append({
            "setting": "field13", "scope": r["graph"], "summary": r["summary"],
            "n_vertices": n, "epsilon": "1/100",
            "summary_bits": int(r["bits_summary"]),
            "message_bits": int(r["high_bits"]),
            "two_stage_bits": int(r["total_two_stage_bits_if_exact"]),
            "layout_bits": bits(math.comb(n, 3)),
            "side_free_bits": int(r["side_free_optimal_bits"]),
            "curve_bits": curve_f13[r["graph"]], "source": "引用存档",
            "note": ("low_bits==high_bits" if r["low_bits"] == r["high_bits"] else "range")
                    + "; curve_bits T=2 p=1/2 only",
        })
    return rows


def main():
    d13, f13 = curve_maps()
    rows = theory_rows() + decision_rows(d13) + field_rows(f13)
    with open(HERE / "unified_costs.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    print("unified rows:", len(rows), Counter((r["setting"], r["epsilon"]) for r in rows))

    print("\nQ6 aggregate by setting x epsilon")
    groups = defaultdict(list)
    for r in rows:
        groups[(r["setting"], r["epsilon"])].append(r)
    for key in sorted(groups):
        g = groups[key]
        def cmp(a, b):
            return "<" if a < b else ("=" if a == b else ">")
        c = Counter(cmp(r["two_stage_bits"], r["layout_bits"]) for r in g)
        cc = Counter(cmp(r["two_stage_bits"], r["curve_bits"]) for r in g if r["curve_bits"] != "")
        msg = [r["message_bits"] for r in g]
        two = [r["two_stage_bits"] for r in g]
        print(f"{key[0]:11s} eps={key[1]:5s} rows={len(g):4d} "
              f"two_stage vs layout <{c['<']} ={c['=']} >{c['>']} "
              f"| vs curve <{cc['<']} ={cc['=']} >{cc['>']} "
              f"| message_bits mean={sum(msg)/len(msg):.2f} max={max(msg)} "
              f"| two_stage mean={sum(two)/len(two):.2f}")

    print("\nQ6 field13 per graph (eps=1/100)")
    for graph in ("karate", "florentine", "davis", "lesmis"):
        g = [r for r in rows if r["setting"] == "field13" and r["scope"] == graph]
        print(f"{graph:10s} n={g[0]['n_vertices']} layout_bits={g[0]['layout_bits']} "
              f"side_free={g[0]['side_free_bits']} "
              f"summaries={len(g)} summary_bits={sorted(set(r['summary_bits'] for r in g))} "
              f"two_stage={sorted(r['two_stage_bits'] for r in g)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
