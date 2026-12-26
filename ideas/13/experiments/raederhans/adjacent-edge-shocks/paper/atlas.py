"""Optional exhaustive check of both classifications through seven vertices.

Generate all simple graphs via edge masks, remove every isomorphic image and
test the predicted positives and endpoint obstructions using exact integers.
Independent of graph catalogues and of the representative lists in audit.py.
"""
from array import array
from itertools import combinations, permutations
from math import comb


def predictions(n, index):
    """Construct the stated classes directly, allowing overlaps between rows."""
    def edge(i, j):
        return 1 << index[min(i,j), max(i,j)]

    def path(seq):
        return sum(edge(i, j) for i, j in zip(seq, seq[1:]))

    full = (1 << len(index)) - 1
    line = path(list(range(n)))
    out = {line, line | edge(0, n-1), full, full ^ edge(0,1)}
    if n >= 4:
        out.add(full ^ edge(0,1) ^ edge(2,3))
        out.add(sum(edge(i,j) for i,j in combinations(range(4), 2) if (i,j) != (0,1))
                + path([0] + list(range(4,n)) + [1]))
        # Split n-2 internal vertices among three paths. At most one is direct.
        for i in range(n-1):
            for j in range(max(1,i), n-1-i):
                k = n-2-i-j
                if k < j:
                    break
                graph, cur = 0, 2
                for count in (i, j, k):
                    graph |= path([0] + list(range(cur,cur+count)) + [1])
                    cur += count
                out.add(graph)
    if n == 6:
        out.add(sum(edge(i,j) for i in range(3) for j in range(3,6)))
        out.add(full ^ path([0,1,2,0]) ^ path([3,4,5]))
        out.add(full ^ path([0,1,2]) ^ path([3,4,5]))
    return out


def check(n):
    pairs = list(combinations(range(n), 2))
    index = {pair: i for i, pair in enumerate(pairs)}
    target = predictions(n, index)
    num = 1 << len(pairs)
    # Coordinates for every relabelling, split across low and high mask bits.
    split = len(pairs) // 2

    def lookup(images):
        table = [0]
        for x in images:
            table += [t | x for t in table]
        return array('I', table)

    actions = []
    for perm in permutations(range(n)):
        images = [1 << index[tuple(sorted((perm[i], perm[j])))] for i,j in pairs]
        actions.append((lookup(images[:split]), lookup(images[split:])))

    def connected(mask):
        reached = 1
        while True:
            old = reached
            for i, (u,v) in enumerate(pairs):
                ends = (1 << u) | (1 << v)
                if (mask >> i & 1) and (reached & ends):
                    reached |= ends
            if old == reached:
                return int(reached == (1 << n)-1)

    # Both counts are constant on an orbit. Enumerate every orbit, including
    # disconnected subsets (which occur in the exponent N(G)-N(G-F)).
    used, wedges = bytearray(num), bytearray(num)
    mob = array('i', [0]) * num
    orbits = {}
    labelled = 0
    for g in range(num):
        if used[g]:
            continue
        lo = g & ((1 << split)-1)
        hi = g >> split
        orbit = {left[lo] | right[hi] for left,right in actions}
        hit = target & orbit
        target -= hit
        live = connected(g)
        degree = [sum((g >> i) & 1 for i,e in enumerate(pairs) if v in e) for v in range(n)]
        count = sum(comb(d, 2) for d in degree)
        for h in orbit:
            used[h] = 1
            mob[h] = live
            wedges[h] = count
        if live:
            labelled += len(orbit)
            orbits.setdefault(g.bit_count(), []).append((g, bool(hit)))
        else:
            assert not hit
    assert not target and all(used)
    assert labelled == {3:4, 4:38, 5:728, 6:26704, 7:1866256}[n]

    for bit in range(len(pairs)):
        step = 1 << bit
        for start in range(step,num,2*step):
            for i in range(start,start+step):
                mob[i] -= mob[i-step]
    M = wedges[-1]
    binoms = [[comb(M-i, j) for j in range(M+1)] for i in range(M+1)]

    def lift(g):
        sums = [0]*(M+1)
        f = g
        while f:
            sums[wedges[g] - wedges[g ^ f]] += mob[f]
            f = (f-1) & g
        assert sum(sums) == 1
        out = [0]*(M+1)
        for i,c in enumerate(sums):
            if c:
                for j,b in enumerate(binoms[i]):
                    out[j] += c*b
        assert all(0 <= c <= comb(M,j) for j,c in enumerate(out))
        return tuple(out)

    assert set(orbits) == set(range(n-1,len(pairs)+1))
    holes = []
    for m, graphs in sorted(orbits.items()):
        polynomials = [lift(g) for g,_ in graphs]
        predicted = {i for i,(_,winner) in enumerate(graphs) if winner}
        # At p near one x is small. Near zero x is large, so reverse the order.
        near_one = max(polynomials)
        near_zero = max(p[::-1] for p in polynomials)
        both = {i for i,p in enumerate(polynomials) if p == near_one and p[::-1] == near_zero}
        assert both == predicted, (n,m)
        if not both:
            holes.append(m)
        else:
            assert all(all(a >= b for a,b in zip(near_one, p)) for p in polynomials)
    print(f'n={n}, connected={labelled}, classes={sum(map(len, orbits.values()))}, '
          f'no uniform maximizer at m={holes}')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    for order in range(3,8):
        check(order)
