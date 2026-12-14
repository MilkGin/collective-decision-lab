"""Generate and archive the four fixed, unweighted topologies before assigning labels."""
import networkx as nx,itertools as it,json,pathlib,subprocess,os,sys
from pathlib import Path
graphs=['karate','florentine','davis','lesmis']
def topology(name):
    return json.loads(Path('graphs/'+name+'.json').read_text())
def cpp(name,triples,mode,p4,saved=None):
    a=topology(name);n=a['n'];edges=a['edges']
    raw='\n'.join(['%d %d'%(n,len(edges))]+[f'{i} {j}' for i,j in edges]+[str(len(triples))]+[f'{i} {j} {k}' for i,j,k in triples])
    seed=13062026+1000*graphs.index(name)+100*p4+mode
    res=subprocess.run(['./check4',str(mode),'131072' if mode else '8192',str(p4),str(seed)],input=raw,text=True,capture_output=True,check=True)
    if saved:Path(saved).write_text(res.stdout)
    else:return [[int(x) for x in row.split()] for row in res.stdout.splitlines()]
def prepare():
    assert nx.__version__=='3.5'
    Path('graphs').mkdir(exist_ok=True);Path('runs').mkdir(exist_ok=True)
    for name,fun in zip(graphs,[nx.karate_club_graph,nx.florentine_families_graph,nx.davis_southern_women_graph,nx.les_miserables_graph]):
        G=fun()
        assert nx.is_connected(G) and not G.is_directed() and not G.is_multigraph() and nx.number_of_selfloops(G)==0
        names=list(G); n=len(names)
        edges=sorted([sorted([names.index(u),names.index(v)]) for u,v in G.edges()])
        info=dict(n=n,func=fun.__name__,nx=nx.__version__,names=names,edges=edges)
        Path('graphs/'+name+'.json').write_text(json.dumps(info,ensure_ascii=False)+'\n')
        triples=list(it.combinations(range(n),3))
        for p4 in (1,2):
            cpp(name,triples,0,p4,'runs/'+name+str(p4)+'.txt')
            print(name,len(triples),p4,'done',flush=True)
if __name__=='__main__':prepare()
