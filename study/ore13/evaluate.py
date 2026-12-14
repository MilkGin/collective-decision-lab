import pandas as pd,numpy as np,itertools
from collections import Counter
from scipy.stats import t
def collect(line):
    s,*x=line.split();adj=np.array(list(map(int,x))).reshape(81,4)
    feat=Counter()
    for i,nb in enumerate(adj):
        counts=Counter(s[j] for j in nb)
        for b,c in itertools.combinations_with_replacement('HNL',2):
            feat[s[i]+b+c]+=counts[b]*(counts[c]-(b==c))//(1+(b==c))
    assert sum(feat.values())==81*6
    return {k:v/3 for k,v in feat.items()}
lines=open('layouts.txt').readlines()[1:]
df=pd.DataFrame(map(collect,lines))
df['layout']=[s.split()[0] for s in lines]
train=pd.read_csv('features.csv');y=pd.read_csv('predictions.csv')
assert (train.layout==y.layout).all()
df['graph']=np.arange(len(df))//8;df['p0']=y.D.mean()
weights=[]
for r in pd.read_csv('sparse.csv').itertuples():
    cols=r.full_set.split()
    X=train[['wedge_'+u for u in cols]].to_numpy()
    X0=(X-X.mean(0))/X.std(0);g=df[cols].to_numpy()
    w=np.linalg.solve(X0.T@X0+(10 if r.k==18 else 1)*np.eye(r.k),X0.T@(y.D-y.D.mean()))/X.std(0)
    b=y.D.mean()-X.mean(0)@w
    df['p'+str(r.k)]=g@w+b
    weights.append(dict(k=r.k,constant=b,**dict(zip(cols,w))))
pd.DataFrame(weights).to_csv('models.csv',index=False)
raw=pd.read_csv('batches.csv')
assert len(raw)==48*8*8 and raw.reps.eq(256).all() and raw.reply.eq(0).all() and raw.seed.is_unique
g=raw.groupby('layout')['mean'];assert g.size().eq(8).all()
df['D']=g.mean();df['se']=g.sem()
df.to_csv('test.csv',index=False)
print('unique per graph',df.groupby('graph').layout.nunique().value_counts().to_dict(),'moves',pd.read_csv('mixing.csv').accepted.describe())
print('MC SE, mean D, pred', df[['se','D','p0','p1','p2','p3','p18']].mean())
rng=np.random.default_rng(21701)
boots=rng.integers(48,size=(20000,48))
rows=[];block={}
def show(measure,rule,array):
    x=np.array(array).reshape(48,-1).mean(1)
    block[measure+'_'+rule]=x
    m=x.mean();moe=t.ppf(.975,47)*x.std(ddof=1)/np.sqrt(48)
    low,high=np.quantile(x[boots].mean(1),[.025,.975])
    rows.append([measure,rule,m,m-moe,m+moe,low,high,sum(x>1e-14),sum(x< -1e-14)])
def pair(x):return x[::2]-x[1::2]
z=df.D.to_numpy()
rules=['p1','p2','p3','p18']
for k in rules:
    p=df[k].to_numpy()
    gain=np.sign(np.round(pair(p),12))*pair(z)/2
    show('rank',k,gain)
    print(k,'pairs',sum(gain>0),sum(gain<0),sum(gain==0))
for ref in ['p1','p2','p18']:
    show('rank','p3-minus-'+ref,block['rank_p3']-block['rank_'+ref])
for c in [.009,.0104,.011]:
    a=(df.p0.to_numpy()>c).astype(float)
    for k in rules+['all','none']:
        v=np.ones(len(z)) if k=='all' else np.zeros(len(z)) if k=='none' else (df[k].to_numpy()>c).astype(float)
        show('vs_const_'+str(c),k,(v-a)*(z-c))
        show('net_'+str(c),k,v*(z-c))
        show('share_'+str(c),k,v)
    for ref in ['all','none','p2','p18']:
        show('c_'+str(c),'p3-minus-'+ref,block['net_'+str(c)+'_p3']-block['net_'+str(c)+'_'+ref])
pd.DataFrame(block).to_csv('by_graph.csv',index_label='graph')
r=pd.DataFrame(rows,columns='measure rule mean tlo thi blo bhi positive negative'.split())
r.to_csv('effects.csv',index=False)
print(r[(r.measure=='rank')|r.rule.isin(['p3','p3-minus-all','p3-minus-none'])].to_string(index=False))
