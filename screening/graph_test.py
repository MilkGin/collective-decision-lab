import pandas as pd,numpy as np,itertools
from collections import Counter
def graph_features(l):
 s,*t=l.split();adj=np.array(list(map(int,t))).reshape(81,4)
 out=Counter()
 for a,neigh in zip(s,adj):
  n=Counter(s[j] for j in neigh)
  for u,v in itertools.combinations_with_replacement('HNL',2):
   out[a+u+v]+=n[u]*(n[v]-(u==v))//(1+(u==v))
 return {k:v/3 for k,v in out.items()}
graphs=pd.DataFrame([graph_features(l) for l in open('graphs.txt').readlines()[1:]])
x=pd.read_csv('features.csv')
y=pd.read_csv('predictions.csv')
sparse=pd.read_csv('sparse.csv')
z=pd.read_csv('graphs.csv').groupby('layout')['mean'].mean().to_numpy()
assert len(z)==240
graphs['D']=z
for _,r in sparse.iterrows():
 cols=r.full_set.split()
 X=x[['wedge_'+c for c in cols]].to_numpy()
 G=graphs[cols].to_numpy()
 scale=X.std(0); A=(X-X.mean(0))/scale
 w=np.linalg.solve(A.T@A+(10 if len(cols)==18 else 1)*np.eye(len(cols)),A.T@(y.D-y.D.mean()))/scale
 p=(G-X.mean(0))@w+y.D.mean()
 graphs['p'+str(r.k)]=p
 pair=z[::2]-z[1::2]; dp=p[::2]-p[1::2]
 picked=np.sign(dp)*pair/2
 print(cols,w,'b',y.D.mean()-X.mean(0)@w)
 print('means predicted, actual',p.mean(),z.mean(),'cor',np.corrcoef(p,z)[0,1],'centered reduction',1-np.var(z-p)/np.var(z),'absolute reduction',1-np.mean((z-p)**2)/np.mean((z-y.D.mean())**2))
 print('pair gain',picked.mean(),'wins loss ties',sum(picked>0),sum(picked<0),sum(picked==0),'CI',np.quantile(np.random.default_rng(739).choice(picked,(5000,len(picked))).mean(1),[.025,.975]))
graphs.to_csv('transfer_graphs.csv',index=False)
# Approximately evaluate rarity of old contrast using independent simulation estimates only.
delta=np.abs(y.D.to_numpy()[:,None]-y.D.to_numpy())
print('fraction of unique pairs >= archived gap',np.mean(delta[np.triu_indices(842,1)]>=.00534223))
for typ in ['nested27','transfer81','transfer_graphs']:
 o=pd.read_csv(typ+'.csv')
 for a in ['p1','p2','p3','p18']:
  delta=((o[a]>.009).astype(float)-(o.constant>.009).astype(float) if typ=='nested27' else (o[a]>.009).astype(float)-float(y.D.mean()>.009))
  print(typ,a,'fixed c=0.009',np.mean(delta!=0),np.mean(delta*(o.D-.009)),'abs MSE',np.mean((o.D-o[a])**2))
