"""Exact finite tests for the disclosure notes. Python 3.10+, standard library."""
from collections import Counter, deque
from fractions import Fraction as Q
from itertools import combinations
from math import prod


def graph(n, edges):
    G = [[] for _ in range(n)]
    for u, v in edges:
        G[u].append(v)
        G[v].append(u)
    return G


def extend(G, u, length):
    for _ in range(length):
        G[u].append(len(G))
        G.append([u])
        u = len(G) - 1
    return u


def distances(G, starts):
    ds = [-1] * len(G)
    todo = deque(starts)
    for v in starts:
        ds[v] = 0
    while todo:
        v = todo.popleft()
        for u in G[v]:
            if ds[u] < 0:
                ds[u] = ds[v] + 1
                todo.append(u)
    return ds


def histogram(G, S, r=1):
    # Rooted balls are trees for every test below (girth > 2r+1).
    def code(v, parent, depth):
        kids = () if depth == 0 else tuple(sorted(
            code(u, v, depth - 1) for u in G[v] if u != parent))
        return (int(v in S), kids)

    return Counter(code(v, -1, r) for v in range(len(G)))


def expected(G, S, H, p):
    # Exact on trees and on balls of radius H that are trees.
    def miss(v, parent, h):
        if v in S:
            return 0
        if not h:
            return 1
        return prod(1 - p + p * miss(u, v, h - 1) for u in G[v] if u != parent)

    return sum(1 - miss(v, -1, H) for v in range(len(G)))


def word(G, S, H):
    # All three pair distances, even if the third seed lies on the path.
    lengths = [distances(G, [u])[v] for u, v in combinations(S, 2)]
    return lengths.count(2 * H - 1), lengths.count(2 * H)


def deficits(H, p):
    return [0, p, 2*p, 3*p - p**(H+1), 2, 2+p, 4, 4+p-p**H]


WORDS = [(0, 0), (0, 1), (0, 2), (0, 3), (1, 0), (1, 1), (2, 0), (2, 1)]
SEEDS = [(4, 10, 14), (4, 9, 14), (2, 6, 9), (2, 9, 14),
         (4, 9, 12), (2, 9, 12), (1, 9, 12), (1, 9, 14)]


def check_table(G, layouts, H, ps):
    baseline = histogram(G, layouts[0], H - 1)
    for S, key in zip(layouts, WORDS):
        assert histogram(G, S, H - 1) == baseline
        assert word(G, S, H) == key
        assert min(distances(G, [i])[j] for i, j in combinations(S, 2)) >= 2*H-1
    for p in ps:
        F = [expected(G, S, H, p) for S in layouts]
        assert [(F[0] - f)/p**(2*H-1) for f in F] == deficits(H, p)


def exhaustive(G, S, H, p):
    # Independent enumeration of all edge states in the small witness.
    edges = [(1 << u) | (1 << v) for u, row in enumerate(G) for v in row if u < v]
    weights = [p**j * (1-p)**(len(edges)-j) for j in range(len(edges)+1)]
    total = 0
    for state in range(1 << len(edges)):
        reached = sum(1 << v for v in S)
        for _ in range(H):
            before = reached
            for i, edge in enumerate(edges):
                if state >> i & 1 and edge & before:
                    reached |= edge
        total += reached.bit_count() * weights[state.bit_count()]
    return total


def small_tree():
    spine = [6, 5, 4, 3, 2, 1, 0, 8, 9, 10, 11, 12]
    return graph(15, list(zip(spine, spine[1:])) + [(3, 7), (0, 13), (13, 14)])


def small():
    G = small_tree()
    p = Q(9, 10)
    check_table(G, SEEDS, 2, [Q(1, 3), Q(1, 2), p])
    for S in SEEDS:
        assert exhaustive(G, S, 2, p) == expected(G, S, 2, p)
    tied = SEEDS[2:5]
    for S in tied:
        assert Counter(distances(G, S)) == Counter(dict(enumerate([3, 5, 4, 2, 1])))
        assert distances(G, S)[7] == 2
    assert [expected(G, S, 2, p) for S in tied] == [
        Q('11.0478'), Q('10.923141'), Q('10.902')]
    a, b = (4, 9, 12), (1, 6, 9)
    assert histogram(G, a) == histogram(G, b) and word(G, a, 2) == word(G, b, 2)
    assert expected(G, a, 2, p) == expected(G, b, 2, p) == Q('10.902')
    assert [expected(G, S, 3, p) for S in (a, b)] == [Q('12.557559'), Q('13.43892')]
    a, b = (2, 6, 7, 9), (2, 7, 9, 14)
    assert histogram(G, a) == histogram(G, b) and word(G, a, 2) == word(G, b, 2)
    assert Counter(distances(G, a)) == Counter(distances(G, b))
    assert [expected(G, S, 2, p) for S in (a, b)] == [Q('11.34319'), Q('11.284141')]
    extend(G, 7, 8)
    check_table(G, SEEDS, 2, [p])
    print("15-vertex witness: eight words, 131072 layout/state pairs and both failures passed.")


def general_decoder():
    """Compare the center-counting rule and tree recursion on every triple."""
    G = small_tree()
    p = Q(2, 3)
    n = len(G)
    # Unique path to each vertex in the fixed tree, as a set of vertices.
    paths = {}
    for start in range(n):
        paths[start, start] = {start}
        todo = deque([start])
        while todo:
            v = todo.popleft()
            for w in G[v]:
                if (start, w) not in paths:
                    paths[start, w] = paths[start, v] | {w}
                    todo.append(w)
    ds = [[len(paths[u, v]) - 1 for v in range(n)] for u in range(n)]
    for H in (2, 3, 4):
        seen = {}
        for S in combinations(range(n), 3):
            # Count only terms whose union fits at a center of an observed ball.
            public = Q(0)
            for v in range(n):
                for size in (1, 2, 3):
                    for J in combinations(S, size):
                        if max(ds[v][i] for i in J) > H:
                            continue
                        union = set().union(*(paths[v, i] for i in J))
                        if any(max(ds[z][u] for u in union) < H for z in union):
                            public += (-1)**(size + 1) * p**(len(union) - 1)
            d = [ds[u][v] for u, v in combinations(S, 2)]
            short = tuple(sorted(x for x in d if x <= 2*H-2))
            report = tuple(sorted(histogram(G, S, H-1).items()))
            assert seen.setdefault(report, (public, short)) == (public, short)
            U, W = word(G, S, H)
            predicted = public - 2*U*p**(2*H-1) - W*p**(2*H)
            if len(short)+U+W == 3 and U+W:
                edges = (sum(short)+(2*H-1)*U+2*H*W)//2
                predicted += (1 if W else 2) * p**edges
            assert predicted == expected(G, S, H, p)
    print("All 1365 triple/horizon cases passed the centered decoder check.")


def arm_witness(H):
    G = [[]]
    arms = [[0] for _ in range(3)]
    frontier = [0]
    for depth in range(3*H):
        new = []
        for v in frontier:
            new.extend(extend(G, v, 1) for _ in range(3 if v == 0 else 2))
        frontier = new
        for j, arm in enumerate(arms):
            arm.append(G[arm[-1]][j if depth == 0 else 1])
    pattern = [(3,3,3),(2,2,4),(1,3,3),(2,2,2),(1,2,4),(1,2,3),(0,3,3),(1,2,2)]
    sets = [tuple(a[i+H-2] for a, i in zip(arms, row)) for row in pattern]
    check_table(G, sets, H, [Q(1, 2), Q(9, 10)])
    print(f"H={H}: shifted eight-word construction passed on {len(G)} vertices.")


def cover_bits(xs, width):
    xs = sorted(xs)
    n = 0
    while xs:
        n += 1
        right = xs[0] + width
        xs = [v for v in xs if v > right]
    return (n - 1).bit_length()


def check_thresholds():
    checks = 0
    for H in range(2, 9):
        for j in range(1, 40):
            p = Q(j, 40)
            D = deficits(H, p)
            a, b = D[3], D[-1]
            mid = max(2, min(a, b - a))
            alternatives = []
            for length in range(1, 2*H-1):
                if length % 2:
                    extra = [2+p-p**((length+1)//2)]
                else:
                    extra = [2*p-p**(1+length//2), 4-2*p**(length//2)]
                alternatives.append([0, p, 2] + extra)
            ds = sorted({abs(x-y) for vals in [D]+alternatives for x in vals for y in vals})
            for d in ds + [(x+y)/2 for x, y in zip(ds, ds[1:])]:
                bits = 3 if d < p else 2 if d < mid else 1 if d < b else 0
                assert cover_bits(D, d) == bits
                assert all(cover_bits(vals, d) <= bits for vals in alternatives)
                checks += 1
    print(f"Checked {checks} interval-cover thresholds and intermediate widths.")


def extra_round(r, m, step):
    G = [[]]
    layouts = []
    for i in range(1, m+1):
        hub = extend(G, 0, r+1)
        candidate = extend(G, hub, r+1)
        layouts.append((0, candidate))
        for j in range(1, m+1):
            if i == j:
                center = hub
            else:
                center = extend(G, candidate, r+1)
                extend(G, center, r+1)
            for _ in range(j * step):
                extend(G, center, 1)
    p = Q(2, 3)
    first = histogram(G, layouts[0], r)
    assert all(histogram(G, S, r) == first for S in layouts)
    for t in (r+1, r+2):
        y = [expected(G, S, t, p) for S in layouts]
        gap = step * p**(2*r+3) if t == r+2 else 0
        assert all(a-b == gap for a, b in zip(y, y[1:]))


def cycle_modules(H, m):
    G, layouts, prev = [], [], None
    for j in range(1, m):
        u = len(G)
        v = u + 1
        G.extend([[], []])
        layouts.append((u, v))
        for _ in range(j):
            w = extend(G, u, 2*H-1)
            G[w].append(v)
            G[v].append(w)
        for _ in range(m-j):
            tail = extend(G, u, 2*H)
            extend(G, v, 2*H)
        if prev is not None:
            G[prev].append(tail)
            G[tail].append(prev)
        prev = tail
    p = Q(3, 4)
    baseline = histogram(G, layouts[0], H-1)
    for j, S in enumerate(layouts, 1):
        assert histogram(G, S, H-1) == baseline
        y = 2 + 2*m*sum(p**i for i in range(1, H+1)) - j*p**(2*H)
        assert expected(G, S, H, p) == y


if __name__ == "__main__":
    small()
    general_decoder()
    check_thresholds()
    for h in (2, 3, 4):
        arm_witness(h)
        extra_round(h-1, 5, 2)
        cycle_modules(h, 6)
    print("Extra-round and cycle modules passed.")
