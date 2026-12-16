"""Finite-rate LPs of PrescribedRows, section 8. Python 3, SciPy.
HiGHS searches for dual prices. A separate rational loop checks every
column, repairing price slack when needed. Only the outer bounds
'Vmax <=' and 'Vmin >=' are certified. The LP point estimates are floats.
"""
from fractions import Fraction as F
from functools import lru_cache
from math import isqrt
from itertools import combinations_with_replacement
from scipy.sparse import coo_matrix
from scipy.optimize import linprog
import scipy

@lru_cache(None)
def log_lower(z):
    # L(z) = 2*atanh(z/(2-z)). The tail after power k-2 is bounded
    # above by the next term divided by (1-x^2). Use exact arithmetic.
    x = z/(2-z)
    if x == 0:
        return F(0)
    tot, power, k = F(0), x, 1
    while 2*power/(k*(1-x*x)) > F(1,10**7):
        tot += 2*power/k
        power *= x*x
        k += 2
    return F((tot*10**8)//1,10**8)

def ceil_root(x):
    u=x*10**18
    return F(isqrt(u.numerator//u.denominator)+1,10**9)

def solve(rates, weights, n, maximize):
    assert 2<=n<=10**6 and sum(weights)<=1 and all(w>0 for w in weights)
    assert len(rates)==len(weights) and all(r>0 for r in rates)
    assert all(isinstance(x,F) for x in rates+weights)
    h = F(1,n)
    z = [F(j+(not maximize),n) for _ in rates for j in range(n)]
    g = [i for i in range(len(rates)) for _ in range(n)]
    q = [r*w for r,w in zip(rates, weights)]
    l = [log_lower(u)/rates[i] if u<1 else None for u,i in zip(z,g)]
    sign = -1 if maximize else 1
    cost = [sign*u/rates[i] for u,i in zip(z,g)]
    cols = list(combinations_with_replacement(range(len(z)),2))
    eq, ub, obj = [], [], []
    for col,(a,b) in enumerate(cols):
        val=0.
        for i,j in ([(a,b)] if a==b else [(a,b),(b,a)]):
            val += float(cost[i])
            eq.append((g[i],col,1.))
            if l[i] is not None:
                entry = (l[i]-h-z[j]) if maximize else (z[j]-l[i])
                ub.append((i,col,float(entry)))
        obj.append(val)
    def matrix(data,rows):
        a,b,c=zip(*data)
        return coo_matrix((c,(a,b)),shape=(rows,len(cols))).tocsc()
    res=linprog(obj,A_ub=matrix(ub,len(z)),b_ub=[0]*len(z),
                A_eq=matrix(eq,len(q)),b_eq=list(map(float,q)),method='highs')
    if not res.success:
        raise RuntimeError(res.message)
    def quant(x):
        return F(round(float(x)*10**9),10**9)
    y = list(map(quant,res.eqlin.marginals))
    t = [min(F(0),quant(x)) for x in res.ineqlin.marginals]
    # In exact arithmetic each oriented incidence contributes
    # y_i + t_a * A(a,b) - cost_a to a dual column excess.
    def excess(a,b):
        i=g[a]
        coeff=0
        if z[a]!=1:
            ratio=log_lower(z[a])/rates[i]
            coeff=ratio-h-z[b] if maximize else z[b]-ratio
        return y[i]+t[a]*coeff-sign*z[a]/rates[i]
    fix=F(0)
    for a,b in combinations_with_replacement(range(len(z)),2):
        fix=max(fix,(excess(a,b)+excess(b,a))/2)
    # Reduce every equality price by fix. This subtracts 2*fix from
    # cross columns and fix from diagonal columns, ensuring feasibility.
    dual=sum(w*(v-fix) for w,v in zip(q,y))
    assert -1e-7 < res.fun-float(dual) < 1e-4
    if maximize:
        bound = min(F(1),-dual+h)
        text = 'Vmax <= %.6f' % (-( (-bound*10**6)//1 )/10**6)
    else:
        bound = max(F(0),dual-h-ceil_root(2*(max(rates)+1)*h))
        text = 'Vmin >= %.6f' % (((bound*10**6)//1)/10**6)
    print(f'n={n:3d}   LP ~ {sign*res.fun:.7f}   {text}   columns={len(cols)}')
    return bound

if __name__ == '__main__':
    print('SciPy',scipy.__version__, 'LP estimates and rational dual outer bounds')
    for rates,weights in [
        ([F(3,2)],[F(1)]),
        ([F(1001,1000),F(101,100)],[F(1,2)]*2),
        ([F(1,2),F(2)],[F(1,2)]*2)]:
        print('rates',list(map(str,rates)),'weights',list(map(str,weights)))
        for n in (16,32,64,128):
            hi=solve(rates,weights,n,True)
            lo=solve(rates,weights,n,False)
            assert lo<=hi
            if len(rates)==1:
                # Scalar survival for rate 1.5 lies between .58 and .59.
                assert lo < F(58,100) and hi > F(59,100)
