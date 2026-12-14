"""Concatenate rings cut immediately before a shared ordered label pair.
The incoming edges across each cut retain their types. Stress test, not a uniform sample of 81-rings."""
import random,pandas as pd
from collections import Counter
rng=random.Random(662019)
base=pd.read_csv('orbits.csv').layout.to_list()
out=[]
while len(out)<240:
 parts=rng.sample(base,3)
 seam=rng.choice(['LL','NN','HH'])
 blocks=[]
 for p in parts:
  cuts=[i for i in range(len(p)) if (p+p)[i:i+2]==seam]
  if not cuts:break
  j=rng.choice(cuts);blocks.append(p[j:]+p[:j])
 if len(blocks)==3:
  s=''.join(blocks)
  assert Counter(s)==dict.fromkeys('HNL',27)
  assert sorted(Counter(''.join(sorted((a,s[i-d]))) for i,a in enumerate(s) for d in (1,2)).values())==[18,18,18,36,36,36]
  out.append((s,seam,*parts))
pd.DataFrame(out,columns=['layout','seam','a','b','c']).to_csv('large.csv',index=False)
