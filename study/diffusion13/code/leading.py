"""Explicit finite witnesses for the integer coefficient in Theorem 9.
No graph is materialized. All inequalities use fractions, including equality
at the integer thresholds. These are rescaled witnesses, not the asymptotic
choice of M and P in the proof.
"""
from fractions import Fraction as F
from math import ceil
from check import save_csv

def certificate(p,eps,choices):
    H=ceil(p/(2*eps))-1
    assert H>=0 and 2*eps*H<p<=2*eps*(H+1)
    if not H:
        return dict(p=str(p),epsilon=str(eps),H=0,coordinates=0,layouts=1,
                    N='',max_degree='',certified_gap='',twice_epsilon=str(2*eps))
    # H groups of identical hubs, each group with its own consecutive range.
    u=max(8,2*choices*H)
    assert u//2>2 and u//2+H*choices-1<=u
    margin=p-2*H*eps
    failure=margin/(4*p)
    M=ceil(1/(failure*p**u))
    # For any chosen distance d<=u, (1-p**d)**M <= 1/(1+M*p**u).
    assert 1/(1+M*p**u)<failure
    other=1+2*u*M+4*u
    P=ceil(4*(H+1)*other/margin)
    N=H*(P+other)
    # The first different group contributes at least P*p*(1-failure).
    # Charge all non-targets against the difference.
    diff=(P*p*(1-failure)-H*other)/N
    assert diff>2*eps
    return dict(p=str(p),epsilon=str(eps),H=H,coordinates=choices,layouts=choices**H,
                N=N,max_degree=P+M+1,certified_gap=str(diff),twice_epsilon=str(2*eps))

if __name__=='__main__':
    if not __debug__:raise SystemExit('Use Python with assertions enabled.')
    rows=[]
    for p in (F(1,3),F(1,2),F(4,5)):
        for denom in [1,2,3,4]:
            # Sample immediately above, at and immediately below a threshold.
            for mult in [F(101,100),F(1),F(99,100)]:
                eps=p/(2*denom)*mult
                row=certificate(p,eps,4)
                assert row['H']==denom-1+(mult<1)
                rows.append(row)
    save_csv('leading.csv',rows)
    print('Threshold checks',len(rows),'positive witnesses',sum(x['H']>0 for x in rows))
