"""Validate identities and matched cases in the research note."""
from collections import Counter
import pandas as pd, numpy as np
d=pd.read_csv('data/nested27.csv')
f=pd.read_csv('data/features.csv').set_index('layout')
assert len(d)==len(set(d.layout))==842
p=d.p3;q=d.constant;D=d.D;B=.015
assert p.between(0,B).all() and q.between(0,B).all()
v=((p-q)*D-(p*p-q*q)/2)/B
assert np.allclose(v,((D-q)**2-(D-p)**2)/(2*B))
print('Integrated benefit',v.mean(),'MSE reduction',1-((D-p)**2).mean()/((D-q)**2).mean())
z=pd.read_csv('oriented_stats.csv').set_index('layout')
a,b=z.index[-2:]
assert z.lower[a]>.009>z.upper[b]
for tag in ('wedge_','hist_'):
 fields=[u for u in f if u.startswith(tag)]
 print('equal columns',tag,len(fields))
 assert (f.loc[a,fields]==f.loc[b,fields]).all()
for s in [a,b]:
 assert Counter(s)==dict(H=9,L=9,N=9)
 edges=Counter(''.join(sorted([v,s[(j+k)%len(s)]])) for j,v in enumerate(s) for k in [1,2])
 assert edges==dict(HH=12,LL=12,NN=12,HL=6,HN=6,LN=6)
 print(s,edges)
assert set(pd.read_csv('confirm13.csv').seed).isdisjoint(set(pd.read_csv('rerun13.csv').seed))
print('selected pair margin lower bound',min(z.lower[a]-.009,.009-z.upper[b]))
