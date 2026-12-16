"""Check pendant replacements at p=1/2 by enumerating exact open-edge masks."""
from collections import Counter
from itertools import combinations, permutations
import json


def graph(n, edges, mask=-1):
    adj = [[] for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        if mask >> i & 1:
            adj[u].append(v)
            adj[v].append(u)
    return adj


def distances(adj, seeds):
    # Use a common sentinel when comparing graphs of different orders.
    dist = [float('inf')] * len(adj)
    queue = list(seeds)
    for v in queue:
        dist[v] = 0
    for v in queue:
        for w in adj[v]:
            if dist[w] > dist[v]+1:
                dist[w] = dist[v]+1
                queue.append(w)
    return dist


def histogram(adj, seeds):
    """Canonical rooted induced one-balls, including edges between neighbors."""
    def record(v):
        return (v in seeds, min((tuple(u in seeds for u in order),
                                 tuple(j in adj[i] for i, j in combinations(order, 2)))
                                for order in permutations(adj[v])))
    return Counter(record(v) for v in range(len(adj)))


def trial(n, tree, deleted, a, b, t):
    q = len(deleted)
    original = tree + deleted
    enlarged = list(tree)
    for side in (0, 1):
        for edge in deleted:
            enlarged.append((edge[side], len(enlarged)+1))
    new_a = a | set(range(n, n+2*q))
    old, new = graph(n, original), graph(n+2*q, enlarged)
    assert all(len(old[i]) == len(new[i]) for i in range(n))
    assert len(enlarged) == len(new)-1 and max(distances(new, {0})) < len(new)
    assert 2 <= distances(new, new_a)[0] < t <= distances(new, b)[0]
    def degrees(seeds):
        return Counter(len(new[v]) for v in seeds if v != 0)

    assert degrees(new_a) == degrees(b) + Counter({1: 2*q})
    assert sum(map(len, new))-sum(map(len, old)) == 2*q
    endpoints = {v for e in deleted for v in e}
    for seeds, replaced, delta in ((a, new_a, 2*q), (b, b, 0)):
        before = sum(len(old[v]) for v in seeds)
        after = sum(len(new[v]) for v in replaced)
        assert after-before == len(replaced)-len(seeds) == delta
        # Neighbor colors at an unaffected center persist. The entire
        # induced ball may change if a deleted edge closes a triangle.
        for v in set(range(n))-endpoints:
            assert (v in seeds) == (v in replaced)
            assert len(seeds.intersection(old[v])) == len(replaced.intersection(new[v]))

    # For each fixed tree state, subtract the coupled arrival counts
    # from the independent ones with common denominator 2^(2q).
    side_states = 1 << q
    strict_root = 0
    for base in range(1 << len(tree)):
        diff = [[0]*(n+1) for _ in range(n)]
        for extra in range(side_states**2):
            adj = graph(n+2*q, enlarged, base | (extra << len(tree)))
            independent = distances(adj, new_a)
            for v in range(n):
                if independent[v] <= n:
                    diff[v][independent[v]] += 1
            first, second = divmod(extra, side_states)
            if first != second:
                continue
            # Equal half-masks mean both pendant edges inherit the old bit.
            before = graph(n, original, base | (first << len(tree)))
            da, db = distances(before, a), distances(before, b)
            reduced_b = distances(adj, b)
            for v in range(n):
                assert independent[v] <= da[v] and reduced_b[v] >= db[v]
                if independent[v] <= n:
                    diff[v][independent[v]] -= side_states
        for v, bins in enumerate(diff):
            running = 0
            for time, count in enumerate(bins):
                running += count
                assert running >= 0
                if v == 0 and time == t-1 and running:
                    strict_root += 1
    return strict_root


def check():
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled.")
    # h=0. Include a triangle through h, a triangle away from h, and
    # overlapping seed sets. The radius-one summaries are checked directly.
    cases = [
        (6, [], {2}, {3}, 3),
        (6, [(1, 4)], {2}, {3}, 3),
        (6, [(0, 6), (5, 6)], {2}, {3}, 3),
        (6, [(1, 4), (1, 6), (4, 6)], {2}, {3}, 3),
        (8, [], {2, 3}, {3, 4}, 3),
        (8, [], {2}, {4}, 4),
    ]
    trees = coupled = independent = strict_root = 0
    for length, extra, a, b, t in cases:
        edges = [(i, (i+1) % length) for i in range(length)] + extra
        n = max(max(e) for e in edges)+1
        old = graph(n, edges)
        assert histogram(old, a) == histogram(old, b)
        assert 2 <= distances(old, a)[0] < t <= distances(old, b)[0]
        q = len(edges)-n+1
        count = 0
        for deleted in combinations([e for e in edges if 0 not in e], q):
            tree = [e for e in edges if e not in deleted]
            if max(distances(graph(n, tree), {0})) >= n:
                continue
            strict_root += trial(n, tree, list(deleted), a, b, t)
            coupled += 1 << len(edges)
            independent += 1 << (len(edges)+q)
            count += 1
        assert count > 0
        trees += count
    assert strict_root > 0
    return dict(blocks=len(cases), spanning_trees=trees, coupled_masks=coupled,
                independent_masks=independent, strict_root_tree_states=strict_root)


if __name__ == "__main__":
    print(json.dumps(check(), sort_keys=True, indent=2))
