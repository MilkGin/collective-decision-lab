"""Paired, simultaneous panel updates. Decisions are made before seeing this round.
Use python replay.py to run the frozen primary analysis, or python replay.py stress.
"""
from pathlib import Path
import numpy as np,pandas as pd
import sys,hashlib,os
from scipy.stats import t
DIR=Path(__file__).resolve().parent
os.chdir(DIR)
tasks=['ARC','HS','WG']
cols=[f'M{x:02d}' for x in range(1,21)]
def rank(score,tie):
    # Tie priorities distinct with probability 1. Integer scores in units of 1/60.
    return np.argsort(-(score+tie),axis=-1)[...,:5]
def election(q,seats,nopt):
    votes=np.take_along_axis(q,seats[:,:,None,:],axis=3)
    v=np.stack([(votes==a).sum(-1,dtype='int8') for a in range(nopt)],axis=-1)
    win=v==v.max(axis=-1,keepdims=True)
    k=win.sum(-1,keepdims=True,dtype='int16')
    assert (60%k==0).all()
    return win*(60//k)
def score(q,ref):
    return np.take_along_axis(ref,q,axis=3).sum(2,dtype='int32')
def acc(gold,v):
    return np.take_along_axis(v,gold[:,None,:,None],axis=3)[...,0].mean((1,2))/60
def sample(task,mode,n,variant,R=64):
    rng=np.random.default_rng(613041+tasks.index(task)*1000)
    suff='_norm' if mode=='norm' and task!='WG' else ''
    data=pd.read_csv('../extra06/'+task+suff+'.csv')
    assert data.id.is_unique and len(data.columns)==23
    if mode in ['wikihow','activitynet']:data=data[data.category==mode].reset_index(drop=True)
    X=data[cols].to_numpy(dtype='S1').view(np.uint8)-65
    Y=data.gold.to_numpy(dtype='S1').view(np.uint8)-65
    assert max(X.max(),Y.max())<5 and not data.isna().any().any()
    all_ids=rng.permutation(len(data))
    cal=all_ids[:len(data)//10]
    remaining=all_ids[len(cal):]
    if mode=='cluster':
        df=pd.read_csv('../extra06/items.csv')
        labs=df[df.task==task].set_index('id').loc[data.id,'cluster_hash'].to_numpy()
        # One question per source group; repartition to avoid calibration overlap.
        keep=np.sort(np.unique(labs[all_ids],return_index=True)[1])
        all_ids=all_ids[keep];cal=all_ids[:len(all_ids)//10];remaining=all_ids[len(cal):]
    blocks=len(remaining)//(10*n)
    assert blocks>=2
    part=remaining[:blocks*10*n].reshape(blocks,10*n)
    assert not set(part.ravel()).intersection(cal)
    perf=(X[cal]==Y[cal,None]).mean(0)
    tie=rng.random(20)
    pairs=np.lexsort((tie,-perf)).reshape(10,2)
    draws=rng.permuted(np.broadcast_to(part[:,None,:],(blocks,R,n*10)),axis=2).reshape(-1,10,n)
    order=rng.random((len(draws),11,2,10))
    pools=rng.random((len(draws),10,2,10)).argsort(-1)[...,:5]
    pools[:,0]=order[:,0].argsort(-1)[...,:5]
    rr=np.random.default_rng(885571+variant*377+tasks.index(task))
    side=rr.integers(0,2,size=10)
    index=np.array([pairs[np.arange(10),side],pairs[np.arange(10),1-side]])
    assert len(set(index.ravel()))==20
    if mode=='raw' and n==20 and variant==0:
        lines=pd.DataFrame({'id':data.id,'group':'unused'})
        lines.loc[cal,'group']='calibration'
        for i,x in enumerate(part):lines.loc[x,'group']=str(i)
        lines.to_csv(task+'_split.csv',index=False)
        pd.DataFrame({'A':np.array(cols)[index[0]],'B':np.array(cols)[index[1]],'acc_A':perf[index[0]],'acc_B':perf[index[1]]}).to_csv(task+'_pairing.csv',index=False)
    return X[:,index],Y,draws,order,pools,blocks,len(cal)
def run(task,mode='raw',n=20,variant=0,R=64,full=False):
    X,Y,items,order,randoms,B,cal=sample(task,mode,n,variant,R)
    E=len(items);nopt=int(max(X.max(),Y.max()))+1
    initial=randoms[:,0].copy()
    ten=np.broadcast_to(np.arange(10),(E,2,10))
    top=ten[...,:5]
    # C = cross-pool, S = same-pool; E incumbents, R random, P all, H fixed skilled, G donor panel.
    dynamic=[area+role+mem for area in 'CS' for role in ('ERPHG' if full else 'ER') for mem in '15']
    rules=dynamic+(['CF','SF','base_random','base_top','base_all'] if full else [])
    panels={k:initial for k in rules}
    hist={k:np.zeros((E,2,10),dtype='int32') for k in rules}
    stats={k:np.zeros((E,3)) for k in rules}
    # seat occupancy, used to compute the sum of squared model selection shares.
    seats={k:np.zeros((E,2,10),dtype=np.uint8) for k in rules}
    for i in range(10):
        u=items[:,i];q=X[u].transpose(0,2,1,3);y=Y[u]
        assert q.shape==(E,2,n,10)
        if full:panels.update(base_all=ten,base_top=top,base_random=randoms[:,i])
        # Freeze all reference ballots before updating seats.
        votes={key:election(q,panels[key],nopt) for key in rules if i>=5 or key[1]=='E'}
        base={'R':election(q,randoms[:,i],nopt)}
        if full:
            base.update(P=election(q,ten,nopt),H=election(q,top,nopt))
        ballot_ok=(q==y[:,None,:,None]).mean(2)
        for k in rules:
            if i>=5:
                stats[k][:,0]+=acc(y,votes[k])/5
                stats[k][:,1]+=np.take_along_axis(ballot_ok,panels[k],axis=2).mean((1,2))/5
                seats[k][np.arange(E)[:,None,None],np.arange(2)[None,:,None],panels[k]]+=1
        nxt={}
        for k in dynamic:
            a,source,mem=k
            if source=='E':ref=votes[k]
            elif source=='G':
                adv=initial if i==0 else np.roll(panels[a+'E'+mem],R,axis=0)
                ref=election(q,adv,nopt)
            else:ref=base[source]
            if a=='C':ref=ref[:,::-1]
            s=score(q,ref)
            if i>=5:stats[k][:,2]+=acc(y,ref)/5
            if mem=='5':
                hist[k]+=s;s=hist[k]
            nxt[k]=rank(s,order[:,i+1])
        if full and i==4:
            nxt['CF']=nxt['CP5'];nxt['SF']=nxt['SP5']
        if i==0:
            for a in 'CS':
                assert np.array_equal(nxt[a+'E1'],nxt[a+'R5'])
        panels.update(nxt)
    rows=[]
    for k in rules:
        a=stats[k].reshape(B,R,3)
        concentration=((seats[k]/(50 if k=='base_all' else 25))**2).sum(2).mean(1).reshape(B,R)
        assert np.all(seats[k].sum(2)==(50 if k=='base_all' else 25))
        for b in range(B):rows.append([mode,n,variant,task,b,cal,R,k,*a[b].mean(0)[:2],a[b,:,2].mean() if k in dynamic else np.nan,concentration[b].mean()])
    contrasts=[]
    for a in 'CS':
        h=lambda key:stats[a+key][:,0]
        diff=(h('E1')-h('R1'))-(h('E5')-h('R5'))
        contrasts.append([mode,n,variant,task,a,B,100*diff.mean(),100*np.sqrt(diff.reshape(B,R).var(axis=1,ddof=1).sum()/R)/B])
    return rows,contrasts
def series(which):
    work=[]
    if which=='primary':work=[(task,'raw',20,0,64,True) for task in tasks]
    elif which=='stress':
        work=[(task,mode,n,0,64,False) for mode,n in [('norm',20),('raw',40),('cluster',20)] for task in tasks]
        work.extend([('HS',mode,20,0,64,False) for mode in ['activitynet','wikihow']])
        work.extend([(task,'raw',20,i,32,False) for i in range(1,11) for task in tasks])
    else:raise ValueError
    rows=[];metrics=[]
    for config in work:
        r,m=run(*config);rows.extend(r);metrics.extend(m)
        print(config,[(x[4],x[5],round(x[6],3)) for x in m],flush=True)
        pd.DataFrame(rows,columns='mode roundsize variant task block cal reps rule accuracy member_accuracy ref_accuracy hhi'.split()).to_csv(which+'.csv',index=False)
        pd.DataFrame(metrics,columns='mode roundsize variant task arm blocks I_pp MCSE_pp'.split()).to_csv(which+'_interaction.csv',index=False)
if __name__=='__main__':series(sys.argv[1] if len(sys.argv)>1 else 'primary')
