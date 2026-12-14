import numpy as np,pandas as pd
from scipy.stats import t
from collections import Counter
rows=pd.read_csv('oriented.csv').layout.to_list()
raw=pd.read_csv('rerun13.csv')
assert raw.seed.is_unique and set(rows)==set(raw.layout) and len(set(rows))==4
g=raw.groupby('layout',sort=False)['mean']
assert g.size().eq(256).all()
m=g.mean();se=g.sem()
z=t.ppf(1-.05/(2*20),255)
out=pd.DataFrame({'mean':m,'se':se,'lower':m-z*se,'upper':m+z*se}).loc[rows]
print(out.to_string(float_format=lambda x:f'{x:.8f}'))
for i in [0,2]:
 a,b=rows[i:i+2]
 def words(s,k):
  return Counter((s+s)[j:j+k] for j in range(len(s)))
 ks=[k for k in range(1,12) if words(a,k)==words(b,k)]
 assert 5 in ks
 print('pair',i//2+1,'same oriented k-words for',ks,'at .009 lower margin:',min(out.lower[a]-.009,.009-out.upper[b]))
out.to_csv('oriented_stats.csv')
