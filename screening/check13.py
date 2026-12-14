"""Validate all ring orbits; compare extra summaries out of fold with a fresh Monte Carlo evaluation."""
import pandas as pd,numpy as np, itertools,json
from collections import Counter
def canon(s):
 return min(u[i:]+u[:i] for u in (s,s[::-1]) for i in range(len(s)))
def shape(s):
 return min(canon(s.translate(str.maketrans('HNL',''.join(p)))) for p in itertools.permutations('HNL'))
def check(s):
 n=len(s)
 assert Counter(s)==dict.fromkeys('HNL',n//3)
 edges=Counter(''.join(sorted((x,s[(i+j)%n]))) for i,x in enumerate(s) for j in (1,2))
 assert len(edges)==6 and all(v==n*(4 if a==b else 2)//9 for (a,b),v in edges.items())
def features(s):
 check(s)
 col='HNL';out=Counter()
 for i,a in enumerate(s):
  nn=Counter(s[(i+j)%27] for j in (-2,-1,1,2))
  out['mixedN']+=int(a=='N' and nn['L']>0 and nn['H']>0)
  out['adj_'+a]+=int(a==s[i-1])
  for b,c in itertools.combinations_with_replacement(col,2):
   out['wedge_'+a+b+c]+=nn[b]*(nn[c]-(b==c))//(1+(b==c))
  out['hist_'+a+str(nn['H'])+str(nn['L'])]+=1
 return dict(out)
o=pd.read_csv('orbits.csv')
assert o.layout.is_unique and (o['count']==54).all() and len(o)==842
for s in json.load(open('extras/ring999.json'))['placements']:check(s)
x=pd.DataFrame([features(s) for s in o.layout]).fillna(0)
x.insert(0,'layout',o.layout)
x['shape']=o.layout.map(shape)
groups=x['shape'].unique()
rng=np.random.default_rng(613427)
foldmap={g:i%5 for i,g in enumerate(rng.permutation(groups))}
x['fold']=x['shape'].map(foldmap)
x.to_csv('features.csv',index=False)
print('orbits, structures',len(o),len(groups))
def fit(name,y):
 cols=[c for c in x.columns if c.startswith(name)]
 X=x[cols].to_numpy(dtype=float); out=np.zeros(len(y))
 for f in range(5):
  test=(x.fold==f).to_numpy()
  u=X[~test]; center=u.mean(0)
  scale=u.std(0);scale[scale<1e-6]=1
  A=(u-center)/scale
  v=y[~test]
  coef=np.linalg.solve(A.T@A+10*np.eye(len(cols)),A.T@(v-v.mean()))
  out[test]=v.mean()+((X[test]-center)/scale)@coef
 return out
def h(t):return np.clip(t,0,.015)
def integrated(p,q,y): # average payoff difference over unidentified cost in [0,.015]
 return ((h(p)-h(q))*y-(h(p)**2-h(q)**2)/2)/.015
def run(filename,suffix):
 df=pd.read_csv(filename)
 by=df.pivot(index='layout',columns='batch',values='mean').loc[o.layout]
 assert by.notna().all().all() and len(by)==842
 Y=by.to_numpy();se=Y.std(1,ddof=1)/np.sqrt(Y.shape[1])
 y=Y.mean(1);yA=Y[:,::2].mean(1);yB=Y[:,1::2].mean(1)
 def cross(u,v):return (u-u.mean())@(v-v.mean())/len(u)
 print(suffix, 'mean',y.mean(),'quantiles',np.quantile(y,[0,.05,.25,.5,.75,.95,1]),'MCse',np.mean(se),'SD_signal',np.sqrt(max(cross(yA,yB),0)))
 out=x[['layout','shape','fold','mixedN']].copy().rename(columns={'mixedN':'both_count'})
 out['D']=y;out['SE']=se;out['first']=yA;out['second']=yB
 models=['constant','mixedN','adj_','wedge_','hist_']
 for model in models:out[model]=fit(model,y)
 base=out['constant'].to_numpy();g=x['shape'].map({v:i for i,v in enumerate(groups)}).to_numpy()
 sample=np.random.default_rng(8940).multinomial(len(groups),np.ones(len(groups))/len(groups),size=5000)
 def block(u):
  vals=sample@np.bincount(g,weights=np.asarray(u))/(sample@np.bincount(g))
  return [u.mean(),*np.quantile(vals,[.025,.975])]
 stats=[]
 for model in models+['split_half']:
  p=(yA if model=='split_half' else out[model].to_numpy())
  v=yB if model=='split_half' else y
  imp=(base-v)**2-(p-v)**2
  gain=integrated(p,base,v)
  print(model,'mse reduction',imp.mean()/((base-v)**2).mean(),'relative to signal',imp.mean()/cross(yA,yB),'integrated',block(gain))
  for c in [None,.0,.005,.007,.008,.009,.010,.011,.013,.015]:
   val=gain if c is None else ((p>c).astype(int)-(base>c).astype(int))*(v-c)
   stats.append([model, 'uniform' if c is None else c,*block(val),np.mean((p>c)!=(base>c)) if c is not None else np.mean(abs(h(p)-h(base))/.015),imp.mean(),((p-v)**2).mean(),cross(yA,yB)])
 out.to_csv('predictions'+suffix+'.csv',index=False)
 meta=pd.DataFrame(stats,columns='model cost gain q025 q975 action_change_rate mse_saved mse signal_var'.split())
 meta.to_csv('gain'+suffix+'.csv',index=False)
 print(meta[(meta.model=='wedge_')|(meta.cost==.009)].to_string(index=False))
 old=pd.read_csv('extras/ring27_layouts.csv');old['layout']=old.sequence.map(canon)
 match=old.merge(out,on='layout');assert len(match)==len(old)
 assert (match.both_count==match.neutral_with_both).all()
 print(match[match.arm.isin(['A','B','probe_01','probe_11'])][['arm','D','SE','wedge_','mixedN']])
 print('mean squared spread',np.mean((y-y.mean())**2),'pair ∆',abs(match.set_index('arm').D['probe_01']-match.set_index('arm').D['probe_11']))
 return out
a=run('batches.csv','')
b=run('reply.csv','_reply')
print('correlation of rule results',a.D.corr(b.D))
