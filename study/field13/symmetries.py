"""Exploratory follow-up, decided AFTER the T=2 results were known."""
import gzip,csv,collections,math,hashlib
from census import unpack,levels,bits,graphs,ig
def run():
    with open('symmetries.csv','w') as f:
        out=csv.writer(f);out.writerow('graph summary layouts orbits bits_orbit bits_layout classes classes_multi_orbit layouts_multi_orbit share_multi_orbit max_orbits_in_class groups_with_unequal_F50'.split())
        for name in graphs:
            g,ts=unpack(name)
            n=len(g)
            G=ig.Graph(n=n,edges=list(g.edges()))
            d={};color=[0]*n
            # Canonicalize colored graph, keeping a full packed adjacency;
            # unique key for each isomorphism class, no hash-only comparisons.
            def code(t):
                for j in t:color[j]=1
                perm=G.canonical_permutation(color=color)
                for j in t:color[j]=0
                a=bytes(sorted(perm[j] for j in t))
                s=bytearray((n*n+7)//8)
                for i,j in ed:
                    x,y=perm[i],perm[j]
                    h=min(x,y)*n+max(x,y)
                    s[h>>3]|=1<<(h&7)
                return a+bytes(s)
            ed=list(g.edges())
            oid=[];norm={}
            mats={s:collections.defaultdict(lambda:[set(),0,set()]) for s in levels}
            with gzip.open('graphs/'+name+'.csv.gz','rt') as fp:
                z=csv.DictReader(fp)
                for t,row in zip(ts,z,strict=True):
                    assert [int(row[k]) for k in 'ijk']==list(t)
                    key=code(t);u=d.setdefault(key,len(d));oid.append(u)
                    # Every summary and three exact means must be invariant under an automorphism.
                    rep=tuple(row[s] for s in levels+['num25','num50','num75'])
                    assert norm.setdefault(u,rep)==rep
                    for s in levels:
                        r=mats[s][row[s]]
                        r[0].add(u);r[1]+=1;r[2].add(row['num50'])
            with gzip.open('graphs/'+name+'-orbits.txt.gz','wt') as fp:
                fp.write('\n'.join(map(str,oid))+'\n')
            for s in levels:
                a=list(mats[s].values())
                b=[x for x in a if len(x[0])>1]
                c=sum(x[1] for x in b)
                out.writerow([name,s,len(ts),len(d),bits(len(d)),bits(len(ts)),len(a),len(b),c,c/len(ts),max(len(x[0]) for x in a),sum(len(x[2])>1 for x in a)])
            print(name,len(d),flush=True)
if __name__=='__main__':run()
