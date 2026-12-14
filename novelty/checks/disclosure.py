"""Exact integer-partition count and triangular inversion of expected coverage.
All arithmetic on coverage uses rational numbers, with p=4/5.
"""
from fractions import Fraction as F
from itertools import product
from collections import defaultdict,Counter
from functools import lru_cache
from cycle import summary
def gaps(s):
    k=s.index('1')
    return tuple(sorted(map(len,(s[k:]+s[:k])[1:].split('1'))))
@lru_cache(None)
def partitions(s,b):
    if s==0:return 1
    if b<=0 or s<0:return 0
    return partitions(s,b-1)+partitions(s-b,b)
@lru_cache(None)
def f(g,t,p):
    return 2*sum((p**j for j in range(1,min(t,g)+1)),F(0))-max(0,min(t,g)-max(1,g+1-t)+1)*p**(g+1)
@lru_cache(None)
def check(v,p):
    n=sum(v)+len(v)
    diff=[sum((f(g,t,p)-f(g,t-1,p) for g in v),F(0)) for t in range(1,n)]
    answer=[]
    for t in range(n-1,0,-1):
        residual=diff[t-1]-sum((f(g,t,p)-f(g,t-1,p) for g in answer),F(0))
        diag=(2*p-p*p if t==1 else 2*p**t*(1-p))
        count=residual/diag
        assert count.denominator==1 and count>=0
        answer.extend([t]*int(count))
    answer.extend([0]*(len(v)-len(answer)))
    assert tuple(sorted(answer))==v
if __name__=='__main__':
    for p in (F(0), F(1,7), F(4,5), F(1)):
        for t in range(1,18):
            prev=F(1)
            for g in range(1,41):
                inc=p**g*(1+min(g,2*t-g)*(1-p)) if g<=2*t else F(0)
                assert f(g,t,p)-f(g-1,t,p)==inc
                assert 0<=inc<=prev
                prev=inc
    print('exact gap-increment checks',4*17*40)
    total=need=bits=0
    for n in range(5,15):
        for r in (1,2,3):
            if 2*r+1>=n:continue
            a=defaultdict(set)
            for i in range(1,2**n):
                s=format(i,'0%db'%n)
                a[summary(s,r)].add(gaps(s))
            for S,vs in a.items():
                total+=1
                v=next(iter(vs));long=[g-2*r for g in v if g>=2*r]
                k=partitions(sum(long),len(long))
                assert k==len(vs)
                need+=k>1;bits=max(bits,(k-1).bit_length())
                for w in vs:check(w,F(4,5))
    print('nonempty-seed classes',total,'requiring extra bits',need,'largest fixed-width cost in this grid',bits)
    print('distinct gap histograms inverted',check.cache_info().misses)
