"""Exact sanity checks for the rootless and strict-lift arguments."""
from fractions import Fraction as F
from itertools import combinations
from math import ceil


def graph_success(m, edges):
    """Full bond enumeration, with vertex 0 the root."""
    totals = [0] * m
    for mask in range(1 << len(edges)):
        reached = {0}
        while True:
            old = len(reached)
            for i, (v, u) in enumerate(edges):
                if (mask >> i) & 1 and (v in reached or u in reached):
                    reached.update((v, u))
            if old == len(reached):
                break
        for v in reached - {0}:
            totals[v-1] += 1
    return [F(t, 1 << len(edges)) for t in totals]


def cycle_lift(vertices, incidence, sheets):
    """Success of each site of a cycle lifted to one longer cycle."""
    m = vertices*sheets
    edges = [(v+1, (v+1) % m + 1) for v in range(m)]
    edges += [(0, v + vertices*i) for i in range(sheets) for v in incidence]
    return graph_success(m, edges)


def proxies(copies, size):
    # 3 nonroots, edges 1-2, 2-3. Two root edges at 1 and one at 3.
    # Use rho=2/3. All added leaves join the same proxy.
    rho = F(2, 3)
    edges = set(combinations(range(size), 2))
    extra = ceil(len(edges)/rho)
    n = size
    for _ in range(copies):
        edges.update(((n, n+1), (n+1, n+2), (0, n), (1, n), (2, n+2)))
        n += 3
    edges.update((0, n+i) for i in range(extra))
    n += extra
    assert len(edges) == size*(size-1)//2 + 5*copies + extra
    assert all(0 <= i < j < n for i, j in edges)
    assert len(edges) <= n*(1+rho)
    a = F(3, 4)
    assert (1+a**(size-2))/2 <= a
    return n, len(edges)


def sampling():
    """Test the largest-component comparison for all connected bases on four sites."""
    pairs = list(combinations(range(1, 5), 2))
    base_count = masks = 0
    for code in range(1 << len(pairs)):
        edges = [e for i, e in enumerate(pairs) if code >> i & 1]
        # Group vertices using only open internal edges.
        def components(mask):
            groups = [{v} for v in range(1, 5)]
            for i, (v, u) in enumerate(edges):
                if mask >> i & 1:
                    a = next(s for s in groups if u in s)
                    b = next(s for s in groups if v in s)
                    if a != b:
                        a.update(b)
                        groups.remove(b)
            return sorted(map(len, groups), reverse=True)

        if len(components((1 << len(edges))-1)) > 1:
            continue
        base_count += 1
        via_root = through_giant = all_groups = 0
        for mask in range(1 << len(edges)):
            sizes = components(mask)
            masks += 1
            # Every possible root edge is installed with probability 1/2,
            # independently of the percolation. Its marginal success is 1/4.
            through_giant += sizes[0]*(1-F(3, 4)**sizes[0])
            all_groups += sum(k*(1-F(3, 4)**k) for k in sizes)
        for installation in range(16):
            selected = [(0, v+1) for v in range(4) if installation >> v & 1]
            via_root += sum(graph_success(4, edges+selected))
        assert through_giant <= all_groups == via_root*(1 << len(edges))/16
    assert base_count == 38
    return dict(connected_bases=base_count, open_states=masks, patterns=base_count*16)


def check():
    witness = []
    masks = 0
    for vertices in (3, 4):
        for endpoints in ((1,), (1, 1), (1, 2)):
            base = cycle_lift(vertices, endpoints, 1)
            lifted = cycle_lift(vertices, endpoints, 2)
            q = vertices + len(endpoints)
            masks += (1 << q) + (1 << (2*q))
            assert lifted[:vertices] == lifted[vertices:]
            assert all(x <= y for x, y in zip(base, lifted))
            assert sum(lifted) > 2*sum(base)
            witness.append([vertices, list(endpoints), str(sum(base)/vertices),
                            str(sum(lifted)/(vertices*2))])
    # Without an internal cycle, two copies of a path give equality.
    path = [(0, 1), (1, 2), (2, 3), (3, 0)]
    assert graph_success(3, path)*2 == graph_success(
        6, path + [(0, 4), (4, 5), (5, 6), (6, 0)])
    return dict(sampling=sampling(), cycle_masks=masks, double_lifts=witness, forest_control=True,
                proxy_orders_and_edges=[proxies(k**3, k) for k in (5, 8, 16)])


if __name__ == "__main__":
    print(check())
