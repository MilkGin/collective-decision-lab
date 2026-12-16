"""Finite checks of the first-bit block construction with exact edge laws."""
from collections import Counter
from fractions import Fraction as F
from itertools import chain
from math import prod


# Each tuple holds the edges and two seed sets. Vertex 0 is distinguished.
def graph(block):
    edges, _, _ = block
    n = 1 + max(chain.from_iterable(edges))
    adj = [[] for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        adj[u].append((v, i))
        adj[v].append((u, i))
    assert len({frozenset(e) for e in edges}) == len(edges) and all(u != v for u, v in edges)
    return adj


def bfs(adj, seeds, mask=-1):
    dist = [len(adj)] * len(adj)
    queue = list(seeds)
    for u in queue:
        dist[u] = 0
    for u in queue:
        for v, i in adj[u]:
            if mask >> i & 1 and dist[v] == len(adj):
                dist[v] = dist[u] + 1
                queue.append(v)
    return dist


def histogram(adj, seeds, r):
    """Exact colored rooted-tree signatures. Check induced balls are trees."""
    def signature(root):
        seen = set()

        def visit(u, parent, depth):
            assert u not in seen
            seen.add(u)
            return (u in seeds, tuple(sorted(visit(v, u, depth-1)
                    for v, _ in adj[u] if depth and v != parent)))

        result = visit(root, None, r)
        assert sum(v in seen for u in seen for v, _ in adj[u]) == 2*(len(seen)-1)
        return result

    return Counter(signature(x) for x in range(len(adj)))


def delivery(adj, seeds, t, p):
    """OR of all simple seed paths, conditioning on each shared edge just once."""
    paths = [[] for _ in adj]

    def walk(u, seen, edges):
        paths[u].append(edges)
        if len(edges) < t:
            for v, i in adj[u]:
                if v not in seen and v not in seeds:
                    walk(v, seen | {v}, edges | {i})

    def union(family):
        if not family:
            return F(0)
        if any(not route for route in family):
            return F(1)
        i, multiplicity = Counter(chain.from_iterable(family)).most_common(1)[0]
        if multiplicity == 1:  # The surviving routes now use disjoint edges.
            return 1 - prod(1 - p**len(route) for route in family)
        return (p * union([route - {i} for route in family])
                + (1-p) * union([route for route in family if i not in route]))

    for s in seeds:
        walk(s, {s}, set())
    return [union(routes) for routes in paths]


def evaluate(block, t, p, counts):
    edges, a, b = block
    adj = graph(block)
    va, vb = (delivery(adj, seeds, t, p) for seeds in (a, b))
    f = 1 - delivery(adj, a, t-1, p)[0]
    if len(edges) <= 13:
        # Independent check using every original assignment of open edges.
        num, den = p.as_integer_ratio()
        expected = [0] * (2*len(adj)+1)
        for mask in range(1 << len(edges)):
            k = mask.bit_count()
            mass = num**k * (den-num)**(len(edges)-k)
            da, db = bfs(adj, a, mask), bfs(adj, b, mask)
            for i, d in enumerate(da+db):
                expected[i] += mass * (d <= t)
            expected[-1] += mass * (da[0] > t-1)
        assert [F(x, den**len(edges)) for x in expected] == va + vb + [f]
        counts["weighted_edge_states"] += 1 << len(edges)
    return va, vb, f, sum(va[1:]) - sum(vb[1:]) - p*(len(adj)-1)


def join(blocks, padding):
    edges, a, b = [], set(), set()
    offset = 0
    for block in blocks:
        edges.extend((u and u+offset, v and v+offset) for u, v in block[0])
        a.update(x+offset for x in block[1])
        b.update(x+offset for x in block[2])
        offset += len(graph(block))-1
    edges.extend((0, offset+i+1) for i in range(padding))
    return edges, a, b


def rank(block):
    return len(block[0]) - len(graph(block)) + 1


def verify(blocks, padding, r, t, p, counts):
    total = F(0)
    failure = F(1)
    old_a, old_b = [], []
    for block in blocks:
        edges, a, b = block
        adj = graph(block)
        assert 2*r <= bfs(adj, a)[0] < t <= bfs(adj, b)[0]
        assert histogram(adj, a, r) == histogram(adj, b, r)
        va, vb, f, surplus = evaluate(block, t, p, counts)
        d = sum((u in a) != (v in a) for u, v in edges)
        assert surplus <= p*(rank(block)-d) and (1-p)**d <= f < 1
        if rank(block) == 0:
            assert f >= (1-p**(2*r))**d
        old_a.extend(va[1:])
        old_b.extend(vb[1:])
        total += surplus
        failure *= f

    whole = join(blocks, padding)
    adj = graph(whole)
    assert histogram(adj, whole[1], r) == histogram(adj, whole[2], r)
    assert rank(whole) == sum(map(rank, blocks))
    va, vb, f, surplus = evaluate(whole, t, p, counts)
    assert failure == f
    assert all(x >= y for x, y in zip(va[1:], old_a))
    assert vb[1:] == old_b + [0]*padding
    assert va[len(old_a)+1:] == [p*(1-f)]*padding
    assert surplus >= total - p*padding*f
    excess = sum(va) - sum(vb) - p*len(adj)
    assert excess >= total - p*padding*f - p - f
    counts["joins"] += 1
    counts["strict_nonroot_gain"] += surplus > total - p*padding*f
    return excess


def arms(edges, root, lengths):
    tips = []
    start = max(chain.from_iterable(edges), default=0)+1
    for length in lengths:
        vertices = [root] + list(range(start, start+length))
        edges.extend(zip(vertices, vertices[1:]))
        tips.append(vertices[-1])
        start += length
    return tips


def boost(counts):
    # h=0, u=1, v=6. Each intermediate target sees the two independent
    # families of length-two routes to h and u by the preceding step.
    m, j, p = 8, 256, F(1, 2)
    edges = [(i, i+1) for i in range(1, 6)]
    for i in range(7, 7+j):
        edges.extend([(0, i), (1, i)])
    a = arms(edges, 0, [2]*m) + arms(edges, 1, [2]*m)
    b = arms(edges, 6, [2]*(2*m))
    block = edges, set(a), set(b)
    adj = graph(block)
    assert histogram(adj, a, 1) == histogram(adj, b, 1)
    assert bfs(adj, a)[0] == 2 and bfs(adj, b)[0] >= 3
    va, vb, f, surplus = evaluate(block, 3, p, counts)
    assert f == (1-p*p)**m
    target = 1-(1-p*(1-f))**2
    assert va[7:7+j] == [target]*j and vb[7:7+j] == [0]*j
    assert target >= p + p*(1-p)/2 and surplus > 0 and rank(block) == j-1
    return {"vertices": len(adj), "rank": rank(block), "arms_per_active_hub": m,
            "targets": j, "failure": str(f), "target_probability": str(target),
            "surplus": str(surplus)}


def attacks(counts):
    p = F(1, 2)
    edges = []
    tips = arms(edges, 0, [2, 4, 4, 3, 3, 3])
    base = edges, set(tips[:3]), set(tips[3:])
    excess = verify([base], 0, 1, 3, p, counts)
    va, vb, _, surplus = evaluate(base, 3, p, counts)
    # B reaches h exactly at the deadline more often than A reaches it.
    assert excess < surplus - p and va[0] - vb[0] == -F(41, 512)

    # A mark one step too near the root becomes visible in a changed ball.
    near = [(i, i+1) for i in range(4)], {1}, {3}
    for block, equal in [(near, True), (join([near], 1), False)]:
        adj = graph(block)
        assert (histogram(adj, block[1], 1) == histogram(adj, block[2], 1)) == equal

    # If B also arrives a step early, padding can benefit both layouts.
    early = [(0, 1), (1, 2), (0, 3), (3, 4)], {2}, {4}
    _, _, f, d = evaluate(early, 3, p, counts)
    whole = join([early, early], 10)
    adj = graph(whole)
    assert histogram(adj, whole[1], 1) == histogram(adj, whole[2], 1)
    a, b, _, _ = evaluate(whole, 3, p, counts)
    assert sum(a) == sum(b)
    lhs, rhs = -p*len(adj), 2*d-1-p-p*10*f**2
    assert lhs < rhs
    return {"negative_hub_gap": str(va[0]-vb[0]), "near_mark_breaks_histogram": True,
            "early_B_excess": str(lhs), "invalid_lower_bound": str(rhs)}


def check():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    counts = Counter()
    for r in (1, 2):
        t = 2*r+1
        path = [(i, i+1) for i in range(2*t-1)]
        tree = path, {t-1}, {t}
        cycle = path + [(2*t-1, 0)], {t-1}, {t}
        for p in (F(1, 3), F(1, 2), F(2, 3)):
            for block in (tree, cycle):
                for k, padding in [(2, 1), (3, 7)]:
                    verify([block]*k, padding, r, t, p, counts)
            verify([tree, cycle], 2, r, t, p, counts)
    attacks_result = attacks(counts)
    witness = boost(counts)
    return {**counts, "boost": witness, "attacks": attacks_result}


if __name__ == "__main__":
    import json
    print(json.dumps(check(), indent=2, sort_keys=True))
