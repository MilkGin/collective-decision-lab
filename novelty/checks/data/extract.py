"""Reduce MMLU-Pro eval 5-shot logs to a common table of option letters.
Usage python extract.py DIR. Fetch missing zip files by exact revision. No question text retained in results.
"""
import hashlib,csv,sys,json,subprocess,zipfile,collections,pathlib
cache=pathlib.Path(sys.argv[1]);cache.mkdir(parents=True,exist_ok=True)
src=list(csv.reader(open('sources.csv')))[1:]
answers={};common=None; log=[]
for code,url,expected in src:
 f=cache/(code+'.zip')
 if not f.exists(): subprocess.run(['curl','-fLsS','--max-time','90',url,'-o',str(f)],check=True)
 assert hashlib.sha256(f.read_bytes()).hexdigest()==expected
 z=zipfile.ZipFile(f)
 raw=json.loads(z.read(next(k for k in z.namelist() if k.endswith('.json') and not k.startswith('__'))))
 vals=collections.defaultdict(list)
 for r in raw:
  key=(r['question'].strip(),tuple(r['options']),r['answer'],r['category'],r['src'])
  p=r['pred']
  vals[key].append(p if type(p)==str and len(p)==1 and p in 'ABCDEFGHIJ'[:len(r['options'])] else '?')
 d=answers[code]={k:v[0] for k,v in vals.items() if len(v)==1}
 common=set(d) if common is None else common & set(d)
 print(code,len(raw),len(d),len(common),sum(v=='?' for v in d.values()))
 log.append([code,len(raw),len(d),sum(v=='?' for v in d.values())])
def digest(k):return hashlib.sha256(json.dumps(k,ensure_ascii=False).encode()).hexdigest()
with open('letters.csv','w') as f:
 w=csv.writer(f);w.writerow(['sha256','category','src','gold',*answers])
 for k in sorted(common,key=digest):
  w.writerow([digest(k),k[3],k[4],k[2]]+[d[k] for d in answers.values()])
with open('extraction.csv','w') as f:
 w=csv.writer(f);w.writerow(['model','raw','unique_only','invalid_unique']);w.writerows(log)
