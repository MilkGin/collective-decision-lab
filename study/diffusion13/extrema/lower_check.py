"""Outward integer bounds for the rank lower bound at p=1/2."""
from functools import lru_cache
from fractions import Fraction as F
from itertools import combinations

P = 100 * 2**60
ERR = 100000
C = 88 * P // 100
BETA = 38 * P // 100


def series(x):
    # Return a lower bound for -P ln(x/P) on [1/2,1].
    assert P//2 <= x <= P
    t = P*(P-x)//(P+x)
    u, term, total = t*t//P, t, 0
    for j in range(1, 60, 2):
        total += term//j
        term = term*u//P
    return 2*total


LOG2 = series(P//2)


@lru_cache(None)
def neglog(x):
    assert 0 < x <= P
    shift = P.bit_length()-x.bit_length()
    if x << shift > P:
        shift -= 1
    assert 0 <= shift <= 67
    return shift*LOG2 + series(x << shift)


def side(x, y, w):
    f = x*(2*y-P)//P
    a = ((x+w)*(2*y+2*w-P)+P-1)//P
    if f >= C:
        return 0
    if a >= C:
        return C-f
    return min(C-f, 1+(C-f)*(neglog(x)+ERR)//neglog(a))


def edge_certificate():
    seen = special = area = depth = 0
    stack = [(P//2, P//2, P//2, 1)]
    while stack:
        x, y, w, d = stack.pop()
        if x > y:
            continue
        if x+w <= P//2+(P >> 18) and y >= P-(P >> 18):
            special += 1
        elif side(x, y, w)+side(y, x, w) <= BETA:
            seen += 1
        else:
            assert d < 40 and w % 2 == 0
            h = w//2
            stack.extend((x+i, y+j, h, d+1) for i in (0, h) for j in (0, h))
            continue
        depth = max(depth, d)
        area += w*w*(1 if x == y else 2)
    assert area == P*P//4 and special
    return dict(boxes=seen, corner=special, depth=depth)


def scalar_certificate():
    count = deepest = 0
    for s in range(1, 16):
        for d in range(1, s+6):
            for i in (0, 1):
                t = min(s, F(241, 100)) if i else 1
                lhs = (F(13, 19)*s+F(6, 25)*d+F(13, 25)*i
                       + F(26, 19)*(1-F(3, 4*2**s))-F(12, 25)*(1+t))
                stack = [(P >> d, P >> i, 0)]
                length = 0
                while stack:
                    lo, hi, depth = stack.pop()
                    # r is the support failure product excluding seed edges.
                    f = hi >> s
                    assert f << s == hi and (lo >> s) << s == lo
                    gamma = F((C-f)*(s+i)*(LOG2+ERR), P*neglog(f))
                    ell = F(neglog((P >> s)+lo-(lo >> s))+ERR, P)
                    if lhs >= F(26, 19)*gamma+F(333, 250)*ell:
                        length += hi-lo
                        count += 1
                        deepest = max(deepest, depth)
                    else:
                        assert hi > lo and depth < 22, (s, d, i, lo/P, hi/P)
                        mid = (lo+hi)//2
                        stack.extend(((lo, mid, depth+1), (mid, hi, depth+1)))
                assert length == (P >> i)-(P >> d)
    return dict(intervals=count, depth=deepest)


def outside_examples():
    """Test both outside estimates independently of any histogram assumption."""
    def adjacency(n, edges, mask=-1):
        adj = [set() for _ in range(n)]
        for j, (u, v) in enumerate(edges):
            if mask >> j & 1:
                adj[u].add(v)
                adj[v].add(u)
        return adj

    def expand(adj, vertices):
        return vertices.union(*(adj[v] for v in vertices))

    def subsets(vertices):
        for j in range(1, len(vertices)+1):
            yield from map(set, combinations(vertices, j))

    def examples():
        pairs = list(combinations(range(5), 2))
        for mask in range(1 << len(pairs)):
            yield 5, [e for j, e in enumerate(pairs) if mask >> j & 1]
        # Extra cases include branches separated by a B seed, and A
        # seed incidences from the core into B's supported vertices.
        yield 8, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (4, 6), (6, 7)]
        yield 8, [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4), (3, 5),
                  (4, 5), (1, 6), (2, 6), (6, 7), (7, 4)]

    layouts = masks = repeated = 0
    for n, edges in examples():
        adj = adjacency(n, edges)
        all_v = set(range(n))
        near = expand(adj, {0})
        two = expand(adj, near)
        connected = two
        for _ in range(n-3):
            connected = expand(adj, connected)
        if connected != all_v:
            continue
        rank = len(edges)-n+1
        for b in subsets(all_v-two):
            covered = expand(adj, b)
            terms = [(len(adj[v] & b), len(adj[v]-b)) for v in covered-b if adj[v]-b]
            baseline = sum(F(1, 2**(s+1)) for s, d in terms)
            charges = baseline+sum(F(d, 2)-1 for s, d in terms)
            total = 0
            states = 1 << len(edges)
            for mask in range(states):
                opened = adjacency(n, edges, mask)
                first = expand(opened, b)
                third = expand(opened, expand(opened, first))
                total += len(third-first-{0})
            masks += states
            gain = F(total, states)
            assert 2*gain >= baseline
            for a in subsets(all_v-near):
                core = {0}
                for _ in range(n-1):
                    core = expand(adj, core)-covered-a
                q = sum(len(adj[v] & core) for v in core)//2-len(core)+1
                excess = max(0, sum(len(adj[v] & a) for v in core)-len(a))
                assert rank-q+2*gain >= F(excess, 2)+charges
                layouts += 1
                repeated += excess > 0
    assert repeated
    return dict(layouts=layouts, open_masks=masks, positive_excess=repeated)


def check():
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled.")
    assert 9*P < 4*61*3**61
    k = neglog(P*3//4)
    assert 6931*P < 10000*LOG2 < 10000*(LOG2+ERR) < 6932*P
    assert 100*(LOG2+ERR) < 241*k
    assert 3-F(12*P, 25*(k+ERR)) < F(333, 250)
    return dict(scalar=scalar_certificate(), edge=edge_certificate(),
                outside=outside_examples())


if __name__ == "__main__":
    print(check())
