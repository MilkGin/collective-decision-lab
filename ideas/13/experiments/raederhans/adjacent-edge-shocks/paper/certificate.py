"""Extra checks for Classification.tex. Run python -IB paper/certificate.py.

No network, archives or third party libraries. Every comparison uses integers
or fractions. The six-vertex check uses the full Boolean lattice of K6 once,
without choosing one representative per isomorphism class.
"""
import argparse
import json
from itertools import combinations, permutations
from math import comb
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent


def labelled():
    n = 6
    edges = list(combinations(range(n), 2))
    count = 1 << len(edges)
    span = [0] * count
    shocks = [0] * count
    for mask in range(count):
        rows = [0] * n
        for i, (a, b) in enumerate(edges):
            if mask >> i & 1:
                rows[a] |= 1 << b
                rows[b] |= 1 << a
        reach = 1
        for _ in range(n - 1):
            for i, row in enumerate(rows):
                if reach >> i & 1:
                    reach |= row
        span[mask] = int(reach == (1 << n) - 1)
        shocks[mask] = sum(comb(row.bit_count(), 2) for row in rows)

    # Möbius transform of connectedness. If F must survive in G, exactly
    # N(G)-N(G-F) clocks have to be silent. Pad every graph to N(K6).
    mob = span[:]
    for i in range(len(edges)):
        for mask in range(count):
            if mask >> i & 1:
                mob[mask] -= mob[mask ^ (1 << i)]
    big = shocks[-1]
    lifts = [[comb(big - e, j) for j in range(big + 1)] for e in range(big + 1)]

    def poly(g):
        coeff = [0] * (big + 1)
        f = g
        while f:
            coeff[shocks[g] - shocks[g ^ f]] += mob[f]
            f = (f - 1) & g
        assert sum(coeff) == 1
        out = [0] * (big + 1)
        for e, c in enumerate(coeff):
            if c:
                for j, term in enumerate(lifts[e]):
                    out[j] += c * term
        assert all(0 <= c <= comb(big, j) for j, c in enumerate(out))
        return out

    for m, omit, size in [(9, '02 04 13 15 24 35', 4945),
                          (10, '01 04 14 25 35', 2997), (11, '02 04 13 35', 1365)]:
        missing = [tuple(map(int, pair)) for pair in omit.split()]
        orbit = {count - 1 - sum(1 << edges.index(tuple(sorted((p[a], p[b]))))
                                 for a, b in missing) for p in permutations(range(n))}
        best = poly(min(orbit))
        ties = set()
        checked = 0
        for g in range(count):
            if g.bit_count() != m or not span[g]:
                continue
            checked += 1
            trial = poly(g)
            assert all(x >= y for x, y in zip(best, trial)), (m, g)
            if best == trial:
                ties.add(g)
        assert checked == size and ties == orbit
        print(f'm={m}: {checked} connected, {len(ties)} optimal labellings, '
              f'{checked-len(ties)} strict comparisons')


def missing_two(subsets=None):
    small = run_path(str(HERE.parent / 'small.py'))
    for n in range(4, 9):
        a, b = [small['by_partitions'](n, small['complete'](n) - small['edges'](q))
                for q in ('01 23', '01 02')]
        v = n * comb(n-1, 2) - 4*(n-2) + 1
        assert len(a) == v and len(b) == v+1
        if subsets:
            tables = json.loads((subsets / f's{n}.json').read_text())
            # Summing the rows of fixed |F| implements the single variable
            # specialization of the Boolean computation in subsets.cpp.
            assert len(tables) == 2
            for table, ref in zip(tables, [a, b]):
                assert len(table) == comb(n, 2)-1
                assert all(len(row) == len(ref) for row in table)
                assert [sum(col) for col in zip(*table)] == ref
        delta = [x - y for x, y in zip(a+[0], b)]
        lifted = [sum(c * comb(v-i, j) for i, c in enumerate(delta)) for j in range(v+1)]
        support = [j for j, e in enumerate(lifted) if e]
        assert min(lifted) >= 0 and support
        assert support == list(range(support[0], support[-1]+1))
        assert (support[0], support[-1], min(lifted[j] for j in support)) == {
            4:(1,1,1), 5:(1,6,1), 6:(2,20,8), 7:(2,46,3), 8:(3,87,8)}[n]
        print('n, v, first, last, positive, least positive:', n, v, support[0],
              support[-1], len(support), min(lifted[j] for j in support))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without optimization to enable assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--subsets', type=Path, help='directory with s4.json through s8.json')
    args = parser.parse_args()
    labelled()
    missing_two(args.subsets)
