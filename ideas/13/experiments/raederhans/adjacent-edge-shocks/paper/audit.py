"""Recount the classification's finite comparisons without importing earlier scripts.

Uses exact deletion states on six vertices and unordered rooted forests for
weighted trees. No data files, graph catalogues or network access.
"""
import argparse
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations, permutations
from math import comb


def connected(n, graph):
    blocks = list(range(n))
    for i, j in graph:
        a, b = blocks[i], blocks[j]
        blocks = [a if x == b else x for x in blocks]
    return len(set(blocks)) == 1


def success(n, graph):
    """Coefficients in fired-shock odds, keeping only connected deletions."""
    pairs = list(sorted(graph))
    shocks = [(1 << i) | (1 << j) for i, j in combinations(range(len(graph)), 2)
              if not set(pairs[i]).isdisjoint(pairs[j])]

    @cache
    def alive(mask):
        return mask.bit_count() <= len(graph)-n+1 and connected(
            n, (e for i, e in enumerate(pairs) if not (mask >> i & 1)))

    # A digit counts at most 2^N histories. The shift marks one firing.
    bits = len(shocks)+1
    states = {0: 1}
    for shock in shocks:
        new = states.copy()
        for mask, v in states.items():
            target = mask | shock
            if alive(target):
                new[target] = new.get(target, 0) + (v << bits)
        states = new
    poly = sum(states.values())
    return [(poly >> (bits*j)) % (1 << bits) for j in range(bits)]


def six():
    edges = frozenset(combinations(range(6), 2))
    for m, omit, expected in [(9, '02 04 13 15 24 35', 20),
                               (10, '01 04 14 25 35', 14), (11, '02 04 13 35', 9)]:
        winner = edges - {tuple(map(int, s)) for s in omit.split()}
        unseen = {frozenset(g) for g in combinations(edges, m) if connected(6, g)}
        labelled = len(unseen)
        ref = success(6, winner)
        classes = 0
        while unseen:
            g = winner if not classes else next(iter(unseen))
            assert g in unseen
            for p in permutations(range(6)):
                unseen.discard(frozenset(tuple(sorted((p[a],p[b]))) for a,b in g))
            if classes:
                trial = success(6, g)
                d = max(len(ref), len(trial))-1

                def lift(seq):
                    return [sum(a*comb(d+1-len(seq), k-i)
                                for i,a in enumerate(seq[:k+1])) for k in range(d+1)]
                diff = [x-y for x,y in zip(lift(ref), lift(trial))]
                assert min(diff) >= 0 and max(diff) > 0
            classes += 1
        assert classes == expected
        print(f'6 vertices, {m} edges: {labelled} labelled, {classes} orbits, '
              f'{classes-1} strict comparisons')


def rooted(missing):
    """Return a weighted-tree counter valid for every n with a universal root.

    A branch root has a parent, so its Pruefer multiplicity is its child
    count. At the global root subtract one. Partition the children by
    selecting the unique branch that contains a distinguished label.
    """
    h = 1+max(max(e) for e in missing)
    r = Counter(i for e in missing for i in e)
    absent = {frozenset(e) for e in missing}
    normal = h

    def attach(v, mask, free):
        return sum(w << (comb(k,2) + r[v]*k)
                   for k,w in enumerate(forest(v, mask, free)))

    @cache
    def branch(parent, mask, free):
        total = free*attach(normal, mask, free-1) if free else 0
        remaining = mask
        while remaining:
            bit = remaining & -remaining
            v = bit.bit_length()-1
            if frozenset((parent,v)) not in absent:
                total += attach(v, mask ^ bit, free)
            remaining ^= bit
        return total

    @cache
    def forest(parent, mask, free):
        if not mask and not free:
            return (1,)
        out = [0]*(mask.bit_count()+free+1)
        mark = mask & -mask
        # If no special label is present, distinguish one ordinary label.
        ordinary_mark = int(not mask)
        subset = mask
        while True:
            if not mark or (subset & mark):
                for j in range(ordinary_mark, free+1):
                    ways = comb(free-ordinary_mark,j-ordinary_mark)
                    first = ways*branch(parent, subset, j)
                    if first:
                        for k,w in enumerate(forest(parent,mask ^ subset,free-j)):
                            out[k+1] += first*w
            if not subset:
                break
            subset = (subset-1) & mask
        return tuple(out)

    def count(n):
        assert n > h
        roots = forest(normal, (1 << h)-1, n-h-1)
        return Fraction(sum(w << comb(k-1,2) for k,w in enumerate(roots) if k),
                        1 << comb(n-2,2))
    return count


def margins():
    a = rooted(((0,1),(2,3)))
    missing = ((0,1),(0,2))
    b = rooted(missing)
    extra = {e:rooted(missing+(e,)) for e in [(0,3),(1,2),(1,3),(3,4)]}
    for n in range(9,32):
        wa, wb = a(n), b(n)
        correction = Fraction(0)
        # Relabel the two leaves of the missing path and all ordinary vertices.
        orbits = Counter()
        for x,y in combinations(range(n),2):
            if (x,y) not in missing:
                if x >= 3:
                    key = (3,4)
                elif y >= 3:
                    key = (int(x > 0),3)
                else:
                    key = (x,y)
                orbits[key] += 1
        for (x,y), mult in orbits.items():
            du,dv = (n-1-sum(v in e for e in missing) for v in (x,y))
            correction += mult*extra[x,y](n)/(1 << (du+dv-4))
        yield n, wa, wb, correction, wb-wa-Fraction(n-1,n)*correction


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--compare', action='store_true',
                        help='also check all 69 values against the earlier Pruefer method')
    if parser.parse_args().compare:
        from pathlib import Path
        from runpy import run_path
        prior = run_path(str(Path(__file__).resolve().parents[1] / 'tree_bounds.py'))['pair']
    else:
        prior = None
    six()
    gaps = {}
    for n, a, b, j, gap in margins():
        if prior is not None:
            assert (a, b, j) == prior(n, Fraction(1, 2)), n
        gaps[n] = gap
        assert gap > 0
        print(n, 'lower margin', gap if n == 9 else f'{float(gap):.6f}')
        if n == 9:
            assert b-a-j == Fraction(-1015849,134217728)
            assert (a,b,j) == (Fraction(15566459,65536), Fraction(16098099,65536),
                               Fraction(1089814569,134217728))
    assert len(gaps) == 23 and min(gaps.values()) == gaps[9] == Fraction(45027997,50331648)
    if prior is not None:
        print('69 exact values agree with tree_bounds.py.')
    print('All deletion and rooted-tree checks passed.')
