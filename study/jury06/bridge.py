"""Exploratory contrasts holding fixed the number of raters.
5->4 averaged, remove own answer with four-member committees, change pool.
"""
from replay import *
def reduced(q,seats,nopt,cross):
    # Each candidate is scored against each of the 5 possible sub-panels of 4.
    # No new panel is formed until all five evaluations have been calculated.
    total=0;own=np.zeros((len(q),2,10),dtype='int32')
    is_member=np.zeros_like(own,dtype=bool)
    i=np.arange(len(q))[:,None];j=np.arange(2)[None,:]
    for ix in range(5):
        s=election(q,np.delete(seats,ix,axis=2),nopt)
        sc=score(q,s[:,::-1] if cross else s)
        total=total+sc
        if not cross:
            loser=seats[:,:,ix]
            own[i,j,loser]=5*sc[i,j,loser]
            is_member[i,j,loser]=True
    assert cross or (is_member.sum(-1)==5).all()
    return total,np.where(is_member,own,total)
def trial(task,R=64,variant=0,mode='raw'):
    X,Y,items,order,rand,B,cal=sample(task,mode,20,variant,R)
    E=len(items);kopt=int(max(X.max(),Y.max()))+1
    arms=[kind+r+w for kind in ['S4','L4','C4'] for r in 'ER' for w in '15']
    panels={k:rand[:,0] for k in arms}
    hist={k:np.zeros((E,2,10),dtype='int32') for k in arms}
    results={k:np.zeros(E) for k in arms}
    for t in range(10):
        ix=items[:,t];q=X[ix].transpose(0,2,1,3);gold=Y[ix]
        # S4 averages 4-judge scores for everyone. L4 targets self removal. C4 uses opposite pool.
        if t>=5:
            for k in arms:
                results[k]+=acc(gold,election(q,panels[k],kopt))*20
        # cache common random-rater subpanel votes
        rnd_S,rnd_L=reduced(q,rand[:,t],kopt,False)
        rnd_C,_=reduced(q,rand[:,t],kopt,True)
        nxt={}
        for k in arms:
            if k[2]=='R':scores=dict(S=rnd_S,L=rnd_L,C=rnd_C)[k[0]]
            else:scores=reduced(q,panels[k],kopt,k[0]=='C')[int(k[0]=='L')]
            if k[3]=='5':
                hist[k]+=scores;scores=hist[k]
            nxt[k]=rank(scores,order[:,t+1])
        panels=nxt
    a=pd.DataFrame({k:v.reshape(B,R).mean(1) for k,v in results.items()})
    a['task']=task;a['block']=np.arange(B)
    for prefix in ['S4','L4','C4']:
        a[prefix]=(a[prefix+'E1']-a[prefix+'R1'])-(a[prefix+'E5']-a[prefix+'R5'])
    return a
if __name__=='__main__':
    views=[]
    for task in tasks:
        a=trial(task)
        print(task,a[['S4','L4','C4']].mean(),flush=True);views.append(a)
    x=pd.concat(views).set_index(['task','block'])
    y=pd.read_csv('contrasts.csv').set_index(['task','block'])
    x['S5']=y.S_I_R;x['C5']=y.C_I_R
    cols=['S5','S4','L4','C4','C5']
    e=[]
    for q,w in zip(cols,cols[1:]):
        x[q+'-'+w]=x[q]-x[w];e.append(q+'-'+w)
    assert np.allclose(x[e].sum(axis=1),y.same_minus_cross)
    x.to_csv('bridge.csv')
    d=x[cols+e].groupby('task').mean()
    print(d.round(4).to_string(),d.mean().round(4),sep='\n')
