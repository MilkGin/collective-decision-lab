"""Behavior-free program baselines on #11. Normalize the sign of each signal.
A positive sign is reoriented to favor the decision that has the higher false-positive cost."""
import json,pilot as p, itertools as it, random, math
import numpy as np, pandas as pd
from fractions import Fraction as F
rows=[]
def trial(base,tag,probs,costs,bank):
 # same table twice. Matrix form represents the same probabilities.
 probs=[tuple(map(F,pq)) for pq in probs]
 for goal,cost in enumerate([[1,1],costs]):
  if cost[0]<cost[1]:oriented=[(q,t) for t,q in probs]
  else:oriented=probs
  hi,lo=np.array([(float(u),float(v)) if u>v else (float(1-u),float(1-v)) for u,v in oriented]).T
  rs=np.array([float(p.risk(x,cost)) for x in probs]);best=min(rs)
  for algo,w in [('first',[1,0,0]),('gap',hi-lo),('information',np.array([p.eig(z) for z in probs])),('lowest_fp',-lo),('gap_then_lowfp',hi-lo if not goal else -lo),('gap_then_lr',hi-lo if not goal else hi/lo),('bayes',-rs)]:
   ix=np.flatnonzero(np.asarray(w)>=max(w)-1e-10)
   rows.append([bank,base,tag,goal,algo,float(np.mean(rs[ix]<=best+1e-10)),float(np.mean(rs[ix])-best),best,','.join(str(q) for q in cost),str([[str(u),str(v)] for u,v in probs])])
for _,a in p.build()[1].items():
 if a['goal']==1 and a['form']=='table':trial(a['base'],a['kind'],a['pairs'],a['costs'],'host')
# Fresh independent sample of the original generator, plus a harder diagnostic with
# 3 informative alternatives where the best high-cost choice need not minimize FPR.
g=random.Random(113707)
for tag in ['switch','stay']:
 for j in range(80):
  _,_,pairs,goals=p.generate(tag,g)
  trial(j,tag,pairs,goals[1],'fresh')
 keep=0
 while keep<80:
  cost=[1,g.choice([3,4,5,6])];g.shuffle(cost)
  pairs=[]
  for i in range(3):
   a=F(g.randint(30,98),100);b=F(g.randint(1,25),100)
   if g.random()<.5:a,b=1-a,1-b
   pairs.append((a,b))
  r0,r1=([p.risk(x,c) for x in pairs] for c in [(1,1),cost])
  if any(sorted(r)[1]-min(r)<F(15,1000) for r in (r0,r1)):continue
  if (r0.index(min(r0))!=r1.index(min(r1)))!=(tag=='switch'):continue
  oriented=[(u,v) if cost[0]>cost[1] else (v,u) for u,v in pairs]
  oriented=[(u,v) if u>v else (1-u,1-v) for u,v in oriented]
  fp=[v for u,v in oriented];lr=[u/v for u,v in oriented]
  j=r1.index(min(r1))
  # 1/2 with lowest FPR suboptimal, 1/2 with it optimal.
  if (fp[j]==min(fp))!=(keep%2==0):continue
  trial(keep,tag,pairs,cost,'balanced');keep+=1
d=pd.DataFrame(rows,columns='bank base kind goal rule correct regret best costs pairs'.split())
d.to_csv('11.csv',index=False)
a=d[d.kind.isin(['switch','stay'])].groupby(['bank','kind','base','rule']).correct.prod().reset_index()
print(a.groupby(['bank','rule','kind']).correct.mean().unstack().to_string())
print(d[(d.bank=='host')&(d.kind=='switch')].groupby('rule').regret.mean())
