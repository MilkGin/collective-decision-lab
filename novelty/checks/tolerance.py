"""Exact chromatic number for small equivalence classes. Rational comparisons."""
from disclosure import gaps,f,F,summary
from collections import defaultdict,Counter
from functools import lru_cache
import csv
@lru_cache(None)
def vector(v):
    n=sum(v)+len(v)
    return tuple((len(v)+sum(f(g,t,F(4,5)) for g in v))/n for t in range(1,n))
def colors(x,epsilon):
    adj=[{j for j,w in enumerate(x) if max(abs(a-b) for a,b in zip(v,w))>2*epsilon} for v in x]
    if all(not s for s in adj):return 1
    order=sorted(range(len(adj)),key=lambda i:-len(adj[i]))
    def solve(i,groups,k):
        if i==len(order):return True
        v=order[i]
        for group in groups:
            if group.isdisjoint(adj[v]):
                group.add(v)
                if solve(i+1,groups,k):return True
                group.remove(v)
        return len(groups)<k and solve(i+1,groups+[{v}],k)
    return next(k for k in range(2,len(x)+1) if solve(0,[],k))
with open('tolerance.csv','w') as f_out:
    out=csv.writer(f_out)
    out.writerow(['n','r','p','epsilon','nonempty_seed_summaries','require_message','max_colors','worst_case_bits','max_no_message_regret'])
    for n in range(5,15):
        for r in (1,2,3):
            if 2*r+1>=n:continue
            a=defaultdict(set)
            for i in range(1,2**n):
                s=format(i,'0%db'%n)
                a[summary(s,r)].add(gaps(s))
            buckets=[[vector(v) for v in vs] for vs in a.values() if len(vs)>1]
            radius=max([max((max(t)-min(t))/2 for t in zip(*bucket)) for bucket in buckets] or [0])
            for eps in [F(0),F(1,100),F(3,100),F(5,100),F(10,100)]:
                codes=[colors(bucket,eps) for bucket in buckets]
                if not eps:assert codes==[len(bucket) for bucket in buckets]
                c=max(codes or [1]);row=[n,r,0.8,float(eps),len(a),sum(k>1 for k in codes),c,(c-1).bit_length(),float(radius)]
                if n==14 and r==1:print(row)
                out.writerow(row)
