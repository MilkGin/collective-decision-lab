"""Exact, offline audit of attachment delays and the marked core reduction."""
from collections import Counter
from fractions import Fraction
from heapq import heappop, heappush
from itertools import combinations, permutations
from math import inf, prod

RATES = ((1, 2), (1, 3), (2, 3))


def adjacency(n, edges, target=()):
    """Contract a target pair, preserving one bit per original edge."""
    root = {u: target[0] for u in target}
    graph = {u: {} for u in range(n) if u not in target[1:]}
    for i, (u, v) in enumerate(edges):
        u, v = root.get(u, u), root.get(v, v)
        if u != v:
            graph[u][1 << i] = v
            graph[v][1 << i] = u
    return graph


def bfs(graph, mask, target):
    distance = dict.fromkeys(target, 0)
    queue = list(target)
    for u in queue:
        for bit, v in graph[u].items():
            if mask & bit and v not in distance:
                distance[v] = distance[u] + 1
                queue.append(v)
    return distance


def split(graph, root, q):
    """Peel pendant trees toward the core. Walk even chains returning to root."""
    parent = {}
    while True:
        leaf = next((u for u in graph if u != root and len(graph[u]) == 1), None)
        if leaf is None:
            break
        (bit, v), = graph.pop(leaf).items()
        del graph[v][bit]
        parent[leaf] = (v, bit)

    junctions = {u for u in graph if u == root or len(graph[u]) != 2}
    chains = []
    used = 0
    for u in sorted(junctions):
        for bit, v in graph[u].items():
            if used & bit:
                continue
            path, bits = [u, v], [bit]
            while v not in junctions:
                bit, v = next((b, w) for b, w in graph[v].items() if b != bits[-1])
                path.append(v)
                bits.append(bit)
            for bit in bits:
                assert not used & bit
                used |= bit
            chains.append((path, bits))
    assert 2 * used.bit_count() == sum(map(len, graph.values()))
    assert len(chains) - len(junctions) + 1 == q
    assert len(junctions) <= max(1, 2*q) and len(chains) <= 3*q
    return parent, junctions, chains


def routes_to_core(seeds, parent):
    """Keep just the last seed on any attachment path toward the core."""
    for v in seeds:
        bits = 0
        while v in parent:
            v, bit = parent[v]
            bits |= bit
            if v in seeds:
                break
        else:
            yield v, bits


def compress(junctions, chains, marks):
    """Split each chain at its first and last marked interior vertices."""
    keep = junctions & marks
    links = {u: [] for u in junctions}
    for path, bits in chains:
        hits = [i for i in range(1, len(bits)) if path[i] in marks]
        cuts = [0, *(hits if len(hits) < 3 else [hits[0], hits[-1]]), len(bits)]
        keep.update(path[i] for i in cuts[1:-1])
        for a, b in zip(cuts, cuts[1:]):
            u, v = path[a], path[b]
            required = sum(bits[a:b])
            links.setdefault(u, []).append((v, b-a, required))
            links.setdefault(v, []).append((u, b-a, required))
    return keep, links


def shortest(root, marks, links, mask):
    heap = [(0, root)]
    seen = set()
    while heap:
        d, u = heappop(heap)
        if u in marks:
            return d
        if u in seen:
            continue
        seen.add(u)
        for v, length, bits in links[u]:
            if v not in seen and mask & bits == bits:
                heappush(heap, (d+length, v))
    return inf


def audit(n, edges, target, layouts, counts):
    graph = adjacency(n, edges)
    root = target[0]
    core = adjacency(n, edges, target)
    q = len(edges) - n + 1
    parent, junctions, chains = split(core, root, q)
    loop = any(path[0] == path[-1] for path, _ in chains)
    # These weights share a denominator for each rate. Include both states
    # of any edge removed during target contraction.
    states = []
    for mask in range(1 << len(edges)):
        k = mask.bit_count()
        weights = tuple(a**k * (b-a)**(len(edges)-k) for a, b in RATES)
        states.append((mask, bfs(graph, mask, target), bfs(core, mask, [root]), weights))
    for i, (_, b) in enumerate(RATES):
        assert sum(w[i] for _, _, _, w in states) == b**len(edges)

    for seeds in layouts:
        counts["layouts_with_target"] += 1
        counts["pair_layouts"] += len(target) == 2
        counts["loop_layouts"] += loop
        routes = list(routes_to_core(seeds, parent))
        dcut = sum((u in seeds) != (v in seeds) for u, v in edges)
        assert sum(bool(bits) for _, bits in routes) <= dcut
        counts["layout_edge_states"] += len(states)
        for a in range(1 + max(bits.bit_count() for _, bits in routes)):
            short = [(v, bits) for v, bits in routes if bits.bit_count() <= a]
            long = [bits for _, bits in routes if bits.bit_count() > a]
            cache = {}
            dead, missed, joint = ([0] * len(RATES) for _ in range(3))
            for mask, direct, on_core, weights in states:
                actual = min(direct.get(v, inf) for v in seeds)
                active = [(v, bits.bit_count()) for v, bits in routes if mask & bits == bits]
                assert actual == min((delay + on_core.get(v, inf) for v, delay in active),
                                     default=inf)
                marks = frozenset(v for v, bits in short if mask & bits == bits)
                if marks not in cache:
                    cache[marks] = compress(junctions, chains, marks)
                kept, links = cache[marks]
                quick = shortest(root, kept, links, mask)
                assert quick == min((on_core.get(v, inf) for v in marks), default=inf)
                assert actual <= a + quick
                counts["pruned_states"] += len(kept) < len(marks)
                if quick == inf:
                    all_failed = all(mask & bits != bits for bits in long)
                    assert not all_failed or actual == inf
                    for i, w in enumerate(weights):
                        missed[i] += w
                        if all_failed:
                            joint[i] += w
                        if actual == inf:
                            dead[i] += w
            counts["cutoff_edge_states"] += len(states)
            for i, (num, den) in enumerate(RATES):
                # Harris applies to the event of no short delivery and each
                # individual long-path failure, even with a common final edge.
                factor = prod(1 - Fraction(num, den)**bits.bit_count() for bits in long)
                assert dead[i] >= joint[i] >= missed[i] * factor
                counts["harris_checks"] += 1
                counts["with_long_routes"] += bool(long)
                counts["strict_harris"] += joint[i] > missed[i] * factor


def small_graphs():
    """All labelled graphs through order four and all order-five orbits."""
    for n in range(2, 6):
        pairs = list(combinations(range(n), 2))
        seen = set()
        for k in range(n-1, len(pairs)+1):
            for edges in combinations(pairs, k):
                if edges in seen or len(bfs(adjacency(n, edges), -1, [0])) < n:
                    continue
                if n == 5:
                    for p in permutations(range(n)):
                        seen.add(tuple(sorted(tuple(sorted((p[u], p[v]))) for u, v in edges)))
                yield n, edges
        if n == 5:
            assert len(seen) == 728


def attacks():
    # Terminal 0, two length-two seed paths sharing the final edge.
    graph = adjacency(4, [(0, 1), (1, 2), (1, 3)])
    distances = [bfs(graph, mask, [2, 3]).get(0, inf) for mask in range(8)]
    failure = Fraction(distances.count(inf), 8)
    assert failure == Fraction(5, 8) > (1 - Fraction(1, 4))**2
    # Cutoff 1 misses every route. Cutoff 2 can report zero core distance
    # even though the attachment consumes two steps.
    parent, junctions, chains = split(graph, 0, 0)
    for a, expected in [(1, inf), (2, 0)]:
        marks = {v for v, bits in routes_to_core({2, 3}, parent) if bits.bit_count() <= a}
        kept, links = compress(junctions, chains, marks)
        assert shortest(0, kept, links, 7) == expected and distances[7] == 2
    # On a cycle the two ends of the compressed chain are the same vertex.
    # Keeping just the first interior mark can lose the only open route.
    core = adjacency(4, [(0, 1), (1, 2), (2, 3), (3, 0)])
    _, junctions, chains = split(core, 0, 1)
    marks, links = compress(junctions, chains, {1, 2, 3})
    assert marks == {1, 3}
    assert shortest(0, marks, links, 8) == 1 and shortest(0, {1}, links, 8) == inf
    return {"shared_failure": str(failure), "independence_guess": "9/16",
            "one_sided_cycle_loss": True}


def check():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    counts = Counter()
    sizes = Counter()
    for n, edges in small_graphs():
        sizes[n] += 1
        for target in [(v,) for v in range(n)] + list(edges):
            free = sorted(set(range(n)) - set(target))
            layouts = (set(s) for k in range(1, len(free)+1) for s in combinations(free, k))
            audit(n, edges, target, layouts, counts)
    assert [sizes[i] for i in range(2, 6)] == [1, 4, 38, 21]
    # A longer loop with marks inside pendant trees, a terminal stem and
    # a further seed blocked by an intervening seed. Also contract the stem.
    edges = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 1),
             (2, 6), (3, 7), (4, 8), (5, 9), (6, 10)]
    for target in [(0,), (0, 1)]:
        audit(11, edges, target, [{6, 7, 8, 9, 10}, {7, 8, 9, 10}], counts)
    assert counts["strict_harris"] and counts["pruned_states"]
    return {"labelled_orders_2_to_4": 43, "order_5_orbits": 21, "extra_graphs": 1,
            "probabilities": [f"{a}/{b}" for a, b in RATES], **counts, "attacks": attacks()}


if __name__ == "__main__":
    import json
    print(json.dumps(check(), indent=2, sort_keys=True))
