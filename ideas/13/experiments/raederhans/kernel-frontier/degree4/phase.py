"""Rational side calculations for the sparse transition. Stdlib only."""
from fractions import Fraction as R
from math import factorial
import json


def exp_bounds(x):
    assert 0 <= x <= 2
    y = sum(x**j/factorial(j) for j in range(33))
    return y, y + x**33/factorial(33)/(1-x/34)


def check():
    if not __debug__:
        raise RuntimeError("Keep assertions enabled")
    a,b = R('1.36957782714250'), R('1.36957782714251')
    e, E = exp_bounds(a)[0], exp_bounds(b)[1]
    assert 3 < e and (exp_bounds(a)[1]-1)*(exp_bounds(a)[1]-3) < 2*a
    assert (exp_bounds(b)[0]-1)*(exp_bounds(b)[0]-3) > 2*b
    lo, hi = R('.25421425926194'), R('.25421425926195')
    assert R(1,4) < lo < 1/E <= 1/e < hi < R(1,3)
    assert R('1.8364226510781') < a/(1-lo) < b/(1-hi) < R('1.8364226510783')
    c,C = R('.907'),R('.908')
    assert c < (8*lo**2-5*hi+1)/(5*hi-1) <= (8*hi**2-5*lo+1)/(5*lo-1) < C
    x,X = R('.895'),R('.896')
    assert x < (1-2*hi**2-3*hi)/(2*hi*(1-3*lo))
    assert (1-2*lo**2-3*lo)/(2*lo*(1-3*hi)) < X
    # Exact quartic at criticality, normalized by h'. Convexity of the cubic reduces this to the two endpoints.
    def quartic_lower_sign(f):
        return f**3+11*f*f-7*f+1
    assert max(quartic_lower_sign(f) for f in (R(1,4),R(1,3))) < 0
    # D'' certificate.
    assert 1/c-1 < R('.103') and 1/C-1 > R('.101')
    assert 1-2*X/c > R('-.99') and (2+2*x)/C-1 > R('3.174')
    assert R('1.5')/exp_bounds(R('.5'))[1] > C
    assert 1/(c*exp_bounds(R('.5'))[0]) < R('.669')
    assert 1/(C*exp_bounds(R('.75'))[1]) > R('.519')
    poly = list(map(R,['-.33','-.06','.319','.36','.22']))
    for n,t in enumerate(poly):
        y = (2**(n+3)-2+R('3.174'))/factorial(n+3)
        z = (2+X)*(2**(n+4)-2)/factorial(n+4)
        assert (n+1)*(n+2)*(y-z) >= t
    assert poly[1]+poly[2]>0
    assert sum(t*R('.5')**n for n,t in enumerate(poly)) > R('-.222')
    assert sum(t*R('.75')**n for n,t in enumerate(poly)) > 0
    for q,Q in ((R(0),R('.25')),(R('.25'),R('.519')),(R('.519'),R('.669'))):
        T = R('.103')*Q/(1-Q)
        lower = R(1,3)+(1-(1-q)**3/(1+q))/4
        margin = (2+2*x)*lower-R('.99')-4*X*T
        assert margin > 0
        if q==R('.519'):
            assert T < R('.21') and lower>R('.56')
            assert R('.101')*q*(1+q)/(1-q)**3 > R('.71')
            assert R('.71')*((2+2*x)*R('.56')-R('.99')-4*X*R('.21')) > R('.26')
    return {"W_star": ["1.36957782714250","1.36957782714251"],
            "lambda_star": ["1.8364226510781","1.8364226510783"],
            "alpha": [".895", ".896"], "c_star": [".907", ".908"]}


if __name__ == "__main__":
    print(json.dumps(check(),indent=2))
