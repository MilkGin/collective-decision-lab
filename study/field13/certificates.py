"""Post hoc finite certificates. Quantifiers are every p, T and cost, on each fixed graph."""
import gzip,csv,json
from collections import defaultdict
from prep import graphs
from census import bits,levels
with open('certificates.csv','w') as f:
    out=csv.writer(f)
    out.writerow('graph summary classes bits_summary low_max_messages high_max_messages low_bits high_bits classes_match_bits layouts_match_bits total_two_stage_bits_if_exact side_free_optimal_bits oracle_F50_T2_1pt_bits'.split())
    for name in graphs:
        with gzip.open('graphs/'+name+'-orbits.txt.gz','rt') as fp:oids=list(map(int,fp))
        with gzip.open('graphs/'+name+'.csv.gz','rt') as fp:raw=list(csv.DictReader(fp))
        assert len(raw)==len(oids)
        values=[tuple(int(r[k]) for k in ('num25','num50','num75')) for r in raw]
        denominator=int(raw[0]['den'])
        assert all(int(row['den'])==denominator for row in raw)
        count=0;r=None
        for x in sorted(v[1] for v in values):
            if r is None or 50*x>r:
                count+=1;r=50*x+denominator
        no_side=bits(len(set(oids)))
        for s in ['none']+levels:
            part=defaultdict(lambda:[set(),set(),0])
            for row,v,oid in zip(raw,values,oids):
                st=part[row.get(s,'all')]
                st[0].add(v);st[1].add(oid);st[2]+=1
            low=max(len(x) for x,y,j in part.values())
            high=max(len(y) for x,y,j in part.values())
            assert all(len(x)<=len(y) for x,y,j in part.values())
            assert bits(low)==bits(high)
            same=[n for x,y,n in part.values() if bits(len(x))==bits(len(y))]
            out.writerow([name,s,len(part),bits(len(part)),low,high,bits(low),bits(high),len(same),sum(same),bits(len(part))+bits(high),no_side,bits(count)])
        if name=='davis':
            info=json.load(open('graphs/davis.json'))
            women={x for x,n in enumerate(info['names']) if not (n.startswith('E') and n[1:].isdigit())}
            assert len(women)==18
            with open('davis_restricted.csv','w') as d:
                z=csv.writer(d);z.writerow('seed_pool layouts summary classes max_half_range share_above_1pt'.split())
                for subset,cond in [('women_only',lambda ids:ids<=women),('events_only',lambda ids:not ids&women),('two_women_one_event',lambda ids:len(ids&women)==2)]:
                    rr=[r for r in raw if cond({int(r[x]) for x in 'ijk'})]
                    for s in levels:
                        a=defaultdict(list)
                        for row in rr:a[row[s]].append(int(row['num50']))
                        z.writerow([subset,len(rr),s,len(a),max(max(t)-min(t) for t in a.values())/(2*denominator),sum(len(t) for t in a.values() if 50*(max(t)-min(t))>denominator)/len(rr)])
