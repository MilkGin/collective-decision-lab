"""Small exact checks of the swap count and the empty-graph expansion."""
from collections import defaultdict
from itertools import combinations, product
from math import lcm, comb, factorial
from pathlib import Path
import runpy

lib = runpy.run_path(str(Path(__file__).resolve().parents[1]/"uniform"/"audit.py"))
labels, elements, components = (lib[k] for k in ("labels", "elements", "components_table"))


def allocations(n):
    edges, _ = labels(n)
    parts = components(n, edges)
    star = [sum(1 << i for i, e in enumerate(edges) if v in e) for v in range(n)]
    # Vertex relabelling lets us hold the pair {0,1} fixed.
    outside = [1 << i for i, e in enumerate(edges) if not e & {0, 1}]
    frozen = sum(outside) | 1
    groups = defaultdict(list)
    connected = 0
    for mask, blocks in enumerate(parts):
        if len(blocks) != 1:
            continue
        connected += 1
        degrees = [(mask & s).bit_count() for s in star]
        status = tuple((mask & star[v] & (star[0] | star[1])).bit_count()
                       for v in range(2,n))
        groups[mask & frozen, status].append((degrees[0]-degrees[1])**2)
        neighbors = [0]*n
        for k in elements(mask):
            i,j = edges[k]
            neighbors[i] |= 1 << j
            neighbors[j] |= 1 << i
        total = sum(((neighbors[i]^neighbors[j]) & ~((1<<i)|(1<<j))).bit_count()
                    for i,j in combinations(range(n), 2))
        assert total == sum(d*(n-1-d) for d in degrees)
    split = 0
    for (base, status), squares in groups.items():
        r = status.count(1)
        if base & 1 or 2 in status:
            assert len(squares) == 2**r and sum(squares) == r*2**r
        else:
            split += 1
            counts = [sum(status[v-2] for v in block) for block in parts[base]
                      if not block & {0,1}]
            k = r-len(counts)
            assert min(counts) > 0 and k >= 1
            assert len(squares) == 2**r-2**len(counts)
            loss = sum(j*(j-1) for j in counts)
            assert (r*len(squares)-sum(squares))*(2**k-1) == loss*len(squares)
        assert sum(squares) >= (r-2)*len(squares)
    print(n, "connected", connected, "classes", len(groups), "split required", split)


def empty_graph(n):
    # At p=1/2 the numerator of Z is a count of shock subsets. Compute
    # these by union of their supports, independently of inclusion-exclusion.
    edges, adj = labels(n)
    full = (1 << len(edges))-1
    expo = [sum((adj[i] & f).bit_count() for i in elements(f))//2
            for f in range(full+1)]
    empty = [0]*(full+1)
    for f in range(full+1):
        counts = {0: 1}
        for i,j in combinations(elements(f),2):
            if adj[i] >> j & 1:
                new = dict(counts)
                for q,num in counts.items():
                    mask = q | (1 << i) | (1 << j)
                    new[mask] = new.get(mask, 0)+num
                counts = new
        assert sum(counts.values()) == 1 << expo[f]
        empty[f] = counts.get(f, 0)

    scale = lcm(*range(1,2*n-3))
    checked = 0
    hits = [0,0,0]
    # Test all hosts and two placements of the marks. The expansion
    # assigns each hit exactly its integral factor (2^k - 1)/k.
    for j in (edges.index({0,2}), edges.index({2,3})):
        a,b = 1, 1 << j
        for f in range(full+1):
            if f & (a|b) != a|b:
                continue
            def num(g):
                return empty[g] << (expo[f]-expo[g])
            def terms(I, mark, index):
                if I & mark:
                    return [(mark,-scale)]
                opts = I & adj[index]
                k = opts.bit_count()
                return [(1<<i, (2**k-1)*(scale//k)) for i in elements(opts)]
            total = [0,0,0]
            single = 0
            I = f
            while I:
                w = (-1)**I.bit_count() << expo[f^I]
                left = terms(I,a,0)
                single += w*sum(c for _,c in left)
                for (i,ci),(l,cl) in product(left,terms(I,b,j)):
                    kind = 0 if i != l else 1 if (i & (a|b)) else 2
                    total[kind] += w*ci*cl
                I = (I-1) & f
            assert single == scale*(num(f-a)-num(f))
            assert sum(total) == scale**2*(num(f-a-b)-num(f-a)-num(f-b)+num(f))
            assert total[1] >= 0 and total[2] <= 0
            if not adj[0] & b:
                assert total[1] == 0
            for k, val in enumerate(total):
                hits[k] += bool(val)
            checked += 1
    print(n, "marked residual hosts", checked, "nonzero categories", hits)


def queue(n):
    # Full polynomial in an edge weight, including all possible untested edges.
    edges,_ = labels(n)
    direct = [0]*(len(edges)+1)
    for mask,parts in enumerate(components(n,edges)):
        if len(parts) == 1:
            direct[mask.bit_count()] += 1
    search = [0]*len(direct)
    valid = 0
    for times in product(range(1,n), repeat=n-1):
        if any(i>j+1 for j,i in enumerate(sorted(times))):
            continue
        valid += 1
        # Each non-root vertex accounts for one test per step until found.
        free = len(edges)-sum(times)
        assert free >= 0
        for r in range(free+1):
            search[n-1+r] += comb(free,r)
    assert direct == search and valid == n**(n-2)
    print(n, "queue sequences", valid, "connected graph counts", sum(search))


def widths():
    for n in range(4,19):
        for r in range(n):
            for y in range(n-r):
                bound = factorial(r)*max(1,comb(r+y,2),y) << (comb(r,2)+r*y)
                size = (bound.bit_length()+1+42)//43
                capacity = (2**42-1)*(2**(43*size)-1)//(2**43-1)
                assert bound <= capacity and size <= 5
        assert n**3*factorial(n)*2**(n+comb(n,2)) < 2**255
    print("balanced digit capacities OK")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions must be enabled.")
    widths()
    for order in range(4,7):
        allocations(order)
        queue(order)
    for order in (4,5):
        empty_graph(order)
