"""Post hoc worst fixed-cost population-average regret, without a cost grid."""
import csv,gzip
from fractions import Fraction as Q
from collections import defaultdict,Counter
from prep import graphs
from census import levels
with open('continuous.csv','w') as f:
    out=csv.writer(f)
    out.writerow('graph p summary worst_cost max_mean_regret exact_cost exact_mean_regret'.split())
    for name in graphs:
        with gzip.open('graphs/'+name+'.csv.gz','rt') as fg:rows=list(csv.DictReader(fg))
        den=int(rows[0]['den']);n=len(rows)
        for s in ['none']+levels:
            d=defaultdict(list)
            for r in rows:d[r.get(s,'all')].append(int(r['num50']))
            slopes=Counter()
            for v in d.values():
                if max(v)==min(v):continue
                slopes.update(v)
                slopes[Q(sum(v),len(v))]-=len(v)
            prev=slope=0;best=at=cur=Q(0,1)
            for x in sorted(slopes):
                cur+=slope*(x-prev)
                assert cur>=0
                if cur>best:best=cur;at=Q(x,den)
                slope+=slopes[x];prev=x
            assert slope==0 and cur==0
            val=best/(den*n)
            out.writerow([name,.5,s,float(at),float(val),str(at),str(val)])
