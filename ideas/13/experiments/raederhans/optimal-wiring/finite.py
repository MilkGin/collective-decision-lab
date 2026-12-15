"""A finite two-cone certificate, at the same cutoff as the asymptotic result.

No graph is explicitly materialized. See finite.md for the vertex counts,
edge independence and the cutoffs making the inequalities valid.
"""
from fractions import Fraction as F
from math import isqrt


def log_interval(num, den):
    """No external functions or floating point. Use the first 100 odd terms."""
    r = F(num - den, num + den)
    assert 0 < r < 1
    low = 2*sum(r**j/j for j in range(1, 201, 2))
    return low, low + 2*r**201/(201*(1-r*r))


def check():
    if not __debug__:
        raise ValueError("Run with Python assertions enabled")
    s, d, M = 10**11, 240942083966, 9885167401
    b = 2*(d+6)
    n = b*(1+M)
    ell = 1 + isqrt(n-1)
    lo_k, hi_k = log_interval(2, 1)
    lo_j, _ = log_interval(4, 3)
    lo_L, _ = log_interval(262144, 30791)
    assert d*lo_j >= s*hi_k
    assert min(d-6*M, n-1, s, ell) >= 1000
    eps = F(3, 4)**1000
    # In the small type, L = -ln(a + t - a*t), B = -E(5,6).
    a, t = F(1, 32), F(3, 4)**6/2
    assert a+t-a*t == F(30791, 262144)
    B = 1+3*a*t+(F(7, 2)-a)/128
    assert B == F(271435, 262144)
    cost = (7*M + d+1 + 7*(F(7, 2)*M+1+F(s, 2)) + 1+F(d, 3))*eps
    lower = b*(F(d, 4)-F(s, 2)-M*B-cost) - F(3, 2)*(16+4*ell)
    upper = (9*M+F(3*d, 2))/(M*lo_L+(s-1)*lo_k)
    assert lower > 10**12
    assert upper < F("4.97736802288")
    order = b*(2+2*s+d+18*M)+17+4*ell
    rank = b*(9*M + 3*d//2)
    return dict(s=s, d=d, M=M, order=order, rank=rank, floor_surplus=int(lower),
                ratio_ceiling_trillionths=1+int(upper*10**12))


if __name__ == "__main__":
    print(check())
