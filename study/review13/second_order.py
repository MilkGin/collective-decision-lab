"""Independent exact finite checks of the second-order proof. Standard library."""
from collections import Counter
from functools import lru_cache
from fractions import Fraction as Q
from itertools import product
from random import Random
from math import ceil, log2
from pathlib import Path

@lru_cache(None)
def f(g,t,p):
    if t<=0:return Q(0)
    return 2*p*(1-p**min(g,t))/(1-p) - max(0,min(t,g)-max(1,g+1-t)+1)*p**(g+1)
@lru_cache(None)
def u(g,t,p):
    if t<=0:return Q(0)
    return p*(1-p**min(t,g))/(1-p)
def split(s,shape):
    if '1' not in s:return [],[]
    j=s.index('1')
    if shape=='ring':
        ret=(s[j:]+s[:j])[1:].split('1')
        return list(map(len,ret)),[]
    ints=list(map(len,s.split('1')))
    return ints[1:-1], [ints[0],ints[-1]]
def curve(s,shape,p):
    interior,tails=split(s,shape)
    n=len(s); m=s.count('1')
    a=Counter(interior);b=Counter(tails)
    return [Q(m+sum(count*f(g,t,p) for g,count in a.items())+
        sum(count*u(g,t,p) for g,count in b.items()),n) for t in range(n+1)]
def weighted(A,p):
    return sum((t+1)/p**t*abs(A[t]-(1+p)*A[t-1]+p*A[t-2]) for t in range(2,len(A)))
def encode(A,p,e):
    # D computed with exact arithmetic to avoid floating-point rounding effects
    D=0
    while p**D>e*(1-p)/4:D+=1
    D=min(D,len(A)-1)
    q=[round(v/e) for v in A[:D+1]]
    w=[q[t]-round((1+p)*q[t-1]-p*q[t-2]) for t in range(2,D+1)]
    z=q[:2]
    for t,num in enumerate(w,2):
        z.append(num+round((1+p)*z[-1]-p*z[-2]))
        assert abs(num-(A[t]-(1+p)*A[t-1]+p*A[t-2])/e)<=3
    assert z==q and all(abs(v-z[min(t,D)]*e)<=e for t,v in enumerate(A))
    L=log2(1/e);d=int((L-2*log2(L))/log2(1/p))
    if 2<=d<=D:
        lhs=sum(abs(w[t-2])*(t+1)/p**t for t in range(2,d+1))
        rhs=8/(1-p)/e+3*sum((t+1)/p**t for t in range(2,d+1))
        assert lhs<=rhs
        return 1
    return 0
def make_graph(s,shape):
    n=len(s);N=n*(1+(shape=='comb'))
    edges=[(i,i+1) for i in range(n-1)]
    if shape=='ring':edges.append((n-1,0))
    if shape=='comb':edges.extend((i,i+n) for i in range(n))
    adj=[[] for _ in range(N)]
    for i,j in edges:adj[i].append(j);adj[j].append(i)
    return adj,s+'0'*(N-n)
def local(s,r,shape):
    adj,labels=make_graph(s,shape)
    def tree(v,prev,h):
        return labels[v],tuple(sorted(tree(u,v,h-1) for u in adj[v] if u!=prev)) if h>0 else ()
    assert shape!='ring' or 2*r+1<len(s)
    return Counter(tree(v,-1,r) for v in range(len(adj)))
def direct(s,p,T,shape):
    # Exact probabilities via disjoint branches on a tree or acyclic finite neighborhoods
    if shape=='ring': assert 2*T+1<len(s)
    adj,labels=make_graph(s,shape);n=len(adj)
    @lru_cache(None)
    def miss(v,prev,t):
        if labels[v]=='1':return 0
        if not t:return 1
        pr=Q(1)
        for u in adj[v]:
            if u!=prev:pr*=1-p+p*miss(u,v,t-1)
        return pr
    return [1-Q(sum(miss(i,-1,t) for i in range(n)),n) for t in range(T+1)]
def layouts(r):
    ks=list(range(2*r+2,2*r+6)); M=2
    for choices in product(range(M+1),repeat=len(ks)):
        s='1'
        for k,m in zip(ks,choices):
            s+=('0'*(k-2)+'1'+'0'*k+'1')*m+('0'*(k-1)+'1')*(2*(M-m))
        yield choices,s
def main():
    rng=Random(132106)
    n1=n2=n3=n4=n5=n6=0
    for p in (Q(1,5),Q(1,2),Q(4,5),Q(9,10)):
        for g in range(81):
            a=[f(g,t,p) for t in range(g+3)]
            b=[u(g,t,p) for t in range(g+3)]
            assert weighted(a,p)<=2*(g+2)/(1-p)
            assert weighted(b,p)<=2*(g+2)/(1-p)
            for t in range(1,g+3):
                z=(2*p**t-a[t]+a[t-1])/p**(g+1) if t<=g else 0
                assert z in {0,1,2} and (t<=g or a[t]==a[t-1])
                n1+=1
        for shape in ('ring','path'):
            for n in (50,91,144):
                for density in (0,.02,.2,.7,1):
                    s=''.join(str(int(rng.random()<density)) for _ in range(n))
                    A=curve(s,shape,p)
                    assert weighted(A,p)<=8/(1-p)
                    assert all(0<=A[t]-A[t-1]<=2*p**t for t in range(1,n+1))
                    for L in (6,12,24,45):
                        n2+=1;n3+=encode(A,p,Q(1,2**L))
    for r in (1,2):
        p=Q(4,5); t=2*r+8
        for shape in ('ring','path','comb'):
            first=None;series=[]
            for j,(choices,s) in enumerate(layouts(r)):
                summary=local(s,r,shape)
                if first is None:first=summary
                assert first==summary;n4+=1
                A=curve(s,shape,p)[:t+1]
                if shape=='comb':
                    A=[(u+p*v)/2 for u,v in zip(A,[0]+A[:-1])]
                if j%8==0:
                    assert A==direct(s,p,t,shape);n5+=1
                series.append((choices,A))
            for j,(choices,A) in enumerate(series):
                for choices2,B in series[:j]:
                    k=max(i+2*r+2 for i,(v,w) in enumerate(zip(choices,choices2)) if v!=w)
                    gap=abs(choices[k-2*r-2]-choices2[k-2*r-2])
                    factor=(1-p)/2 if shape=='comb' else Q(1)
                    assert max(abs(v-w) for v,w in zip(A,B))>=factor*(1-p)*p**k*gap/len(s)
                    n6+=1
    print('gap-time checks',n1)
    print('prediction encodings',n2,'including nonempty coarse interval',n3)
    print('same-summary layouts',n4,'independent tree recursions',n5,'packed-curve comparisons',n6)
if __name__=='__main__':main()
