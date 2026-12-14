"""Tree test. Integer arithmetic for all propagation and all regret threshold checks."""
import random,csv,itertools,math
import numpy as np
from collections import Counter
from itertools import combinations,product
def tree(n,kind,rng):
    if kind=='prufer':
        code=rng.choices(range(n),k=n-2)
        d=[1+code.count(i) for i in range(n)];edges=[]
        for v in code:
            u=d.index(1);edges.append((u,v));d[u]-=1;d[v]-=1
        edges.append(tuple(i for i,x in enumerate(d) if x))
    else:
        edges=[(0,1)];ends=[0,1]
        for i in range(2,n):
            v=rng.choice(ends);edges.append((v,i));ends.extend([v,i])
    return edges
def adjlist(n,edges):
    a=[[] for _ in range(n)]
    for u,v in edges:a[u].append(v);a[v].append(u)
    assert len(edges)==n-1
    return a
def make(n,k):
    comb=np.array(list(combinations(range(n),k)))
    seeds=np.zeros((len(comb),n),dtype=np.int64)
    seeds[np.arange(len(comb))[:,None],comb]=1
    return seeds,comb
def cover(a,seeds,pnum=3):
    n=len(a);assert n<=30 and 0<pnum<=4
    scale=4**(n-1);den=n*scale
    def size(i,j):return 1+sum(size(l,i) for l in a[i] if l!=j)
    directed=[(i,j) for i in range(n) for j in a[i]]
    # state[i,j] = prob(no delivery from i across ij by t), scaled by 4^side
    multipliers={(i,j):4**(size(i,j)-1) for i,j in directed}
    state={e:np.full(len(seeds),v*4,dtype='int64') for e,v in multipliers.items()}
    non=(1-seeds).T.copy();curves=[];dist=[]
    for t in range(n):
        total=np.zeros(len(seeds),dtype=np.int64);d=np.zeros_like(total);nxt={}
        for i,nei in enumerate(a):
            # leave-one-branch-out products
            pref=[non[i]]
            for j in nei:pref.append(pref[-1]*state[j,i])
            total+=scale-pref[-1]
            d+=(pref[-1]<scale)
            tail=1
            for ix in range(len(nei)-1,-1,-1):
                j=nei[ix]
                nxt[i,j]=(4-pnum)*multipliers[i,j]+pnum*(pref[ix]*tail)
                tail=tail*state[j,i]
        if t:curves.append(total)
        dist.append(d)
        if t>0 and np.array_equal(total,prev):
            curves.pop();dist.pop();break
        prev=total;state=nxt
    c=np.array(curves).T.copy()
    c=np.pad(c,((0,0),(0,n-1-c.shape[1])),mode='edge')
    assert (c>=0).all() and (c<=den).all() and (np.diff(c)>=0).all()
    return c,den,np.array(dist).T
def group(rows):
    x=np.ascontiguousarray(rows)
    y=x.view(np.dtype((np.void,x.dtype.itemsize*x.shape[1]))).ravel()
    return np.unique(y,return_inverse=True)[1].astype('int64')
def local(a,seeds,r):
    # directed-edge rooted branch types, with parent suppressed; no hash collisions.
    n=len(a);m=len(seeds)
    direct=[(i,j) for i in range(n) for j in a[i]]
    z={(i,j):seeds[:,i] for i,j in direct}
    for h in range(1,r+1):
        keys=[(i,-1) for i in range(n)] if h==r else direct
        width=max(map(len,a))+1
        enc=np.zeros((len(keys),m,width),dtype='int32')
        for l,(i,j) in enumerate(keys):
            enc[l,:,0]=seeds[:,i]
            kids=[z[k,i] for k in a[i] if k!=j]
            if kids:enc[l,:,1:len(kids)+1]=np.sort(np.stack(kids,axis=1),axis=1)+1
        ids=group(enc.reshape(-1,width)).reshape(len(keys),m)
        z=dict(zip(keys,ids))
    return group(np.sort(ids.T,axis=1))
def idgroups(ids):
    ix=np.argsort(ids,kind='stable')
    return np.split(ix,np.flatnonzero(np.diff(ids[ix]))+1)
def approx(v,cutoff):
    # cover vectors by coordinate boxes; greedy pairwise-incompatible packing.
    boxes=[];clique=[]
    for x in v:
        if all(np.max(np.abs(x-z))>cutoff for z in clique):clique.append(x)
        for i,(lo,hi) in enumerate(boxes):
            l=np.minimum(lo,x);h=np.maximum(hi,x)
            if np.max(h-l)<=cutoff:boxes[i]=(l,h);break
        else:boxes.append((x,x))
    return len(clique),len(boxes)
def summarize(s,c,den,vid,comb,name,gid,proof):
    ids=idgroups(s)
    lo=np.full((len(ids),c.shape[1]),den,dtype='int64');hi=np.zeros_like(lo)
    np.minimum.at(lo,s,c);np.maximum.at(hi,s,c)
    width=hi-lo
    if name[0]=='r':assert not np.any(width[:,:int(name[1])])
    spans=width.max(1)
    bad=spans>(den//50)
    counts=np.bincount(s)
    worst=np.argmax(spans);T=np.argmax(width[worst])
    f=ids[worst];a=f[c[f,T].argmin()];b=f[c[f,T].argmax()]
    assert int(c[b,T])-int(c[a,T])==spans[worst]
    proof.writerow([gid,name,int(T+1),*comb[a],*comb[b],int(c[a,T]),int(c[b,T]),den])
    nvec=np.bincount(np.unique(s*(1+int(vid.max()))+vid)//(1+int(vid.max())),minlength=len(ids))
    lb=ub=1
    for u in np.flatnonzero(bad):
        if nvec[u]<=lb:continue
        ii=ids[u];x=c[ii[np.unique(vid[ii],return_index=True)[1]]]
        l,h=approx(x,den//50);lb=max(l,lb);ub=max(h,ub)
    benefit=c[:,3]/den-.4
    loss=(np.maximum(benefit,0).sum()-np.maximum(np.bincount(s,weights=benefit),0).sum())/len(s)
    return [gid,name,len(ids),(len(ids)-1).bit_length(),(counts==1).sum()/len(s),np.mean(spans[s]/den)/2,max(spans)/den/2,int(bad[s].sum()),bad[s].mean(),int(nvec.max()),(int(nvec.max())-1).bit_length(),lb,ub,(lb-1).bit_length(),(ub-1).bit_length(),max(0,loss)]
def validate():
    r=random.Random(4986);total=0
    for kind in ['prufer','pa']:
        for n in range(5,10):
            edges=tree(n,kind,r);a=adjlist(n,edges);s,comb=make(n,3)
            c,den,d=cover(a,s)
            truth=np.zeros_like(c)
            for bits in product(range(2),repeat=len(edges)):
                live=[e for e,b in zip(edges,bits) if b]
                st=s.copy().astype(bool)
                for t in range(n-1):
                    prev=st.copy()
                    for i,j in live:st[:,i]|=prev[:,j];st[:,j]|=prev[:,i]
                    truth[:,t]+=st.sum(1)*3**sum(bits)
            assert np.array_equal(truth,c)
            total+=truth.size
            # Independent recursive canonical form for each seed layout
            for depth in [1,2,3]:
                ids=local(a,s,depth);tags={}
                for k,seed in enumerate(s):
                    def code(v,parent,h):
                        return (int(seed[v]),tuple(sorted(code(w,v,h-1) for w in a[v] if w!=parent)) if h else ())
                    sig=tuple(sorted(code(v,-1,depth) for v in range(n)))
                    tags.setdefault(sig,ids[k]);assert tags[sig]==ids[k]
                assert len(set(ids))==len(tags)
    print('small-graph coverage checks',total)
def run():
    validate()
    rng=random.Random(190631);n=30
    s,comb=make(n,3)
    with open('trees.csv','w') as fk,open('effects.csv','w') as fe,open('certificates.csv','w') as fx:
        wk=csv.writer(fk);we=csv.writer(fe);wx=csv.writer(fx)
        wk.writerow(['graph','family','edges']);wx.writerow('graph summary T lo1 lo2 lo3 hi1 hi2 hi3 lo_num hi_num denominator'.split())
        we.writerow('graph summary classes basebits singleton mean_R max_R over_n over_share exact_messages exact_bits lower_messages upper_messages lower_bits upper_bits avg_loss_c4t4'.split())
        for g in range(60):
            fam='prufer' if g<30 else 'pa'
            ed=tree(n,fam,rng);wk.writerow([g,fam,' '.join(f'{i}-{j}' for i,j in ed)])
            adj=adjlist(n,ed);c,den,d=cover(adj,s);vid=group(c)
            baseline=group(np.sort(np.array(list(map(len,adj)))[comb],1))
            r1,r2,r3=[local(adj,s,r) for r in [1,2,3]]
            for a,b in [(baseline,r1),(r1,r2),(r2,r3)]:assert len(set(zip(a,b)))==len(set(b))
            for name,q in [('degree',baseline),('r1',r1),('r2',r2),('r3',r3),('r1D',group(np.column_stack([r1,d])))]:
                we.writerow(summarize(q,c,den,vid,comb,name,g,wx))
            fe.flush()
            if g%5==0:print('done',g,flush=True)
if __name__=='__main__':run()
