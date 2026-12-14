"""Adversarial checks of the clipping code and the path count used in the tail.
Uses the finite-tree message implementation from check.py for the first part.
"""
from itertools import combinations
from collections import defaultdict, Counter
from random import Random
from functools import lru_cache
import json
from check import comb_tree, out, Engine, spine_key, ps

def clipped_corrections():
    @lru_cache(None)
    def engine(n,a,b):
        return Engine(comb_tree(n),a,b)
    def effect(n,B,D,T,a,b):
        # Return expected count changes, scaled by the full open-state denominator.
        E=engine(n,a,b)
        x=E.curve(B|{i+n for i in D},T)
        y=E.curve(B,T)
        return [i-j for i,j in zip(x,y)]
    def shrink(n,B,D,T):
        # Encode only nearest borders, mark flags and successive capped distances.
        _,U=spine_key(n,B|{i+n for i in D})
        prev=pos=-1
        Y=set();Z=set()
        for i in sorted(set(U)|D|{n}):
            pos+=min(2*T+1,i-prev)
            if i in B:Y.add(pos)
            if i in D:Z.add(pos)
            prev=i
        return pos,Y,Z
    def layouts():
        # Exercise empty/full, singly and doubly marked sites, clipped endpoints,
        # islands of discarded spine seeds, and overlap of adjacent windows.
        for n in range(2,7):
            for mask in range(1<<(2*n)):
                yield n,{i for i in range(n) if mask>>i&1},{i for i in range(n) if mask>>(i+n)&1}
        rg=Random(1313)
        for n in [11,25,57,100]:
            for q in range(128):
                B=set(rg.sample(range(n),rg.randrange(0,n+1)))
                D=set(rg.sample(range(n),rg.randrange(1,8)))
                yield n,B,D
    cases=shorter=dropped=double=0
    for n,B,D in layouts():
        for T in ([1,2,3] if n<7 else [1,2,4,7]):
            N,Y,Z=shrink(n,B,D,T)
            assert N<=n
            for a,b in ps:
                A=effect(n,B,D,T,a,b);C=effect(N,Y,Z,T,a,b)
                assert A==[v*b**(2*(n-N)) for v in C],(n,B,D,T,a,b,N,Y,Z)
                cases+=1
                shorter+=N<n
                dropped+=len(Y)<len(B)
                double+=bool(B&D)
    return dict(cases=cases,shortened=shorter,discarded_spine_seeds=dropped,both_at_one_site=double)

def cycle_paths(n,q):
    # Enumerate all connected labelled graphs with q extra edges. Verify
    # combinatorial inequalities BEFORE multiplication by the open probabilities.
    edges=list(combinations(range(n),2))
    connected=count=largest=0
    for chosen in combinations(edges,n-1+q):
        adj=[[] for _ in range(n)]
        for u,v in chosen:adj[u].append(v);adj[v].append(u)
        parent={0:None}
        order=[0]
        for u in order:
            for v in adj[u]:
                if v not in parent:parent[v]=u;order.append(v)
        if len(order)<n:continue
        connected+=1
        degree=max(map(len,adj))
        tree_counts=Counter()
        for start in range(n):
            cert=defaultdict(set)
            stack=[(start,1<<start,0,0,0,False)]
            while stack:
                u,mask,t,parity,j,down=stack.pop()
                for v in adj[u]:
                    if mask>>v&1:continue
                    up=parent[u]==v
                    tree=up or parent[v]==u
                    P=parity
                    if not tree:P|=1<<(min(u,v)*n+max(u,v))
                    assert P not in cert[v]
                    cert[v].add(P)
                    count+=1
                    if P==0:
                        assert not (down and up)
                        tree_counts[t+1,j+int(up),v]+=1
                    stack.append((v,mask|(1<<v),t+1,P,j+int(up),down or not up))
            maximum=max(map(len,cert.values()))
            assert maximum<=2**q
            largest=max(largest,maximum)
        for (length,j,end),c in tree_counts.items():
            assert c<=degree**j
    return dict(n=n,q=q,graphs=connected,oriented_simple_paths=count,max_per_pair=largest)

if __name__=='__main__':
    if not __debug__:raise SystemExit('Use Python with assertions enabled.')
    data={'clipping':clipped_corrections()}
    print(data,flush=True)
    data['cycles']=[cycle_paths(n,q) for q in [1,2] for n in range(3,7) if n-1+q<=n*(n-1)//2]
    print(data['cycles'],flush=True)
    (out/'upper.json').write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
