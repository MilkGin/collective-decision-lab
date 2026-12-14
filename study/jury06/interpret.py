import pandas as pd,numpy as np
from scipy.stats import t
x=pd.read_csv('stress_interaction.csv')
d=x.groupby(['mode','roundsize','variant','arm']).I_pp.mean().unstack()
d.to_csv('stress_macro.csv')
s=pd.read_csv('inference.csv')
# Donor replays link pairs of blocks. Do not report naive independent intervals.
s.loc[s.contrast.str.contains('G'),['tlo','thi','blo','bhi','df_t','se']]=np.nan
s.to_csv('inference.csv',index=False)
y=pd.read_csv('bridge.csv')
r=[];rng=np.random.default_rng(314615)
for name in 'S4 L4 C4 S4-L4 L4-C4 S5-S4 C4-C5'.split():
    a=[g[name].to_numpy() for q,g in y.groupby('task')]
    avg=np.mean([x.mean() for x in a]);se=np.array([x.var(ddof=1)/len(x)/9 for x in a])
    df=se.sum()**2/sum(s*s/(len(x)-1) for x,s in zip(a,se))
    h=t.ppf(.975,df)*np.sqrt(se.sum())
    q=np.mean([rng.choice(x,(20000,len(x))).mean(1) for x in a],axis=0)
    r.append([name,avg,avg-h,avg+h,*np.quantile(q,[.025,.975])])
z=pd.DataFrame(r,columns='contrast macro tlo thi blo bhi'.split())
print(z.round(3));z.to_csv('bridge_inference.csv',index=False)
