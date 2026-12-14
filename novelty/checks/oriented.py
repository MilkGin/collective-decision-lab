"""Leave handedness intact. Find the largest crossing margin at the old c=.009,
and the largest range inside the sets with the same 5-word frequencies.
Independent simulation from the undirected study, including the low endpoint."""
import numpy as np,pandas as pd
x=pd.read_csv('data/nested27.csv')
def sw(s,k=5):
 return tuple(sorted((s+s)[i:i+k] for i in range(len(s))))
g=x.groupby(x.layout.map(sw)).D
a=g.min();b=g.max();rows=[]
for m in [b-a,np.minimum(b-.009,.009-a)]:
 j=m.loc[m==m.max()].index[0];hi=x.loc[g.idxmax().get(j)].layout;lo=x.loc[g.idxmin().get(j)].layout
 assert sw(hi)==sw(lo)
 print('k=5, canonical representatives only',len(a),m.max(),hi,lo,b.get(j),a.get(j))
 rows.extend([hi,lo])
pd.DataFrame({'layout':rows}).to_csv('oriented.csv',index=False)
