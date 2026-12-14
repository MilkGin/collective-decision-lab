"""Exploratory matching of the first 3 tasks to MC1. Keep the main study unchanged."""
from holdout import *
import os
root=Path(__file__).resolve().parent
rows=[]
for j,task in enumerate(['ARC','HS','WG']):
    dest=root/'matched'/task;dest.mkdir(exist_ok=True,parents=True);os.chdir(dest)
    d=pd.read_csv(root.parent/'extra06'/(task+'.csv'))
    fields=[f'M{j:02d}' for j in range(1,21)]
    a=simulate(d,10,16,fields,613041+j*1000)
    a['task']=task;rows.append(a)
x=pd.concat(rows)
x.to_csv(root/'matched'/'matched.csv',index=False)
print(x.groupby('task')[['J','U','M','V','S','C']].mean())
