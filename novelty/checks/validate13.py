import numpy as np,pandas as pd
from scipy.stats import t
from collections import Counter
pairs=pd.read_csv('pairs.csv')
raw=pd.read_csv('confirm13.csv')
y=raw.groupby('layout')['mean']
m=y.mean();se=y.sem()
assert len(m)==16 and raw.seed.is_unique and y.size().eq(128).all()
z=t.ppf(1-.05/(2*20),127)
print('Approximate Bonferroni critical value for the initial 16 of 20 cases',z)
for label,k in [('hi','high'),('lo','low')]:
 pairs[label]=pairs[k].map(m)
 pairs[label+'_se']=pairs[k].map(se)
 pairs[label+'_min']=pairs[label]-z*pairs[label+'_se']
 pairs[label+'_max']=pairs[label]+z*pairs[label+'_se']
pairs['lower_margin']=np.minimum(pairs.hi_min-pairs.frozen_c,pairs.frozen_c-pairs.lo_max)
pairs['clear']=pairs.lower_margin>0
pairs.to_csv('result13.csv',index=False)
print(pairs[['summary','objective','frozen_c','hi','hi_min','hi_max','lo','lo_min','lo_max','lower_margin','clear']].to_string(index=False))
def windows(x,k,oriented):
 return Counter(z if oriented else min(z,z[::-1]) for z in [(x+x)[i:i+k] for i in range(len(x))])
for a in pairs.loc[pairs.summary=='window5'].itertuples():
 for flag in [False,True]:
  print(a.objective,flag,[k for k in range(1,12) if windows(a.high,k,flag)==windows(a.low,k,flag)])
