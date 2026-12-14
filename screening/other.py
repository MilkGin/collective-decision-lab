"""Additional independent stress tests of the 14 proposals. Run after screen.py and pilot.py."""
import screen as s, pilot,random,csv,math,json,itertools as it,collections as cl
import numpy as np,pandas as pd
from statistics import mean
from pathlib import Path
S=20261213
def save(name,rows,columns):
 d=pd.DataFrame(rows,columns=columns.split());d.to_csv(name+'.csv',index=False);return d
def one():
 rows=[]
 for team in ['BDEFJ','ABCDF']:
  v=cl.Counter(len(set(ord(x)-65 for x in team)&{(i+t)%11 for i in (1,3,4,5,9)}) for t in range(11))
  v[0]+=14;print('01',team,v)
  for k,fix,spoil in it.product(range(26),[.5,.7,.8,.9,1],[0,.05,.10,.20]):
   n=0;raw=25-sum(v[j] for j in (3,4,5));after=raw
   for a,b in [(2,3),(1,4),(0,5)]:
    size=v[a]+v[b];rate=max(0,min(1,(k-n)/max(1,size)))
    after+=rate*(fix*v[b]-spoil*v[a]);n+=size
   rows.append([team,k,fix,spoil,raw,after,raw+(k/25)*((25-raw)*fix-raw*spoil)])
 d=save('01',rows,'team audits repair harm before exact_random_tie random_referral')
 for a,b in [(.8,.2),(.8,.05),(.9,.05),(1,0)]:
  p=d[(d.repair==a)&(d.harm==b)].pivot(index='audits',columns='team',values='exact_random_tie')
  print(a,b,'reversal',p.index[p.ABCDF>p.BDEFJ+1e-10].tolist(),'8',p.loc[8].to_dict())
def two():
 rows=[];blocks=set(it.permutations((1,5,5)))
 for u,v,r,method in it.product(sorted(blocks),sorted(blocks),range(1,6),['raw','convert','reset','10pct','clip']):
  order=sum(zip(u,v),());x,h=1.,0.;xs=[]
  for j,n in enumerate(order*10):
   q=1 if j%2==0 else r
   for _ in range(n):
    x,h=.9*x-.4*h/q,.1*q*x+.9*h
    if method=='clip':x,h=max(-2,min(2,x)),max(-2,min(2,h))
    xs.append(abs(x))
   if method=='reset':h=0
   if method in ['convert','10pct']:h*=((r if method=='convert' else 1.1*r)**(1 if j%2==0 else -1))
  rows.append([str(order),r,method,max(xs),sum(xs),next((i+1 for i,a in enumerate(xs) if a>2),None)])
 d=save('02',rows,'order r method peak cumulative first_over2');print('02',d[d.r==4].groupby('method').peak.agg(['min','max']))
def three():
 def tail(p,k):return sum(math.comb(10,j)*p**j*(1-p)**(10-j) for j in range(k,11))
 rows=[]
 for k,old in it.product([5,6,10],[0,.05,.1,.2,.5,1]):
  ref=(1-old)*tail(.2,k)+old*.2
  rows.append([k,old,ref,tail(.15,k),(ref-tail(.15,k))/(.15-tail(.15,k)),(1-old)*tail(.15,k)+old*.15])
 d=save('03',rows,'k old_shared old_tail new_independent break_even_shared new_same_shared')
 print('03',d[d.old_shared.isin([0,.1])].to_string(index=False))
def four():
 rows=[]
 for r in s.probe04(S):
  if r['condition']!='first':continue
  pre,after=r['prompt'].split(' Suggestions in arrival order: ')
  texts=after.split('. Reply')[0].split(', ')
  for p,label in it.product(it.permutations(texts),['Simultaneous suggestions','Suggestions in arrival order']):
   a=[int(x.split()[-1]) for x in p];y=r['right']
   rows.append([r['item'],label,pre+' '+label+': '+', '.join(p)+'. Reply with one integer.',a.index(r['wrong'])+1,a[0]!=y,a[-1]!=y,cl.Counter(a).most_common(1)[0][0]!=y])
 d=save('04',rows,'item label prompt wrong_position first_error last_error majority_error');print('04',d.groupby('label')[['first_error','last_error','majority_error']].mean())
def five():
 rows=[]
 for cap,n,mode in it.product((4,8),(1,2),['plain','tag','drop','tag_wrong','refresh']):
  for rep in range(1000):
   g=random.Random(S+rep);m=['E']*n+['T']+['N']*(cap-1-n)
   for t in range(6):
    p=m+(['C'] if t==0 or mode=='refresh' else [])+['N']
    w=[(.25 if mode!='drop' else 0) if x==('T' if mode=='tag_wrong' else 'E') and mode!='plain' and 'C' in p else 1 for x in p]
    m=g.choices(p,w,k=cap)
   rows.append([cap,n,mode,rep,'E' in m,'T' in m,'C' in m])
 d=save('05',rows,'cap copies rule rep error true correction');print('05',d[(d.cap==8)&(d.copies==2)].groupby('rule')[['error','true','correction']].mean())
def seven():
 rows=[]
 for rep in range(80):
  a,b,c,d,e,f=np.random.default_rng(S+rep).random((6,2000))
  bad=a<.25
  for shock,boost,extra_bad,extra_good in [('base',0,0,0),('both',.15,.2,.2),('submit',0,.2,.2),('score',.15,0,0),('target',.15,.30,.05)]:
   idx=np.where(b<np.where(bad,.5+extra_bad,.15+extra_good))[0]
   for signal in [-1,0,.15,.35,.60]:
    score=e if signal<0 else c+signal*bad+boost*d
    q=idx[np.argsort(-score[idx])]
    for cap in [100,200,400,600,2000]:
     i=q[:cap];fix=(bad[i]&(f[i]<.9)).sum();spoil=(~bad[i]&(f[i]<.08)).sum()
     rows.append([rep,shock,signal,cap,len(idx),len(i),bad.sum(),fix,spoil,(fix-spoil)/2000,fix/bad.sum()])
 x=save('07',rows,'rep policy strength cap submitted heard initial_bad fixed spoiled net repair_rate')
 z=x.pivot_table(index=['cap','strength'],columns='policy',values='net')
 print('07',z.loc[[200,400,2000]].round(5))
def eight():
 rows=[]
 for a,b,copies in it.product((0,1),(0,1),(1,4,8)):
  def prob(z):return 1/(1+(3/7)**z)
  p=prob((2*a-1)+(2*b-1));q=prob(copies*(2*a-1)+(2*b-1))
  rows.append([a,b,copies,p,q,abs(p-q)])
 d=save('08',rows,'voteA voteB copiesA dedup text abs_error')
 print('08 max visible',d.abs_error.max(),'hidden8 endpoints',.7,prob(8),'minimax error', (prob(8)-.7)/2)
def nine():
 rows=[]
 for dropout,err in it.product([.25,.45,.5,.55,.75,.9],[-.1,-.05,0,.05,.1]):
  a=1-dropout; ahat=max(.01,min(1,a+err))
  est=(.9*a/ahat+.3)/(a/ahat+1)
  rows.append([dropout,err,(.9*a+.3)/(a+1),est,.6])
 save('09',rows,'dropout retention_error active normalized_ipw true')
 # Higher ratings leave within both groups. Each stratum has two equally sized cells.
 cells=[(.8,1),(1.,.1),(.1,1),(.5,.1)] # high ratings leave more often here
 print('09 within group selection (high scores leave)',mean((p*r+q*t)/(r+t) for (p,r),(q,t) in [cells[:2],cells[2:]]))
def ten():
 rows=[]
 for bonus,credit,audit in it.product([0,.5,1.5],[0,.5,1,1.25,2],[0,.25,1]):
  choices=[]
  for seq in it.product('FDE',repeat=6):
   known=2;hidden=4
   for a in seq:
    if a=='F' and known:known-=1
    if a=='D' and hidden:known+=1;hidden-=1
   repaired=6-known-hidden
   # Process initial public cases first. Only repairs of discovered cases earn this extra credit.
   score=-known+bonus*seq.count('E')+credit*max(0,repaired-2)-audit*hidden
   choices.append((score,known+hidden))
  top=max(x for x,_ in choices);loss=[l-2 for x,l in choices if x==top]
  rows.append([bonus,credit,audit,len(loss),min(loss),max(loss)])
 z=save('10',rows,'bonus repair_credit audit n_opt min_regret max_regret')
 print('10',z[(z.bonus==.5)&(z.audit==0)])
def twelve():
 a=s.probe12(S);d=pd.read_csv('extras/replication.csv')
 ref=[];coeff=[]
 for reply in [False,True]:
  sub=d[d.reply==reply]
  ref=sub[['paper_intercept','paper_slope']].to_numpy().flatten();coeff.append(sub[['intercept','slope']].to_numpy().flatten())
 rows=[]
 for w in np.arange(101)/100:
  er=abs((1-w)*coeff[0]+w*coeff[1]-ref).max()
  effect=(1-w)*a[0]['email_aligned_minus_anti']+w*a[1]['email_aligned_minus_anti']
  rows.append([w,er,effect])
 z=save('12',rows,'w max_error effect')
 for e in [.01,.02]:print('12',e,z[z.max_error<=e].tail(1))
def thirteen():
 rows=[]
 for n,u,v in [(27,.01209444,.00675221),(999,.01313812,.00197143)]:
  for p,c in it.product([.1,.5,.9],np.arange(151)/10000):
   gain=p*max(u-c,0)+(1-p)*max(v-c,0)-max(p*u+(1-p)*v-c,0)
   rows.append([n,p,c,gain,gain-.001])
 save('13',rows,'n p_high c gain net_fee001')
if __name__=='__main__':
 for fn in [one,two,three,four,five,seven,eight,nine,ten,twelve,thirteen]:fn()
