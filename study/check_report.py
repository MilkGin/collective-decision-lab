"""Cross-check the reported headline results from the included tables, offline."""
from pathlib import Path
from math import isclose
from statistics import mean
from csv import DictReader

root=Path(__file__).resolve().parent

def rows(path, **match):
    with (root/path).open(encoding='utf-8-sig',newline='') as f:
        return [r for r in DictReader(f) if all(r[k]==str(v) for k,v in match.items())]

def single(path, **match):
    out, = rows(path, **match)
    return out

def rounded(x,target):
    assert isclose(float(x),target,rel_tol=0,abs_tol=0.0005), (x,target)

def interval(r,points):
    for k,v in zip(('estimate','tlo','thi','blo','bhi'),points):
        rounded(r[k],v)

assert len(rows('theory13/small.csv'))==936
assert sum(int(r['layout_edge_state_pairs']) for r in rows('theory13/direct.csv'))==3945360
s=single('theory13/small.csv',family='path',backbone_n=14,r=1,p='4/5',eps='3/100')
assert [s[k] for k in ('worst_bits','lower_bits','upper_bits')]==['2','0','24']
print('13 | 936 configurations, 3,945,360 state checks, path example verified')
for fam,count,share in [('prufer',30,62.23),('pa',27,20.89)]:
    s=single('decision13/summary.csv',family=fam,summary='r1')
    assert int(s['graphs'])==30 and int(s['graphs_above_5pct'])==int(s['graphs_at_risk'])==count
    for t,target in [(2,0),(4,share)]:
        vals=rows('decision13/common.csv',family=fam,p='0.5',radius=1,T=t)
        assert len(vals)==30 and round(100*mean(float(r['over_share']) for r in vals),2)==target
assert len(rows('decision13/exact_bits.csv'))==240
print('13 | 60 trees, matched horizons and 240 bit counts verified')
s=rows('field13/exact.csv',p='0.5',summary='S2')
assert sum(int(r['layouts']) for r in s)==84549
assert {r['graph']:int(r['layouts_above_1pt']) for r in s}==dict(karate=0,florentine=12,davis=5,lesmis=3)
assert all(float(r['share_above_1pt'])<.05 for r in s)
c=rows('field13/certificates.csv')
assert len(c)==28 and all(r['low_bits']==r['high_bits'] for r in c)
for g,base,extra in [('karate',12,0),('florentine',9,2),('davis',13,1),('lesmis',15,1)]:
    cert=single('field13/certificates.csv',graph=g,summary='S2')
    assert int(cert['bits_summary'])==int(single('field13/certificates.csv',graph=g,summary='none')['low_bits'])==base
    assert int(cert['low_bits'])==extra
print('13 | four public graphs, 84,549 layouts and 28 matched bounds verified')
z=single('ore13/effects.csv',measure='rank',rule='p3')
assert int(z['positive'])==44 and all(round(float(z[k]),6)==v for k,v in [('mean',.000463),('tlo',.000372),('thi',.000555)])
print('13 | O.R.E. ranking gain verified')
def macro(c):
    return single('jury06/inference.csv',task='macro',contrast=c)
a,b=[float(macro(k)['estimate']) for k in ('CE1-CR1','CE5-CR5')]
rounded(a,.683)
rounded(b,.902)
assert abs(a-b-float(macro('C_I_R')['estimate']))<1e-12
interval(macro('C_I_R'),[-.219,-.448,.011,-.404,-.057])
rounded(single('jury06/bridge_inference.csv',contrast='S4-L4')['macro'],.908)
interval(single('confirm06/inference.csv',n=10,contrast='J'),[.054,-.148,.255,-.092,.203])
interval(single('confirm06/inference.csv',n=20,contrast='J'),[.142,-.455,.739])
print('06 | primary interaction, self-rating contrast and fourth task verified')
audit=rows('audit06/audit.csv')
assert len({r['rule'] for r in audit})==37 and sum(int(r['checked_values']) for r in audit)==5778
assert max(float(r['max_abs_error_probability']) for r in audit)<6e-16
for row in rows('audit06/intervals.csv'):
    orig=single('jury06/inference.csv',task=row['task'],contrast=row['contrast'])
    assert all(abs(float(row[k])-float(orig[k]))<1e-10 for k in ('estimate','tlo','thi','blo','bhi'))
print('06 | independent replay tables and confidence intervals verified')
