"""Two-type binary thought experiment. Exact enumeration of selection, cohort
replacement (3 of each type), fresh votes on disjoint questions. No self scoring.
"""
from fractions import Fraction as F
from itertools import product
from math import comb
import csv
a,b=F(3,4),F(13,20)
def match(x,y):return x*y+(1-x)*(1-y)
def maj(x):return x*x*(3-2*x)
crit=(a-b)*(2*maj(b)-1)/((a-b)*(2*maj(b)-1)+1-match(a,b))
def evaluate(k,rho):
    # positions 0..2 vote as the incumbent reference. 3=strong, 4=weak applicant.
    probs=[b]*k+[a]*(3-k)+[a,b]
    mass=good=agree_a=agree_b=F(0)
    for common in (False,True):
        for x in product([0,1],repeat=5):
            w=rho if common else 1-rho
            for j,(u,p) in enumerate(zip(x,probs)):
                if common and j<k:w*=int(u==x[4])
                else:w*=p if u else 1-p
            isright=sum(x[:3])>=2
            mass+=w;good+=w*isright;agree_a+=w*(x[3]==isright);agree_b+=w*(x[4]==isright)
    assert mass==1
    if k==3:
        assert agree_b-agree_a==rho*(1-match(a,b))-(1-rho)*(a-b)*(2*maj(b)-1)
        assert good==(1-rho)*maj(b)+rho*b
    if k==0:assert agree_b-agree_a==-(a-b)*(2*maj(a)-1)
    return good,agree_a,agree_b
print('all-weak bifurcation',crit,float(crit))
assert evaluate(3,crit)[1]==evaluate(3,crit)[2]
with open('succession.csv','w') as f:
    out=csv.writer(f);out.writerow(['rho','weak_in_reference','reference_accuracy','strong_agreement','weak_agreement','weak_advantage','gold_break_even','weak_next_ties_to_strong'])
    for i in range(101):
        rho=F(i,100)
        s=[evaluate(k,rho) for k in range(4)]
        for k,(acc,u,v) in enumerate(s):
            gap=v-u;cost=gap/(gap+a-b) if gap>0 else F(0)
            out.writerow([float(rho),k,*map(float,(acc,u,v,gap,cost)),3*int(gap>0)])
            if i==20:print(k,'acc',float(acc),'W-S',float(gap),'gold*',float(cost))
        if i in (0,10,20,50,100):
            prob=sum(F(comb(3,k)**2,20)*(v>u) for k,(_,u,v) in enumerate(s))
            print('rho',float(rho),'redraw P(weak)',float(prob),'redraw expected next acc',float(prob*s[3][0]+(1-prob)*s[0][0]))
