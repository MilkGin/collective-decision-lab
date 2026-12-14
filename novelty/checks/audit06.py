"""Same panels as compare06.py. Review occurs AFTER panel selection and never changes
future panels. Perfect review, with capacity integral per round, uniform ties and no
cost on the other votes. This is a sensitivity analysis, not a measured human review."""
import pandas as pd, numpy as np
ids='16 18 37 38 40 43 44 47 48 51'.split()
d=pd.read_csv('data/letters.csv')
d=d[~d[ids].eq('?').any(axis=1)].reset_index(drop=True)
P=np.array([[ord(v)-65 for v in d[k]] for k in ids],dtype=np.int16); Y=np.array([ord(v)-65 for v in d.gold])
df=pd.read_csv('out06.csv');ans=[]
for (sub,rep),f in df[df['round']>=5].groupby(['subject','rep']):
 n=int(f.n.iloc[0]);ix=d.index[d.category==sub].to_numpy()
 u=np.random.default_rng(74120+rep).choice(ix,10*n,replace=False).reshape(10,n)
 for rec in f.itertuples():
  idx=u[rec.round]
  Q=P[[ids.index(j) for j in rec.panel.split(',')]][:,idx]
  v=sum(np.eye(10,dtype=np.int8)[p] for p in Q)
  m=v.max(1);best=(v==m[:,None]);err=1-best[np.arange(n),Y[idx]]/best.sum(1)
  assert abs((1-err.mean())-rec.accuracy)<1e-8
  margin=m-np.partition(v,-2,axis=1)[:,-2]
  counts=np.bincount(margin,minlength=6)
  for b in [0,.10,.20,.30,.40,.50,.60,.70,.80]:
   nrev=int(b*n)
   rv=np.clip((nrev-np.cumsum(counts)+counts)/np.maximum(1,counts),0,1)[margin]
   ans.append([sub,rep,rec.round,rec.rule,b,nrev/n,((1-rv)*err).mean()])
a=pd.DataFrame(ans,columns='subject rep round rule budget actual remaining_errors'.split())
a=a.groupby(['subject','rule','budget'])[['actual','remaining_errors']].mean();a.to_csv('audit06.csv')
print(a.groupby(['rule','budget']).remaining_errors.mean().unstack().round(5).to_string())
s=pd.read_csv('subject06.csv')
t=s.groupby('rule')[['accuracy','unanimity','unanimous_wrong']].mean()
t['wrong_given_unanimous']=t.unanimous_wrong/t.unanimity
t['unanimous_given_wrong']=t.unanimous_wrong/(1-t.accuracy)
print(t.to_string())
t.to_csv('metrics06.csv')
for other in ['draw','pool_voter','random_voter','frozen_voter','once']:
 x=s.set_index(['subject','rule']).unanimous_wrong.unstack();r=x.endogenous-x[other]
 print('excess per 1000 vs',other,r.mean()*1000,sum(r>1e-10),'subjects positive',np.quantile(np.random.default_rng(22011).choice(r.to_numpy(),(20000,len(r))).mean(1)*1000,[.025,.975]))
