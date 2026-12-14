"""Cross-size tests of neighbor counts. Train slopes on 27 only. Compare level transfer
and 5-fold recalibration of mean given a subset of 81-rings. Pair contrasts remove the intercept."""
import pandas as pd,numpy as np,itertools,json
from collections import Counter
def counts(s):
 feat=Counter()
 for i,a in enumerate(s):
  n=Counter(s[(i+j)%len(s)] for j in [-2,-1,1,2])
  for b,c in itertools.combinations_with_replacement('HNL',2):
   feat['wedge_'+a+b+c]+=n[b]*(n[c]-(b==c))//(1+(b==c))
 return {k:v*27/len(s) for k,v in feat.items()}
x=pd.read_csv('features.csv'); y=pd.read_csv('predictions.csv')
z=pd.read_csv('large.csv')
cols=sorted(k for k in x if k.startswith('wedge_'))
X=x[cols].to_numpy()
Z=pd.DataFrame(map(counts,z.layout))[cols].to_numpy()
Z9=pd.DataFrame(map(counts,json.load(open('extras/ring999.json'))['placements']))[cols].to_numpy()
assert np.allclose(X,pd.DataFrame(map(counts,x.layout))[cols].to_numpy())
def train(a,b,c,pen):
 center=a.mean(0);scale=a.std(0);scale[scale<1e-10]=1
 m=(a-center)/scale
 w=np.linalg.solve(m.T@m+pen*np.eye(len(center)),m.T@(b-b.mean()))/scale
 return (c-center)@w+b.mean()
def test(k,a,b):
 candidates=[]
 for group in itertools.combinations(range(18),k):
  ss=a[:,group]
  pred=train(ss,b,ss,1)
  candidates.append((np.sum((pred-b)**2),group))
 return min(candidates)[1]
def split_metrics(design,target):
 # subtract group means using a fixed signature. Estimate *residual* signal via independent splits
 labels=np.unique(design,axis=0,return_inverse=True)[1]
 yc=target[['first','second']].copy()
 r=yc-yc.groupby(labels).transform('mean')
 n=np.bincount(labels)
 return [len(n),sum(n==1),np.dot(r['first'],r['second'])/len(labels)]
result=[]
for k in [1,2,3,18]:
 val=np.zeros(len(y));picks=[]
 for j in range(5):
  hold=(x.fold==j).to_numpy()
  sub=test(k,X[~hold],y.D.to_numpy()[~hold])
  val[hold]=train(X[~hold][:,sub],y.D.to_numpy()[~hold],X[hold][:,sub],10 if k==18 else 1)
  picks.append(' '.join(cols[i][6:] for i in sub))
 sub=test(k,X,y.D.to_numpy())
 gain=1-((y.D-val)**2).sum()/((y.D-y.constant)**2).sum()
 print('nested',k,gain,'fold picks',picks[:5] if k<18 else 'all')
 features=' '.join(cols[i][6:] for i in sub)
 print('full features',features,'n signatures, unique layouts, residual',split_metrics(X[:,sub],y))
 testx=np.vstack((Z,Z9))
 pred=train(X[:,sub],y.D.to_numpy(),testx[:,sub],10 if k==18 else 1)
 print('999 projected',pred[-2:],'gap',pred[-2]-pred[-1])
 z['p'+str(k)]=pred[:-2];y['p'+str(k)]=val
 result.append([k,gain,features,*split_metrics(X[:,sub],y),*pred[-2:],'|'.join(picks)])
pd.DataFrame(result,columns='k heldout_reduction full_set signatures singleton residual_var pred999_high pred999_low fold_sets'.split()).to_csv('sparse.csv',index=False)
y.to_csv('nested27.csv',index=False)
print('histogram signatures',split_metrics(x[[c for c in x if c.startswith('hist_')]].to_numpy(),y))
a=pd.read_csv('batches81.csv').groupby('layout')['mean'].mean()
z['D']=z.layout.map(a)
assert z.D.notna().all() and len(a)==240
print('81 mean',z.D.mean(),'mean p',z.p18.mean())
for k in [1,2,3,18]:
 p=z['p'+str(k)].to_numpy();v=z.D.to_numpy();pair=v[::2]-v[1::2];dp=p[::2]-p[1::2]
 picked=np.sign(dp)*pair/2
 print(k,'cor',np.corrcoef(p,v)[0,1],'centered MSE reduction',1-np.var(v-p)/np.var(v),'absolute MSE reduction',1-np.mean((v-p)**2)/np.mean((v-y.D.mean())**2),'pair_gain over random',picked.mean(), 'wins loss ties',sum(picked>0),sum(picked<0),sum(picked==0))
 print('pair gain bootstrap',np.quantile(np.random.default_rng(739).choice(picked,(5000,len(picked))).mean(1),[.025,.975]))
z.to_csv('transfer81.csv',index=False)
