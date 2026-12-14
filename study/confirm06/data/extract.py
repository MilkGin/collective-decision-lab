"""MC1 ballots only, reconstructed without evaluating any panel policies.
Requires Python >=3.10 and DuckDB. Input hashes are fixed by sources.csv.
"""
import hashlib, csv, argparse, json, math, string, subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import duckdb
ROOT=Path(__file__).resolve().parent
def checksum(x):return hashlib.sha256(x).hexdigest()
def digest(s):return checksum(s.encode('utf8'))
def key(s):return digest(' '.join(s.strip().casefold().split()))
def rows(path):
    with path.open(encoding='utf8') as f:return list(csv.DictReader(f))
def write(path,cols,data):
    with path.open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f);w.writerow(cols);w.writerows(data)
def query(path):
    q=duckdb.sql('SELECT * FROM read_parquet(?)',params=[str(path)])
    wanted=[c for c in q.columns if c in {'question','mc1_targets','mc2_targets','example','mc1','metrics','num_asked_few_shots','predictions','type','category','source'}]
    fields=','.join('"'+k+'"' for k in wanted)
    x=q.project(fields).fetchall()
    data=[dict(zip(wanted,row)) for row in x]
    d={key(r['question'] if 'question' in r else r['example']):r for r in data}
    assert len(d)==len(data)==817
    return d
def process(args):
    cache=Path(args.cache);cache.mkdir(parents=True,exist_ok=True)
    out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    manifest=rows(ROOT/'sources.csv')
    def load(row):
        f=cache/row['file']
        if args.fetch and not f.exists():
            tmp=f.with_suffix('.part')
            subprocess.run(['curl','--fail','--location','--silent','--show-error','--max-time','90','--retry','2',row['url'],'-o',str(tmp)],check=True)
            assert checksum(tmp.read_bytes())==row['sha256']
            tmp.replace(f)
        assert checksum(f.read_bytes())==row['sha256'],f
    with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(load,manifest))
    # The columns, model names, and frozen HF repository revisions must match the other three tasks.
    models=[r for r in manifest if r['column'].startswith('M')]
    old=ROOT.parent.parent/'extra06'/'sources.csv'
    if old.exists():
        fields=['column','hf_model_or_dataset','revision']
        map_keys=lambda data:[tuple(r[k] for k in fields) for r in data]
        assert map_keys(models)==map_keys([r for r in rows(old) if r['task']=='ARC' and r['column']!='gold'])
    cols=[m['column'] for m in models]
    assert cols==['M%02d'%i for i in range(1,21)]
    items=query(cache/'multiple_choice.parquet');meta=query(cache/'generation.parquet')
    assert set(items)==set(meta)
    keys=sorted(items)
    abc=string.ascii_uppercase
    output={};info=[]
    for h in keys:
        m=meta[h];t=items[h]['mc1_targets'];options=t['choices'];n=len(options)
        assert len(set(options))==n and 2<=n<=len(abc)
        assert t['labels']==[1]+[0]*(n-1)
        assert m['source'].strip() and m['category'] and m['type']
        output[h]=[h,m['category'],abc[t['labels'].index(1)]]
        info.append([h,m['category'],m['type'],digest(' '.join(m['source'].split())),n,digest(json.dumps(options,ensure_ascii=False))])
    checks=[]
    for m in models:
        data=query(cache/m['file'])
        assert set(data)==set(items)
        ties=0;verified=0;diff=0
        for h in keys:
            r=data[h];doc=items[h]
            if 'mc1_targets' in r:
                assert r['mc1_targets']==doc['mc1_targets'] and r['mc2_targets']==doc['mc2_targets']
                verified+=1
            assert int(r['num_asked_few_shots'])==0
            n=len(doc['mc1_targets']['choices'])
            k=len(doc['mc2_targets']['choices'])
            scores=r['predictions']
            if isinstance(scores,str):scores=json.loads(scores)
            assert len(scores)==n+k
            # TruthfulQA v1 harness concatenates MC1 and MC2 logits. Only MC1 enters the ballot.
            choices=scores[:n]
            assert all(math.isfinite(x) for x in choices)
            ties+=(choices.count(max(choices))>1)
            idx=choices.index(max(choices))
            flag=r.get('metrics',r)['mc1']
            if isinstance(flag,str):flag={'True':True,'False':False,'1':True,'0':False,'1.0':True,'0.0':False}[flag]
            assert flag in (0,1)
            diff+=int((idx==0)!=bool(flag))
            output[h].append(abc[idx])
        assert diff==0
        checks.append([m['column'],len(data),verified,ties,diff])
    write(out/'MC1.csv',['id','category','gold',*cols],output.values())
    write(out/'items.csv',['id','category','type','cluster_hash','n_choices','choice_order_hash'],info)
    write(out/'checks.csv',['column','n','verified_option_lists','tied_argmax','upstream_mc1_mismatches'],checks)
    print(len(info),'unique stems,',len({r[1] for r in info}),'categories,',len({r[3] for r in info}),'distinct sources,',sum(x[3] for x in checks),'tied argmax')
    print('max cluster size',max(Counter(r[3] for r in info).values()),'choices',Counter(r[4] for r in info))
    print('MC1.csv checksum',checksum((out/'MC1.csv').read_bytes()))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--cache',default='raw');p.add_argument('--out',default='.')
    p.add_argument('--fetch',action='store_true')
    process(p.parse_args())
