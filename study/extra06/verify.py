"""Offline structural verification using only the Python standard library."""
import csv,hashlib
from pathlib import Path
root=Path(__file__).parent
def records(name):
    with (root/name).open(encoding='utf-8') as f:return list(csv.DictReader(f))
def sha(name):
    return hashlib.sha256((root/name).read_bytes()).hexdigest()
def main():
    summary=records('summary.csv')
    items=records('items.csv')
    refs={item['id']:item for item in items}
    assert len(items)==len(refs)==12432
    tasks={}
    names=['M%02d'%i for i in range(1,21)]
    for d in summary:
        fname=d['file'];task=fname.partition('.')[0].partition('_')[0]
        assert sha(fname)==d['sha256']
        data=records(fname)
        assert len(data)==int(d['final_items']) and len(data)*20==int(d['checked_predictions'])
        assert set(row['id'] for row in data)=={idx for idx,r in refs.items() if r['task']==task}
        assert len({row['id'] for row in data})==len(data)
        assert list(data[0])==['id','category','gold',*names]
        keys=[(d['id'],d['category'],d['gold']) for d in data]
        assert tasks.setdefault(task,keys)==keys
        for row in data:
            info=refs[row['id']]
            assert row['category']==info['category']
            assert {row[k] for k in ['gold',*names]}<=set('ABCDE'[:int(info['n_choices'])])
    checks=records('checks.csv');assert len(checks)==60
    audit=['missing','unknown','duplicate_model','invalid','order','shots','error_raw','error_norm']
    assert not any(int(r[key]) for key in audit for r in checks)
    assert {(r['task'],r['column']) for r in checks}=={(t,k) for t in tasks for k in names}
    assert len({(r['column'],r['hf_model_or_dataset']) for r in records('sources.csv') if r['column']!='gold'})==20
    for line in (root/'cohort.sha256').read_text().splitlines():
        ref,fn=line.split();assert sha(fn)==ref
    print('Unique stems',len(items),'model columns',len(names),'main ballots',len(items)*20,'including length sensitivity',sum(int(r['checked_predictions']) for r in summary))
if __name__=='__main__':main()
