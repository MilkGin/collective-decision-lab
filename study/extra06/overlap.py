"""Check literal / near-duplicate stems against an unfiltered MMLU-Pro answer archive.
Source file contains more items than the previous complete-case replay.
"""
from derive import *
from collections import defaultdict
from zipfile import ZipFile
URL='https://raw.githubusercontent.com/TIGER-AI-Lab/MMLU-Pro/f418b116db00b065c2aea046518d8fcf74d39872/eval_results/model_outputs_Meta-Llama-3_1-70B-Instruct_5shots.zip'
SHA='26573565138fcd27358a0945c9f525a7d9a75a756689058a0d5bfcbc64fa55cb'
def tokens(t):return tuple(re.findall(r'\w+',t.casefold()))
def shingles(x):
    if len(x)<5:return {x}
    return {x[i:i+5] for i in range(len(x)-4)}
def main(args):
    raw=Path(args.cache);out=Path(args.out)
    materialize(raw,[dict(url=URL,file='overlap.zip',sha256=SHA)],args.fetch)
    z=ZipFile(raw/'overlap.zip')
    old=json.loads(z.read(next(n for n in z.namelist() if n.endswith('.json') and not n.startswith('__'))))
    known={tokens(d['question']) for d in old}
    sg=[shingles(t) for t in sorted(known)]
    inv=defaultdict(set)
    for j,S in enumerate(sg):
        for x in S:inv[x].add(j)
    tab=[]
    for task in ('ARC','WG','HS'):
        _,refs,_=source(task,raw);hits=set();same=set()
        for h,item in refs.items():
            txt=item['txt']
            if task=='ARC':txt=txt.removeprefix('Question: ').removesuffix('\nAnswer:')
            if task=='HS':txt=txt.partition(': ')[2] or txt
            t=tokens(txt);T=shingles(t)
            if t in known:same.add(h)
            counts=Counter(j for x in T for j in inv.get(x,()))
            if any(5*v>=4*(len(T)+len(sg[j])-v) for j,v in counts.items()):hits.add(h)
        tab.append([task,len(old),len(known),len(refs),len(same),len(hits)])
    write(out/'overlap.csv',['task','mmlu_pro_all','mmlu_pro_distinct_stems','external_distinct','exact_match','shingle_jaccard_ge_0.8'],tab)
    print(tab)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cache',default='raw');p.add_argument('--out',default='.')
    p.add_argument('--fetch',action='store_true')
    main(p.parse_args())
