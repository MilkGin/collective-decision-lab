"""Independent rational check of the new support cost in strengthen.md.

The unchanged two-message inequality is an input, checked in PR 1 by
lower_check.py:edge_certificate(). This script uses only the standard library.
"""
from fractions import Fraction as F
from functools import lru_cache
import json

A = F(251, 500)
Z = 1 - A
C = F(22, 25)
B = A/(C-F(1, 2))
D = F(7, 125)
M = F(164, 125)


@lru_cache(None)
def logbounds(x):
    """Bound -ln x using exact fractions and the integrated geometric series."""
    assert 0 < x <= 1
    if x == 1:
        return F(0), F(0)
    if x < F(1, 2):
        n = x.denominator.bit_length()-x.numerator.bit_length()
        if x * (2**n) > 1:
            n -= 1
        return tuple(n*u + v for u,v in zip(logbounds(F(1, 2)), logbounds(x * (2**n))))
    t = (1-x)/(1+x)
    y = t*t
    value = 0
    for j in reversed(range(1, 24, 2)):
        value = F(1, j) + y*value
    lower = 2*t*value
    return lower, lower + 2*t**25/(25*(1-y))


def base(s, i):
    return (A*i + B*(1-F(3, 4*2**s))
            - Z*(1+(min(s, F(241, 100)) if i else 1)))


def coefficient(s, d, i):
    return (B*s/2 + Z*d/2 + base(s,i)
            + D*(s == d == 1) - D*d*(s == 1 and d >= 3))


def check():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    k, K = logbounds(F(3, 4))
    l, L = logbounds(F(1, 2))
    assert 100*L < 241*k
    assert M+Z/K > F(3043077, 10**6)
    assert (B+Z)/2 > M*L
    assert B/4 >= Z/2 and 3*B/64 > D and Z > 2*D
    assert B*(1-C) < Z/2
    assert A-D > 0 and A-Z/2 > 0
    # Uniform remainder, then the long and unbalanced tails.
    assert B*(1-C)-2*Z > F(-11, 10)
    for s in (1, 2, 3):
        assert base(s,1)-B*(C-F(1, 2**(s+1))) > F(-11, 10)
    assert 3*Z-7*D > F(11, 10) and Z/2 > D and B > F(11, 10)
    for i in (0,1):
        assert base(32, i)-B*C*33/62 > -Z
    assert Z/2 + M*logbounds(F(64,79))[0] > Z
    assert M*logbounds(F(32,47))[0] > Z
    leaves = rectangles = deepest = 0
    for s in range(1, 32):
        a = F(1, 2**s)
        for d in range(1, s+6):
            for i in (0, 1):
                rectangles += 1
                cost = coefficient(s,d,i)
                todo = [(F(1, 2**d), F(1, 2**i), 0)]
                covered = 0
                while todo:
                    lo, hi, depth = todo.pop()
                    gam = (s+i)*(C-a*hi)*L/logbounds(a*hi)[0]
                    ell = logbounds(a+(1-a)*lo)[1]
                    if cost >= B*gam + M*ell:
                        covered += hi-lo
                        leaves += 1
                        deepest = max(deepest, depth)
                    else:
                        assert depth < 64 and lo < hi, (s,d,i,lo,hi)
                        mid = (lo+hi)/2
                        todo.extend(((lo,mid,depth+1),(mid,hi,depth+1)))
                assert covered == F(1, 2**i)-F(1, 2**d)
    return dict(integer_cases=rectangles, intervals=leaves, depth=deepest,
                coefficient_floor_millionths=int(10**6*(M+Z/K)))


if __name__ == "__main__":
    print(json.dumps(check(), sort_keys=True))
