"""A new #11 probability-table diagnostic, now paired on two *asymmetric* loss functions.
Balance best false-positive rank pairs with the theoretical monotonicity constraint.
Host labels never go in prompt. No external model calls."""
import pilot as p,json,random,collections as cl,itertools
from fractions import Fraction as F
rng=random.Random(20261218)
want={(a,b):12 for a in range(3) for b in range(a+1)}
rows=[];private=[];combos=cl.Counter()
def score(pair,c):
 u,v=pair
 return (min(c*v,u)+min(c*(1-v),1-u))/2
for attempt in range(200000):
 # Random signal on 0.01 grid, reorient so the less common false positive is the favorable sign
 ps=sorted([(F(rng.randint(28,98),100),F(rng.randint(1,22),100)) for _ in range(3)],key=lambda z:z[1])
 if len({q for a,q in ps})!=3:continue
 R=[[score(t,c) for t in ps] for c in (2,6)]
 if any(sorted(r)[1]-min(r)<F(15,1000) for r in R):continue
 ranks=tuple(r.index(min(r)) for r in R)
 if not want.get(ranks):continue
 want[ranks]-=1
 rev=rng.choice([True,False]);order=rng.sample(range(3),3)
 probs=[]
 for j in order:
  u,v=ps[j]
  if rng.choice([True,False]):u,v=1-u,1-v
  probs.append((v,u) if rev else (u,v))
 base=len(rows)//2
 for goal,c in enumerate((2,6)):
  costs=[1,c] if rev else [c,1]
  key=p.oracle(probs,costs)
  assert key['optimal']==[p.E[order.index(ranks[goal])]]
  uid=f'{rng.getrandbits(64):016x}'
  rows.append(dict(id=uid,prompt=p.prompt(None,None,probs,costs,'table')))
  private.append(dict(id=uid,base=base,kind='stay' if ranks[0]==ranks[1] else 'switch',goal=goal,costs=costs,pairs=[[str(u),str(v)] for u,v in probs],fp_rank=ranks[goal]+1,**key))
 combos[ranks]+=1
 if sum(want.values())==0:break
assert not sum(want.values()) and len(rows)==144
print(attempt,combos)
rng.shuffle(rows)
for fname,x in [('public',rows),('private',private)]:
 with open('diagnostic_'+fname+'.jsonl','w') as f:
  for r in x:print(json.dumps(r,ensure_ascii=False),file=f)
# best cost-class-specific choice according to fixed FPR, gap, and likelihood ratio rankings
for kind in ['switch','stay']:
 a=[r for r in private if r['kind']==kind]
 for method in ['fp','lr','gap','info']:
  outcomes=[]
  for r in a:
   if method=='fp':outcomes.append(r['fp_rank']==1);continue
   qs=[tuple(map(F,t)) for t in r['pairs']]
   if r['costs'][1]>1:qs=[(v,u) for u,v in qs]
   qs=[(u,v) if u>v else (1-u,1-v) for u,v in qs]
   ranks=[{'lr':u/v,'gap':u-v,'info':p.eig((u,v))}[method] for u,v in qs]
   # deterministic first in a tie
   outcomes.append(p.E[ranks.index(max(ranks))] in r['optimal'])
  print(kind,method,sum(x and y for x,y in zip(outcomes[::2],outcomes[1::2])),'/',len(a)//2)
