import csv,json,hashlib,pandas as pd,numpy as np, pathlib,zipfile,sys
from pathlib import Path
from pilot import grade,branches,F,oracle
def check():
 assert len(json.load(open('screen_run/host_results.json')))==14
 rows=list(csv.DictReader(open('review.csv',encoding='utf-8-sig')))
 assert [r['id'] for r in rows]==[f'{i:02}' for i in range(1,15)] and all(all(r.values()) for r in rows)
 for name,count in [('batches',16),('low',8),('reply',4),('graphs',12),('batches81',8)]:
  d=pd.read_csv(name+'.csv')
  assert (d.groupby('layout').size()==count).all() and d.seed.is_unique and d.reps.eq(512).all()
  assert (d.second_moment>=d['mean']**2).all()
 assert set(pd.read_csv('features.csv').groupby('shape').fold.nunique())=={1}
 for title in ['diagnostic_public.jsonl','diagnostic_private.jsonl']:
  q=[json.loads(k) for k in open(title)]
  assert len(q)==len({r['id'] for r in q})==144
  if 'public' in title:public={r['id'] for r in q}
  else:assert public=={r['id'] for r in q}
 for key in q:
  pairs=[tuple(map(F,t)) for t in key['pairs']]
  assert oracle(pairs,key['costs'])['optimal']==key['optimal']
  for j,pair in enumerate(pairs):
   replies=[dict(decision=1 if key['costs'][0]*v<=key['costs'][1]*u else 2,p1=float(u/(u+v))) for u,v in branches(pair)]
   r=grade(key,{'experiment':'E'+str(j+1),'informative':True,'useful':True},*replies)
   assert r['inference']==0 and r['value_ok'] and r['signal_ok']
 assert len(pd.read_csv('successors.csv'))==14*30*5*8
 assert len(pd.read_csv('14.csv'))==24*400
 for title in ['report.md','README.md']:
  import re
  s=Path(title).read_text()
  for p in re.findall(r'\]\(([^)]+)\)',s):
   if not p.startswith(('https:', '../')):assert Path(p).exists(),p
 print('14 records; layout batch counts, blocked folds, 144 paired prompts and 432 grade checks, panel rows, synthetic worlds, internal links passed.')
if __name__=='__main__':check()
