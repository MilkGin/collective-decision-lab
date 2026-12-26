"""Direct critical slot counts for the four families in MARKS.md, no bridge formula."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from functools import cache


def examples(n):
    def path(start,first):
        return list(zip([start]+list(range(first,n-1)),range(first,n)))
    for k in (3,4):
        g = [(a+i,a+(i+1)%k) for a in (0,k,2*k) for i in range(k)]
        yield g+[(0,k),(k,2*k)]+path(1,3*k)
    g = list(combinations(range(4),2))
    yield g+path(0,4)
    g.remove((1,2))
    yield g+[(1,4),(4,2)]+path(0,5)


def direct(n, graph):
    pairs = list(combinations(range(n),2))
    E = [frozenset(e) for e in graph]
    assert len(E) == n+2 == len(set(E))
    assert sorted(sum(v in e for e in E) for v in range(n)) == [1]+[2]*(n-5)+[3]*3+[4]
    indices = [(frozenset(e),1<<i) for i,e in enumerate(pairs)]
    host = dict(indices)
    H = sum(host[e] for e in E)
    slots = [i|j for (e,i),(f,j) in combinations(indices,2) if e&f]
    touches = [0]*n
    for e in E:
        for u in e:
            touches[u] |= host[e]

    @cache
    def connected(mask):
        seen = {0}
        frontier = [0]
        while frontier:
            v = frontier.pop()
            z = touches[v]&mask
            while z:
                b = z&-z
                a,c = pairs[b.bit_length()-1]
                w = a^c^v
                if w not in seen:
                    seen.add(w)
                    frontier.append(w)
                z -= b
        return len(seen)==n

    count, total = [0,0],[0,0]
    for e,f in combinations(E,2):
        q = host[e] | host[f]
        if not connected(H^q):
            continue
        kind = int(bool(e&f))
        count[kind] += 1
        risks = Counter(t&H for t in slots if not t&q)
        total[kind] += sum(times for t,times in risks.items() if not connected(H^q^t))
    return tuple(count+total)


def check(n):
    T,U,M,P = list(direct(n,g) for g in examples(n))
    assert [t[:2] for t in (T,U,M,P)] == [(27,0),(48,0),(3,12),(8,12)]
    L = 2*n-6
    base = (L+2)*n-(n-5+9+6)
    k = base-3*L+F(10,3)
    assert T[2]==27*k and U[2]==48*(k-L)
    assert M[2]==3*(base-4*L+10) and M[3]==12*(base-3*L+F(17,2))
    assert P[2]>=8*(base-F(15,4)*L+6) and P[3]==12*(base-F(7,2)*L+F(17,2))
    # Both scores are affine in p. Compare the endpoints of [1/2,1].
    for p in (F(1,2),F(1)):
        h = 3*p*(n-3)
        w = (h-8)/27
        v = F(5,21)
        assert w > v > 0
        plus = [a+w*b for a,b in zip(P,T)]
        minus = [a+(w-v)*b+v*c for a,b,c in zip(M,T,U)]
        assert plus[:2]==minus[:2]==[h,12]
        assert plus[2]-h*plus[3]/12 > 0 > minus[2]-h*minus[3]/12
    print(n,"direct counts and both signs OK",flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions must be enabled.")
    for n in (19,20,25,36):
        check(n)
