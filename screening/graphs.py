"""Uniform configuration model conditional on type edge totals. Reject loops, parallel edges
and disconnected draws. The vertex labels are fixed. This is not a ring."""
import numpy as np,random,csv,itertools
from collections import Counter
rng=random.Random(8827123);s='H'*27+'L'*27+'N'*27
def graph():
 while True:
  pool=[]
  for t in range(3):
   u=list(range(t*27,t*27+27))*4;rng.shuffle(u);pool.append(u)
  edges=[]
  for i in range(3):
   for j in range(i,3):
    for _ in range(36 if i==j else 18):
     edges.append(tuple(sorted((pool[i].pop(),pool[j].pop()))))
  if any(a==b for a,b in edges) or len(set(edges))!=162:continue
  adj=[[] for i in s]
  for i,j in edges:adj[i].append(j);adj[j].append(i)
  reach={0};queue=[0]
  for i in queue:
   for j in adj[i]:
    if j not in reach:reach.add(j);queue.append(j)
  if len(reach)<81:continue
  assert all(len(a)==4 for a in adj)
  assert sorted(Counter(''.join(sorted((s[i],s[j]))) for i,j in edges).values())==[18,18,18,36,36,36]
  return adj
with open('graphs.txt','w') as f:
 print('labels followed by 81 x 4 neighbor indices (0-based)',file=f)
 for j in range(240):
  adj=graph()
  print(s,*itertools.chain.from_iterable(adj),file=f)
