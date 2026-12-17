"""Supplementary curve counts for decision13 (trees) and field13 (public graphs).

decision13: distinct coverage vectors over all C(30,3)=4060 seed layouts at p=3/4,
using the archived tree edges and exact.cover (reused archived algorithm).
field13: exact T=2, p=1/2 coverage value per seed layout from the archived graph
JSON and the closed-form two-step formula in study/field13/README.md; distinct
values counted by exact integers (common denominator n*2^K).
"""
from __future__ import annotations

import csv
import json
import sys
import time
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / "study" / "decision13"))
import exact as E  # noqa: E402
import numpy as np  # noqa: E402


def bits(c):
    return (int(c) - 1).bit_length()


def decision13():
    out = []
    rows = list(csv.DictReader(open(ROOT / "study/decision13/trees.csv", encoding="utf-8")))
    t0 = time.time()
    for r in rows:
        edges = [tuple(map(int, x.split("-"))) for x in r["edges"].split()]
        a = E.adjlist(30, edges)
        s, _ = E.make(30, 3)
        c, den, d = E.cover(a, s)
        uniq = np.unique(c, axis=0)
        cnt = len(uniq)
        out.append({"graph": r["graph"], "family": r["family"], "curves": cnt,
                    "curve_bits": bits(cnt)})
        if int(r["graph"]) % 10 == 0:
            print("decision13 graph", r["graph"], "done", round(time.time() - t0, 1), "s", flush=True)
    print("decision13 done", round(time.time() - t0, 1), "s", flush=True)
    return out


def field13():
    out = []
    for name in ("karate", "florentine", "davis", "lesmis"):
        t0 = time.time()
        info = json.load(open(ROOT / "study/field13/graphs" / (name + ".json"), encoding="utf-8"))
        n = info["n"]
        adj = [[] for _ in range(n)]
        for u, v in info["edges"]:
            adj[u].append(v)
            adj[v].append(u)
        deg = [len(x) for x in adj]
        K = max(deg[v] + sum(deg[u] for u in adj[v]) for v in range(n))
        unit = 1 << K
        base = n * unit
        vals = set()
        for S in combinations(range(n), 3):
            seed = [0] * n
            for x in S:
                seed[x] = 1
            a = [0] * n
            for v in range(n):
                a[v] = sum(seed[u] for u in adj[v])
            total = 0
            for v in range(n):
                if seed[v]:
                    continue
                exp = 0
                num = 1
                for u in adj[v]:
                    if not seed[u]:
                        exp += a[u]
                        num *= (1 << a[u]) + 1
                exp += deg[v]
                total += num << (K - exp)
            vals.add(base - total)
        cnt = len(vals)
        out.append({"graph": name, "n": n, "layouts": len(list(combinations(range(n), 3))),
                    "curves_T2p50": cnt, "curve_bits_T2p50": bits(cnt),
                    "seconds": round(time.time() - t0, 1)})
        print("field13", name, "n", n, "distinct F(T=2,p=1/2)", cnt,
              "bits", bits(cnt), "in", round(time.time() - t0, 1), "s", flush=True)
    return out


def main():
    d = decision13()
    f = field13()
    with open(HERE / "curve_ext.csv", "w", encoding="utf-8", newline="") as fp:
        w = csv.writer(fp)
        w.writerow(["setting", "id", "family_or_n", "curves", "curve_bits", "note"])
        for r in d:
            w.writerow(["decision13", r["graph"], r["family"], r["curves"], r["curve_bits"],
                        "p=3/4, all t, 4060 layouts; reused exact.cover"])
        for r in f:
            w.writerow(["field13", r["graph"], r["n"], r["curves_T2p50"], r["curve_bits_T2p50"],
                        "T=2, p=1/2 exact closed form; not all queries"])
    print("written curve_ext.csv", len(d), len(f))
    return 0


if __name__ == "__main__":
    sys.exit(main())
