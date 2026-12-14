"""Historical 5-shot MMLU-Pro multiple choice logs, not new API calls."""
import numpy as np,pandas as pd,itertools as it
from collections import Counter
d=pd.read_csv('letters.csv')
ids='16 18 37 38 40 43 44 47 48 51'.split()
d=d[~d[ids].eq('?').any(axis=1)].reset_index(drop=True)
print('complete cases',len(d))
P=np.array([[ord(x)-65 for x in d[m]] for m in ids],dtype=np.int16)
Y=np.array([ord(x)-65 for x in d.gold])
subjects=sorted(d.category.unique())
I=[np.flatnonzero(d.category==s) for s in subjects]
print(pd.Series((P==Y).mean(1),index=ids))
def ballot(Q):
 v=sum(np.eye(10,dtype=np.int8)[p] for p in Q)
 m=v.max(1);w=(v==m[:,None]);return w/w.sum(1)[:,None],m-np.partition(v,-2,axis=1)[:,-2],m
def audit(acc,margin,r,b):
 # exact fractional expectation of random tiebreaking; budget rounded down
 counts=np.bincount(margin,minlength=6)
 remaining=int(len(acc)*b)-np.cumsum(counts)+counts
 rate=np.clip(remaining/np.maximum(counts,1),0,1)[margin]
 return (acc+rate*(r-acc)).mean()
data=[];cv=[]
for reviewer in ['38','47']:
 rid=ids.index(reviewer)
 pool=[j for j in range(10) if j!=rid]
 teams=list(it.combinations(pool,5))
 r=(P[rid]==Y).astype(float)
 bs=[0,.05,.10,.20,.32,.40,.60]
 mat=np.zeros((len(teams),len(I),len(bs)))
 for j,team in enumerate(teams):
  probs,margin,m=ballot(P[list(team)])
  acc=probs[np.arange(len(Y)),Y]
  for k,idx in enumerate(I):
   a,z,e=acc[idx],margin[idx],r[idx]
   mat[j,k,:]=[audit(a,z,e,b) for b in bs]
   data.append([reviewer,','.join(ids[q] for q in team),subjects[k],len(idx),e.mean(),np.mean((m[idx]==5)&(a==0)),*mat[j,k,:]])
 for k,idx in enumerate(I):
  train=[a for a in range(len(I)) if a!=k]
  train_score=mat[:,train,:].mean(1)
  baseline=train_score[:,0].argmax()
  macc=np.array([(P[:,I[a]]==Y[I[a]]).mean(1) for a in train]).mean(0)
  top=teams.index(tuple(sorted(sorted(pool,key=lambda i:-macc[i])[:5])))
  for h,b in enumerate(bs):
   j=train_score[:,h].argmax()
   alt=mat[j,k,h];out=mat[baseline,k,h];raw=mat[j,k,0];raw0=mat[baseline,k,0]
   random=raw0+(r[idx].mean()-raw0)*(int(len(idx)*b)/len(idx))
   cv.append([reviewer,subjects[k],len(idx),b,','.join(ids[q] for q in teams[baseline]),','.join(ids[q] for q in teams[j]),out,alt,alt-out,raw-raw0,mat[top,k,h],random,r[idx].mean()])
pd.DataFrame(data,columns=['review','team','category','n','review_acc','unanimous_wrong','raw']+['b'+str(b) for b in bs[1:]]).to_csv('teams.csv',index=False)
f=pd.DataFrame(cv,columns='review subject n budget raw_team chosen_team standard selected diff pre_diff top5 random_review reviewer'.split())
f.to_csv('panels.csv',index=False);f['changed']=f.raw_team!=f.chosen_team
print(f.groupby(['review','budget']).agg(standard=('standard','mean'),selected=('selected','mean'),diff=('diff','mean'),pre=('pre_diff','mean'),top5=('top5','mean'),random=('random_review','mean'),reviewer=('reviewer','mean'),swaps=('changed','sum')).round(6).to_string())
# Probability of joint mistakes; permutation within each subject or subject x difficulty proxy from seven unused models.
rng=np.random.default_rng(314159)
wrong=(P!=Y)
rest=[c for c in d.columns[4:] if c not in ids]
proxy=d[rest].eq(d.gold,axis=0).sum(axis=1)
rows=[]
for method in ['subject','subject_proxy']:
 groups=[np.array(v) for v in d.groupby([d.category] if method=='subject' else [d.category,proxy]).indices.values()]
 for i in range(101):
  w=wrong.copy()
  if i:
   for u in groups:w[:,u]=rng.permuted(w[:,u],axis=1)
  cnt=w.sum(0)
  rows.append([method,i,len(Y),len(groups),np.mean(cnt>=5),np.mean(cnt>=6),np.mean(cnt==10)])
tail=pd.DataFrame(rows,columns='strata rep n groups at_least5 at_least6 all10'.split())
tail.to_csv('tail.csv',index=False)
print(tail.iloc[0]);print(tail[tail.rep!=0].groupby('strata').mean())
# Ten rounds of 40 fresh items per subject, 30 permutations. Later rounds held out in time.
# Repetitions within a subject share labels. In leave-out scheme all candidates scored
# against 4 other incumbents (averaged over valid omissions for challengers).
ts=[]
for sub,ix in zip(subjects,I):
 n=min(40,len(ix)//10)
 for rep in range(30):
  rng=np.random.default_rng(74120+rep)
  S=rng.choice(ix,10*n,replace=False).reshape(10,n)
  start=rng.permutation(10)[:5]
  seats={p:start for p in ['random','fixed','agree','omit','truth10','truth100','blend10','blend25']}
  for rnd,u in enumerate(S):
   Q=P[:,u];true=Y[u];priority=rng.permutation(10)
   def rank(score):return priority[np.argsort(-score[priority],kind='stable')][:5]
   for p,g in seats.items():
    vote,_,m=ballot(Q[g]);w=np.arange(n)
    if rnd>=5:ts.append([sub,rep,rnd,n,p,vote[w,true].mean(),np.mean(m==5)])
    if p=='fixed':continue
    if p=='random':seats[p]=priority[:5];continue
    gold=(Q==true)
    agree=vote[w,Q]
    k=max(1,round(n*.1))
    if p=='omit':
     score=np.zeros(10);cnt=np.zeros(10)
     for loser in g:
      ref=g[g!=loser]
      eligible=np.ones(10);eligible[ref]=0
      score+=ballot(Q[ref])[0][w,Q].mean(1)*eligible;cnt+=eligible
     seats[p]=rank(score/cnt)
    elif p=='agree':seats[p]=rank(agree.mean(1))
    elif p.startswith('truth'):seats[p]=rank(gold[:,:(n if p=='truth100' else k)].mean(1))
    elif p.startswith('blend'):
     cutoff=k if p=='blend10' else round(n*.25)
     agree[:,:cutoff]=gold[:,:cutoff];seats[p]=rank(agree.mean(1))
tr=pd.DataFrame(ts,columns='subject rep round n rule acc unanimous'.split())
tr.to_csv('successors.csv',index=False)
m=tr.groupby(['subject','rule']).mean(numeric_only=True)
print(m.groupby('rule')[['acc','unanimous']].mean())
for r in ['agree','omit','truth10','truth100','blend10','blend25']:
 a=m.acc.unstack();a=a[r]-a.random;print(r, 'better',sum(a>0),len(a))
