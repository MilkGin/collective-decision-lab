"""Exact rational enclosures for a strict gain from splitting type 3.
Run with Python 3 (no dependencies). The global optimality of the
coarse coupling uses the rearrangement theorem in PrescribedRows.tex.
"""
from fractions import Fraction as F

scale = 10**32
N = 56
steps = 25
coarse = [[0, 0, 5], [0, 0, 6], [F(5, 2), 3, F(3, 2)]]
fine = [[F(v,20) for v in row] for row in
        [[0,0,54,46], [0,0,45,75], [54,45,26,15], [46,75,15,4]]]
pi = [F(1,4), F(1,4), F(1,2)]
pi2 = [F(1,4)] * 4

def rounded(x, upper):
    """Bound 1-exp(-x) using positive series, then round outwards."""
    assert 0 <= x <= 7
    term = total = F(1)
    for k in range(1, N+1):
        term *= x / k
        total += term
    if upper:
        total += (term*x/(N+1))/(1-x/(N+2))
    y = 1 - 1/total
    sign = -1 if upper else 1
    return F(sign * ((sign * y * scale)//1), scale)

def enclose(M, weights):
    assert sum(weights)==1
    assert all(w>0 for w in weights)
    assert all(weights[i]*x==weights[j]*M[j][i] and x>=0
               for i,row in enumerate(M) for j,x in enumerate(row))
    assert [sum(row) for row in M] == [5,6]+[7]*(len(M)-2)
    def apply(t,upper):
        return [rounded(sum(a*b for a,b in zip(row,t)), upper) for row in M]
    lo = [F(99,100)]*len(M)
    hi = [F(1)]*len(M)
    for _ in range(steps):
        lnext,hnext = apply(lo,False),apply(hi,True)
        assert all(a<=b<=c<=d for a,b,c,d in zip(lo,lnext,hnext,hi))
        lo,hi = lnext,hnext
    return tuple(sum(t*w for t,w in zip(v,weights)) for v in (lo,hi))

def show(x):
    u = x * scale * 100
    assert u.denominator == 1
    return f"{u.numerator//(scale*100)}.{u.numerator%(scale*100):034d}"

if __name__ == '__main__':
    a,b=enclose(coarse,pi)
    c,d=enclose(fine,pi2)
    assert c>b
    print('Coarse optimum between', show(a), 'and', show(b))
    print('Fine example between  ', show(c), 'and', show(d))
    print('Gain between          ', show(c-b), 'and', show(d-a))
    print('PASS strict gain, both laws have masses 1/4, 1/4, 1/2 at 5, 6, 7')
