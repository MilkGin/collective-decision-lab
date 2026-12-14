"""Post-hoc common p and T diagnostic. Same 60 graphs, no new draws."""
from exact import *
def test():
    s,comb=make(30,3)
    rows=[]
    with open('trees.csv') as f:
        for g in csv.DictReader(f):
            edges=[tuple(map(int,t.split('-'))) for t in g['edges'].split()]
            a=adjlist(30,edges)
            types={depth:local(a,s,depth) for depth in [1,2,3]}
            for p in [1,2,3]:
                c,den,_=cover(a,s,p)
                for rad,ids in types.items():
                    hi=np.zeros((ids.max()+1,c.shape[1]),dtype=np.int64)
                    lo=np.full_like(hi,den)
                    np.minimum.at(lo,ids,c);np.maximum.at(hi,ids,c)
                    assert not np.any(hi[:,:rad]-lo[:,:rad])
                    for horizon in [2,4,29,'all']:
                        widths=hi-lo
                        w=widths.max(1) if horizon=='all' else widths[:,horizon-1]
                        rows.append([int(g['graph']),g['family'],rad,p/4,str(horizon),max(w)/den/2,np.mean(w[ids]/den)/2,np.mean(w[ids]>den//50)])
    with open('common.csv','w') as f:
        w=csv.writer(f);w.writerow('graph family radius p T max_R mean_R over_share'.split());w.writerows(rows)
if __name__=='__main__':test()
