"""Summarise scan_fast output: best Delta_N / N per n, with exact fractions and argmax trees.

Usage:
    python summarize.py trees.txt scan_out.txt
Optional:
    python summarize.py --verify-pair "par..." maskA maskB

The trees file and scan_fast output must come from the same run (same line order).
Standard library only.
"""
import sys
from fractions import Fraction
from math import prod


def neighbors(par):
    adj = [[] for _ in par]
    for v, u in enumerate(par[1:], 1):
        adj[u].append(v)
        adj[v].append(u)
    return adj


def missed_scaled(par, mask):
    n = len(par)
    adj = neighbors(par)
    j = [sum((mask >> u) & 1 for u in row) for row in adj]
    missed = 0
    for v, row in enumerate(adj):
        if (mask >> v) & 1:
            continue
        sel = [j[u] for u in row if not (mask >> u) & 1 and j[u]]
        left = n - 1 - j[v] - sum(sel) - len(sel)
        missed += prod((1 << a) + 1 for a in sel) << left
    hist = sorted(((mask >> v) & 1, len(adj[v]), j[v]) for v in range(n))
    return missed, hist


def verify_pair(par, a, b):
    ma, ha = missed_scaled(par, a)
    mb, hb = missed_scaled(par, b)
    assert ha == hb, "summaries differ"
    n = len(par)
    return Fraction(abs(ma - mb), (1 << (n - 1)) * n), ha == hb


def main():
    if sys.argv[1] == '--verify-pair':
        par = tuple(-1 if i == 0 else int(x) for i, x in enumerate(sys.argv[2].split()))
        a, b = int(sys.argv[3]), int(sys.argv[4])
        val, ok = verify_pair(par, a, b)
        print("summaries equal:", ok, " Delta_N/N =", val, float(val))
        return
    trees = {}
    with open(sys.argv[1]) as f:
        for line in f:
            xs = list(map(int, line.split()))
            trees.setdefault(xs[0], []).append(tuple([-1] + xs[1:]))
    outs = [tuple(map(int, l.split())) for l in open(sys.argv[2])]
    i = 0
    best = {}
    for n in sorted(trees):
        for par in trees[n]:
            nn, gap, a, b = outs[i]
            i += 1
            assert nn == n
            val = Fraction(gap, (1 << (n - 1)) * n)
            if n not in best or gap > best[n][0]:
                best[n] = (gap, a, b, par, val)
        g, a, b, par, val = best[n]
        print(f"n={n:2d} max Delta_N/N = {val} ({float(val):.10f}) gap={g} masks={a},{b} par={par}")


if __name__ == '__main__':
    main()