"""Separate directed integer interval check for the three close comparisons.

Build stars from the labelled missing edges, then add one edge of a star
at a time. Reuse only the analytic cut estimate and parameter bounds in FOUR.md.
"""
from collections import Counter
from fractions import Fraction as Q
from math import comb

N = 500
S = 1 << 960


def types(omit):
    bad = [set() for i in range(N)]
    for i,j in omit:
        bad[i].add(j)
        bad[j].add(i)
    stars = Counter()
    for i in range(N):
        d = N-1-len(bad[i])
        special = tuple(sorted(len(bad[j]) for j in range(N)
                               if i!=j and bad[j] and j not in bad[i]))
        stars[d,special] += 1
    clocks = sum(mult*comb(d,2) for (d,_),mult in stars.items())
    return stars, clocks


A,u = types([(0,1),(2,3)])
B,v = types([(0,1),(0,2)])
assert v == u+1


def sum_stars(p,types):
    # Enclose p^j with downward and upward rounding.
    lo = [S]
    hi = [S]
    for _ in range(2*N):
        lo.append(lo[-1]*p.numerator//p.denominator)
        hi.append(-(-hi[-1]*p.numerator//p.denominator))
    # F(d,m) for d ordinary neighbours with external silence p^m.
    lower = [S]*(N+1)
    upper = [S]*(N+1)
    ordinary = []
    for d in range(N):
        ordinary.append((lower[:8],upper[:8]))
        # m=N-2+k. Adding a new incidence uses p^(m+d).
        new_lo, new_hi = [], []
        for k in range(N-d):
            new_lo.append(max(0,lower[k+1] + (-hi[N-2+k+d]*upper[k]//S)))
            new_hi.append(min(S,upper[k+1] - lo[N-2+k+d]*lower[k]//S))
        lower,upper = new_lo,new_hi

    def star(d,special,k=0):
        if not special:
            a,b = ordinary[d]
            return a[k],b[k]
        a,b = star(d-1,special[:-1],k+1)
        x,y = star(d-1,special[:-1],k)
        j = N-2+k+d-1-special[-1]
        return max(0,a+(-hi[j]*y//S)),min(S,b-lo[j]*x//S)

    lower = upper = 0
    for kind,mult in types.items():
        a,b = star(*kind)
        assert 0 <= a <= b <= S
        lower += mult*a
        upper += mult*b
    assert upper-lower < S//10**110
    return Q(lower,S),Q(upper,S)


def audit(p,cap,unit,left,right):
    a,b = sum_stars(p,A)
    l = sum_stars(p+(1-p)/v,B)[0]
    r = sum_stars(p+p*(1-p)/v,B)[1]
    # Different summation from four.py. Bound each power from above.
    z = p**(2*N-4)
    assert 1-z+(N-2)*(1-p)*z*z/(2*p*(1-z)) < cap < 1
    powers = [S]
    for _ in range(N*N//4):
        powers.append(-(-powers[-1]*cap.numerator//cap.denominator))
    err = Q(2*sum(comb(N,k)*powers[k*(N-k)-2] for k in range(2,N//2+1)), S)
    assert left*unit < l-b-err <= r-a+err < right*unit
    print(p, 'direct star recurrence agrees')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Assertions must be enabled.')
    audit(Q(2493,2500),Q(471,500),Q(1,10**18),8,9)
    audit(Q(499,500),Q(7,8),Q(1,10**34),-23,-22)
    audit(Q(1997,2000),Q(801,1000),Q(1,10**54),15,16)
