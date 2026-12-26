"""Rational enclosures for the compact part of DENSE.md. No floating point."""
from fractions import Fraction as Q
from functools import cache

N = 500


@cache
def exp_negative(x):
    """For 0 <= x <= 10, bound exp(-x) via exp(x/10)."""
    assert 0 <= x <= 10
    term = value = Q(1)
    for j in range(1, 14):
        term *= x/(10*j)
        value += term
    tail = term*x/(10*14)*Q(15,14)
    scale = 10**10
    def floor(v):
        return Q((scale*v.numerator)//v.denominator, scale)
    return floor((value+tail)**-10), floor(value**-10)+Q(1,scale)


def check(i):
    a, b = Q(i,1000), Q(i+1,1000)
    h = 1-exp_negative(Q(199,100)*a)[1]
    f = max(Q(3,20),h)
    cap = 1-exp_negative(2*b)[0] + Q(101,200)*b*exp_negative(Q(199,50)*a)[1]/h
    cap = Q(-(-cap.numerator*10**8//cap.denominator), 10**8)
    assert 0 < cap < Q(95,100)
    assert exp_negative(1/(2*b))[1] < Q(9,10)*f
    assert 7*b/12 < Q(9,10)*f
    assert Q(27,256)/exp_negative(22*b/N)[0] < Q(9,10)*f
    assert exp_negative(Q(199,100)*a)[1] < 1-7*b/12
    assert a*exp_negative(2*b+1)[0] > Q(16,1000)
    assert cap**2/f < Q(95,100)
    # 2U <= (1-1/100)^(-1) n^2 cap^(2n-6).
    assert N*cap**(N//2-2) < Q(1,100)
    assert 4000*100*N**3*cap**(2*N-6) < 99*f**N
    return cap**(2*N-6)/f**N


def constants():
    assert Q(501,500)**3*Q(95,100) < 1
    assert Q(501,500)**2*Q(95,100) < 1
    assert 9*N**2*10**5*Q(9,10)**(N-3) < Q(3,20)**3
    assert Q(501,500)**2*Q(9,10) < 1
    # Y, r, b2 and powers of r on the compact central set.
    assert Q(101,100)*Q(12,7) < Q(174,100)
    assert Q(202,100)*Q(12,7) < Q(35,10)
    assert Q(174,100)**2/Q(996,1000)**2 < Q(31,10)
    assert exp_negative(Q(175,100))[0] > Q(17,100)
    assert 2*Q(992,1000)**2-Q(174,100) > Q(22,100)
    assert 2*Q(17,100)*Q(99,100)*Q(22,100)*Q(16,1000) > Q(1,1000)
    # Integration on [-.22,-.20] when f=3/20.
    assert exp_negative(Q(199,1000))[1] < Q(85,100)
    assert 1-exp_negative(Q(199,2000)+Q(1,5))[1] > Q(1,4)
    assert Q(1,4)*exp_negative(Q(441,1000))[0] > Q(3,20)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions must be enabled.')
    constants()
    worst = max(range(50,1400), key=check)
    print('All 1350 rational intervals passed. Largest bound on',
          (worst, worst+1), '/ 1000.')
