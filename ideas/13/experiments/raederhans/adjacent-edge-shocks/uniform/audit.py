"""Independent local checks of the mixed formula, counts, and pivot identity."""
from collections import Counter
from itertools import combinations, product
from math import comb, lcm


def labels(n):
    edges = [frozenset(e) for e in combinations(range(n),2)]
    adj = [sum(1<<j for j,f in enumerate(edges) if e != f and e & f)
           for e in edges]
    return edges, adj


def elements(mask):
    while mask:
        b = mask & -mask
        yield b.bit_length()-1
        mask -= b


def mixed_terms(adj, a, b):
    def choice(e):
        yield 0,1<<e
        for i in elements(adj[e]):
            yield 1<<e,1<<i
    for (p,i),(q,j) in product(choice(a),choice(b)):
        if (p|q)&(i|j):
            continue
        yield p|q, i|j


def counts(n):
    edges,adj = labels(n)
    for shared in (False,True):
        a,b = 0, edges.index({0,2} if shared else {2,3})
        observed = Counter()
        for P,I in mixed_terms(adj,a,b):
            k = P.bit_count()
            i = next(elements(I))
            kind = 0 if I.bit_count()==1 else 1 if adj[i]&I else 2
            observed[k,kind] += 1
        d = 2*n-4
        expected = ([(0,1,0),(2,2*(n-2),2*(d-1-(n-2))),
                     (n-2,(n-3)*(n+1),(d-1)**2-(n-2)-(n-3)*(n+1))]
                    if shared else
                    [(0,0,1),(0,8,2*(d-4)),(4,12*n-40,d*d-4-(12*n-40))])
        assert all(observed[i,j]==expected[i][j] for i,j in product(range(3),repeat=2))


def all_monomials(n):
    edges,adj = labels(n)
    K = (1<<len(edges))-1
    scale = lcm(*range(1,2*n-3))
    # shocks[H] counts all adjacent pairs in H. Joint survival exponent
    # for a subset F in H is shocks[H]-shocks[H-F].
    shocks = [0]*(K+1)
    for f in range(1,K+1):
        i = (f & -f).bit_length()-1
        shocks[f] = shocks[f^(1<<i)]+(adj[i]&f).bit_count()
    for b in (edges.index({0,2}),edges.index({2,3})):
        a = 0
        terms = []
        for P,I in mixed_terms(adj,a,b):
            H = K-P-I
            ex = shocks[K]-shocks[K-I] + shocks[H]
            terms.append((P,I,ex,list(elements(P))))
        for F in range(K+1):
            # Compare both sides after multiplication by 2^shocks[K].
            def direct(Q):
                if Q&F:
                    return 0
                return 1 << (shocks[K]-shocks[K-Q]+shocks[K-Q-F])
            expected = direct((1<<a)|(1<<b))-direct(1<<a)-direct(1<<b)+direct(0)
            total = 0
            for P,I,ex,variables in terms:
                if F&P or F&I != I:
                    continue
                # At p=1/2, h=1 and the integral of (1+s)^(k-1)
                # is (2^k-1)/k. Account for thinning of the unmarked edges.
                exp = ex-shocks[K-P-F]
                c = (-scale)**(2-len(variables))
                for i in variables:
                    extra = (adj[i]&(F-I)).bit_count()
                    exp += extra
                    k = extra+(adj[i]&I).bit_count()
                    c *= (scale//k)*((1<<k)-1)
                assert exp <= shocks[K]
                total += c << (shocks[K]-exp)
            assert expected*scale*scale == total, (n,b,F)
    return 2*(K+1)


def components_table(n,edges):
    # Compute components from scratch, without using any shock probabilities.
    table = []
    for mask in range(1<<len(edges)):
        blocks = [{v} for v in range(n)]
        for i in elements(mask):
            e = edges[i]
            new = set(e)
            keep = []
            for part in blocks:
                if e & part:
                    new.update(part)
                else:
                    keep.append(part)
            blocks = keep+[new]
        table.append(blocks)
    return table


def graph_checks(n):
    edges,adj = labels(n)
    table = components_table(n,edges)
    K = len(table)-1
    count = 0
    a = 0
    for b in (edges.index({0,2}),edges.index({2,3})):
        host = K-(1<<a)-(1<<b)
        shocks = [(i,j) for i,j in combinations(elements(host),2) if adj[i]>>j&1]
        for H,parts in enumerate(table):
            if H&~host or len(parts)!=1:
                continue
            bridges = {i for i in elements(H) if len(table[H-(1<<i)])>1}
            ways = sum((adj[i]&host).bit_count() for i in bridges)
            actual = 0
            for i,j in shocks:
                disconnected = len(table[H&~((1<<i)|(1<<j))])>1
                actual += disconnected
                if i in bridges and j in bridges:
                    ways -= 1
                elif i not in bridges and j not in bridges and disconnected:
                    assert H>>i&1 and H>>j&1
                    ways += 1
            assert ways == actual
            count += 1
    # Test the cancellation W=C+S and all second-difference signs.
    C = [int(len(z)==1) for z in table]
    S = [sum(len(block)==1 for block in z) for z in table]
    for j in (edges.index({0,2}),edges.index({2,3})):
        I = 1|(1<<j)
        for H,parts in enumerate(table):
            if H&I:
                continue
            def mixed(row):
                return row[H|I]-row[H|1]-row[H|(1<<j)]+row[H]
            def across(i):
                return not any(edges[i]<=block for block in parts)
            assert C[H|1]-C[H] == int(len(parts)==2 and across(0))
            assert mixed(C) == (int(len(parts)==3 and C[H|I])
                                -int(len(parts)==2 and across(0) and across(j)))
            if len(parts)==2 and S[H]==1:
                assert mixed(C)+mixed(S)==0
                assert C[H|1]+S[H|1]==C[H]+S[H]
    return count


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions must be enabled.")
    for n in range(4,36):
        counts(n)
    print("All mixed count tables passed for n=4..35.")
    print("Monomial identities at p=1/2:",sum(map(all_monomials,range(4,7))))
    print("Connected subgraphs checked for the pivot count:",sum(map(graph_checks,range(4,7))))
