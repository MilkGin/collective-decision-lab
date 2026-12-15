"""Boundary tests using unions of path events and exact rational inequalities."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, permutations
from math import ceil, comb, prod


def finite_graph():
    """u and v have the same marked one-hop profile when seeded separately."""
    u, v, a, b, w = range(5)
    graph = [set() for _ in range(5)]

    def connect(x, y):
        graph[x].add(y)
        graph[y].add(x)

    def bridges(x, y, size):
        for _ in range(size):
            z = len(graph)
            graph.append(set())
            connect(x, z)
            connect(y, z)

    bridges(u, a, 8)
    bridges(u, b, 8)
    bridges(v, w, 16)
    connect(w, a)
    bridges(a, b, 128)
    return graph, u, v


def profile(adj, seed):
    # The witness is triangle-free. All induced one-balls are stars.
    assert all(not (adj[x] & adj[y]) for x, nb in enumerate(adj) for y in nb)
    return Counter((len(nb), x == seed, seed in nb) for x, nb in enumerate(adj))


@lru_cache(None)
def union_probability(paths):
    """Condition on one edge in a DNF of open-path events at p=1/2."""
    if not paths:
        return F(0)
    if frozenset() in paths:
        return F(1)
    counts = Counter(e for path in paths for e in path)
    if max(counts.values()) == 1:
        return 1 - prod(1-F(1, 2**len(path)) for path in paths)
    edge = max(counts, key=lambda e: (counts[e], e))
    closed = frozenset(path for path in paths if edge not in path)
    opened = frozenset(path - {edge} for path in paths)
    return (union_probability(closed) + union_probability(opened)) / 2


def short_curve(adj, seed):
    n = len(adj)
    paths = [set() for _ in adj]
    stack = [(seed, {seed}, frozenset())]
    while stack:
        x, visited, edges = stack.pop()
        paths[x].add(edges)
        if len(edges) < 3:
            for y in adj[x] - visited:
                e = min(x,y)*n + max(x,y)
                stack.append((y, visited | {y}, edges | {e}))
    result = []
    for t in range(4):
        values = (union_probability(frozenset(path for path in subset if len(path) <= t))
                  for subset in paths)
        result.append(sum(values, F(0)) / n)
    return result


def witness():
    adj, u, v = finite_graph()
    assert profile(adj, u) == profile(adj, v)
    n = len(adj)
    q = sum(map(len, adj))//2 - n + 1
    first, second = short_curve(adj, u), short_curve(adj, v)
    p = F(1, 2)

    def h(m):
        return 1 - (1-p*p)**m

    def arms(m):
        return m * (p + (1-p)*p*h(m-1))

    assert n == 165 and q == 157 and first[:2] == second[:2]
    assert n*first[3] == 1 + 2*arms(8) + (2+p)*h(8) + 128*(1-(1-p*h(8))**2)
    assert n*second[3] == 1 + arms(16) + (1+p)*h(16)
    gap = first[3] - second[3]
    assert gap > p
    return dict(n=n, q=q, F_u=list(map(str, first)), F_v=list(map(str, second)),
                gap=str(gap), separating_cost=str((first[3]+second[3])/2))


def endpoint_field():
    """The block labels by themselves can fail even if the pair meets the tail bound."""
    # Three hubs with 128 arms of length 24 per hub and two links
    # (paths of 12 edges each) between consecutive hubs. Target leaves
    # are split 2:1:2. Compare arm distances (3,4,18) and (18,18,18).
    other = 3*(1+128*24)+2*11
    unit = 200000
    n = 5*unit + other
    p, eps = F(1, 2), F(1, 8)

    def signal(d):
        return p*(1-(1-p**d)**128)

    # At t=4, only the first early group has reached targets.
    through_four = (2*unit*p+other)/n
    assert through_four < 2*eps
    # At any time, a path to a different hub must traverse its 12-edge
    # link. Union bound over two links, irrespective of other routes.
    remote = 2*p**12
    residual = (unit*p + 5*unit*(signal(18)+remote) + other)/n
    assert residual < eps
    # At t=5, the late layout still reaches no target.
    gap = (2*unit*signal(3) + unit*signal(4) - other)/n
    assert gap > 2*eps
    return dict(n=n, t=4, early_upper=str(through_four),
                tail_upper=str(residual),
                gap_at_five_lower=str(gap))


def check_chain(links, width, targets, shared, radius, options):
    """Build the graph and verify local indistinguishability by an explicit map."""
    adj = [[] for _ in range(links + 1)]
    coord = [(j, -1) for j in range(links + 1)]

    def add(ends, label):
        x = len(adj)
        adj.append(ends)
        coord.append(label)
        for y in ends:
            adj[y].append(x)

    for j in range(links):
        for k in range(width):
            add([j, j+1], (j, k))
    target_start = len(adj)
    for k in range(targets):
        add([0, 1] if k < shared else [0], None)

    def distances(roots, limit=None):
        queue = list(roots)
        dist = dict.fromkeys(queue, 0)
        for x in queue:
            if dist[x] == limit:
                continue
            for y in adj[x]:
                if y not in dist:
                    dist[y] = dist[x] + 1
                    queue.append(y)
        return dist

    # One representative of each target type suffices by symmetry.
    near = distances([target_start])
    far = distances([target_start+shared])
    assert len(near) == len(far) == len(adj)
    reference = None
    sites = list(range(radius+2, links-radius, 2))
    assert len(sites) == options
    for d in sites:
        assert near[d] == 2*d-1 and far[d] == 2*d+1
        ball = distances([d], 2*radius)
        labels = {x: (coord[x][0]-d, coord[x][1]) for x in ball}
        assert len(set(labels.values())) == len(ball)
        induced = {labels[x]: {labels[y] for y in adj[x] if y in ball} for x in ball}
        if reference is None:
            reference = induced
        assert reference == induced
    for d, later in combinations(sites, 2):
        assert min(near[later], far[later]) > 2*d+1
    return len(adj), sum(map(len, adj))//2 - len(adj) + 1


def chain_examples():
    """Rescaled finite instances of the layered construction in the supplement."""
    cases = []
    for radius in (1, 2, 5):
        for options in (2, 4, 16):
            # Consecutive eligible seed sites are separated by two links.
            links = 2*radius + 2*options + 1
            width = 64
            fixed = 1 + links*(width+1)
            targets = 64*fixed
            shared = 10*fixed
            n = fixed + targets
            q = links*(width-1) + shared
            assert check_chain(links, width, targets, shared, radius, options) == (n, q)
            error = links*F(3,4)**width
            excess = (F(shared,4) - F(3,2)*fixed - targets*error)/n
            assert 0 < q <= n and excess > 0
            cases.append(dict(radius=radius, layouts=options, n=n, q=q,
                              gap_over_half=str(excess)))
    return cases


def _reachable(n, edges, mask):
    front = [(1 << v) for v in range(n)]
    by_time = [front]
    for _ in range(n-1):
        nxt = front.copy()
        for j, (x,y) in enumerate(edges):
            if mask >> j & 1:
                nxt[x] |= front[y]
                nxt[y] |= front[x]
        by_time.append(nxt)
        front = nxt
    return by_time


def small_graphs():
    """Every connected labelled simple graph of orders 2 through 5.

    Compute expected coverage in every seed layout at p=1/2 by subset
    zeta transform over edge masks. Include triangles in ball canonization.
    """
    graphs = layouts = pairs = transmissions = 0
    for n in range(2, 6):
        edges = list(combinations(range(n), 2))
        count = 1 << len(edges)
        reach = [_reachable(n, edges, mask) for mask in range(count)]
        connected = [i for i, r in enumerate(reach) if r[-1][0] == (1 << n)-1]
        graphs += len(connected)
        ball_orders = {}
        for mask in connected:
            balls = []
            for v in range(n):
                nb = [i for i in range(n) if i != v and reach[mask][1][v] >> i & 1]
                options = []
                for order in permutations(nb):
                    induced = tuple(reach[mask][1][x] >> y & 1 for x,y in combinations(order, 2))
                    options.append(((v,)+order, induced))
                balls.append(options)
            ball_orders[mask] = balls
        groups = {i: {} for i in connected}
        for seeds in range(1 << n):
            sums = [[sum(bool(seeds & comp) for comp in layer) for layer in r]
                    for r in reach]
            for bit in range(len(edges)):
                for mask in range(count):
                    if mask >> bit & 1:
                        sums[mask] = [a+b for a,b in zip(sums[mask], sums[mask^(1 << bit)])]
            for mask in connected:
                layouts += 1
                canon = tuple(sorted(min((arcs, tuple(seeds >> v & 1 for v in vs))
                                         for vs, arcs in options)
                                     for options in ball_orders[mask]))
                m = mask.bit_count()
                den = n * (1 << m)
                d = sum((seeds >> x ^ seeds >> y) & 1 for j,(x,y) in enumerate(edges)
                        if mask >> j & 1)
                row = sums[mask]
                # F_infty - F_1 <= p (|E|-d) (1-(1-p)**d) / n.
                assert 2*(row[-1]-row[1])*(1 << d) <= (m-d)*((1 << d)-1)*(1 << m)
                if m == n-1:
                    assert 2*(row[-1]-row[0]) <= den - (1 << m)
                groups[mask].setdefault(canon, []).append(row)
        for mask in connected:
            den = n*(1 << mask.bit_count())
            for group in groups[mask].values():
                if len(group) < 2:
                    continue
                assert len({row[1] for row in group}) == 1
                pairs += comb(len(group), 2)
                if any(2*(row[-1]-row[1]) > den for row in group):
                    continue  # Only check the fixed-tolerance code when its premise holds.
                for j in (1, 2, 3, 4):
                    for factor in (F(99,100), F(1), F(101,100)):
                        eps = factor / (4*j)
                        bins = ceil(F(1,4) / eps)
                        horizon = next(t for t in range(1,n)
                                       if all(row[-1]-row[t] <= eps*den for row in group))
                        groups_by_code = {}
                        for row in group:
                            key = tuple(min(bins-1, int((v-row[1]) // (2*eps*den)))
                                        for v in row[1:horizon+1])
                            key += (int(row[horizon] // (eps*den)),)
                            groups_by_code.setdefault(key, []).append(row)
                            transmissions += 1
                        for block in groups_by_code.values():
                            assert all(max(z)-min(z) <= 2*eps*den for z in zip(*block))
    return dict(connected_graphs=graphs, seed_layouts=layouts, same_profile_pairs=pairs,
                bin_codes_tested=transmissions)


def run():
    return dict(witness=witness(), endpoint=endpoint_field(), chains=chain_examples(),
                small=small_graphs())


if __name__ == "__main__":
    print(run())
