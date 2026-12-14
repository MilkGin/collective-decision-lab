"""Negative control on *selection only*. Gold is used only to design the placebo.
Permute incorrect letters among the incorrect candidates within each item. A
second test breaks wrong-answer collisions with distinct artificial symbols.
All actual panel outcomes are measured with unaltered future model outputs.
"""
import pandas as pd,numpy as np
ids='16 18 37 38 40 43 44 47 48 51'.split()
d=pd.read_csv('data/letters.csv')
d=d[~d[ids].eq('?').any(axis=1)].reset_index(drop=True)
P=np.array([[ord(v)-65 for v in d[k]] for k in ids],dtype=np.int16);Y=np.array([ord(v)-65 for v in d.gold])
eye=np.eye(20,dtype=np.int8)
scores=[]
for s,(subject,ix) in enumerate(sorted(d.groupby('category').indices.items())):
 n=min(40,len(ix)//10);w=np.arange(n)
 for rep in range(30):
  rng=np.random.default_rng(74120+rep);items=rng.choice(ix,10*n,replace=False).reshape(10,n)
  order=rng.permutation(10)
  g={(role,mode):order[:5] for role in ['endogenous','pool','redraw'] for mode in ['actual','shuffle','separate','merge']}
  rg=np.random.default_rng(71901+rep+100*s);draw=order[:5]
  for t,u in enumerate(items):
   priority=rng.permutation(10);Q=P[:,u];truth=Y[u]
   wrong=Q!=truth
   perm=Q.copy()
   for j in range(n):
    perm[wrong[:,j],j]=rg.permutation(Q[wrong[:,j],j])
   assert (np.sort(perm,axis=0)==np.sort(Q,axis=0)).all() and ((perm==truth)==(Q==truth)).all()
   variants={'actual':Q,'shuffle':perm,'separate':np.where(wrong,np.arange(10)[:,None]+10,Q),'merge':np.where(wrong,10,Q)}
   def ballot(v):
    counts=eye[v].sum(0);m=counts.max(1);win=counts==m[:,None]
    return win/win.sum(1)[:,None],m
   for (role,mode),seats in g.items():
    if t>=5:
     v,m=ballot(Q[seats]);acc=v[w,truth]
     scores.append((subject,rep,t,role,mode,acc.mean(),np.mean((m==5)&(acc==0)),np.mean(m==5)))
    ref=seats if role=='endogenous' else (draw if role=='redraw' else order)
    a=variants[mode]
    panel,_=ballot(a[ref])
    score=panel[w,a].mean(1)
    g[role,mode]=priority[np.argsort(-score[priority],kind='stable')][:5]
   draw=priority[:5]
z=pd.DataFrame(scores,columns='subject rep round role mode acc unanimous_wrong unanimous'.split())
a=z.groupby(['subject','role','mode'])[['acc','unanimous_wrong','unanimous']].mean()
a.to_csv('shuffle06.csv');print(a.groupby(['role','mode']).mean())
p=a.acc.unstack(['role','mode'])
for mode in ['actual','shuffle','separate','merge']:
 for base in ['redraw','pool']:
  delta=p['endogenous',mode]-p[base,mode]
  diff=delta-(p['endogenous','actual']-p[base,'actual'])
  print(mode,base,'diff pp',100*delta.mean(),'change',100*diff.mean(),'interval',np.quantile(np.random.default_rng(62320).choice(100*diff.to_numpy(),(20000,14)).mean(1),[.025,.975]))
