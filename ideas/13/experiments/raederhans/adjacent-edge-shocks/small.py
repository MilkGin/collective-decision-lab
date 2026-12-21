"""Full-interval certificates for the exceptional winners. Python 3.10+.

No downloaded graph catalogue. All computations are over Python integers.
"""
from collections import defaultdict
from functools import lru_cache
from itertools import chain, combinations, permutations, product, zip_longest
from math import comb, factorial
import sys


def complete(n):
    return set(combinations(range(n), 2))


def edges(text):
    return {tuple(sorted(map(int, pair))) for pair in text.split()}


def connected(n, graph):
    seen = {0}
    for _ in range(n-1):
        for u, v in graph:
            if u in seen or v in seen:
                seen.update((u, v))
    return len(seen) == n


def canonical(n, graph):
    by_degree = defaultdict(list)
    for v in range(n):
        by_degree[sum(v in edge for edge in graph)].append(v)
    choices = [permutations(by_degree[d]) for d in sorted(by_degree)]
    keys = []
    for parts in product(*choices):
        order = tuple(chain.from_iterable(parts))
        keys.append(tuple(int(tuple(sorted(e)) in graph) for e in combinations(order, 2)))
    return min(keys)


def small_classes(n, m):
    classes = {}
    for edgeset in combinations(sorted(complete(n)), m):
        graph = set(edgeset)
        if connected(n, graph):
            classes[canonical(n, graph)] = graph
    return classes


def shock_count(n, graph):
    return sum(comb(sum(v in e for e in graph), 2) for v in range(n))


def by_subsets(n, graph):
    """Multilinear expansion of the connectedness indicator on edge sets."""
    pairs = sorted(graph)
    m = len(pairs)
    shocks = shock_count(n, graph)
    counts = [0] * (shocks + 1)
    coefficients = []
    for mask in range(1 << m):
        subset = [e for i, e in enumerate(pairs) if mask >> i & 1]
        coefficients.append(int(connected(n, subset)))
    for bit in range(m):
        for mask in range(1 << m):
            if mask >> bit & 1:
                coefficients[mask] -= coefficients[mask ^ (1 << bit)]
    for mask, coeff in enumerate(coefficients):
        if coeff:
            outside = [e for i, e in enumerate(pairs) if not (mask >> i & 1)]
            counts[shocks-shock_count(n, outside)] += coeff
    assert sum(counts) == 1
    return counts


def partitions(n):
    """Restricted growth strings, one for each unordered set partition."""
    def visit(labels, size):
        if len(labels) == n:
            yield labels, (-1)**(size-1)*factorial(size-1)
        else:
            for k in range(size+1):
                yield from visit(labels+(k,), max(size, k+1))
    yield from visit((0,), 1)


def by_partitions(n, graph):
    """Partition-lattice formula with vertex elimination and integer packing.

    For each partition select a subset U of the crossing edges to join all
    internal edges in B. The integer value encodes sum (-1)^|U| z^N(B).
    Crossing edges outside U are the joint survival requirements.
    """
    states = defaultdict(int)
    norm = 0
    exceptional = set(chain.from_iterable(complete(n) - graph))
    for labels, mu in partitions(n):
        norm += abs(mu)
        # Universal vertices can be permuted freely. Group them by block.
        fixed = sorted(exceptional)
        others = sorted(set(range(n))-exceptional,
                        key=lambda i: (-labels.count(labels[i]), labels[i]))
        rank = {v: i for i, v in enumerate(fixed+others)}
        internal = [0]*n
        optional = [0]*n
        cross = 0
        for u, v in graph:
            if labels[u] == labels[v]:
                internal[rank[u]] += 1
                internal[rank[v]] += 1
            else:
                i, j = sorted((rank[u], rank[v]))
                optional[i] |= 1 << (j-i-1)
                cross += 1
        states[tuple(optional), tuple(internal)] += mu*(-1)**cross

    # The sum of all absolute monomial contributions is bounded by
    # norm * 2^m. Balanced base-2^bits decoding is therefore exact.
    bits = (norm << len(graph)).bit_length()+1
    base = 1 << bits

    @lru_cache(maxsize=60000)
    def solve(rows, degrees):
        if not rows:
            return 1
        total = 0
        subset = rows[0]
        while True:
            new = tuple(d+((subset >> j) & 1) for j, d in enumerate(degrees[1:]))
            exponent = comb(degrees[0]+subset.bit_count(), 2)
            child = solve(rows[1:], new)
            total += (-1)**subset.bit_count() * (child << (bits*exponent))
            if not subset:
                return total
            subset = (subset-1) & rows[0]

    packed = sum(weight*solve(*state) for state, weight in states.items() if weight)
    solve.cache_clear()
    coeffs = []
    for _ in range(shock_count(n, graph)+1):
        c = (packed + base//2) % base - base//2
        coeffs.append(c)
        packed = (packed-c)//base
    assert not packed and sum(coeffs) == 1
    return coeffs[::-1]


def strict(left, right):
    """Coefficientwise nonnegativity after p=1/(1+x), x>0."""
    delta = [a-b for a, b in zip_longest(left, right, fillvalue=0)]
    d = len(delta)-1
    cert = [sum(c*comb(d-i, j) for i, c in enumerate(delta)) for j in range(d+1)]
    assert min(cert) >= 0 and max(cert) > 0
    return next(i for i, c in enumerate(delta) if c), next(i for i, c in enumerate(cert) if c)


def crossing_nine():
    hosts = [complete(9)-edges(q) for q in ('01 23', '01 02')]
    left, right = [by_partitions(9, host) for host in hosts]
    delta = [a-b for a, b in zip_longest(left, right, fillvalue=0)]
    degree = len(delta)-1
    # Multiply by (1+x)^degree and put p=x/(1+x).
    cert = [sum(delta[i]*comb(degree-i, k-i) for i in range(k+1))
            for k in range(degree+1)]
    signs = [int(c > 0) for c in cert if c]
    assert sum(a != b for a, b in zip(signs, signs[1:])) == 2

    def numerator(a, b):
        return sum(c*a**i*b**(degree-i) for i, c in enumerate(delta))

    assert degree == 225 and delta[-1] == 1355490
    assert numerator(1, 2) == -368839626774828693621239240798802525057390086
    for k, sign in [(368, 1), (369, -1), (541, -1), (542, 1)]:
        assert numerator(k, 1000)*sign > 0
    print('n=9: exactly two crossings, in (0.368,0.369) and (0.541,0.542)')
    print('2^225 (R_A(1/2) - R_B(1/2)) =', numerator(1, 2))


def main():
    if not __debug__:
        raise SystemExit('Enable assertions.')
    if sys.argv[1:] == ['--nine']:
        crossing_nine()
        return
    if sys.argv[1:]:
        raise SystemExit('Usage: python small.py [--nine]')
    for m, missing, expected in [
        (9, '02 04 13 15 24 35', 20),
        (10, '01 04 14 25 35', 14),
        (11, '02 04 13 35', 9),
    ]:
        winner = complete(6) - edges(missing)
        graphs = small_classes(6, m)
        assert len(graphs) == expected
        graphs.pop(canonical(6, winner))
        left = by_subsets(6, winner)
        assert left == by_partitions(6, winner)
        for other in graphs.values():
            strict(left, by_subsets(6, other))
        print(f'n=6 m={m} classes={len(graphs)+1} strict={len(graphs)}')

    for n in range(4, 9):
        hosts = [complete(n)-edges(q) for q in ('01 23', '01 02')]
        polys = [by_partitions(n, host) for host in hosts]
        if n <= 6:
            assert polys == [by_subsets(n, host) for host in hosts]
        a, b = strict(*polys)
        print(f'q=2 n={n} matching strictly wins; endpoint orders={a},{b}')


if __name__ == '__main__':
    main()
