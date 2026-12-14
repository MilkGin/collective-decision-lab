"""Post-hoc sharpening of the nine unresolved r1/r1D fixed-width bit counts.
Fast paths: pairwise incompatibility witness or explicit feasible grouping.
"""
from exact import *
import pandas as pd
def distinguish(curves,den,k,rng):
    if len(curves)<=k:return 'singletons'
    conflict=np.abs(curves[:,None,:]-curves[None,:,:]).max(2)>den//50
    order=np.argsort(-conflict.sum(1))
    for _ in range(100):
        can=list(order)
        clique=[]
        while len(can):
            i=can[0];clique.append(i)
            can=[j for j in can if conflict[i,j]]
        if len(clique)>k:
            assert sum(conflict[i,j] for i,j in combinations(clique,2))==len(clique)*(len(clique)-1)//2
            return 'clique'
        color=[]
        for i in order:
            for h in color:
                if not np.any(conflict[i,h]):h.append(i);break
            else:color.append([i])
        if len(color)<=k:
            for h in color:assert not any(conflict[i,j] for i,j in combinations(h,2))
            return 'coloring'
        rng.shuffle(order)
    # Complete DSATUR search at the first power-of-two cutoff, for the sole
    # unresolved graph. Disallow label permutations of unused colors.
    adj=[set(np.flatnonzero(x)) for x in conflict]
    uncolored=set(range(len(adj)));assigned={}
    def visit(used):
        if not uncolored:return True
        def forbidden(i):return {assigned[w] for w in adj[i] if w in assigned}
        i=max(uncolored,key=lambda j:(len(forbidden(j)),len(adj[j]),-j))
        uncolored.remove(i);blocked=forbidden(i)
        for x in range(min(k,used+1)):
            if x in blocked:continue
            assigned[i]=x
            if visit(max(used,x+1)):return True
            del assigned[i]
        uncolored.add(i)
        return False
    if visit(0):
        assert all(assigned[i]!=assigned[j] for i in assigned for j in adj[i])
        return 'coloring'
    return 'no_coloring'
s,comb=make(30,3);rng=np.random.default_rng(1311)
df=pd.read_csv('effects.csv');trees=pd.read_csv('trees.csv').set_index('graph')
result=[]
for row in df[(df.summary!='degree') & (df.lower_bits!=df.upper_bits)].itertuples():
    a=adjlist(30,[tuple(map(int,e.split('-'))) for e in trees.loc[row.graph,'edges'].split()])
    c,den,d=cover(a,s);vid=group(c);ids=local(a,s,1)
    if row.summary=='r1D':ids=group(np.column_stack([ids,d]))
    outcomes=Counter()
    for ix in idgroups(ids):
        v=c[ix[np.unique(vid[ix],return_index=True)[1]]]
        outcomes[distinguish(v,den,2**row.lower_bits,rng)]+=1
    proof=(row.upper_bits if (outcomes['clique'] or outcomes['no_coloring']) else row.lower_bits if not outcomes['unknown'] else -1)
    print(row.graph,row.summary,proof,outcomes,flush=True)
    result.append([row.graph,row.summary,row.lower_bits,row.upper_bits,proof,*[outcomes[k] for k in ['singletons','clique','coloring','no_coloring','unknown']]])
pd.DataFrame(result,columns='graph summary lower upper confirmed_bits automatic larger_clique feasible no_coloring unclassified_classes'.split()).to_csv('sharpen.csv',index=False)
