"""Exact checks for the boundary-sharing construction. No graph packages needed."""
from collections import defaultdict
from fractions import Fraction as F
from math import comb, isqrt
import json


def log_bounds(y, terms=100):
    """Rational bounds on -ln(1-y) from the positive Taylor series."""
    assert 0 < y < 1
    lower = sum(y**j / j for j in range(1, terms+1))
    return lower, lower + y**(terms+1) / ((terms+1)*(1-y))


def parameters(p, s, sigma, x):
    k1, K1 = log_bounds(p)
    k2, K2 = log_bounds(p*p)
    assert 0 <= x < 1-p-sigma*K2/k1
    d = 1+int(s*k1/K2)
    assert (d-1)*K2 < s*k1 <= s*K1 <= d*k2
    return d, d-int(x*d), 1+isqrt(s-1)


def distances(g, roots, radius=None):
    queue = list(roots)
    dist = dict.fromkeys(queue, 0)
    for v in queue:
        if radius is None or dist[v] < radius:
            for u in g[v]:
                if u not in dist:
                    dist[u] = dist[v]+1
                    queue.append(u)
    return dist


def certificate(g, A, B, r, pairs):
    """Verify induced-ball isomorphisms, not only counts or local degrees.

    Each pair supplies a bijection of the two closed 2r-neighborhoods
    of corresponding groups. It exchanges the two layouts. Restriction
    and inversion match every affected r-ball, including unmarked ones.
    """
    seen = set()
    for left, right, mapping in pairs:
        dl = distances(g, left, 2*r)
        dr = distances(g, right, 2*r)
        assert set(mapping) == dl.keys()
        assert len(mapping) == len(dr) and set(mapping.values()) == dr.keys()
        for v, w in mapping.items():
            assert dl[v] == dr[w]
            assert (v in A, v in B) == (w in B, w in A)
            assert {mapping[u] for u in g[v] if u in dl} == g[w] & dr.keys()
            if dl[v] <= r:
                assert v != w and v not in seen and w not in seen
                seen.update((v, w))
    assert seen == distances(g, A | B, r).keys()
    return len(seen)


def build(r, s, sigma, d, dp, ell):
    a, t, n = 2*r-1, 2*r+2, 2*d
    g = {}
    A, B = set(), set()

    def vertex():
        v = len(g)
        g[v] = set()
        return v

    def edge(u, v):
        assert u != v and u not in g[v]
        g[u].add(v)
        g[v].add(u)

    def path(u, size, end=None):
        seq = [u]
        for j in range(size):
            v = end if end is not None and j == size-1 else vertex()
            edge(seq[-1], v)
            seq.append(v)
        return seq

    h, w = vertex(), vertex()
    path(h, 2*t+3, w)
    pairs, left, right = [], [], []
    targets, opposite = defaultdict(list), defaultdict(list)
    for index in range(n):
        def copy(seeds):
            layers = [[vertex() for _ in range(s*s if not i and sigma else s)]
                      for i in range(a+1)]
            seeds.update(layers[0])
            for i in range(a):
                for j, u in enumerate(layers[i]):
                    for v in ([layers[1][j//s]] if not i and sigma else layers[i+1]):
                        edge(u, v)
            return layers

        L, R = copy(A), copy(B)
        left.append(L)
        right.append(R)
        mapping = {u: v for x, y in zip(L, R) for u, v in zip(x, y)}
        pairs.append((L[0], R[0], mapping))
        for layer in ([1, a] if sigma and a != 1 else [a]):
            for u, v in zip(L[layer], R[layer]):
                for _ in range(ell):
                    q, z, y = (path(start, 2*r) for start in (u, v, w))
                    A.add(z[-1])
                    B.add(y[-1])
                    pairs.append(([z[-1]], [y[-1]], dict(zip(z, y))))
                    visible = 2*r-layer
                    mapping.update(zip(q[1:visible+1], z[1:visible+1]))
        for u, v in zip(L[a], R[a]):
            targets[u].extend(path(u, 2, h)[1] for _ in range(d))
            opposite[v].extend(path(v, 1)[1] for _ in range(d-dp))
            if not index:
                mapping[path(u, 1)[1]] = path(v, 2*t+3, h)[1]

    for i in range(d):
        for shift in range(dp):
            j = d+(i+shift) % d
            for u, v in zip(right[i][a], right[j][a]):
                edge(u, v)
                opposite[u].append(v)
                opposite[v].append(u)
    for _, _, mapping in pairs:
        for u, v in list(mapping.items()):
            if u in targets:
                assert len(targets[u]) == len(opposite[v]) == d
                mapping.update(zip(targets[u], opposite[v]))
    return g, A, B, pairs, h, left[0]


def rank(r, s, sigma, d, dp):
    a, n = 2*r-1, 2*d
    return (2*n*(a-sigma)*s*s - 2*n*(a+1-sigma)*s
            + n*s*d + n*s*dp//2 + s)


def failure(p, a, s, d):
    """One-copy failure via the exact distribution of reachable layer sizes."""
    dist = [F(0)]*s+[F(1)]
    for _ in range(a):
        nxt = [F(0)]*(s+1)
        for k, mass in enumerate(dist):
            q = (1-p)**k
            for i in range(s+1):
                nxt[i] += mass*comb(s, i)*(1-q)**i*q**(s-i)
        assert sum(nxt) == 1
        dist = nxt
    return sum(mass*(1-p*p)**(d*i) for i, mass in enumerate(dist))


def masked_failure(g, layer, h, p):
    """Enumerate actual open edges in a small copy, restricted to shortest routes."""
    dt = distances(g, [h])
    da = distances(g, layer[0], dt[layer[0][0]])
    core = {v for v in da if da[v]+dt[v] == dt[layer[0][0]]}
    edges = [(v, w) for v in core for w in g[v] & core if da[w] == da[v]+1]
    edges.sort(key=lambda e: da[e[0]])
    assert len(edges) <= 16
    ways = [0]*(1+len(edges))
    for mask in range(1 << len(edges)):
        reached = set(layer[0])
        for j, (v, w) in enumerate(edges):
            if v in reached and mask >> j & 1:
                reached.add(w)
        ways[mask.bit_count()] += h not in reached
    return (sum(m*p**k*(1-p)**(len(edges)-k) for k, m in enumerate(ways)),
            1 << len(edges))


def block(p, r, s, sigma, x):
    d, dp, ell = parameters(p, s, sigma, x)
    n, a, t = 2*d, 2*r-1, 2*r+2
    g, A, B, pairs, h, layers = build(r, s, sigma, d, dp, ell)
    assert dp >= 2
    assert len(distances(g, [h])) == len(g)
    assert distances(g, A)[h] == t-1 and distances(g, B)[h] > t
    assert sum(map(len, g.values()))//2-len(g)+1 == rank(r, s, sigma, d, dp)
    affected = certificate(g, A, B, r, pairs)
    if sigma == r == 1:
        other = 2*n*s+6*n*s*ell+1+(s+1)*(2*t+2)+s
        assert len(g) == 1+n*s*(2*s+d+d-dp)+other
    q = failure(p, a, s, d)
    assert (1-p)**(s*s) <= q <= 2**(a*s)*(1-p)**(s*s)
    if a == 1:
        miss = (1-p)**s
        assert q**n == (miss+(1-miss)*(1-p*p)**d)**(n*s)
    states = 0
    if a*s*s+2*d*s <= 16:
        q_ref, states = masked_failure(g, layers, h, p)
        assert q_ref == q
    return len(g), affected, states


def positive_certificate():
    """An implicit large finite example. Use only rational bounds, no sampling."""
    p, r, sigma, s, x = F(1, 2), 1, 1, 10**12, F(849, 10000)
    d, dp, ell = parameters(p, s, sigma, x)
    n, t = 2*d, 4
    # For any target, exclude both its edges. The own terminal fails by
    # time 1 with probability 2^-s. A fixed terminal of a different copy
    # and its d paths fail by time 3 with probability <= 2*2^-s.
    assert min(s, ell) >= 100
    miss = (1-p)**100
    target = (1-(1-p)**2)*(1-3*miss)-p
    # The auxiliary paths at a right terminal fail with probability
    # (1-p²)^ell. This bound covers unmarked leaves and paired input tips.
    leaf = -p*(1+(1-p*p)**100)
    # Remaining non-h vertices are terminals, three families of helper paths,
    # w, joining-path interiors and the compensating leaves at the first copy.
    remaining = 2*n*s+6*n*s*ell+1+(s+1)*(2*t+2)+s
    D_lower = n*s*(d*target+(d-dp+s)*leaf) - (1+p)*remaining
    assert D_lower > 0
    k1, K1 = log_bounds(p)
    k2, K2 = log_bounds(p*p)
    L_lower = n*s*(s-1)*k1
    upper = rank(r, s, sigma, d, dp)/L_lower
    low = F(1, 2)/K1+F(5, 4)/K2
    high = F(1, 2)/k1+F(5, 4)/k2
    assert F(5066421891, 10**9) < low < high < F(5066421892, 10**9)
    assert high < upper < F(5067, 1000)
    return dict(s=s, d=d, horizontal=dp, x=str(x), rank=rank(r, s, sigma, d, dp),
                D_lower_floor=int(D_lower), L_lower_floor=int(L_lower),
                Q_over_L_ceiling_millionths=1+int(upper*10**6),
                prefactor_floor_billionths=int(low*10**9))


def check():
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled.")
    cases = [(p, r, s, sigma, x)
             for p, sigma, x in ((F(1, 2), 0, F(1, 3)), (F(1, 2), 1, F(1, 16)),
                                 (F(1, 3), 1, F(1, 4)), (F(2, 3), 0, F(1, 5)))
             for r in (1, 2, 3) for s in (1, 2, 3)]
    cases.append((F(1, 2), 1, 7, 1, F(1, 16)))
    sizes, roots, states = zip(*(block(*case) for case in cases))
    return dict(blocks=len(cases), largest_graph=max(sizes),
                affected_roots=sum(roots), edge_states=sum(states),
                finite_example=positive_certificate())


if __name__ == "__main__":
    print(json.dumps(check(), indent=2, sort_keys=True))
