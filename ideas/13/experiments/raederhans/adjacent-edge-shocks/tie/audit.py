"""Small exact tests of the queue, the score, and the removable-pair formula."""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import runpy

lib = runpy.run_path(str(Path(__file__).resolve().parents[1]/"uniform"/"audit.py"))
labels, elements, components = (lib[k] for k in ("labels","elements","components_table"))


def queue(n, live, star, wedges):
    # z=1/2. Group actual labelled graphs by the vector of discovery times.
    M = len(star)*(n-1)//2
    exact = [0]*6
    for g, ok in enumerate(live):
        if ok:
            d = (g & star[0]).bit_count()
            for j, value in enumerate((1,d,d*(d-1))):
                exact[2*j] += value
                exact[2*j+1] += value*(2*g.bit_count()-M)
    via = [0]*6
    for t in product(range(1,n),repeat=n-1):
        s = (0,*sorted(t))
        if any(v > i for i,v in enumerate(s)):
            continue
        free = M-sum(t)
        count = 1 << free
        # Record score for z d/dz is #successes - #failures.
        d = t.count(1)
        for j, value in enumerate((1,d,d*(d-1))):
            via[2*j] += count*value
            via[2*j+1] += count*value*(2*(n-1)-sum(t))
        earlier = mean_m4 = mean_j8 = derivative_j8 = 0
        for i, found in enumerate(s,1):
            x = t.count(i)
            u = earlier-found
            assert u >= 0
            twice = 2*(int(i>1)+x)+u
            mean_m4 += twice
            mean_j8 += twice*(twice-2)+u
            derivative_j8 += 2*(twice-1)*u    # 8 times z d/dz at 1/2
            earlier += x
        assert mean_m4 == 4*(n-1)+2*free
        # Replay the search to identify the untested pairs, then complete them.
        order = [0]+sorted(range(1,n),key=lambda v:t[v-1])
        mask = tree = 0
        for i,v in enumerate(order,1):
            for w in order[i:]:
                edge = star[v] & star[w]
                if t[w-1] == i:
                    tree |= edge
                elif t[w-1] < i:
                    mask |= edge
        assert tree.bit_count() == n-1 and mask.bit_count() == free
        total = slope = 0
        subset = mask
        while True:
            g = tree | subset
            assert live[g]
            total += wedges[g]
            slope += (2*subset.bit_count()-free)*wedges[g]
            if not subset:
                break
            subset = (subset-1)&mask
        assert count*mean_j8 == 8*total and count*derivative_j8 == 8*slope
    assert exact == via


def distribution(G, slots):
    # At p=1/2 one common denominator 2^J(G). Keep p d/dp as well.
    states = {G:(1,0)}
    for q in slots:
        if q&G != q:
            continue
        new = {}
        for g,(mass,der) in states.items():
            for h,sign in ((g,1),(g & ~q,-1)):
                u,v = new.get(h,(0,0))
                new[h] = u+mass,v+der+sign*mass
        states = new
    return states


def test(n):
    edges,adj = labels(n)
    star = [sum(1<<j for j,e in enumerate(edges) if v in e) for v in range(n)]
    live = [len(parts)==1 for parts in components(n,edges)]
    K = len(live)-1
    slots = [(1<<i)|(1<<j) for i,j in combinations(range(len(edges)),2) if adj[i]>>j&1]
    wedges = [sum((adj[j]&g).bit_count() for j in elements(g))//2 for g in range(K+1)]
    queue(n,live,star,wedges)
    empty = [1<<w for w in wedges]
    for i in range(len(edges)):
        bit = 1<<i
        for g in range(K+1):
            if bit&g:
                empty[g] -= empty[g^bit]
    direct = distribution(K,slots)
    for g in range(K+1):
        f = K^g
        score = (wedges[K]-wedges[f])*empty[f]
        score -= sum((adj[j]&f).bit_count()*empty[f^(1<<j)] for j in elements(f))
        score -= sum(empty[f^q] for q in slots if q&f==q)
        assert direct.get(g,(0,0)) == (empty[f],score)
    for e in ({2,3},{0,2}):
        q = 1 | (1 << edges.index(e))
        host = K^q
        other = distribution(host,slots)
        mass = slope = 0
        for h,(c,d) in other.items():
            if live[h]:
                mass += c
                slope += d
        compatible = [slot for slot in slots if not slot&q]
        marked = pivots = 0
        for g,(weight,_) in direct.items():
            if g&q == q and live[g^q]:
                marked += weight
                pivots += weight*sum(not live[(g^q)&~slot] for slot in compatible)
        assert (mass,slope) == (marked,pivots)
    print(n,"connected graphs",sum(live),"score checks",K+1,"marks OK",flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions must be enabled.")
    for n in (4,5,6):
        test(n)
