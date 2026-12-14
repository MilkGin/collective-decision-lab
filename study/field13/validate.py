"""Independent checks of integer formulas, class identities, and exact controls."""
import itertools as it,math,csv,gzip,random
from fractions import Fraction as Q
from collections import defaultdict
from census import graphs,calc,unpack,levels,nx,canonical,np
def brute(G,ts,F,den):
    n=len(G);es=list(G.edges());m=len(es)
    numerators=[[0]*len(ts) for _ in range(3)]
    for mask in range(1<<m):
        on=mask.bit_count();v=[r**on*(4-r)**(m-on) for r in [1,2,3]]
        a=[1<<i for i in range(n)]
        for h,(i,j) in enumerate(es):
            if mask>>h & 1:a[i]|=1<<j;a[j]|=1<<i
        reach=[0]*n
        for i in G:
            for j in G:
                if a[i]>>j&1:reach[i]|=a[j]
        for h,(i,j,k) in enumerate(ts):
            ct=(reach[i]|reach[j]|reach[k]).bit_count()
            for col,w in zip(numerators,v):col[h]+=ct*w
    for x,y in zip(numerators,F):
        assert all(a*den==b*(n*4**m) for a,b in zip(x,y))
    return (1<<m)*len(ts)
def direct(G,t,r):
    p=Q(r,4);q=1-p
    aa={v:len(set(G[v]).intersection(t)) for v in G}
    return 1-sum(q**aa[v]*math.prod(q+p*q**aa[u] for u in G[v] if u not in t)
                 for v in G if v not in t)/len(G)
def test():
    rng=random.Random(13062027)
    a=b=c=0
    for g in nx.graph_atlas_g():
        if not (4<=len(g)<=6 and g.size()<=9 and nx.is_connected(g)):continue
        ts=list(it.combinations(g,3));F,den,grp=calc(g,ts)
        c+=brute(g,ts,F,den);a+=1;b+=len(ts)
    print('atlas graphs, triples, layout-edge state combinations, exact mean checks',a,b,c,b*3)
    ntest=0
    for name in graphs:
        G,ts=unpack(name);n=len(G)
        with gzip.open('graphs/'+name+'.csv.gz','rt') as f:
            rows=list(csv.DictReader(f))
        assert len(rows)==len(ts)==math.comb(n,3)
        def same(a,b):return a['mark']==b['mark']
        def colored(t):
            H=G.copy();nx.set_node_attributes(H,{v:v in t for v in G},'mark');return H
        with gzip.open('graphs/'+name+'-orbits.txt.gz','rt') as f:oids=[int(x) for x in f]
        with open('exact.csv') as f:
            exact=[row for row in csv.DictReader(f) if row['graph']==name]
        with open('holdout.csv') as f:
            held=[row for row in csv.DictReader(f) if row['graph']==name]
        checks=set(rng.sample(range(len(ts)),50))
        for d in exact+held:
            checks.update([int(d['high_id']),int(d['low_id'])])
        for j in checks:
            for r in [1,2,3]:
                assert direct(G,ts[j],r)==Q(int(rows[j]['num'+str(25*r)]),int(rows[j]['den']))
                ntest+=1
        # Cross-check graph-isomorphism classification using NetworkX VF2++ on
        # held-out and exact S2/S3 witnesses, with no assumption of exchangeability.
        for d in exact+held:
            s=d['summary'];u,v=int(d['high_id']),int(d['low_id'])
            assert rows[u][s]==rows[v][s]
            if s in ('S2','S3') and u!=v:
                assert nx.vf2pp_is_isomorphic(colored(ts[u]),colored(ts[v]),node_label="mark")==(oids[u]==oids[v])
        # For a 3-seed assignment, independently recompute the S2 histogram.
        def sig(t):return tuple(sorted((v in t,G.degree(v),len(set(G[v])&set(t))) for v in G))
        eq={};keyset=set()
        for j in checks:
            q=rows[j]['S2']
            key=sig(ts[j]);keyset.add(key);assert eq.setdefault(q,key)==key
        assert len(eq)==len(keyset)
        # Check canonical labels under fresh vertex permutations.
        for center in G:
            ns=list(G[center]);d=len(ns)
            es=[(i,j) for i,j in it.combinations(range(d),2) if G.has_edge(ns[i],ns[j])]
            for r in range(min(3,d)+1):
                lab=list(range(d));rng.shuffle(lab)
                x=[int(i<r) for i in range(d)];y=[0]*d
                for i in range(d):y[lab[i]]=x[i]
                assert canonical(d,es,x)==canonical(d,[(lab[i],lab[j]) for i,j in es],y)
        print(name,'layout count, check cases',len(ts),len(checks))
    print('independent fractional checks',ntest)
if __name__=='__main__':test()
