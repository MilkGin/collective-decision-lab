"""Adversarial checks. Independent reduced base at two points, plus controls.
Uses only the degree-5 and degree-6 incidence strings from witness.py.
"""
import json
from math import isqrt, prod
from fractions import Fraction as R
from collections import Counter
import witness, pair, dual


def direct(p):
    """Bound the full least fixed point by iteration and a strict supersolution.
    Scale all values by 10^31. Do not assume any branch is regular at its end.
    """
    S = 10**31
    n,den = p.numerator,p.denominator
    rows = [Counter() for _ in range(45)]
    size = [1]*45
    for i, letters in enumerate(witness.D_ROWS+witness.E_ROWS,26):
        for char in letters:
            j = ord(char)-65
            rows[i][j] += 1
            rows[j][i] += 1
    for i in range(26,38):
        prev = i
        for depth in range(10):
            child = len(rows)
            rows.append(Counter({prev:1}))
            size.append(2*3**depth)
            rows[prev][child]=2 if depth==0 else 3
            prev = child
        rows[prev][prev]=3
    N=sum(size)
    assert N==708621 and len(rows)==165
    assert sum(s*sum(row.values()) for s,row in zip(size,rows))==4*N
    assert all(size[i]*k==size[j]*rows[j][i]
               for i,row in enumerate(rows) for j,k in row.items())
    arcs = {(i,j):None for i,row in enumerate(rows) for j in row}
    updates = []
    for i,j in arcs:
        inputs = [(k,i) for k in rows[i].elements()]
        inputs.remove((j,i))
        updates.append(((i,j),inputs,den*S**(len(inputs)-1)))
    base=(den-n)*S//den
    def step(x):
        return {a:base+n*prod(x[e] for e in edges)//D for a,edges,D in updates}
    assert S % den == 0
    x=dict.fromkeys(arcs,base)
    for _ in range(220):
        x=step(x)
    y={a:t+10000 for a,t in x.items()}
    u=step(y)
    assert all(base<=x[a]<=y[a]<=S and u[a]+1<y[a] for a in arcs)
    # All terms over S^6, including the comparator.
    def fail(vec):
        return sum(size[i]*S**(6-sum(row.values()))*
                   prod(vec[j,i] for j in row.elements()) for i,row in enumerate(rows))
    z=(isqrt((4*den-3*n)*S**2//n)-S)//2
    lo=(N*z**4*S**2-fail(y))//(N*S**5)
    hi=-((fail(x)-N*(z+1)**4*S**2)//(N*S**5))
    assert lo<=hi
    return [lo,hi]


def check():
    if not __debug__:
        raise RuntimeError("Keep assertions enabled")
    pos=direct(R(".506762964"))
    neg=direct(R(".50677"))
    assert pos[0]>0 and neg[1]<0
    # Below the price criterion, failure only tests the method.
    assert not pair.check_box(5,R(2,5),R(2,5))
    # Validate near-contact at mean four. Decreasing the asserted cap by
    # 1e-10 is falsified at the regular point, even allowing interval error.
    p=dual.A
    f,F,H,_ = dual.parameters(p)
    c,C = dual.intercept(p)
    assert 2*(c-F) > 2*(C-f)-4*10**14
    # Corrupt the degree-7 charge far from the center. At f=g=.130,
    # no reliance on cached interval calculations. Compute the lower log
    # and upper -ln f from an independent rational series enclosure.
    def log_bounds(t):
        assert 0<t<=1
        v=(1-t)/(1+t)
        total=2*sum(v**k/k for k in range(1,153,2))
        return total,total+2*v**153/(153*(1-v*v))
    # At f=g, x is the positive root x(x-r)=pf.
    f = R('.13')
    r = 1-R(p,dual.P)
    xhi=R('.61')
    assert xhi*(xhi-r)>f*(1-r)
    alow=log_bounds(xhi)[0]
    Lhigh=log_bounds(f)[1]
    wrong = (R(c,dual.P)-f)/7+R('.49')*(alow-Lhigh/7)
    Qhigh=R(C-dual.parameters(p)[0],2*dual.P)
    assert 2*wrong>Qhigh
    idx = dual.KNOTS.index(130*10**21)
    f0=dual.KNOTS[idx]
    assert dual.corner(idx,idx,f0,f0,p,True)<0
    original=dual.ROWS
    try:
        changed=list(original)
        changed[idx]=changed[idx][:-1]+(49000000,)
        dual.ROWS=tuple(changed)
        for method in (dual.knot,dual.coeff,dual.corner,dual.curvature):
            method.cache_clear()
        assert dual.corner(idx,idx,f0,f0,p,True)>0
    finally:
        dual.ROWS=original
        for method in (dual.knot,dual.coeff,dual.corner,dual.curvature):
            method.cache_clear()
    return dict(mean_excess_scale="1e-31",at_0506762964=pos,at_050677=neg,
                rejected=["d=5 pair test at p=.4","degree-4 cap minus 1e-10",
                          "degree-7 slope .49 at f=.130"])


if __name__=="__main__":
    print(json.dumps(check(),indent=2))
