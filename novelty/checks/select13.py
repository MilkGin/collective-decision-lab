from collections import Counter
import pandas as pd,numpy as np
x=pd.read_csv('data/features.csv').merge(pd.read_csv('data/nested27.csv')[['layout','D']],on='layout',validate='1:1')
def hist(s,r):
 return tuple(sorted(Counter(min(w,w[::-1]) for w in [(s+s)[i:i+2*r+1] for i in range(len(s))]).items()))
def groups(columns):
 return x.groupby(columns).ngroup()
def counter(s,k):
 a=s+s
 return Counter(min(a[i:i+k],a[i:i+k][::-1]) for i in range(len(s)))
for r in range(1,6):
 x['r'+str(r)]=x.layout.map(lambda s:hist(s,r))
rows=[];info=[];summaries={'edges':pd.Series(0,index=x.index),'three':groups(['wedge_NHH','wedge_NLL','wedge_LHL']),'wedges':groups([k for k in x if k.startswith('wedge_')]),'neighbor_counts':groups([k for k in x if k.startswith('hist_')])}
summaries.update({f'window{2*r+1}':groups([f'r{r}']) for r in range(1,6)})
for label,idx in summaries.items():
 gr=x.groupby(idx).D
 a=gr.min();b=gr.max();p=gr.size()
 c=.009
 info.append([label,len(p),sum(p==1),max(b-a),sum((a<c)&(b>c)),sum(p[(a<c)&(b>c)])])
 for objective,metric in [('range',b-a),('around009',np.minimum(c-a,b-c))]:
  u=metric.idxmax()
  if p[u]<=1 or metric.loc[u]<=0:continue
  hi=x.loc[gr.idxmax()[u]];lo=x.loc[gr.idxmin()[u]]
  rows.append([label,objective,p[u],hi.layout,lo.layout,hi.D,lo.D,hi.D-lo.D,(hi.D+lo.D)/2 if objective=='range' else c])
d=pd.DataFrame(rows,columns='summary objective size high low discovery_H discovery_L gap frozen_c'.split())
d.to_csv('pairs.csv',index=False);d=pd.DataFrame({'layout':pd.unique(d[['high','low']].to_numpy().ravel())})
d.to_csv('layouts.csv',index=False)
pd.DataFrame(info,columns='summary classes unique max_gap straddling_classes layouts_in_straddling'.split()).to_csv('classes.csv',index=False)
