"""Parameterize original #14 plus an equal budget and uniform shuffled-key control."""
import inspect,random,screen,pandas as pd,numpy as np,textwrap
from statistics import mean
from itertools import product
from pathlib import Path
S=20261213
# Generate auditable source from the reviewed, bundled function only.
code=inspect.getsource(screen.probe14)
code=code.replace('probe14(seed)','probe14(seed,pack,world_count)').replace("funds>=2","funds>=pack").replace('funds -= 2','funds -= pack').replace('if total:',"if total and rule!='equal':").replace("('first','citation','reuse')","('first','citation','reuse','equal')").replace('range(40)','range(world_count)').replace('worlds=40','worlds=world_count')
code=code.replace('return len(done),',"""random_keys = random.Random(seed+index+200000).sample([(a,b) for a in range(6) for b in range(6)],len(library))
        return test(random_keys,0)-test({},0),len(done),""").replace('solved,size,near,far','_,solved,size,near,far')
Path('variant14.py').write_text('import random\nfrom itertools import product\nfrom statistics import mean\n'+code)
from variant14 import probe14
rows=[]
for pack in [0,2,4]:
 for r in probe14(S,pack,400):
  for i,out in enumerate(r['by_world']):
   rows.append([pack,r['price'],r['rule'],S+i,*out])
d=pd.DataFrame(rows,columns='pack price rule world shuffled targets components new_gain shifted_gain'.split())
d.to_csv('14.csv',index=False)
orig=pd.read_csv('screen_run/worlds_14.csv')
a=d[(d.pack==2)&(d.world<S+40)&(d.rule!='equal')]
assert np.allclose(a[orig.columns[3:]],orig.iloc[:,3:])
print(d.groupby(['pack','price','rule'])[['new_gain','shifted_gain','shuffled','components']].mean().round(5).to_string())
for n in [40,400]:
 t=d[(d.pack==2)&(d.world<S+n)].pivot(index='world',columns=['rule','price'],values='new_gain')
 u=t['reuse']-t['first'];w=u[1]-u[2]
 print(n,'interaction(reuse-first cheap minus expensive)',w.mean(),w.mean()+np.array([-1,1])*1.96*w.sem())
