import random, csv, itertools
from collections import Counter
rng=random.Random(2310649)
s='H'*27+'L'*27+'N'*27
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
  adj=[[] for _ in s]
  for i,j in edges:adj[i].append(j);adj[j].append(i)
  reach={0};queue=[0]
  for i in queue:
   for j in adj[i]:
    if j not in reach:reach.add(j);queue.append(j)
  if len(reach)==81:return adj,edges
def signature(labels,edges):
 return Counter(''.join(sorted((labels[a],labels[b]))) for a,b in edges)
with open('layouts.txt','w') as f,open('mixing.csv','w') as m:
 print('labels followed by 81 x 4 neighbor indices (0-based)',file=f)
 w=csv.writer(m);w.writerow(['graph','layout','accepted','hamming'])
 for j in range(48):
  adj,edges=graph()
  assert all(len(a)==4 for a in adj)
  expected=signature(s,edges)
  assert sorted(expected.values())==[18]*3+[36]*3
  for i in range(8):
   lab=list(s);count=0
   for _ in range(3000):
    a=rng.randrange(81);b=rng.randrange(81)
    if lab[a]==lab[b]:continue
    if sorted(lab[k] for k in adj[a] if k!=b)==sorted(lab[k] for k in adj[b] if k!=a):
     lab[a],lab[b]=lab[b],lab[a];count+=1
   assert signature(lab,edges)==expected and Counter(lab)==Counter(s)
   print(''.join(lab),*itertools.chain.from_iterable(adj),file=f)
   w.writerow([j,i,count,sum(x!=y for x,y in zip(lab,s))])
