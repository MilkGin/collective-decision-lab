"""Exploratory search over summary-preserving swap constructions for the two-step gap.

All constructions below are trees on which two seed layouts share the radius-1
marked-neighbourhood histogram (seed flag, degree, number of seeded neighbours).
Ratios printed are Delta / N for p = 1/2, evaluated by the exact per-vertex formula
(in floating point for search; the base family is cross-checked in exact integers
by scan.py's missed formula).

Parts:
  A. Base two-hub family of study/diffusion13/extrema/tree.tex (lower bound 3/28 - o(1)).
  B. Rooted swap-gadget families: gadgets of size <= 6; pairs with equal histogram
     difference; and self-swap single gadgets.
  C. Spider leg-swap families: zero-sum combinations of 2 or 3 leg-pattern pairs.

Usage: python constructions.py      # about 1-2 minutes, prints top ratios
"""
from collections import Counter, defaultdict
from math import ceil, log2
from fractions import Fraction as F


# ---------------------------------------------------------------- tree utilities
def adjacency(par):
    n = len(par)
    adj = [[] for _ in range(n)]
    for i in range(1, n):
        adj[i].append(par[i])
        adj[par[i]].append(i)
    return adj


def rooted_by_size(max_size):
    by_size = {1: [()]}
    all_sorted = [(1, ())]
    for n in range(2, max_size + 1):
        res = set()
        target = n - 1

        def dfs(idx, remaining, acc):
            if remaining == 0:
                res.add(tuple(acc))
                return
            for j in range(idx, len(all_sorted)):
                s, t = all_sorted[j]
                if s > remaining:
                    break
                acc.append(t)
                dfs(j, remaining - s, acc)
                acc.pop()

        dfs(0, target, [])
        lst = sorted(res)
        by_size[n] = lst
        for t in lst:
            all_sorted.append((n, t))
    return by_size


def tree_to_par(t):
    par = [-1]

    def rec(node):
        base = len(par) - 1
        for c in node:
            par.append(base)
            rec(c)

    rec(t)
    return tuple(par)


def gadget_delta(par, smask):
    """Histogram difference (unseeded) - (seeded) over the gadget's own vertices."""
    s = len(par)
    adj = adjacency(par)

    def hist(seeded):
        seeds = [False] * s
        if seeded:
            for i in range(1, s):
                if (smask >> (i - 1)) & 1:
                    seeds[i] = True
        c = Counter()
        for v in range(s):
            deg = len(adj[v]) + (1 if v == 0 else 0)  # root also touches the hub
            j = sum(1 for u in adj[v] if seeds[u])
            c[(int(seeds[v]), deg, j)] += 1
        return c

    return tuple(sorted((hist(False) - hist(True)).items()))


# ---------------------------------------------------------------- measurements
def vertex_new(adj, seeds):
    n = len(adj)
    j = [sum(1 for u in adj[v] if seeds[u]) for v in range(n)]
    tot = 0.0
    for v in range(n):
        if seeds[v]:
            continue
        p1 = 2.0 ** (-j[v])
        p2 = p1
        for u in adj[v]:
            if not seeds[u] and j[u] > 0:
                p2 *= 1 - (1 - 2.0 ** (-j[u])) / 2.0
        tot += p1 - p2
    return tot


def measure_pair(gx, sx, gy, sy, m, extra_u=0):
    """Two hubs h=0,u=1; m copies of gx at h, m copies of gy at u; l=ceil(log2 N)
    seeded pad leaves at h (both layouts). A: gx unseeded, gy seeded; B: swapped."""
    sxN, syN = len(gx), len(gy)
    N = 2 + m * (sxN + syN) + 10
    for _ in range(20):
        l = ceil(log2(N))
        N2 = 2 + m * (sxN + syN) + l + extra_u
        if N2 == N:
            break
        N = N2
    l = ceil(log2(N))
    N = 2 + m * (sxN + syN) + l + extra_u
    adj = [[], []]

    def add(a, b):
        adj[a].append(b)
        adj[b].append(a)

    add(0, 1)
    seedsA = [False] * N
    seedsB = [False] * N
    nxt = 2
    for _ in range(m):
        nodes = list(range(nxt, nxt + sxN))
        adj.extend([] for _ in range(sxN))
        nxt += sxN
        for i in range(1, sxN):
            add(nodes[i], nodes[gx[i]])
        add(0, nodes[0])
        for i in range(1, sxN):
            if (sx >> (i - 1)) & 1:
                seedsB[nodes[i]] = True
    for _ in range(m):
        nodes = list(range(nxt, nxt + syN))
        adj.extend([] for _ in range(syN))
        nxt += syN
        for i in range(1, syN):
            add(nodes[i], nodes[gy[i]])
        add(1, nodes[0])
        for i in range(1, syN):
            if (sy >> (i - 1)) & 1:
                seedsA[nodes[i]] = True
    for _ in range(l):
        v = nxt
        nxt += 1
        adj.append([])
        add(0, v)
        seedsA[v] = True
        seedsB[v] = True
    for _ in range(extra_u):
        v = nxt
        nxt += 1
        adj.append([])
        add(1, v)
        seedsA[v] = True
        seedsB[v] = True
    N = nxt
    assert len(adj) == N and len(seedsA) >= N
    seedsA = seedsA[:N]
    seedsB = seedsB[:N]

    def hist(seeds):
        j = [sum(1 for u in adj[v] if seeds[u]) for v in range(N)]
        return Counter((int(seeds[v]), len(adj[v]), j[v]) for v in range(N))

    ok = hist(seedsA) == hist(seedsB)
    ra, rb = vertex_new(adj, seedsA), vertex_new(adj, seedsB)
    return abs(ra - rb) / N, ok


# ---------------------------------------------------------------- spider legs
def leg_hist(bits):
    L = len(bits)
    c = Counter()
    for i in range(L):
        deg = 1 if i == L - 1 else 2
        j = (1 if i - 1 >= 0 and bits[i - 1] else 0) + (1 if i + 1 < L and bits[i + 1] else 0)
        c[(bits[i], deg, j)] += 1
    return c


def leg_R(bits, J):
    L = len(bits)
    js = []
    for i in range(L):
        j = (1 if i - 1 >= 0 and bits[i - 1] else 0) + (1 if i + 1 < L and bits[i + 1] else 0)
        js.append(j)
    tot = F(0)
    for i in range(L):
        if bits[i]:
            continue
        p1 = F(1, 2 ** js[i])
        p2 = p1
        for u in (i - 1, i + 1):
            if 0 <= u < L and not bits[u] and js[u] > 0:
                p2 *= 1 - (F(1, 2) - F(1, 2 ** (js[u] + 1)))
        if i == 0 and J > 0:
            p2 *= 1 - (F(1, 2) - F(1, 2 ** (J + 1)))
        tot += p1 - p2
    return tot


def hub_R(leg_bits_list, J):
    p1 = F(1, 2 ** J)
    p2 = p1
    for bits in leg_bits_list:
        if bits[0]:
            continue
        j = 1 if len(bits) > 1 and bits[1] else 0
        if j > 0:
            p2 *= 1 - (F(1, 2) - F(1, 2 ** (j + 1)))
    return p1 - p2


_seen = set()
for _L in range(1, 7):
    for _m in range(1 << _L):
        _seen |= set(leg_hist(tuple((_m >> i) & 1 for i in range(_L))).keys())
LEG_KEYS = sorted(_seen)
LEG_IDX = {k: i for i, k in enumerate(LEG_KEYS)}


def leg_dvec(legsA, legsB):
    v = [0] * len(LEG_KEYS)
    for bits in legsA:
        for k, c in leg_hist(bits).items():
            v[LEG_IDX[k]] += c
    for bits in legsB:
        for k, c in leg_hist(bits).items():
            v[LEG_IDX[k]] -= c
    # extra slot: number of legs whose hub-adjacent vertex is a seed (hub's j)
    v.append(sum(1 for x in legsA if x[0]) - sum(1 for x in legsB if x[0]))
    return tuple(v)


def evaluate_spider(legsA, legsB):
    J = sum(1 for x in legsA if x[0])
    assert J == sum(1 for x in legsB if x[0])
    assert len(legsA) == len(legsB)
    ra = sum(leg_R(a, J) for a in legsA) + hub_R(legsA, J)
    rb = sum(leg_R(b, J) for b in legsB) + hub_R(legsB, J)
    length = sum(len(x) for x in legsA)
    assert length == sum(len(x) for x in legsB)
    return float((ra - rb) / length), J, length


def spider_search(Lmax=5):
    pairs = []
    for L in range(1, Lmax + 1):
        for ai in range(1 << L):
            a = tuple((ai >> i) & 1 for i in range(L))
            for bi in range(1 << L):
                if bi == ai:
                    continue
                b = tuple((bi >> i) & 1 for i in range(L))
                pairs.append((leg_dvec([a], [b]), L, a, b))
    # 2-leg zero-sum
    by = defaultdict(list)
    for i, p in enumerate(pairs):
        by[p[0]].append(i)
    best2 = 0.0
    for d, idxs in by.items():
        neg = tuple(-x for x in d)
        for i in idxs:
            for j in by.get(neg, []):
                p, q = pairs[i], pairs[j]
                ratio, J, L = evaluate_spider([p[2], q[2]], [p[3], q[3]])
                best2 = max(best2, ratio)
    # 3-leg zero-sum using unique delta representatives (shortest length)
    rep = {}
    for d, L, a, b in pairs:
        if d not in rep or L < rep[d][0]:
            rep[d] = (L, a, b)
    deltas = list(rep.items())
    idx = {d: i for i, (d, _) in enumerate(deltas)}
    best3 = 0.0
    for i in range(len(deltas)):
        for j in range(i, len(deltas)):
            s = tuple(deltas[i][0][k] + deltas[j][0][k] for k in range(len(deltas[i][0])))
            neg = tuple(-x for x in s)
            if neg in idx and idx[neg] >= j:
                combos = [deltas[i], deltas[j], deltas[idx[neg]]]
                ratio, J, L = evaluate_spider([c[1][1] for c in combos], [c[1][2] for c in combos])
                best3 = max(best3, ratio)
    return best2, best3


def main():
    # A. base two-hub family
    gx, sx = (-1, 0, 0), 3
    gy, sy = (-1, 0, 1, 1), 6
    print("A. base two-hub family (target 3/28 = %.6f):" % (3 / 28))
    for m in (30, 100, 300):
        ratio, ok = measure_pair(gx, sx, gy, sy, m)
        assert ok
        assert ratio < 3 / 28
        print(f"   m={m:3d}: ratio={ratio:.6f}")

    # B. gadgets up to size 6
    by_size = rooted_by_size(6)
    gadgets = []
    for s in range(2, 7):
        for t in by_size[s]:
            g = tree_to_par(t)
            for mask in range(1, 1 << (s - 1)):
                gadgets.append((g, mask, gadget_delta(g, mask)))
    print("B. gadgets:", len(gadgets))
    # self-swap
    best_self = (0.0, None)
    for g, mask, _ in gadgets:
        ratio, ok = measure_pair(g, mask, g, mask, 40)
        if ok and ratio > best_self[0]:
            best_self = (ratio, (len(g), g, mask))
    print("   self-swap max: %.6f  %s" % best_self)
    # matched pairs with same delta class
    groups = defaultdict(list)
    for g, mask, d in gadgets:
        groups[d].append((g, mask))
    n_pairs = 0
    best_pair = (0.0, None)
    for d, lst in groups.items():
        if len(lst) < 2:
            continue
        for i in range(len(lst)):
            for j in range(i + 1, len(lst)):
                (a, ma), (b, mb) = lst[i], lst[j]
                if a == b:
                    continue
                ratio, ok = measure_pair(a, ma, b, mb, 40)
                n_pairs += 1
                if ok and ratio > best_pair[0]:
                    best_pair = (ratio, (len(a), a, ma, len(b), b, mb))
    print("   matched gadget pairs tested:", n_pairs)
    print("   best matched pair: %.6f  %s" % best_pair)
    assert best_pair[0] < 3 / 28

    # C. spider leg-swap
    b2, b3 = spider_search(5)
    print("C. spider leg-swaps (L<=5): best 2-leg %.6f, best 3-leg %.6f" % (b2, b3))
    assert max(b2, b3) < 3 / 28


if __name__ == '__main__':
    main()