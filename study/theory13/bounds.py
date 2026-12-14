"""Constructive message-count bounds for deterministic worst-case regret.
Only exact integer/rational arithmetic is used for certified bit counts.
n denotes backbone size, also for comb (total size 2*n).
"""
from fractions import Fraction as Q
from functools import lru_cache
from math import prod,log2,ceil
from collections import Counter
import csv

def bits(count):
    assert isinstance(count,int) and count>=1
    return (count-1).bit_length()

def budget(n,s,p,eps,kind,candidates=None):
    """Lower bound from equal-budget exchanges. Upper from grouped counts.
    A truncation K excludes any gap >= K. All bits rounded only after
    multiplying integer choices. No floating point in certificates.
    """
    assert kind in ('cycle','path','comb') and s<n-1 and 0<p<1 and eps>0
    kappa=(1-p)/2 if kind=='comb' else Q(1)
    def weight(g):
        return p**(g+1)*(g+2/(1-p))
    K=s
    while K<n and weight(K)*2>eps*(K+1):
        K+=1
    tail=s
    if kind!='cycle':
        while tail<n and 4*p**(tail+1)>n*eps*(1-p):
            tail+=1
    upper=(tail-s+1)**2
    steps=[]
    for g in range(s,K):
        block=1+int(n*eps/((K-s)*weight(g)))
        upper*=1+n//((g+1)*block)
        k=g+2
        steps.append((k,1+int(2*n*eps/(kappa*(1-p)*p**k))))
    # No d after K-s can help. The bound for any chosen d is valid.
    if candidates is None:
        if len(steps)<=60:candidates=range(1,len(steps)+1)
        else:
            points={1,len(steps)}
            points.update(max(1,(len(steps)*a)//20) for a in range(1,20))
            candidates=sorted(points)
    best,dmax=1,0
    for d in candidates:
        if d<1 or d>len(steps): continue
        val=prod(1+(n-1)//(2*k*d*h) for k,h in steps[:d])
        if val>best:best,dmax=val,d
    assert best<=upper
    return bits(best),bits(upper),dmax,K,tail

def export():
    with open('asymptotic.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow('family backbone_log2_n p radius_mode r log2_inv_epsilon beta lower_bits upper_bits lower_choice_d cutoff_internal cutoff_tail first_term_bits'.split())
        for k in [10,20,40,80,160,256]:
            n=2**k
            for p in [Q(1,2),Q(4,5)]:
                lam=-log2(float(p))
                for b in [Q(1,2),Q(1),Q(2)]:
                    L=int(k*b);eps=Q(1,2**L)
                    for mode,r in [('fixed',1),('half',max(1,int(L/(4*lam)))),('beyond',ceil(L/(2*lam))+5)]:
                        if 2*r+1>=n:continue
                        D=max(0,L-2*r*lam)
                        approx=(D**2-max(0,D-k)**2)/(2*lam)
                        for kind in ['path','cycle','comb']:
                            lo,hi,d,K,H=budget(n,2*r,p,eps,kind)
                            w.writerow([kind,k,str(p),mode,r,L,str(b),lo,hi,d,K,H,round(approx,4)])
    print('Bounds complete. Values refer to graphs specified by parameters, not enumerated.')

if __name__=='__main__':export()
