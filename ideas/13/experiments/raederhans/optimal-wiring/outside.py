"""Exact controls of (1) before introducing A and U. Stdlib only."""
from itertools import combinations
from fractions import Fraction as F
import json

Z = F(249, 500)
B = F(251, 190)
D = F(7, 125)


def reachable(vertices, graph):
    new = set(vertices)
    for v in vertices:
        new.update(graph[v])
    return new


def adjacency(n, edges, state=-1):
    graph = [set() for _ in range(n)]
    for j, (u,v) in enumerate(edges):
        if (state >> j) & 1:
            graph[u].add(v)
            graph[v].add(u)
    return graph


def layout(n, seeds, edges):
    graph = adjacency(n, edges)
    core = set(range(n)) - reachable(seeds, graph)
    R = {0}
    connected = {0}
    for _ in range(n-1):
        R = reachable(R, graph) & core
        connected = reachable(connected, graph)
    if len(connected) < n:
        return None
    assert 0 in R
    qR = sum(len(graph[v] & R) for v in R)//2 - len(R) + 1
    kR = sum(len(graph[v] - R) for v in R)
    charge = 0
    requests = hosts = 0
    for v in reachable(seeds, graph) - seeds:
        s = len(graph[v] & seeds)
        d = len(graph[v] - seeds)
        if d:
            requests += (s == d == 1)
            hosts += d*(s == 1 and d >= 3)
            charge += Z*(F(d,2)-1) + B*F(1, 2**(s+2))
    rank = len(edges) - n + 1
    need = charge + D*(requests-hosts) - Z*(rank - qR - F(kR,2))
    count = 0
    states = 1 << len(edges)
    for j in range(states):
        opened = adjacency(n, edges, j)
        step1 = reachable(seeds, opened)
        step3 = reachable(reachable(step1, opened), opened)
        count += len(step3 - step1 - {0})
    assert B*F(count, states) >= need, (n, seeds, edges)
    return states, requests > hosts


def controls():
    # Any nonempty B can be relabeled to {1,...,b}, preserving h=0.
    for n in range(4, 7):
        for b in range(1, n-2):
            seeds = set(range(1, b+1))
            pairs = [e for e in combinations(range(n),2) if e[0] or e[1] > b]
            for mask in range(1 << len(pairs)):
                if mask.bit_count() < n-1:
                    continue
                edges = [e for j,e in enumerate(pairs) if (mask >> j) & 1]
                graph = adjacency(n,edges)
                if graph[0] & reachable(seeds,graph):
                    continue
                yield n, seeds, edges
    # Additional leaves paired in an isolated component, attached through
    # a single external edge, or competing for a common support.
    core = [(0,2), (2,3), (3,1)]
    for extra in ([(1,4),(4,5),(5,1)],
                  [(1,4),(4,5),(5,1),(5,6)],
                  [(1,4),(4,5),(5,1),(5,6),(6,1)],
                  [(1,4),(4,5),(5,1),(5,6),(6,1),(5,7),(7,1)]):
        yield max(max(e) for e in extra)+1, {1}, core + extra


def check():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    total = positive = masks = 0
    for case in controls():
        record = layout(*case)
        if record:
            total += 1
            masks += record[0]
            positive += record[1]
    assert positive > 0
    return dict(layouts=total, positive_corrections=positive, open_masks=masks)


if __name__ == "__main__":
    print(json.dumps(check(), sort_keys=True))
