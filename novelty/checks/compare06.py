"""Rolling panel placebo controls, entirely on the historical log, no additional LLM calls.
The same labels and random tie breaks are used as in the initial analysis. Outcomes are
averaged within category before averaging over the 14 academic categories.
"""
import pandas as pd,numpy as np
ids='16 18 37 38 40 43 44 47 48 51'.split()
d=pd.read_csv('data/letters.csv')
d=d[~d[ids].eq('?').any(axis=1)].reset_index(drop=True)
P=np.array([[ord(x)-65 for x in d[m]] for m in ids],dtype=np.int16)
Y=np.array([ord(x)-65 for x in d.gold])
assert len(d)==11288
out=[]; paths=[]
for subject,ix in sorted(d.groupby('category').indices.items()):
 n=min(40,len(ix)//10)
 for rep in range(30):
  rng=np.random.default_rng(74120+rep)
  items=rng.choice(ix,10*n,replace=False).reshape(10,n)
  order=rng.permutation(10)
  groups={k:order[:5] for k in ['draw','endogenous','opposite_start','frozen_voter','random_voter','pool_voter','once','own_excluded','item_gold']}
  groups['opposite_start']=order[5:]
  for t,u in enumerate(items):
   priority=rng.permutation(10);Q=P[:,u];truth=Y[u]; w=np.arange(n)
   def ballot(g):
    count=sum(np.eye(10,dtype=np.int8)[p] for p in Q[g])
    m=count.max(1);win=count==m[:,None]
    return win/win.sum(axis=1)[:,None],m
   def rank(score):
    return priority[np.argsort(-score[priority],kind='stable')][:5]
   shadow=groups['draw'].copy()
   current=groups['endogenous']
   alt=groups['opposite_start']
   paths.append([subject,rep,t,len(set(current)&set(alt)),len(set(current)&set(shadow))])
   for k,g in groups.items():
    vote,m=ballot(g)
    acc=vote[w,truth].mean()
    unanimous=(m==5)
    mm=(Q[g]==truth).mean()
    out.append([subject,rep,t,k,n,acc,mm,unanimous.mean(),np.mean(unanimous&(vote[w,truth]==0)),','.join(ids[j] for j in g)])
    if k=='draw':groups[k]=priority[:5];continue
    if k=='once' and t>0:continue
    if k=='item_gold':groups[k]=rank((Q==truth).mean(1));continue
    if k=='own_excluded':
     score=np.zeros(10);count=np.zeros(10)
     for loser in g:
      ref=g[g!=loser];eligible=np.ones(10);eligible[ref]=0
      score+=ballot(ref)[0][w,Q].mean(1)*eligible;count+=eligible
     groups[k]=rank(score/count);continue
    if k=='random_voter':vote=ballot(shadow)[0]
    if k=='frozen_voter':vote=ballot(order[:5])[0]
    if k=='pool_voter':vote=ballot(order)[0]
    groups[k]=rank(vote[w,Q].mean(1))
data=pd.DataFrame(out,columns='subject rep round rule n accuracy member_accuracy unanimity unanimous_wrong panel'.split())
data.to_csv('out06.csv',index=False)
df=data[data['round']>=5].groupby(['subject','rule'])[['accuracy','member_accuracy','unanimity','unanimous_wrong']].mean()
df.to_csv('subject06.csv')
print(df.groupby('rule').mean().to_string())
acc=df.accuracy.unstack();rng=np.random.default_rng(135001)
for k in acc.columns:
 a=(acc.endogenous-acc[k]).to_numpy()
 print('incumbent minus',k,'mean pp',a.mean()*100,'positive',sum(a>1e-10),'of',len(a),'resampled subjects',np.quantile(rng.choice(a,(20000,len(a))).mean(1),[.025,.975])*100)
pd.DataFrame(paths,columns='subject rep round overlap random_overlap'.split()).to_csv('paths06.csv',index=False)
print(pd.read_csv('paths06.csv').groupby('round').mean(numeric_only=True))
