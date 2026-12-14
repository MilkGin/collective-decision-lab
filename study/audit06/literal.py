"""Read inputs from sibling dirs. No import of replay.py or effects.py."""
import csv,io,math,subprocess,tempfile,hashlib,os
from pathlib import Path
from collections import defaultdict
import numpy as np
from scipy.stats import t
os.chdir(Path(__file__).resolve().parent)
j=Path('../jury06');d=Path('../extra06')
def read(p):
    with p.open() as f:return list(csv.DictReader(f))
def task_inputs(task,n):
    data=read(d/(task+'.csv'));cells=list(data[0])[3:]
    rng=np.random.default_rng(613041+1000*n)
    pp=list(rng.permutation(len(data)));cal=pp[:len(data)//10]
    rest=pp[len(cal):];B=len(rest)//200;blocks=[rest[b*200:(b+1)*200] for b in range(B)]
    assign={row['id']:row['group'] for row in read(j/(task+'_split.csv'))}
    assert {r['id'] for r in data}==assign.keys() and len(data)==len(assign)
    labels=['unused']*len(data)
    for a in cal:labels[a]='calibration'
    for b,bucket in enumerate(blocks):
        for a in bucket:labels[a]=str(b)
    assert labels==[assign[r['id']] for r in data]
    correct={k:sum(data[i]['gold']==data[i][k] for i in cal) for k in cells}
    ties={k:rng.random() for k in cells}
    rank=sorted(cells,key=lambda k:(-correct[k],ties[k]))
    side=np.random.default_rng(885571+n).integers(0,2,10)
    pools=[[rank[2*k+int(s)^a] for k,s in enumerate(side)] for a in range(2)]
    # Check independently generated adjacent pairs, complete separation and stored calibration performance.
    assert not set(pools[0])&set(pools[1])
    for i,pair in enumerate(read(j/(task+'_pairing.csv'))):
        for g,code in enumerate(['A','B']):
            who=pools[g][i]
            assert pair[code]==who and abs(float(pair['acc_'+code])-correct[who]/len(cal))<1e-12
    v=np.array([[ord(r[name])-65 for name in pools[0]+pools[1]+['gold']] for r in data],dtype=np.uint8)
    draw=np.array([rng.permutation(q) for q in blocks for r in range(64)],dtype=np.uint16)
    weights=rng.random((len(draw),11,20))
    order=np.empty((len(draw),10,20),dtype=np.uint8)
    random=np.empty((len(draw),10,2),dtype=np.uint32)
    for z in range(len(draw)):
        for u in range(10):
            for g in range(2):
                ix=list(range(10*g,10*g+10))
                for rank_,i in enumerate(sorted(ix,key=weights[z,u+1].__getitem__)):order[z,u,i]=rank_
                vals=dict(zip(ix,rng.random(10)))
                winners=sorted(ix,key=(weights[z,0].__getitem__ if u==0 else vals.__getitem__))[:5]
                random[z,u,g]=sum(1<<k for k in winners)
    return len(data),B,b''.join(x.tobytes() for x in [v,draw,order,random])
def main():
    assert hashlib.sha256((j/'PLAN.md').read_bytes()).hexdigest()==(j/'PLAN.sha256').read_text().split()[0]
    raw={(v['task'],int(v['block']),v['rule']):v for v in read(j/'primary.csv')}
    bridge={(v['task'],int(v['block'])):v for v in read(j/'bridge.csv')}
    exceed=[];ests={};checks=[]
    with tempfile.TemporaryDirectory(dir='.') as td:
        exe=str(Path(td).resolve()/'scalar')
        subprocess.run(['g++','-std=c++17','-O3','literal.cpp','-o',exe],check=True)
        for n,task in enumerate(['ARC','HS','WG']):
            N,B,payload=task_inputs(task,n)
            res=subprocess.run([exe,str(N),str(B)],input=payload,stdout=subprocess.PIPE,check=True)
            values=defaultdict(list);errors=defaultdict(lambda:[0,0.,0,0])
            for b,name,avg,member,judge,hhi,ties in csv.reader(io.StringIO(res.stdout.decode())):
                b=int(b);values[name].append(float(avg)*100)
                if (task,b,name) in raw:
                    expected=raw[task,b,name]
                    err=[abs(float(x)-float(expected[k])) for x,k in zip([avg,member,judge,hhi],['accuracy','member_accuracy','ref_accuracy','hhi']) if expected[k]!='']
                else:err=[abs(float(avg)-float(bridge[task,b][name])/100)]
                if max(err)>1e-12:exceed.append((task,b,name,max(err)))
                row=errors[name];row[0]+=1;row[1]=max(row[1],max(err));row[2]+=len(err);row[3]+=int(ties)
            assert len(values)==37 and all(len(a)==B for a in values.values())
            checks.extend([[task,k,*r] for k,r in errors.items()])
            ests[task]={arm:np.array(values[arm+'E1'])-values[arm+'R1']-values[arm+'E5']+values[arm+'R5'] for arm in ['C','S','C4','S4','L4']}
            print(task,B,'max abs difference',max(x[1] for x in errors.values()),'issues',exceed[:4],flush=True)
    with open('audit.csv','w') as f:
        w=csv.writer(f);w.writerow(['task','rule','blocks','max_abs_error_probability','checked_values','tied_panel_predictions']);w.writerows(checks)
    assert not exceed
    inf={(r['task'],r['contrast']):r for r in read(j/'inference.csv')}
    rgen=np.random.default_rng(613048)
    out=[]
    for ks in [list(ests)]+[[k] for k in ests]:
        idx=[rgen.choice(len(ests[k]['C']),size=(20000,len(ests[k]['C']))) for k in ks]
        for arm in ('C','S','same_minus_cross'):
            groups=[ests[k][arm] if arm!='same_minus_cross' else ests[k]['S']-ests[k]['C'] for k in ks]
            mean=sum(map(np.mean,groups))/len(ks)
            se2=[np.var(q,ddof=1)/(len(q)*len(groups)**2) for q in groups]
            se=math.sqrt(sum(se2))
            df=se**4/sum(v**2/(len(q)-1) for v,q in zip(se2,groups))
            radius=t.isf(.025,df)*se
            boot=sum(q[ix].mean(1) for ix,q in zip(idx,groups))/len(groups)
            low,high=np.quantile(boot,[.025,.975])
            stats=[mean,mean-radius,mean+radius,low,high,df,se]
            task='macro' if len(ks)>1 else ks[0];contrast=arm+'_I_R' if arm in ('C','S') else arm
            row=inf[task,contrast]
            assert max(abs(float(row[name])-x) for name,x in zip(['estimate','tlo','thi','blo','bhi','df_t','se'],stats))<1e-9
            out.append([task,contrast,*stats])
    with open('intervals.csv','w') as f:
        w=csv.writer(f);w.writerow(['task','contrast','estimate','tlo','thi','blo','bhi','df_t','se']);w.writerows(out)
    print('n checks',sum(x[4] for x in checks),'primary intervals',out[0])
if __name__=='__main__':main()
