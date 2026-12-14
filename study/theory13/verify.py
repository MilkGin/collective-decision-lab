"""Finite verification for path, cycle and leaf-decorated path. Exact arithmetic.
All data are generated from the mathematical definitions. Run with Python 3.10+.
"""
from collections import Counter,defaultdict
from functools import lru_cache
from fractions import Fraction as Q
from itertools import product
import csv
from bounds import budget,bits
ps=(Q(3,10),Q(1,2),Q(4,5))
epsilons=(Q(0),Q(1,100),Q(3,100),Q(1,10))
kinds=('path','cycle','comb')

def summary(x,r,cycle=False):
    u=x[-r:]+x+x[:r] if cycle else '#'*r+x+'#'*r
    return tuple(sorted(min(v,v[::-1]) for v in (u[i:i+2*r+1] for i in range(len(x)))))

def hist(x,cycle=False):
    if cycle:
        i=x.index('1')
        return tuple(sorted(map(len,(x[i:]+x[:i])[1:].split('1')))),()
    g=list(map(len,x.split('1')))
    return tuple(sorted(g[1:-1])),tuple(sorted((g[0],g[-1])))

def descriptors(S,r,cycle):
    n=len(S);s=2*r
    m=sum(x[r]=='1' for x in S)
    short=[[],[]]
    for k in range(s):
        for l,words,den in [(0,['1'+'0'*k+'1'],s-k),(1,['#'+'0'*k+'1','1'+'0'*k+'#'],min(r,s-k))]:
            if l==0:
                # Only count windows centered on a nearest integer midpoint.
                # Counting all offsets is inaccurate near a path endpoint.
                offsets={r-(k+1)//2,r-(k+2)//2}
                den=len(offsets)
            else:offsets=range(s-k)
            v=sum(w[a:a+k+2] in words for w in S for a in offsets)
            assert v%den==0
            short[l]+=[k]*(v//den)
    a=m-(not cycle)-len(short[0])
    b=2*(not cycle)-len(short[1])
    E=n-m-sum(map(sum,short))-s*(a+b)
    assert min(a,b,E)>=0
    return m,tuple(short[0]),tuple(short[1]),a,b,E

@lru_cache(None)
def split(n,k,lo=0):
    if k==0:return ((),) if n==0 else ()
    return tuple((i,)+rest for i in range(lo,n//k+1) for rest in split(n-i,k-1,i))

def all_hist(S,r,cycle):
    m,A,B,a,b,E=descriptors(S,r,cycle)
    return {(A+tuple(u+2*r for u in L),B+tuple(u+2*r for u in R))
            for j in range(E+1) for L in split(E-j,a) for R in split(j,b)}

def actual_comb(n,r):
    # Node IDs 0,...,n-1 along backbone, n+i is a leaf.
    # Encode rooted trees by their label and sorted child encodings.
    nb=[[] for _ in range(2*n)]
    for i,j in [(i,i+1) for i in range(n-1)]+[(i,i+n) for i in range(n)]:
        nb[i].append(j);nb[j].append(i)
    names={}
    def intern(t):
        if t not in names:names[t]=len(names)
        return names[t]
    def encode(x,i,d,prev):
        return intern((x[i] if i<n else '0',tuple(sorted(encode(x,v,d-1,i) for v in nb[i] if v!=prev)) if d else ()))
    return lambda x:tuple(sorted(encode(x,i,r,-1) for i in range(2*n)))

@lru_cache(None)
def tables(n,p):
    D=p.denominator**(n+1)
    powers=[int(p**i*D) for i in range(n+2)]
    # Compute per-gap expected reach by individual node probabilities.
    I=[];E=[]
    for g in range(n+1):
        I.append(tuple(sum((powers[j] if j<=t else 0)+(powers[g+1-j] if g+1-j<=t else 0)-
                            (powers[g+1] if max(j,g+1-j)<=t else 0) for j in range(1,g+1))
                       for t in range(n+1)))
        E.append(tuple(sum(powers[1:min(g,t)+1]) for t in range(n+1)))
    return I,E,D

@lru_cache(None)
def vector(n,p,kind,shape):
    inside,ends=shape
    m=n-sum(inside)-sum(ends)
    I,E,D=tables(n,p)
    F=tuple(m*D+sum(I[g][t] for g in inside)+sum(E[g][t] for g in ends) for t in range(n+1))
    if kind=='comb':
        G=tuple(p.denominator*a+p.numerator*b for a,b in zip(F,(0,)+F[:-1]))
        return G,2*n*D*p.denominator
    return F,n*D

def extremes(n,p,kind,S,r):
    m,A,B,a,b,E=descriptors(S,r,kind=='cycle')
    I,H,D=tables(n,p);s=2*r
    ans=[]
    for t in range(n+1):
        # For comb, convolve before applying extrema.
        def val(typ,g):
            f=I if typ==0 else H
            return f[g][t] if kind!='comb' else p.denominator*f[g][t]+(p.numerator*f[g][t-1] if t else 0)
        C=m*D*(1 if kind!='comb' else p.denominator+(p.numerator if t else 0))
        C+=sum(val(0,g) for g in A)+sum(val(1,g) for g in B)+a*val(0,s)+b*val(1,s)
        marg=[val(typ,s+j)-val(typ,s+j-1) for typ,k in [(0,a),(1,b)] if k for j in range(1,E+1) for _ in range(k)]
        lo=C+(val(int(b>0),s+E)-val(int(b>0),s) if E else 0)
        hi=C+sum(sorted(marg,reverse=True)[:E])
        ans.append((lo,hi))
    return list(zip(*ans))

def direct(n,p,kind):
    """Sum over all live edge states. For comb the spine is the only seed support."""
    N=2*n if kind=='comb' else n
    m=n if kind=='cycle' else N-1
    D=p.denominator**m
    weights=[p.numerator**j*(p.denominator-p.numerator)**(m-j) for j in range(m+1)]
    states=[(e&((1<<(n-1))-1),e>>(n-1),weights[e.bit_count()]) for e in range(1<<m)]
    for s in range(1,1<<n):
        shape=hist(format(s,'0%db'%n)[::-1],kind=='cycle')
        y,v=vector(n,p,kind,shape)
        total=[0]*(n+1)
        for edge,b,w in states:
            x=s;z=0
            for t in range(n+1):
                total[t]+=w*(x.bit_count()+z.bit_count())
                xn=x|((x&edge)<<1)|((x>>1)&edge)
                if kind=='cycle' and b:xn|=((x&1)<<(n-1))|(x>>(n-1))
                if kind=='comb':z|=x&b
                x=xn
        for i,u in enumerate(total):
            assert u*v==y[i]*N*D,(n,p,kind,s,i,u,v,y[i],N,D)
    return ((1<<n)-1)*(1<<m)

def colors(adj):
    order=sorted(range(len(adj)),key=lambda v:-len(adj[v]))
    if not adj[order[0]]:return 1
    def solve(i,classes,k):
        if i==len(order):return True
        v=order[i]
        for bucket in classes:
            if not (adj[v]&bucket):
                bucket.add(v)
                if solve(i+1,classes,k):return True
                bucket.remove(v)
        return len(classes)<k and solve(i+1,classes+[{v}],k)
    return next(k for k in range(2,len(order)+1) if solve(0,[],k))

def check(n,r):
    groups={q:defaultdict(set) for q in [True,False]}
    sizes={q:Counter() for q in [True,False]}
    tree=actual_comb(n,r)
    forward={};inverse={}
    for u in range(1,1<<n):
        x=format(u,'0%db'%n)
        for q in [True,False]:
            S=summary(x,r,q)
            sizes[q][S]+=1;groups[q][S].add(hist(x,q))
        t=tree(x)
        assert forward.setdefault(S,t)==t and inverse.setdefault(t,S)==S
    for q,items in groups.items():
        for S,shapes in items.items():assert all_hist(S,r,q)==shapes
    for kind in kinds:
        q=kind=='cycle'
        for p in ps:
            req=[[] for eps in epsilons];reached=Counter();collisions=0
            radius=0;hashes=0
            for S,shapes in groups[q].items():
                # Singleton classes provide no ambiguity. Still check extrema.
                obj=[vector(n,p,kind,v) for v in shapes]
                D=obj[0][1];vs=list(set(v[0] for v in obj))
                assert all(v[1]==D for v in obj)
                hashes+=len(vs)
                collisions+=int(len(vs)<len(shapes))
                if q:assert len(vs)==len(shapes)
                lower,upper=extremes(n,p,kind,S,r)
                assert lower==tuple(map(min,zip(*vs))) and upper==tuple(map(max,zip(*vs))),(n,p,kind,r,S)
                width=max(v-u for u,v in zip(lower,upper));radius=max(radius,width)
                req[0].append(len(vs))
                if len(vs)>1:reached[0]+=sizes[q][S]
                dist={(i,j):max(abs(x-y) for x,y in zip(vs[i],vs[j])) for i in range(len(vs)) for j in range(i)}
                for k,eps in enumerate(epsilons[1:],1):
                    adj=[set() for v in vs]
                    for (i,j),d in dist.items():
                        if d*eps.denominator>2*eps.numerator*D:
                            adj[i].add(j);adj[j].add(i)
                    count=colors(adj)
                    assert (count>1)==(width*eps.denominator>2*eps.numerator*D)
                    if count>1:reached[k]+=sizes[q][S]
                    req[k].append(count)
            for i,eps in enumerate(epsilons):
                cost=bits(max(req[i]))
                lo,hi=('','') if not eps else budget(n,2*r,p,eps,kind)[:2]
                if eps:assert lo<=cost<=hi
                yield (kind,n,r,str(p),str(eps),2**n-1,len(req[i]),hashes,collisions,sum(v>1 for v in req[i]),reached[i],max(req[i]),cost,float(Q(radius,2*D)),lo,hi)

if __name__=='__main__':
    with open('direct.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow('family backbone_n p layout_edge_state_pairs'.split())
        for kind in kinds:
            for n in range(5,8 if kind=='comb' else 9):
                for p in ps:w.writerow([kind,n,str(p),direct(n,p,kind)])
        print('All edge-state checks passed.',flush=True)
    with open('small.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow('family backbone_n r p eps layouts summaries coverage_vectors_by_summary duplicate_histogram_classes requiring_message_classes requiring_message_layouts worst_messages worst_bits worst_no_message_regret lower_bits upper_bits'.split())
        for n in range(5,15):
            for r in range(1,4):
                if 2*r+1<n:w.writerows(check(n,r))
            f.flush();print('n',n,'passed',flush=True)
