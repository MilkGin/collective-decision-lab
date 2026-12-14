"""Derive paired option-level predictions from Open LLM Leaderboard v1 details.
Python >=3.10 and DuckDB. Do not run any dataset-supplied code.
"""
from pathlib import Path
import argparse, csv, hashlib, json, math, re, subprocess, sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import duckdb

def flag(v):
    if isinstance(v,str):v={'False':False,'True':True,'0':False,'1':True,'0.0':False,'1.0':True}[v]
    assert v in (0,1)
    return bool(v)
def digest(t):return hashlib.sha256(t.encode('utf8')).hexdigest()
def key(s):return digest(' '.join(s.strip().casefold().split()))
def prep(text):
    t=text.strip().replace(' [title]', '. ')
    return re.sub(r'\[.*?\]','',t).replace('  ',' ')
def file_hash(f):
    h=hashlib.sha256()
    with f.open('rb') as s:
        for b in iter(lambda:s.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def load(f):
    return duckdb.sql("SELECT * FROM read_parquet(?)",params=[str(f)])
def source(task,raw):
    relation=load(raw/(task+'src.parquet'))
    counts=Counter();rows={};n=0
    for x in relation.fetchall():
        d=dict(zip(relation.columns,x));n+=1
        if task=='ARC':
            txt='Question: '+d['question']+'\nAnswer:'
            gold='ABCDE'.index(d['answerKey']) if d['answerKey'] in 'ABCDE' else int(d['answerKey'])-1
            choices=d['choices']['text'];src=d['id']
            group=src.split('_')[0];category='ARC-Challenge';cluster=src
        if task=='HS':
            txt=prep(d['activity_label']+': '+d['ctx_a']+' '+d['ctx_b'].capitalize())
            gold=int(d['label']);choices=[prep(e) for e in d['endings']]
            src=d['ind'];group=d['activity_label'];category=d['source_id'].partition('~')[0];cluster=d['source_id']
        if task=='WG':
            txt=d['sentence'];gold=int(d['answer'])-1;choices=[d['option1'],d['option2']]
            src=key(txt);group='WinoGrande';category='WinoGrande'
            cluster=key(' '.join(sorted(a.casefold() for a in choices)))
        assert 0<=gold<len(choices)
        h=key(txt);counts[h]+=1
        rows[h]=dict(src=src,category=category,group=group,cluster=cluster,choices=choices,gold=gold,txt=txt)
    return n,{h:s for h,s in rows.items() if counts[h]==1},counts
def model(task,i,raw,refs,counts):
    meta=Counter();rows={}
    view=load(raw/(task+str(i)+'.parquet'))
    use=[c for c in ('example','sentence','query','choices','gold','option1','option2','answer','num_asked_few_shots','predictions','metrics','acc','acc_norm') if c in view.columns]
    for x in view.project(','.join('"'+z+'"' for z in use)).fetchall():
        d=dict(zip(use,x));m=d.get('metrics',d)
        meta['N']+=1
        h=key(d.get('query',d.get('sentence',d['example'])))
        if h not in counts:
            meta['unknown']+=1; continue
        if h not in refs:
            meta['duplicate_source']+=1;continue
        r=refs[h];gold=r['gold'];choices=r['choices']
        if h in rows:meta['duplicate_model']+=1;continue
        if d.get('choices') and (d['choices']!=choices or int(d['gold'])!=gold):meta['order']+=1
        if 'option1' in d and (choices!=[d['option1'],d['option2']] or int(d['answer'])-1!=gold):meta['order']+=1
        scores=d["predictions"];scores=json.loads(scores) if isinstance(scores,str) else scores;k=len(scores)
        if len(choices)!=k or not all(math.isfinite(x) for x in scores):
            meta['invalid']+=1;continue
        if int(d['num_asked_few_shots'])!={'ARC':25,'HS':10,'WG':5}[task]:meta['shots']+=1
        raw_idx=max(range(k),key=scores.__getitem__)
        meta['raw_tie']+=int(scores.count(max(scores))>1)
        if flag(m['acc'])!=(gold==raw_idx):meta['error_raw']+=1
        if task!='WG':
            norm=[v/len(c) for v,c in zip(scores,choices)]
            norm_idx=max(range(k),key=norm.__getitem__)
            meta['norm_tie']+=int(norm.count(max(norm))>1)
            if flag(m['acc_norm'])!=(gold==norm_idx):meta['error_norm']+=1
        else:norm_idx=raw_idx
        rows[h]=(raw_idx,norm_idx)
    meta['missing']=len(set(refs)-rows.keys())
    return rows,meta
def materialize(raw,manifest,fetch):
    def get(row):
        target=raw/row['file']
        if not target.is_file() and fetch:
            temp=raw/(row['file']+'.part')
            subprocess.run(['curl','--fail','--silent','--show-error','--location','--max-time','180','--retry','2',row['url'],'-o',str(temp)],check=True)
            assert file_hash(temp)==row['sha256'],target
            temp.replace(target)
        if not target.is_file():raise FileNotFoundError(f'{target} missing. Use --fetch to retrieve it.')
        assert file_hash(target)==row['sha256'],target
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(get,manifest))
def write(path,header,rows):
    with path.open('w',encoding='utf8',newline='') as s:
        w=csv.writer(s);w.writerow(header);w.writerows(rows)
def main(args):
    raw=Path(args.cache);out=Path(args.out);raw.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
    manifest=list(csv.DictReader((Path(__file__).with_name('sources.csv')).open()))
    materialize(raw,manifest,args.fetch)
    groups={r['column']:r['candidate_id'] for r in manifest if r['column']!='gold'}
    assert list(groups)==['M%02d'%i for i in range(1,21)]
    items=[];quality=[];summary=[]
    checks='N duplicate_source missing unknown duplicate_model invalid order shots raw_tie norm_tie error_raw error_norm'.split()
    ids=set();alphabet='ABCDE'
    for task in ('ARC','WG','HS'):
        n,refs,counts=source(task,raw);answers=[]
        for col,i in groups.items():
            a,m=model(task,i,raw,refs,counts)
            assert (m['N']==n and m['duplicate_source']==n-len(refs) and set(a)==set(refs)),(task,i,m)
            assert not (set(m)-{'N','duplicate_source','raw_tie','norm_tie','missing'}),(task,i,m)
            quality.append([task,col,*[m[z] for z in checks]])
            answers.append(a)
        keys=sorted(refs)
        for h in keys:
            r=refs[h];assert h not in ids;ids.add(h)
            items.append([task,h,r['src'],r['category'],r['group'],digest(r['cluster']),len(r['choices']),digest(json.dumps(r['choices'],ensure_ascii=False))])
        for idx,suffix in ([(0,'')] if task=='WG' else [(0,''),(1,'_norm')]):
            rows=[[h,refs[h]['category'],alphabet[refs[h]['gold']],*[alphabet[a[h][idx]] for a in answers]] for h in keys]
            name=task+suffix+'.csv'
            write(out/name,['id','category','gold',*groups],rows)
            summary.append([name,n,n-len(keys),len(keys),len(rows)*len(groups),file_hash(out/name)])
            print(name,len(rows),len(groups))
    write(out/'items.csv',['task','id','upstream_id','category','subgroup','cluster_hash','n_choices','choice_order_hash'],items)
    write(out/'checks.csv',['task','column',*checks],quality)
    write(out/'summary.csv',['file','initial_items','removed_nonunique','final_items','checked_predictions','sha256'],summary)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--cache',default='raw')
    p.add_argument('--out',default='.')
    p.add_argument('--fetch',action='store_true')
    main(p.parse_args())
