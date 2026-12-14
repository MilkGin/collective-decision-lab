"""Exact finite T=2 census, followed by fresh T=4 holdout simulations."""
import csv,json,math,collections,itertools as it,functools,gzip,sys,os
from pathlib import Path
import igraph as ig
import numpy as np
import networkx as nx
from prep import topology,graphs,cpp
levels=['S0','S1','S2','S3','D','S2D']
def bits(n):return (int(n)-1).bit_length()
def canonical(d,edges,colors):
    g=ig.Graph(n=d,edges=edges,directed=False)
    perm=g.canonical_permutation(color=colors)
    return (d,tuple(sorted(perm[i] for i,c in enumerate(colors) if c)),
            tuple(sorted((min(perm[i],perm[j]),max(perm[i],perm[j])) for i,j in edges)))
def egos(G):
    # The root is fixed. It connects to all other vertices, so canonicalize
    # only the colored graph on its neighbors. Root status is added separately.
    cache={};look=[]
    for v in G:
        ns=sorted(G[v]);d=len(ns)
        edges=[(i,j) for i,j in it.combinations(range(d),2) if G.has_edge(ns[i],ns[j])]
        ls={}
        for n in range(min(3,d)+1):
            for selected in it.combinations(range(d),n):
                q=sum(1<<ns[i] for i in selected)
                colors=[int(i in selected) for i in range(d)]
                key=canonical(d,edges,colors)
                ls[q]=cache.setdefault(key,len(cache))
        look.append(ls)
    return look
def unpack(name):
    a=topology(name);n=a['n']
    G=nx.Graph();G.add_nodes_from(range(n));G.add_edges_from(a['edges'])
    return G,list(it.combinations(range(n),3))
def calc(G,ts):
    n=len(G);nbr=[sum(1<<i for i in G[v]) for v in G]
    deg=[m.bit_count() for m in nbr];dmax=max(deg)
    look=egos(G)
    dist=np.array([[row[j] for j in G] for _,row in nx.all_pairs_shortest_path_length(G)],dtype=np.uint8)
    ds=np.min(dist[np.array(ts)],axis=1)
    full=1<<(8*dmax);den=full*n
    @functools.lru_cache(None)
    def fail(a,b,c,d):
        exp=a+2*b+3*c+4*d
        assert exp<=4*dmax
        out=[]
        for w in (1,2,3):
            q=4-w
            numerator=q**a * (q*4+w*q)**b*(q*16+w*q**2)**c*(q*64+w*q**3)**d
            out.append(numerator<<(2*(4*dmax-exp)))
        return out
    grp={s:[] for s in levels};dd={s:{} for s in levels};F=[[],[],[]]
    for z,tri in enumerate(ts):
        mask=sum(1<<s for s in tri)
        seeddeg=tuple(sorted(deg[i] for i in tri))
        exp=[(k&mask).bit_count() for k in nbr]
        h=[0,0,0,0]
        s1=[0]*8;s2=[];s3=[]
        for v in G:
            selected=(mask>>v)&1
            a=exp[v]
            if not selected and a:h[a]|=1<<v
            s1[a+4*selected]+=1
            s2.append(deg[v]*8+a+4*selected)
            s3.append(2*look[v][mask&nbr[v]]+selected)
        # Full tuple keys, hash collisions cannot merge unequal tuples.
        s1=(seeddeg,*s1)
        s2=tuple(sorted(s2));s3=tuple(sorted(s3))
        dh=tuple(int(x) for x in np.bincount(ds[z]))
        for s,key in zip(levels,[seeddeg,s1,s2,s3,dh,(s2,dh)]):
            grp[s].append(dd[s].setdefault(key,len(dd[s])))
        tot0=tot1=tot2=den
        for v,bits in enumerate(nbr):
            if (mask>>v)&1:continue
            x,y,k=fail(exp[v],(bits&h[1]).bit_count(),(bits&h[2]).bit_count(),(bits&h[3]).bit_count())
            tot0-=x;tot1-=y;tot2-=k
        for j,total in enumerate([tot0,tot1,tot2]):
            assert 3*full<=total<=den
            F[j].append(total)
    for child,parent in [('S1','S0'),('S2','S1'),('S3','S2'),('S2D','S2'),('S2D','D')]:
        assert len(set(zip(grp[child],grp[parent])))==len(dd[child])
    return F,den,grp
def summarize(name,G,ts,F,den,grp,wout,cout,aout):
    N=len(ts);n=len(G)
    fd=[np.loadtxt('runs/'+name+str(p)+'.txt',dtype=int).tolist() for p in (1,2)]
    pairs=[[],[]]
    for s in levels:
        classes=collections.defaultdict(list)
        for j,key in enumerate(grp[s]):classes[key].append(j)
        for j,V in enumerate(F):
            p=(j+1)/4
            cells=list(classes.values())
            counts=[len(c) for c in cells]
            sortedv=[sorted(V[i] for i in c) for c in cells]
            span=[v[-1]-v[0] for v in sortedv]
            biggest=max(range(len(span)),key=span.__getitem__)
            maj=cells[biggest];lo=min(maj,key=V.__getitem__);hi=max(maj,key=V.__getitem__)
            maxmsg=max0=1
            for v in sortedv:
                right=None;ct=0
                for val in v:
                    if right is None or 50*val>right:
                        ct+=1;right=50*val+den
                maxmsg=max(maxmsg,ct);max0=max(max0,len(set(v)))
            wit=(sum(c for c,r in zip(counts,span) if 50*r>den))
            wout.writerow([name,n,G.size(),N,p,s,len(cells),bits(len(cells)),sum(c==1 for c in counts)/N,
                            max(span)/(2*den),sum(c*r for c,r in zip(counts,span))/(2*den*N),wit,wit/N,
                            maxmsg,bits(maxmsg),max0,bits(max0),hi,lo,V[hi]/den,V[lo]/den])
            for a in range(2,19):
                crossed=regret=0
                for v in sortedv:
                    if 20*v[0]<a*den<20*v[-1]:
                        crossed+=len(v)
                        excess=[20*x-a*den for x in v]
                        regret+=sum(max(x,0) for x in excess)-max(sum(excess),0)
                cout.writerow([name,p,s,a/20,crossed/N,regret/(20*den*N)])
        for j in (0,1):
            chosen=None;bestgap=-1;u=fd[j]
            for c in classes.values():
                high=max(c,key=u.__getitem__);low=min(c,key=u.__getitem__)
                diff=u[high]-u[low]
                if diff>bestgap:chosen=high,low;bestgap=diff
            pairs[j].append(chosen)
    for j in (0,1):
        v=fd[j];Nmc=131072
        hold=cpp(name,[ts[i] for pair in pairs[j] for i in pair],1,j+1)
        for s,(hi,lo),(sh,sl,s2,sh2,sl2) in zip(levels,pairs[j],hold):
            assert grp[s][hi]==grp[s][lo]
            D=(sh-sl)/(Nmc*n)
            var=(s2-((sh-sl)**2)/Nmc)/(n*n*(Nmc-1))
            t=math.log(2*48/.05)
            radius=math.sqrt(2*var*t/Nmc)+14*t/(3*(Nmc-1))
            L=D-radius
            aout.writerow([name,(j+1)/4,s,hi,lo,(v[hi]-v[lo])/(8192*n),sh/(Nmc*n),sl/(Nmc*n),D,var,L,max(0,L)/2,
                            sh2/(Nmc*n)-F[j][hi]/den,sl2/(Nmc*n)-F[j][lo]/den,sh,sl,s2])
def main():
    with open('exact.csv','w') as w,open('costs.csv','w') as c,open('holdout.csv','w') as a:
        wout=csv.writer(w);cout=csv.writer(c);aout=csv.writer(a)
        wout.writerow('graph nodes edges layouts p summary classes bits_summary singleton_share max_half_range mean_half_range layouts_above_1pt share_above_1pt messages_1pt bits_1pt messages_exact bits_exact high_id low_id high_F low_F'.split())
        cout.writerow('graph p summary cost cross_share mean_regret'.split())
        aout.writerow('graph p summary high_id low_id discovery_diff held_high held_low diff sample_var lower_diff lower_half_range test_T2_high_bias test_T2_low_bias total_high total_low sumsq_diff'.split())
        for name in graphs:
            G,ts=unpack(name);F,den,grp=calc(G,ts)
            print(name,'T=2 done',len(ts),flush=True)
            with gzip.open('graphs/'+name+'.csv.gz','wt') as f:
                z=csv.writer(f);z.writerow(['id','i','j','k',*levels,'F25','F50','F75','num25','num50','num75','den'])
                for i,t in enumerate(ts):
                    z.writerow([i,*t,*[grp[s][i] for s in levels],*[v[i]/den for v in F],*[v[i] for v in F],den])
            summarize(name,G,ts,F,den,grp,wout,cout,aout)
            for out in [w,c,a]:out.flush()
            print(name,'T=4 done',flush=True)
if __name__=='__main__':main()
