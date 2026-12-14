"""Separate generalization of rankings from absolute calibration, and refit under changed rules."""
import pandas as pd,numpy as np
from collections import Counter
x=pd.read_csv('features.csv');a=pd.read_csv('nested27.csv')
cols=['wedge_'+k for k in ['LHL','NHH','NLL']]
X=x[cols].to_numpy()
out=[]
def fit(X,y,x):
 sd=X.std(0);z=(X-X.mean(0))/sd
 w=np.linalg.solve(z.T@z+np.eye(z.shape[1]),z.T@(y-y.mean()))/sd
 return y.mean()+(x-X.mean(0))@w,w
for name in ['batches','low','reply']:
 d=pd.read_csv(name+'.csv').groupby('layout')['mean'].mean()[a.layout].to_numpy()
 p=a.p3.to_numpy()
 r=np.zeros(len(d));base=np.zeros(len(d))
 for j in range(5):
  leave=(x.fold==j).to_numpy()
  r[leave]=fit(X[~leave],d[~leave],X[leave])[0]
  base[leave]=d[~leave].mean()
 print(name,'mean D',d.mean(),'correlation transferred',np.corrcoef(p,d)[0,1],'MSE reduction centered',1-np.var(p-d)/np.var(d),'refit (fixed features)',1-np.mean((r-d)**2)/np.mean((base-d)**2),'weights',fit(X,d,X)[1])
 for i in range(len(d)):out.append([name,a.layout[i],d[i],p[i],r[i],base[i]])
pd.DataFrame(out,columns=['variant','layout','D','transfer','retrained','constant']).to_csv('rule_limits.csv',index=False)
for name in ['transfer81','transfer_graphs']:
 f=pd.read_csv(name+'.csv');y=f.D.to_numpy()
 print(name)
 for k in ['p1','p2','p3','p18']:
  p=f[k].to_numpy()
  adj=np.zeros(len(p));base=np.zeros(len(p))
  for j in range(5):
   hold=np.arange(len(p))%5==j
   adj[hold]=p[hold]+(y-p)[~hold].mean()
   base[hold]=y[~hold].mean()
  print(k,'MSE reduction with both intercepts recalibrated',1-np.mean((y-adj)**2)/np.mean((y-base)**2))
# numeric checks #12
import screen,inspect,ast
raw=ast.parse(inspect.getsource(screen.probe12))
m=ast.literal_eval(raw.body[0].body[1].value)
table=pd.read_csv('extras/replication.csv')
for i,(name,v,*_) in enumerate(m):
 ref=table[table.reply==bool(i)][['intercept','slope']].to_numpy().flatten()
 print(name,'coeff differences',np.sum(ref!=v),max(abs(ref-v)))
