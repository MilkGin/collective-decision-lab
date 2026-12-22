"""Exact finite enumeration of the two-step coverage gap on trees (p = 1/2, r = 1).

For every non-isomorphic tree on n vertices and every pair of seed layouts with the
same radius-1 marked rooted-neighbourhood histogram (the summary), compute

    Delta_N = max | (expected number newly reached at step two) difference |

scaled by 2^(n-1).  M_N(2) = max over all n-vertex trees of Delta_N / N.

Python 3.10+, standard library only, deterministic.  Usage:
    python scan.py            # n = 2..11, about 20 s on a laptop
    python scan.py 2 13       # up to n = 13 in pure Python
    python scan.py --dump 14  # print all tree parent lists for C++ accelerator
"""
import sys
from math import prod


def neighbors(par):
    adj = [[] for _ in par]
    for v, u in enumerate(par[1:], 1):
        adj[u].append(v)
        adj[v].append(u)
    return adj


def canonical(par):
    adj = neighbors(par)

    def rooted(v, u):
        return '(' + ''.join(sorted(rooted(i, v) for i in adj[v] if i != u)) + ')'

    return min(rooted(i, -1) for i in range(len(par)))


def all_trees(start_n, limit):
    trees = [(-1,)]
    for n in range(2, limit + 1):
        vals = trees if isinstance(trees, list) else list(trees.values())
        trees = {canonical(t + (i,)): t + (i,) for t in vals for i in range(n - 1)}
        if n >= start_n:
            yield n, list(trees.values())


def direct_reached(par, mask):
    """Sum of reached counts over all 2^(n-1) edge states, for the n<=7 assertion."""
    reached = 0
    n = len(par)
    for bits in range(1 << (n - 1)):
        a = mask
        for _ in range(2):
            b = a
            for v, u in enumerate(par[1:], 1):
                edge = (1 << v) | (1 << u)
                if bits >> (v - 1) & 1 and a & edge:
                    b |= edge
            a = b
        reached += a.bit_count()
    return reached


def scan(par):
    """Return (gap_scaled_by_2^(n-1), min_mask, max_mask) for one tree."""
    n = len(par)
    adj = neighbors(par)
    deg = [len(row) for row in adj]
    groups = {}
    best = (0, 0, 0)
    for mask in range(1 << n):
        j = [sum((mask >> u) & 1 for u in row) for row in adj]
        hist = tuple(sorted((((mask >> v) & 1), deg[v], j[v]) for v in range(n)))
        missed = 0
        for v, row in enumerate(adj):
            if (mask >> v) & 1:
                continue
            sel = [j[u] for u in row if not (mask >> u) & 1 and j[u]]
            left = n - 1 - j[v] - sum(sel) - len(sel)
            missed += prod((1 << a) + 1 for a in sel) << left
        if n <= 7:
            assert missed + direct_reached(par, mask) == n << (n - 1)
        g = groups.get(hist)
        if g is None:
            groups[hist] = [missed, mask, missed, mask]
            continue
        if missed < g[0]:
            g[0], g[1] = missed, mask
        if missed > g[2]:
            g[2], g[3] = missed, mask
        gap = g[2] - g[0]
        if gap > best[0]:
            best = (gap, g[1], g[3])
    return best


def dump(limit):
    for n, trees in all_trees(2, limit):
        for par in trees:
            print(n, *par[1:])


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == '--dump':
        dump(int(sys.argv[2]))
        return
    lo, hi = (2, 11) if len(sys.argv) < 3 else (int(sys.argv[1]), int(sys.argv[2]))
    known = {7: (3, 112), 8: (5, 128), 9: (1, 24), 10: (3, 64), 11: (37, 704)}
    for n, trees in all_trees(lo, hi):
        bestgap = 0
        bestinfo = None
        for par in trees:
            gap, a, b = scan(par)
            if gap > bestgap:
                bestgap, bestinfo = gap, (par, a, b)
        from fractions import Fraction
        val = Fraction(bestgap, (1 << (n - 1)) * n)
        print(f"n={n:2d} trees={len(trees):6d} max_Delta/N={val} ({float(val):.10f})")
        if bestinfo:
            print("   par:", bestinfo[0], "masks:", bestinfo[1], bestinfo[2])
        if n in known and (lo, hi) == (2, 11):
            assert val == Fraction(*known[n])


if __name__ == '__main__':
    main()