"""Sharp coverage extremes for a binary cycle under a radius-r neighborhood histogram.
All tests implemented with Python 3.12 standard library. Values checked against
enumerated *layouts* and direct node probabilities, plus exhaustive edge states n=10.
"""
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import product
import csv
def summary(s,r):
    k=2*r+1
    return tuple(sorted(Counter(min(w,w[::-1]) for w in [(s+s)[i:i+k] for i in range(len(s))]).items()))
def gap(g,t,p):
    return 2*sum(p**d for d in range(1,min(g,t)+1))-max(0,min(t,g)-max(1,g+1-t)+1)*p**(g+1)
def endpoints(S,n,r,t,p):
    m=sum(v*int(k[r]) for k,v in S)
    if m==0:return 0.,0.
    small=[]
    for g in range(2*r):
        short='1'+'0'*g+'1'
        c=sum(w*sum(k[j:j+g+2]==short for j in range(len(k)-g-1)) for k,w in S)
        count,rem=divmod(c,2*r-g)
        assert rem==0
        small.extend([g]*count)
    b=m-len(small);G=n-m-sum(small)
    a=m+sum(gap(g,t,p) for g in small)
    if not b:
        assert G==0
        return a/n,a/n
    assert G>=2*r*b
    q,h=divmod(G,b)
    lo=a+(b-1)*gap(2*r,t,p)+gap(G-2*r*(b-1),t,p)
    hi=a+(b-h)*gap(q,t,p)+h*gap(q+1,t,p)
    return lo/n,hi/n
def nodewise(s,t,p):
    a=s.count('1')
    if not a:return 0.
    for i,b in enumerate(s):
        if b=='1':continue
        u=1
        for sign in [-1,1]:
            j=1
            while s[(i+j*sign)%len(s)]=='0': j+=1
            if j<=t:u*=1-p**j
        a+=1-u
    return a/len(s)
def edges(s,t,p):
    # undirected live edges on the cycle, m=number of seeds.
    n=len(s);a=0.
    for e in product([0,1],repeat=n):
        active={j for j,b in enumerate(s) if b=='1'}
        for _ in range(t):
            active=active|{(i+1)%n for i in active if e[i]}|{(i-1)%n for i in active if e[i-1]}
        a+=len(active)*(p**sum(e))*((1-p)**(n-sum(e)))
    return a/n
def reduce_one(n,r):
    groups=defaultdict(list)
    for i in range(2**n):
        s=format(i,'0%db'%n);groups[summary(s,r)].append(s)
    for t in sorted({1,r,r+1,2*r,n}):
        for p in [.3,.8,1.]:
            maxerr=0;amb=0
            for S,ss in groups.items():
                L,U=endpoints(S,n,r,t,p)
                vals=[nodewise(s,t,p) for s in ss]
                maxerr=max(maxerr,abs(min(vals)-L),abs(max(vals)-U))
                amb+=int(U-L>1e-10)
            assert maxerr<1e-10
            yield (n,r,t,p,2**n,len(groups),amb,maxerr)
if __name__=='__main__':
    rows=[row for n in range(5,15) for r in (1,2,3) if 2*r+1<n for row in reduce_one(n,r)]
    with open('cycle_test.csv','w') as out:
        w=csv.writer(out);w.writerow('n r T p binary_strings summary_classes nonunique_coverage_classes max_abs_err'.split());w.writerows(rows)
    print('numeric checks',len(rows),sum(2*x[5] for x in rows),'worst_abs_error',max(x[-1] for x in rows))
    s='1001000000';u='1000010000'
    assert summary(s,1)==summary(u,1)
    for p in [.3,.8,1.]:
        print('N=10, r=1, T=2, p=',p)
        a,b=endpoints(summary(s,1),10,1,2,p)
        for x,v in [(s,a),(u,b)]:
            f=edges(x,2,p);assert abs(f-v)<1e-10;print(x,v,f)
