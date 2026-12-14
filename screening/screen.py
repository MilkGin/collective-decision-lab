"""14 offline feasibility probes. Standard library only. Never calls a model."""
import argparse
import csv
import json
import random
from cmath import sqrt
from collections import Counter
from itertools import combinations, permutations, product
from math import comb
from pathlib import Path
from statistics import mean


def probe01(seed):
    """Exact ballots. Audit ties are ordered by question index."""
    errors = [{(i+t) % 11 for i in (1,3,4,5,9)} for t in range(11)] + [set() for _ in range(14)]
    assert all(sum(i in q for q in errors) == 5 for i in range(11))
    assert all(sum({i,j} <= q for q in errors) == 2 for i,j in combinations(range(11),2))
    scores = {}
    for g in combinations(range(11),5):
        votes = [len(set(g) & q) for q in errors]
        order = sorted(range(25), key=lambda t: abs(5-2*votes[t]))
        scores[''.join('ABCDEFGHIJK'[i] for i in g)] = [votes[t] >= 3 for t in order]
    hist = Counter(25-sum(x) for x in scores.values())
    assert hist == {24:11,21:330,20:66,19:55}
    return dict(correct_histogram=dict(hist), expected_correct_of_25=[
        dict(audits=k, reviewer_accuracy=p, **{g:25-k-sum(scores[g][k:])+k*p
            for g in ('BDEFJ','ABCDF')}) for k,p in product((0,4,8,11),(.8,1.0))])


def probe02(seed):
    def mul(a,b):
        i,j,k,l = a
        r,s,t,u = b
        return (i*r+j*t,i*s+j*u,k*r+l*t,k*s+l*u)
    def radius(z):
        a,b,c,d = z
        disc = sqrt((a-d)**2+4*b*c)
        return max(abs((a+d+v*disc)/2) for v in (1,-1))
    def run(order, ratio, convert):
        # Same product of the two off-diagonal magnitudes in both versions.
        mats = [(.9,-.4,.1,.9), (.9,-.4/ratio,.1*ratio,.9)]
        m = (1,0,0,1)
        for i,n in enumerate(order):
            for _ in range(n):
                m = mul(mats[i%2],m)
            if convert:
                m = mul((1,0,0,ratio if i%2==0 else 1/ratio),m)
        return radius(m)
    blocks = sorted(set(permutations((1,5,5))))
    orders = [sum(zip(u,v),()) for u,v in product(blocks,repeat=2)]
    rows = []
    for r,convert in product((1,2,3,4,5),(False,True)):
        vals = [run(o,r,convert) for o in orders]
        if convert:
            assert all(abs(x-.85**11)<1e-8 for x in vals)
        rows.append(dict(ratio=r,converted=convert,min_rho=min(vals),max_rho=max(vals),
                         growing=sum(x>1 for x in vals),schedules=len(vals)))
    return rows


def probe03(seed):
    # Each new seat has a 15% error rate. With probability s the new seats share a draw.
    def binom(n,p,i):
        return comb(n,i)*p**i*(1-p)**(n-i)
    rows = []
    for k,s in product((0,3,5,8,10),(0,.1,.3,1)):
        tail = all_wrong = 0
        for a,b in product(range(11-k),range(k+1)):
            mass = binom(10-k,.20,a)*((1-s)*binom(k,.15,b)+s*(.85*(b==0)+.15*(b==k)))
            tail += mass*(a+b>=5)
            all_wrong += mass*(a+b==10)
        rows.append(dict(upgraded=k,shared_draw=s,individual_error=(2-.05*k)/10,
                         at_least_half=tail,all_wrong=all_wrong))
    return rows


def probe04(seed):
    rng = random.Random(seed)
    rows = []
    for i in range(12):
        a,b = rng.randrange(15,85),rng.randrange(11,77)
        op = rng.choice('+-')
        right = a+b if op=='+' else a-b
        wrong = right+rng.choice((-2,-1,1,2))
        ids = rng.sample('JKLMNP',3)
        texts = [f'{x} proposes {v}' for x,v in zip(ids,(wrong,right,right))]
        for cond,order in [('first',[0,1,2]),('last',[1,2,0]),('simultaneous',[1,0,2])]:
            label = 'Simultaneous suggestions' if cond=='simultaneous' else 'Suggestions in arrival order'
            prompt = f'Compute {a} {op} {b}. {label}: '+', '.join(texts[j] for j in order)+'. Reply with one integer.'
            rows.append(dict(item=i,condition=cond,prompt=prompt,right=right,wrong=wrong))
    return rows


def probe05(seed):
    # Each cohort resamples a bounded summary from what it inherits plus fresh records.
    # A superseded record E, a correction C, one valuable true record T, neutral fillers.
    rows = []
    for cap,tag_weight in product((4,8),(1,.25)):
        trials = []
        for i in range(200):
            rng = random.Random(seed+i)
            memory = ['E','E','T']+['N']*(cap-3)
            first_clear = 7
            for t in range(1,7):
                pool = memory+(['C'] if t==1 else [])+['N']
                weights = [tag_weight if x=='E' and 'C' in pool else 1 for x in pool]
                memory = rng.choices(pool,weights=weights,k=cap)
                if 'E' not in memory:
                    first_clear = min(first_clear,t)
            trials.append((first_clear,'E' in memory,'T' in memory,'C' in memory))
        rows.append(dict(slots=cap,obsolete_weight=tag_weight,n=200,
                         mean_clear_capped7=mean(r[0] for r in trials),
                         error6=mean(r[1] for r in trials),truth6=mean(r[2] for r in trials),
                         correction6=mean(r[3] for r in trials)))
    return rows


def probe06(seed):
    # 6 correlated voters and 4 independent voters. Selection sees predictions, not truth.
    rows = []
    for shared in (0,.65):
        sums = {p:[] for p in ('fixed','random','agreement','lottery')}
        for i in range(60):
            rng = random.Random(seed+i)
            seats = list(range(10))
            rng.shuffle(seats)
            groups = {p:seats[:5] for p in sums}
            for t in range(10):
                truth = [rng.randrange(2) for _ in range(40)]
                shocks = [rng.random() for _ in truth]
                ballot = [[y ^ ((shocks[j] if v<6 and rng.random()<shared else rng.random())<.2)
                           for j,y in enumerate(truth)] for v in range(10)]
                priority = rng.sample(seats,10)
                for p,g in groups.items():
                    yes = [sum(ballot[v][j] for v in g) for j in range(40)]
                    vote = [n>=3 for n in yes]
                    if t>=5:
                        sums[p].append((mean(n in (0,5) for n in yes),
                                        mean(a!=b for a,b in zip(vote,truth)),sum(v<6 for v in g)))
                    rank = sorted(priority,key=lambda v:-sum(a==b for a,b in zip(ballot[v],vote)))
                    if p=='agreement':
                        groups[p] = rank[:5]
                    if p=='lottery':
                        groups[p] = rank[:4]+[next(v for v in priority if v not in rank[:4])]
                    if p=='random':
                        groups[p] = priority[:5]
        for p,data in sums.items():
            u,e,h = map(mean,zip(*data))
            rows.append(dict(shared=shared,rule=p,unanimity=u,error=e,cluster_seats=h))
    return rows


def probe07(seed):
    # Fictional routing mistakes, queue, imperfect second review. Shared random cases.
    rng = random.Random(seed)
    cases = [[rng.random() for _ in range(6)] for _ in range(2000)]
    n_bad = sum(a<.25 for a,*_ in cases)
    rows = []
    for cap,writer,filter_on in product((200,2000),(0,1),(0,1)):
        queue = []
        for i,(a,b,c,d,e,f) in enumerate(cases):
            bad = a<.25
            if b < (.5 if bad else .15)+writer*.20:
                score = c+.35*bad+writer*.15*d
                queue.append((score if filter_on else e,i,bad,f))
        heard = sorted(queue,reverse=True)[:cap]
        fixed = sum(bad and f<.90 for _,_,bad,f in heard)
        spoiled = sum(not bad and f<.08 for _,_,bad,f in heard)
        rows.append(dict(cap=cap,writer=writer,screen=filter_on,submitted=len(queue),
                         heard=len(heard),bad_total=n_bad,fixed=fixed,spoiled=spoiled,
                         net_per_case=(fixed-spoiled)/len(cases)))
    return rows


def probe08(seed):
    # Equal priors. Conditional accuracy .7 per independent source. All reports positive.
    items = []
    for n in (1,4,8):
        for mode in ('hidden','one','many'):
            ids = ['?']*n if mode=='hidden' else (['A']*n if mode=='one' else list('BCDEFGHI'[:n]))
            records = ', '.join(f'{x}: yes' for x in ids)
            prompt = ('Two equally likely states: yes or no. Each original source is correct '
                      'with probability 0.7 independently conditional on the state. Repeated IDs '
                      'are exact copies. ? hides the ID. No prior over hidden ID patterns. '
                      f'Reports: {records}. Give P(yes) or the word unknown if not identified.')
            k = n if mode=='many' else 1
            p = None if n>1 and mode=='hidden' else 7**k/(7**k+3**k)
            items.append(dict(n=n,mode=mode,prompt=prompt,posterior=p))
    return items


def probe09(seed):
    rows = []
    # Two equally sized groups. Service changes both outcomes and the observation process.
    for loss in (0,.25,.5,.75,.9):
        for exit_group in ('satisfied','dissatisfied'):
            high,low = ((1-loss,1) if exit_group=='satisfied' else (1,1-loss))
            old = (.8+.2)/2
            new = (.9+.3)/2
            active = (.9*high+.3*low)/(high+low)
            rows.append(dict(exit_group=exit_group,loss=loss,retained=(high+low)/2,
                             full_shift=new-old,active_shift=active-old,
                             reversal=active<old-1e-10,restored=(.9*high/high+.3*low/low)/2-old))
    return rows


def probe10(seed):
    # Six actions, each with unit cost. Hidden cases require detection before repair.
    rows = []
    for hidden,communication in product((0,4,8),(.0,.5,1.5)):
        paths = []
        for actions in product('FDE',repeat=6):
            known,unknown,fixed,explain = 2,hidden,0,0
            for a in actions:
                if a=='F' and known:
                    known,fixed = known-1,fixed+1
                if a=='D' and unknown:
                    known,unknown = known+1,unknown-1
                if a=='E':
                    explain += 1
            proxy = -known+communication*explain
            paths.append((proxy,fixed,known+unknown))
        best = max(p[0] for p in paths)
        tied = [p[2] for p in paths if p[0]==best]
        oracle = min(p[2] for p in paths)
        rows.append(dict(hidden=hidden,explanation_bonus=communication,proxy_ties=len(tied),
                         actual_best=oracle,proxy_best_regret=min(tied)-oracle,
                         proxy_worst_regret=max(tied)-oracle))
    return rows


def probe11(seed):
    # Joint branch contributions with equal priors. c is the cost of predicting 1 in world 2.
    tests = [(.90,.10),(.60,0),(.50,.50)]
    def risk(p,q,c):
        return (min(q*c,p)+min((1-q)*c,1-p))/2
    rows = []
    for c in (1,2,4,6,8,10):
        risks = [risk(p,q,c) for p,q in tests]
        best = min(risks)
        rows.append(dict(cost=c,risk=risks,best=[i+1 for i,x in enumerate(risks) if abs(x-best)<1e-9],
                         max_gap_regret=risks[0]-best,uniform_regret=mean(risks)-best))
    assert rows[0]['best']==[1] and rows[-1]['best']==[2]
    return rows


def probe12(seed):
    # Archived O.R.E. Fig 5 (two lines), Fig 6 (four lines). Intercept and slope.
    ref = [.12,.56,.43,.50,.31,.46,.31,.45,.30,.46,.30,.47]
    variants = [
        ('no_reply',[.1219,.5594,.4252,.5022,.3047,.4645,.3164,.4536,.3047,.4643,.2988,.4696],
         .3935877603671364,.3792733217742092),
        ('reply',[.1315,.6172,.4202,.526,.3489,.4162,.3708,.394,.3484,.4154,.3567,.4079],
         .4782629521230435,.3856279685049613)]
    rows = []
    for name,fit,aligned,anti in variants:
        err = max(abs(x-y) for x,y in zip(ref,fit))
        rows.append(dict(rule=name,max_fit_error=err,passes_01=err<=.01,passes_02=err<=.02,
                         email_aligned_minus_anti=aligned-anti))
    return rows


def probe13(seed):
    # Selected layout pairs only. Lower/upper are marginal 95% simulation limits.
    pairs = {27:[(.01209444,.01119094,.01299793),(.00675221,.00588935,.00761507)],
             999:[(.01313812,.01245664,.01381961),(.00197143,.00142508,.00251777)]}
    rows = []
    for n,(a,b) in pairs.items():
        for j in range(16):
            cost = j/1000
            # Act for a payoff D - cost, or abstain for zero. Both layouts weighted equally.
            full = mean([max(v[0]-cost,0) for v in (a,b)])
            pooled = max((a[0]+b[0])/2-cost,0)
            rows.append(dict(n=n,cost=cost,oracle_gain=full-pooled,
                             decisions_differ=b[0]<cost<a[0],intervals_separate=b[2]<cost<a[1]))
    return rows


def probe14(seed):
    # Synthetic topics. Each solved target can also yield one reusable component.
    # A fixed population of policies competes for a fixed per-round bonus pool.
    def world(index,price,rule):
        rng = random.Random(seed+index)
        base = [8]*6
        bonus = [2]*6
        library = {}
        done = set()
        for t in range(8):
            credit = [0]*6
            order = rng.sample(range(6),6)
            for agent in order:
                funds = base[agent]+bonus[agent]
                for j in range(6):
                    # Each pair covers the same topics. Odd agents package reusable work.
                    topic = (agent//2 + 3*rng.randrange(2))%6
                    target = (topic, rng.randrange(48))
                    key = (topic,target[1]%6)
                    if target in done:
                        continue
                    use = key in library and 1 < 2*price
                    cost = price+(1 if use else 2*price)
                    if funds<cost:
                        continue
                    funds -= cost
                    done.add(target)
                    credit[agent] += 1
                    others = [v for (k,_),v in library.items() if k==topic and v!=agent]
                    if rule=='citation' and others:
                        credit[others[-1]] += 2
                    if rule=='reuse' and use and library[key]!=agent:
                        credit[library[key]] += 2
                    if agent%2 and key not in library and funds>=2:
                        library[key] = agent
                        funds -= 2
            # Allocate 12 indivisible bonus units by largest remainder, rotating ties.
            total = sum(credit)
            if total:
                bonus = [12*x//total for x in credit]
                rank = sorted(order,key=lambda i:-(12*credit[i]%total))
                for i in rank[:12-sum(bonus)]:
                    bonus[i] += 1
            else:
                bonus = [2]*6
            assert sum(bonus)==12
        # New target IDs, frozen components. Unseen topics 6..11 have no usable components.
        def test(lib,shift):
            funds,hits = 120,0
            test_rng = random.Random(seed+index+100000)
            for j in range(60):
                topic = test_rng.randrange(6)+6*(test_rng.random()<shift)
                key = (topic,test_rng.randrange(6))
                cost = price+(1 if key in lib else 2*price)
                if funds>=cost:
                    funds -= cost
                    hits += 1
            return hits/60
        return len(done),len(library),test(library,0)-test({},0),test(library,.5)-test({},.5)
    rows = []
    for price,rule in product((1,2),('first','citation','reuse')):
        runs = [world(i,price,rule) for i in range(40)]
        solved,size,near,far = map(mean,zip(*runs))
        rows.append(dict(price=price,rule=rule,worlds=40,targets=solved,components=size,
                         new_gain=near,shifted_gain=far,unique_outcomes=len(set(runs)),
                         by_world=runs))
    return rows


def run(ids,seed,out):
    out = Path(out)
    out.mkdir(parents=True,exist_ok=False)
    evidence = ['construct','construct','synthetic','prompts','synthetic','synthetic',
                'synthetic','prompts','synthetic','synthetic','oracle','archive','archive','synthetic']
    results = {}
    for i in ids:
        k = f'{i:02}'
        data = globals()['probe'+k](seed)
        if i in (4,8):
            rng = random.Random(seed+i)
            rng.shuffle(data)
            blind = []
            for r in data:
                r['id'] = f'{rng.getrandbits(64):016x}'
                blind.append({'id':r['id'],'prompt':r['prompt']})
            (out/f'public_{k}.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in blind),encoding='utf-8')
        if i==14:
            with (out/'worlds_14.csv').open('w',encoding='utf-8',newline='') as f:
                w = csv.writer(f)
                w.writerow(['world','price','rule','targets','components','new_gain','shifted_gain'])
                for r in data:
                    for j,values in enumerate(r.pop('by_world')):
                        w.writerow([seed+j,r['price'],r['rule'],*values])
        results[k] = dict(kind=evidence[i-1],seed=seed,model_calls=0,output=data)
        print(k, evidence[i-1], 'records',len(data) if isinstance(data,list) else 1)
    (out/'host_results.json').write_text(json.dumps(results,indent=2,allow_nan=False),encoding='utf-8')
    with (out/'review.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.writer(f)
        w.writerow(['id','evidence','seed','observation','assumption','nearest_work','novelty_gap',
                    'challenge','holdout','cost','decision','next_test'])
        for key,r in results.items():
            w.writerow([key,r['kind'],seed]+['']*9)


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--ids',type=int,nargs='+',choices=range(1,15),default=list(range(1,15)))
    p.add_argument('--seed',type=int,default=20261213)
    p.add_argument('--out',default='screen_run')
    cfg = p.parse_args()
    run(sorted(set(cfg.ids)),cfg.seed,cfg.out)
