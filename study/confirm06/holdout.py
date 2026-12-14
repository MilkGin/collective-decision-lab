"""Fourth task, prospective test of self credit on the memory interaction."""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import t
from itertools import product
import sys
def vote(x,g,v):
    y=np.take_along_axis(x,g[:,:,None,:],axis=-1)
    # plurality tie distribution, scored in integer multiples of 1/60
    count=v[y].sum(axis=-2,dtype=np.int8)
    w=count==count.max(-1,keepdims=True)
    div=w.sum(-1,keepdims=True,dtype=np.int16);assert (60%div==0).all()
    return w*(60//div)
def match(x,f):
    return np.take_along_axis(f,x,axis=3).sum(2,dtype=np.int32)
def grade(x,g,v):
    # Compute all 4-voter sub-panel distributions by subtracting one vote.
    # L is the total across all 5 such subpanels. V is 5 times the self-excluded score.
    y=np.take_along_axis(x,g[:,:,None,:],axis=-1)
    rows=v[y];a=rows.sum(axis=3,keepdims=True,dtype=np.int8)-rows
    lead=a==a.max(-1,keepdims=True)
    w=lead*(60//lead.sum(-1,keepdims=True,dtype=np.int16))
    U=match(x,w.sum(axis=3,dtype='int16'))
    V=U.copy()
    member=5*np.take_along_axis(w,y[...,None],axis=-1)[...,0].sum(axis=2,dtype=np.int32)
    np.put_along_axis(V,g,member,axis=2)
    assert np.all(U>=V)
    return U,V
def test():
    for nopt in [2,3,4,5]:
        y=np.array(list(product(range(nopt),repeat=5)),dtype=np.uint8)
        x=np.concatenate([y,y],axis=1)[:,None,None,:]
        g=np.broadcast_to(np.arange(5),(len(x),1,5))
        v=np.eye(nopt,dtype='int8');U,V=grade(x,g,v)
        scores=[match(x,vote(x,np.delete(g,i,2),v)) for i in range(5)]
        assert np.array_equal(U,sum(scores))
        for j in range(5):
            assert np.array_equal(V[...,j],5*scores[j][...,j])
            assert np.array_equal(V[...,5+j],U[...,5+j])
        if nopt==2:
            same=(y==y[:,0,None]).sum(1)-1
            assert np.array_equal((U-V)[:,0,0],np.array([0,90,60,0,0])[same])
    print('4-judge score identity cases',sum(i**5 for i in range(2,6)))
def simulate(d,n,R,fields,taskseed=613044):
    X=d[fields].to_numpy(dtype='S1').view('uint8')-65;Y=d.gold.to_numpy(dtype='S1').view('uint8')-65
    assert X.shape[1]==20 and max(X.max(),Y.max())<26 and d.id.is_unique and not d.isna().any().any()
    v=np.eye(1+int(max(X.max(),Y.max())),dtype='int8')
    rng=np.random.default_rng(taskseed);ix=rng.permutation(len(X));h=len(ix)//10;cal=ix[:h]
    B=(len(ix)-h)//(10*n);part=ix[h:h+B*10*n].reshape(B,-1)
    perf=(X[cal]==Y[cal,None]).mean(0)
    pairs=np.lexsort((rng.random(20),-perf)).reshape(10,2)
    klist=[a+r+m for a in 'UVMSC' for r in 'ER' for m in '15']
    result=[];assign=[]
    split=pd.DataFrame({'id':d.id,'role':'unused'});split.loc[cal,'role']='calibration'
    for b in range(B):split.loc[part[b],'role']=str(b)
    split.to_csv('split'+str(n)+'.csv',index=False)
    print('round length',n,'cal',h,'blocks',B,flush=True)
    for rep in range(8):
        lr=rng.integers(2,size=10);m=np.arange(10)
        idx=np.array([pairs[m,lr],pairs[m,1-lr]])
        assert set(idx.ravel())==set(range(20))
        assign.append([rep,*np.array(fields)[idx].ravel()])
        Q=X[:,idx]
        draws=rng.permuted(np.broadcast_to(part[:,None,:],(B,R,n*10)),axis=2).reshape(B*R,10,n)
        priority=rng.random((B*R,10,2,10))
        panels=rng.random((B*R,10,2,10)).argsort(-1)[...,:5]
        start=panels[:,0]
        who={k:start for k in klist}
        agg={k:np.zeros((B*R,2,10),dtype='int32') for k in klist}
        val={k:np.zeros(B*R) for k in klist}
        for j in range(10):
            it=draws[:,j];x=Q[it].transpose(0,2,1,3);y=Y[it]
            if j>=5:
                for k in klist:
                    c=vote(x,who[k],v)
                    val[k]+=np.take_along_axis(c,y[:,None,:,None],axis=3).mean((1,2,3))/3
            if j==9:break
            nxt={}
            rand=panels[:,j];ru,rv=grade(x,rand,v);rf=vote(x,rand,v)
            for k in klist:
                g=who[k]
                if k[0] in 'SC':
                    ref=rf if k[1]=='R' else vote(x,g,v)
                    z=match(x,ref[:,::-1] if k[0]=='C' else ref)
                else:
                    u,vs=(ru,rv) if k[1]=='R' else grade(x,g,v)
                    z=u if k[0]=='U' else vs if k[0]=='V' else u+vs
                if k[2]=='5':agg[k]+=z;z=agg[k]
                nxt[k]=np.argsort(-(z+priority[:,j]),axis=-1)[...,:5]
            who=nxt
        f=pd.DataFrame({k:x.reshape(B,R).mean(1) for k,x in val.items()})
        for a in 'UVMSC':f[a]=(f[a+'E1']-f[a+'R1'])-(f[a+'E5']-f[a+'R5'])
        f['J']=f.U-f.V;f['block']=np.arange(B);f['assignment']=rep;f['n']=n
        result.append(f)
    pd.DataFrame(assign,columns=['variant']+[f'{a}{b}' for a in 'AB' for b in range(10)]).to_csv('assignments'+str(n)+'.csv',index=False)
    return pd.concat(result)
def analyze(df):
    rows=[];rng=np.random.default_rng(613045)
    for n,z in df.groupby('n'):
        a=z.groupby('block')[['J','U','M','V','S','C']].mean()
        print('grouped effects',n,a.round(3).to_string())
        for j in a:
            vals=a[j].to_numpy();b=len(vals)
            mu=vals.mean();low,high=np.quantile(rng.choice(vals,(20000,b)).mean(1),[.025,.975])
            h=t.ppf(.975,b-1)*vals.std(ddof=1)/np.sqrt(b)
            rows.append([n,j,mu,mu-h,mu+h,low,high,sum(vals>0),b])
    f=pd.DataFrame(rows,columns='n contrast estimate tlo thi blo bhi positive blocks'.split())
    f.to_csv('inference.csv',index=False);print(f.round(4).to_string())
if __name__=='__main__':
    test()
    if '--test' not in sys.argv:
        d=pd.read_csv(sys.argv[1] if len(sys.argv)>1 else 'data/MC1.csv')
        fields=[f'M{j:02d}' for j in range(1,21)]
        z=pd.concat([simulate(d,n,64,fields) for n in [10,20]])
        z.to_csv('scores.csv',index=False);analyze(z)
