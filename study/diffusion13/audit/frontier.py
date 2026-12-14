"""Exhaustive check for the delayed exploration used in the critical-window proof."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from math import prod


def expanded_distance(n, edges, mask):
    """Replace each link by a disjoint path. Traverse the actual open graph."""
    graph = [[] for _ in range(n)]
    k = 0
    for u, v, length in edges:
        for j in range(length):
            target = v if j+1 == length else len(graph)
            if target != v:
                graph.append([])
            if mask >> k & 1:
                graph[u].append(target)
                graph[target].append(u)
            u = target
            k += 1
    distance = {0: 0}
    queue = [0]
    for u in queue:
        for v in graph[u]:
            if v not in distance:
                distance[v] = distance[u]+1
                queue.append(v)
    return distance.get(n-1)


def lazy(n, edges, mask):
    """Reveal a compressed edge only at the earliest possible completion."""
    reached = {0}
    pending = {}
    scheduled = set()
    layers = []
    revealed = 0
    for t in range(1+sum(k for _,_,k in edges)):
        for j in list(pending):
            deadline, target = pending[j]
            if deadline == t:
                revealed |= 1 << j
                if mask >> j & 1:
                    reached.add(target)
                del pending[j]
        if n-1 in reached:
            return t, layers
        for j in list(pending):
            if pending[j][1] in reached:
                del pending[j]
        # Schedule each edge at most once, when it first crosses the cut. Do not retry failures.
        for j, (u, v, length) in enumerate(edges):
            if (u in reached) != (v in reached) and j not in scheduled:
                scheduled.add(j)
                pending[j] = (t+length, v if u in reached else u)
        if not pending:
            return None, layers
        layers.append((revealed, tuple(pending)))
    raise ArithmeticError('Unexpected unfinished exploration')


def test_instance(n, edges):
    # p=1/2. Enumerate the original edge states once. Group by which links
    # survived, checking the multiplicity and exact passage time of each mask.
    total = sum(k for _,_,k in edges)
    m = len(edges)
    frequencies = Counter()
    truth = {}
    for state in range(1 << total):
        offset = mask = 0
        for j, (_, _, length) in enumerate(edges):
            bits = (1 << length)-1
            if ((state >> offset) & bits) == bits:
                mask |= 1 << j
            offset += length
        distance = expanded_distance(n, edges, state)
        assert truth.setdefault(mask, distance) == distance
        frequencies[mask] += 1
    if truth[(1 << m)-1] is None:
        return None
    delay = max(length for _,_,length in edges)
    observations = Counter()
    histories = {}
    for mask in range(1 << m):
        d, layers = lazy(n, edges, mask)
        assert d == truth[mask]
        multiplicity = prod(2**k - 1 for j,(_,_,k) in enumerate(edges) if not (mask >> j & 1))
        assert multiplicity == frequencies[mask]
        exposure = Counter(e for _, layer in layers for e in layer)
        assert all(exposure[e] <= length for e, (_, _, length) in enumerate(edges))
        # The all-closed frontier has conditional probability at least 1/4
        # at every selected observation. Check observations even on paths
        # that eventually fail. The proof also permits an empty frontier.
        next_time = selected = 0
        for t, (revealed, layer) in enumerate(layers):
            block = prod(1-F(1, 2**edges[j][2]) for j in layer)
            # Histories contain only completed tests. Enumerate the mass of
            # their continuations, including those that never deliver.
            key = (t, revealed, mask & revealed)
            entry = histories.setdefault(key, [layer, block, 0, 0])
            assert entry[0] == layer and all(not (revealed >> j & 1) for j in layer)
            entry[2] += multiplicity
            if not any(mask >> j & 1 for j in layer):
                assert d is None
                entry[3] += multiplicity
            if t >= next_time and block >= F(1,4):
                selected += 1
                next_time = t + delay
        if d is None and len(layers) >= next_time:
            selected += 1
        observations[selected, d is None] += multiplicity
    for layer, expected, weight, closed in histories.values():
        assert closed == weight * expected
    fail = sum(x for (j, dead),x in observations.items() if dead)
    first = sum(x for (j, dead),x in observations.items() if j)
    assert first <= 4*fail
    selections = max(j for j, _ in observations)
    for k in range(1, selections+1):
        delivered = sum(x for (j, dead),x in observations.items() if not dead and j >= k)
        assert delivered*4**k <= (1 << total)*3**k
    return 1 << total, 1 << m, selections, len(histories)


def reduce_to_links(n, edges, seeds, target):
    """Identify endpoints, retain simple paths and suppress degree-two vertices.

    Edges carry their original index, even in a parallel bundle. The final
    entries give the original edge bits needed for each link to work.
    """
    def root(x):
        if x in seeds:
            return -1
        if x in target:
            return n
        return x

    graph = {k: {} for k in range(-1, n+1)}
    for j, (x, y) in enumerate(edges):
        u, v = root(x), root(y)
        if u != v:
            graph[u][j] = v
            graph[v][j] = u

    used = set()

    def walk(u, seen, path):
        if u == n:
            used.update(path)
            return
        for j, v in graph[u].items():
            if v not in seen:
                walk(v, seen | {v}, path + [j])

    walk(-1, {-1}, [])
    assert used
    core = {u: {j:v for j,v in row.items() if j in used} for u,row in graph.items()}
    kept = [-1] + [u for u in range(n) if len(core[u]) > 2] + [n]
    links = []
    used_edges = []
    seen = set()
    for u in kept:
        for j,v in core[u].items():
            if j in seen:
                continue
            chain = [j]
            while v not in kept:
                assert len(core[v]) == 2
                j,v = next((k,w) for k,w in core[v].items() if k != chain[-1])
                chain.append(j)
            assert u != v and seen.isdisjoint(chain)
            seen.update(chain)
            links.append((kept.index(u), kept.index(v), len(chain)))
            used_edges.append(sum(1 << k for k in chain))
    assert seen == used
    q = len(edges)-n+1
    d = sum((u in seeds) != (v in seeds) for u,v in edges)
    assert len(links) <= 3*(q+d-1)+1
    return len(kept), links, used_edges


def contraction_checks():
    """Compare original multi-source BFS to the reduced one for each edge state."""
    cases = states = pairs = 0
    for n in range(2, 5):
        all_edges = list(combinations(range(n), 2))
        for flags in product((0,1), repeat=len(all_edges)):
            edges = [e for e, on in zip(all_edges, flags) if on]
            graphs = []
            for mask in range(1 << len(edges)):
                graph = [[] for _ in range(n)]
                for j,(x,y) in enumerate(edges):
                    if mask >> j & 1:
                        graph[x].append(y)
                        graph[y].append(x)
                graphs.append(graph)
            for bits in range(1, (1 << n)-1):
                seeds = [u for u in range(n) if bits >> u & 1]
                dist = []
                for graph in graphs:
                    queue = seeds.copy()
                    current = dict.fromkeys(queue, 0)
                    for u in queue:
                        for v in graph[u]:
                            if v not in current:
                                current[v] = current[u]+1
                                queue.append(v)
                    dist.append(current)
                if bits == 1 and len(dist[-1]) < n:
                    break  # Original graph disconnected.
                for target in [(v,) for v in range(n)] + edges:
                    if set(target).intersection(seeds):
                        continue
                    size, links, required = reduce_to_links(n, edges, seeds, target)
                    cache = {}
                    for mask, current in enumerate(dist):
                        opened = sum(1 << j for j, need in enumerate(required)
                                     if mask & need == need)
                        if opened not in cache:
                            cache[opened] = lazy(size, links, opened)[0]
                        earliest = min((current[v] for v in target if v in current), default=None)
                        assert earliest == cache[opened]
                        states += 1
                    cases += 1
                    pairs += len(target) == 2
    return dict(terminals=cases, adjacent_pairs=pairs, edge_states=states)


def run():
    graphs = states = masks = longest = histories = 0
    for n in (2,3,4):
        pairs = list(combinations(range(n), 2))
        for lengths in product(range(3), repeat=len(pairs)):
            edges = [(u,v,k) for (u,v), k in zip(pairs, lengths) if k]
            case = test_instance(n, edges)
            if case is not None:
                a,b,c,h = case
                histories += h
                graphs += 1
                states += a
                masks += b
                longest = max(longest,c)
    # Parallel paths and a failed competing arrival.
    for edges in [[(0,1,2),(0,1,2),(1,2,1),(1,2,3)],
                  [(0,1,1),(0,1,3),(1,2,2),(0,2,4)]]:
        a,b,c,h = test_instance(3, edges)
        histories += h
        graphs += 1
        states += a
        masks += b
        longest = max(longest,c)
    return dict(instances=graphs, edge_states=states, compressed_states=masks,
                live_histories=histories, contraction=contraction_checks(),
                max_observations=longest)


if __name__ == "__main__":
    print(run())
