"""Exact polynomial and common-report checks for the three-seed catalogues.

Run without -O. Only the Python standard library is used.
"""

from collections import Counter, defaultdict, deque
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, combinations_with_replacement
from math import comb


# Coefficients in increasing degree. The empty tuple is zero.
def add(*terms):
    result = [0] * max(map(len, terms), default=0)
    for term in terms:
        for i, x in enumerate(term):
            result[i] += x
    while result and not result[-1]:
        result.pop()
    return tuple(result)


def mono(i, a=1):
    return (0,) * i + (a,) if a else ()


def mul(a, b):
    return add(*((0,) * i + tuple(x * y for y in b)
                 for i, x in enumerate(a) if x))


def value(poly, p):
    total = 0
    for coeff in reversed(poly):
        total = total * p + coeff
    return total


def table(h, g):
    """List actual tree arms / cycle arcs and the predicted deficit Y."""
    assert h >= 2 and g > 4*h
    s = 2*h - 1
    rows = defaultdict(list)

    def record(lengths, shape, ring=False):
        short = tuple(x for x in lengths if x < s)
        if len(short) == 3:
            return
        terms = [mono(s, 2*lengths.count(s)), mono(s+1, lengths.count(s+1))]
        if len(lengths) == 3 and not ring:
            terms.append(mono(sum(lengths)//2, max(lengths)-s-2))
        rows[short].append((ring, shape, add(*terms)))

    record((), (h+1, h+1, h+1))
    for a in range(1, 2*h+1):
        record((a,), (0, a, 2*h+1))
    for a, b in combinations_with_replacement(range(1, 2*h+1), 2):
        if a+b > 2*h:
            record((a, b), (0, a, b))
        for d in range(b, 2*h+1):
            if a+b >= d and (a+b+d) % 2 == 0:
                record((a, b, d), ((a+b-d)//2, (a+d-b)//2, (b+d-a)//2))
            if a+b+d >= g:
                record((a, b, d), (a, b, d), True)
    return rows


class Graph:
    def __init__(self):
        self.adj = []
        self.last = None
        self.cycles = []

    def vertex(self):
        self.adj.append(set())
        return len(self.adj) - 1

    def edge(self, a, b):
        assert a != b and b not in self.adj[a]
        self.adj[a].add(b)
        self.adj[b].add(a)

    def path(self, a, steps):
        for _ in range(steps):
            b = self.vertex()
            self.edge(a, b)
            a = b
        return a

    def module(self, ring, shape, radius):
        first = self.vertex()
        if ring:
            a, b, d = shape
            second = self.path(first, a)
            third = self.path(second, b)
            end = self.path(third, d-1)
            self.edge(end, first)
            self.cycles.append((end, first, sum(shape)))
            seeds = (first, second, third)
        else:
            seeds = tuple(self.path(first, length) for length in shape)
        assert len(set(seeds)) == 3
        layer = range(first, len(self.adj))
        for _ in range(2*radius):
            new = len(self.adj)
            for v in layer:
                while len(self.adj[v]) < 3:
                    self.edge(v, self.vertex())
            layer = range(new, len(self.adj))
        assert len(layer) >= 2
        if self.last is not None:
            self.edge(self.last, layer[0])
        self.last = layer[-1]
        return frozenset(seeds)

    def distances(self, sources, limit=None, exclude=None):
        queue = deque(sources)
        dist = dict.fromkeys(sources, 0)
        while queue:
            v = queue.popleft()
            if dist[v] == limit:
                continue
            for u in self.adj[v]:
                if (v, u) == exclude or (u, v) == exclude:
                    continue
                if u not in dist:
                    dist[u] = dist[v]+1
                    queue.append(u)
        return dist

    def ball(self, v, r):
        nodes = self.distances([v], r)
        edges = sum(u in nodes for w in nodes for u in self.adj[w])
        assert edges == 2*(len(nodes)-1)
        return nodes

    def verify(self, g):
        n = len(self.adj)
        assert len(self.distances([0])) == n
        assert max(map(len, self.adj)) == 3
        assert sum(map(len, self.adj)) == 2*(n-1+len(self.cycles))
        for a, b, length in self.cycles:
            assert self.distances([a], exclude=(a, b))[b]+1 == length >= g

    def report_change(self, seeds, r):
        """Exact marked histogram minus the SAME unmarked histogram."""
        def code(v, parent, depth, marks):
            children = () if not depth else tuple(sorted(
                code(u, v, depth-1, marks) for u in self.adj[v] if u != parent
            ))
            return v in marks, children

        counts = Counter()
        for v in self.distances(seeds, r):
            counts[code(v, None, r, seeds)] += 1
            counts[code(v, None, r, ())] -= 1
        return counts

    def coverage(self, seeds, h):
        """Independent branch recursion, polynomial in p. No distance formula."""
        def miss(v, parent, depth):
            if v in seeds:
                return ()
            result = (1,)
            if depth:
                for u in self.adj[v]:
                    if u != parent:
                        sub = miss(u, v, depth-1)
                        result = mul(result, add((1, -1), (0,)+sub))
            return result

        return add(*(add((1,), tuple(-x for x in miss(v, None, h)))
                     for v in self.distances(seeds, h)))


def witness(h, g):
    graph = Graph()
    classes = {}
    for short, rows in table(h, g).items():
        classes[short] = [(graph.module(ring, shape, h-1), y)
                          for ring, shape, y in rows]
    graph.verify(g)
    for short, layouts in classes.items():
        reports, constants = [], set()
        for seeds, y in layouts:
            pair = sorted(graph.distances([a], 2*h-2).get(b, 2*h)
                          for a, b in combinations(seeds, 2))
            assert tuple(d for d in pair if d <= 2*h-2) == short
            for seed in seeds:
                assert len(graph.ball(seed, 2*h-2)) == 3*2**(2*h-2)-2
            reports.append(graph.report_change(seeds, h-1))
            constants.add(add(graph.coverage(seeds, h), y))
        assert all(report == reports[0] for report in reports)
        assert len(constants) == 1
    print(f"H={h} G={g} N={len(graph.adj)} classes={len(classes)} "
          f"layouts={sum(map(len, classes.values()))} "
          f"empty-short responses={len(set(y for _, y in classes[()]))}")


def cover(points, width):
    right, count = None, 0
    for point in sorted(points):
        if right is None or point > right:
            right = point + width
            count += 1
    return count


def partition(points, width):
    """Small independent exhaustive partition, without a sorted-order rule."""
    @lru_cache(None)
    def count(mask):
        if not mask:
            return 0
        bit = mask & -mask
        other = subset = mask ^ bit
        best = mask.bit_count()
        while True:
            block = [x for i, x in enumerate(points) if (subset | bit) >> i & 1]
            if max(block)-min(block) <= width:
                best = min(best, 1+count(other ^ subset))
            if not subset:
                return best
            subset = (subset-1) & other
    return count((1 << len(points))-1)


@lru_cache(None)
def bound(poly, width):
    """Integer-scaled Bernstein coefficients certify |poly| <= width."""
    n = len(poly) - 1
    for i in range(n+1):
        num = sum(comb(n-j, i-j) * poly[j] for j in range(i+1))
        assert abs(num) <= width * comb(n, i), (poly, width, i)


def late_groups(h, j, distinct):
    top = 4 + (j >= 3) + (j == 4)
    for short, group in distinct.items():
        for y, z in combinations(group, 2):
            diff = add(y, tuple(-x for x in z))
            bound(diff, top)
            if len(short) >= 2:
                bound(diff, 2)
                continue

            def bucket(poly):
                if not short:
                    return value(poly, 1)
                # For one short distance each term is in one of the
                # four groups of Section 5. Classify by its endpoint.
                return {0: 0, 1: 0, 2: None, 3: 2, 4: 3}[value(poly, 1)]

            if not short:
                a, b = bucket(y), bucket(z)
                if a // 2 == b // 2:
                    bound(diff, 1)
                if (a <= top//2) == (b <= top//2):
                    bound(diff, top//2)
            else:
                def index(poly):
                    v = bucket(poly)
                    if v is not None:
                        return v
                    # The odd-parity tree term has endpoint 2 too.
                    ell = short[0]
                    odd = add(mono(2*h-1, 2), mono(2*h), mono(2*h-1+(1+ell)//2, -1))
                    return 2 if ell % 2 and poly == odd else 1

                if index(y) == index(z):
                    bound(diff, 1)
                if index(y) // 2 == index(z) // 2:
                    bound(diff, 2)


def arithmetic():
    tested = comparisons = 0
    for h in range(2, 13):
        for j in range(5):
            rows = table(h, 6*h+1-j)
            distinct = {b: set(y for _, _, y in group) for b, group in rows.items()}
            assert max(map(len, distinct.values())) == len(distinct[()]) == 8+j
            buckets = Counter(value(y, 1) for y in distinct[()])
            assert set(buckets) == set(range(5+(j >= 3)+(j == 4)))
            assert max(buckets.values()) <= 3
            late_groups(h, j, distinct)
            for p in map(Fraction, ('1/4', '1/2', '2/3', '3/4', '9/10')):
                actual = [set(value(y, p) for y in group) for group in distinct.values()]
                expected = 8+j-(3*p-p**(h+1) == 2)-(j >= 1 and 3*p == 2)
                assert max(map(len, actual)) == expected
                tested += 1
                if h <= 3 and p in (Fraction(1, 2), Fraction(2, 3)):
                    for points in actual:
                        for width in (0, p**(2*h), p**(2*h-1), 2*p**(2*h-1), 1):
                            assert cover(points, width) == partition(tuple(points), width)
                            comparisons += 1
    print(f"known-p catalogue checks={tested} exact cover checks={comparisons}")
    print(f"late-p polynomial bounds={bound.cache_info().misses}")


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable Python assertions.')
    for horizon in (2, 3):
        for level in range(5):
            witness(horizon, 6*horizon+1-level)
    arithmetic()
    print('All checks passed.')
