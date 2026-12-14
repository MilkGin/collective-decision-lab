import pandas as pd,numpy as np
from scipy.stats import t
from pathlib import Path
tasks=['ARC','HS','WG']
d=pd.read_csv('primary.csv')
r=d.pivot(index=['task','block'],columns='rule',values='accuracy')*100
summ=d.groupby(['task','rule'])[['accuracy','member_accuracy','ref_accuracy','hhi']].mean().reset_index()
summ.to_csv('task_rules.csv',index=False)
print(r.groupby(level=0).mean().T.assign(macro=lambda x:x.mean(1)).round(4))
s={}
for area in 'CS':
    h=lambda k:r[area+k]
    for m in '15':
        for k in ['R','P','H','G']:
            s[area+'E'+m+'-'+area+k+m]=h('E'+m)-h(k+m)
        s[area+'E'+m+'-static']=h('E'+m)-h('F')
        for k in ['base_top','base_random','base_all']:
            s[area+'E'+m+'-'+k]=h('E'+m)-r[k]
    for k in ['R','G','P','H']:
        s[area+'_I_'+k]=s[area+'E1-'+area+k+'1']-s[area+'E5-'+area+k+'5']
s['same_minus_cross']=s['S_I_R']-s['C_I_R']
out=pd.DataFrame(s)
out.to_csv('contrasts.csv')
rng=np.random.default_rng(613048)
def bands(x):
    k=len(x)
    means=[];vs=[];df=[];boot=np.zeros((20000,x[0].shape[1]))
    for m in x:
        n=m.shape[0]
        means.append(m.mean(0));vs.append(m.var(0,ddof=1)/n);df.append(n-1)
        z=rng.integers(0,n,(len(boot),n))
        boot+=m[z].mean(1)/k
    v=np.array(vs);mu=np.mean(means,axis=0)
    nu=(v.sum(0)**2)/np.maximum(1.e-30,((v**2)/np.array(df)[:,None]).sum(0))
    se=np.sqrt(v.sum(0))/k
    delta=t.ppf(.975,np.maximum(nu,1))*se
    lo,hi=np.quantile(boot,[.025,.975],axis=0)
    return pd.DataFrame(dict(estimate=mu,tlo=mu-delta,thi=mu+delta,blo=lo,bhi=hi,df_t=nu,se=se),index=out.columns)
x=[out.loc[j].to_numpy() for j in tasks]
df=pd.concat([bands(x)]+[bands([a]) for a in x],keys=['macro']+tasks,names=['task','contrast'])
df.to_csv('inference.csv')
print(df.loc[(slice(None),['C_I_R','S_I_R','same_minus_cross','CE1-CR1','CE5-CR5','CE1-static','CE5-static','CE1-base_top','CE5-base_top','C_I_G']),:].round(3).to_string())
print('raw counts',d.groupby('task').block.nunique())
print('MCSE (pp)',(pd.read_csv('primary_interaction.csv').groupby('arm').MCSE_pp.apply(lambda x:np.sqrt(np.square(x).sum())/3)))
