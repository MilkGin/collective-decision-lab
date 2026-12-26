"""Check CONNECTIVITY.md by direct shock propagation and ER edge enumeration."""

from collections import defaultdict
from fractions import Fraction
from itertools import combinations, product
from math import prod


def subsets(mask):
    original = mask
    while mask:
        yield mask
        mask = (mask-1) & original
    yield 0


def connected(n, edges, mask):
    components = list(range(n))
    for k, (i, j) in enumerate(edges):
        if mask >> k & 1 and components[i] != components[j]:
            old = components[j]
            components = [components[i] if x == old else x for x in components]
    return int(len(set(components)) == 1)


def law(host, shocks, a, b):
    """Each entry is (probability, p*d/dp probability), scaled by b^#shocks."""
    distribution = {host: (1, 0)}
    for pair in shocks:
        if pair & host != pair:
            continue
        following = defaultdict(lambda: (0, 0))
        for h, (w, v) in distribution.items():
            old, derivative = following[h]
            following[h] = (old + a*w, derivative + a*(w+v))
            lost = h & ~pair
            old, derivative = following[lost]
            following[lost] = (old + (b-a)*w, derivative + (b-a)*v - a*w)
        distribution = following
    return distribution


def check_shocks(n, a, b):
    edges = list(combinations(range(n), 2))
    bits = [1 << i for i in range(len(edges))]
    k = (1 << len(edges))-1
    shocks = [bits[i] | bits[j] for i, j in combinations(range(len(edges)), 2)
              if set(edges[i]) & set(edges[j])]
    jcount = [sum(f & h == f for f in shocks) for h in range(k+1)]
    conn = [connected(n, edges, h) for h in range(k+1)]
    laws = [law(f, shocks, a, b) for f in range(k+1)]
    # (5) multiplied by (2n-4)Z. Use the undivided identity even when Z=0.
    for f, dist in enumerate(laws):
        assert sum(w for w, v in dist.values()) == b**jcount[f]
        assert sum(v for w, v in dist.values()) == 0
        rhs = -sum((jcount[f]-jcount[f ^ e]) * dist.get(e, (0, 0))[0]
                   for e in bits if e & f)
        rhs -= sum(dist.get(pair, (0, 0))[0] for pair in shocks)
        assert rhs == dist.get(0, (0, 0))[1]
        for h in subsets(f):
            # A fixed survivor graph has all its incident shocks absent.
            expected = a**(jcount[f]-jcount[f ^ h])*laws[f ^ h].get(0, (0, 0))[0]
            assert expected == dist.get(h, (0, 0))[0]
    # E_K[1_{I alive} partial_I C(H-I)], by actual additions/removals.
    diffs = [0]*(k+1)
    for h, (weight, _) in laws[k].items():
        for i in subsets(h):
            diffs[i] += weight*sum((-1)**j.bit_count()*conn[h ^ j] for j in subsets(i))
    p = Fraction(a, b)
    for missing in (((0, 1), (2, 3)), ((0, 1), (0, 2))):
        q = sum(bits[edges.index(edge)] for edge in missing)
        r = [sum(v in e for e in missing) for v in range(n)]
        delta = [-1 if q & mask else p**(-r[i]-r[j])-1
                 for (i, j), mask in zip(edges, bits)]
        products = [prod(delta[i] for i in range(len(bits)) if h & bits[i])
                    for h in range(k+1)]
        scale = b**(jcount[k]-jcount[k ^ q])
        # (3) and (15), computed by a route independent of both target hosts.
        zero = sum((-1)**i.bit_count()*products[i]*w for i, (w, _) in laws[k].items())
        reliable = sum(products[i]*v for i, v in enumerate(diffs))
        assert zero == laws[k ^ q].get(0, (0, 0))[0]*scale
        assert reliable == scale*sum(w*conn[h] for h, (w, _) in laws[k ^ q].items())
        # (2), without division by a potentially zero probability.
        for h in subsets(k ^ q):
            ell = sum(r[u]+r[v] for mask, (u,v) in zip(bits, edges) if h & mask)
            f = k ^ h
            lhs = laws[k ^ q].get(h, (0, 0))[0]*laws[f].get(0, (0, 0))[0]
            rhs = laws[k].get(h, (0, 0))[0]*laws[f ^ q].get(0, (0, 0))[0]
            assert jcount[k]-jcount[k ^ q] == jcount[f]-jcount[f ^ q]+ell
            assert lhs*a**ell == rhs
    return len(laws)


def check_bfs(n, a, b):
    """Compare connected mass and the first two degree moments, scaled by b^M."""
    edges = list(combinations(range(n), 2))
    m = len(edges)
    brute = [0, 0, 0, 0]
    for h in range(1 << m):
        if not connected(n, edges, h):
            continue
        d = [0]*n
        for i, (u, v) in enumerate(edges):
            if h >> i & 1:
                d[u] += 1
                d[v] += 1
        w = a**h.bit_count() * (b-a)**(m-h.bit_count())
        for i, v in enumerate((1, sum(d), sum(x*x for x in d), sum(d)**2)):
            brute[i] += w*v
    bfs = [0]*4
    for y in product(range(1, n), repeat=n-1):
        counts = [y.count(j) for j in range(1, n+1)]
        if any(sum(counts[:j]) < j for j in range(1, n)):
            continue
        free = m-sum(y)
        w = a**(n-1)*(b-a)**(sum(y)-n+1)*b**free
        z = Fraction(a, b)
        means = [counts[0]]
        squares = [counts[0]**2]
        for j, s in enumerate(sorted(y), start=1):
            residual = sum(counts[:j])-s
            mu = 1+counts[j]+residual*z
            means.append(mu)
            squares.append(mu**2+residual*z*(1-z))
        total = 2*(n-1 + free*z)
        assert total == sum(means)
        for i, v in enumerate((1, total, sum(squares), total**2+4*free*z*(1-z))):
            bfs[i] += w*v
    assert brute == bfs


def main():
    if not __debug__:
        raise SystemExit("Enable assertions.")
    for a, b in ((1, 2), (2, 3), (4, 5)):
        hosts = sum(check_shocks(n, a, b) for n in (4, 5))
        for n in (4, 5, 6):
            check_bfs(n, a, b)
        print(f"{a}/{b}: {hosts} shock laws, both missing-pair types and 3 BFS checks passed.")


if __name__ == "__main__":
    main()
