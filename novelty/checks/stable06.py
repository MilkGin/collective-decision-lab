"""Additional high-bar controls on the identical item streams. All selection before
round t uses only labels or ballots strictly before t, never evaluation labels at t.
"""
import pandas as pd,numpy as np
ids='16 18 37 38 40 43 44 47 48 51'.split()
d=pd.read_csv('data/letters.csv')
d=d[~d[ids].eq('?').any(axis=1)].reset_index(drop=True)
P=np.array([[ord(x)-65 for x in d[m]] for m in ids],dtype=np.int16)
Y=np.array([ord(x)-65 for x in d.gold])
out=[]
for subject,ix in sorted(d.groupby('category').indices.items()):
 n=min(40,len(ix)//10)
 for rep in range(30):
  rng=np.random.default_rng(74120+rep)
  items=rng.choice(ix,10*n,replace=False).reshape(10,n)
  order=rng.permutation(10)
  base=order[:5];history={k:np.zeros(10) for k in ['rolling_pool','rolling_self','rolling_gold','rolling_redraw']}
  groups={k:base for k in [*history,'endogenous','all10','first5_gold','first5_pool','first5_self','first5_redraw']}
  groups['all10']=order;shadow=base
  for t,u in enumerate(items):
   priority=rng.permutation(10);Q=P[:,u];truth=Y[u]; w=np.arange(n)
   def ballot(g):
    count=sum(np.eye(10,dtype=np.int8)[p] for p in Q[g])
    win=count==count.max(1)[:,None]
    return win/win.sum(axis=1)[:,None]
   def rank(score):
    return priority[np.argsort(-score[priority],kind='stable')][:5]
   if t>=5:
    for k,g in groups.items():out.append([subject,rep,t,k,ballot(g)[w,truth].mean()])
   groups['endogenous']=rank(ballot(groups['endogenous'])[w,Q].mean(1))
   for k,score in [('rolling_pool',ballot(order)[w,Q].mean(1)),('rolling_redraw',ballot(shadow)[w,Q].mean(1)),('rolling_self',ballot(groups['rolling_self'])[w,Q].mean(1)),('rolling_gold',(Q==truth).mean(1))]:
    history[k]+=score;groups[k]=rank(history[k])
    if t==4:groups[k.replace('rolling_','first5_')]=groups[k]
   shadow=priority[:5]
a=pd.DataFrame(out,columns='subject rep round rule acc'.split()).groupby(['subject','rule']).acc.mean().unstack()
z=pd.read_csv('subject06.csv');z=z[z.rule=='endogenous'].set_index('subject').accuracy
assert np.allclose(z.loc[a.index],a.endogenous)
a.to_csv('stable06.csv')
for name in ['endogenous','rolling_self']:
 rng=np.random.default_rng(130600)
 for k in a:
  dif=a[name]-a[k]
  print(name,k,round(a[k].mean()*100,3),'diff pp',round(dif.mean()*100,3),'positive',int((dif>0).sum()),'resampled',np.quantile(rng.choice(dif,(20000,len(a))).mean(1),[.025,.975])*100)
