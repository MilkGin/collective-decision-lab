"""Integer certificate for four or more changes under equal total shock rate.

No libraries beyond Python 3.10. Run with assertions on. See FOUR.md.
S means expected number of isolated vertices. Delta = R_A - R_B.
"""
from fractions import Fraction as Q
from math import comb
from collections import Counter
from functools import cache

N = 500
U = N * comb(N-1, 2) - 4*(N-2)
V = U+1
SCALE = 10**250


def isolated(d, ones, twos):
    """Polynomial for isolating a vertex of degree d.

    Of its neighbours, ones lack one edge and twos lack two edges.
    """
    out = Counter()
    ordinary = d-ones-twos
    for i in range(ones+1):
        for j in range(twos+1):
            for k in range(ordinary+1):
                size = i+j+k
                power = size*(d+N-3) - i - 2*j - comb(size, 2)
                assert power >= 0
                out[power] += ((-1)**size * comb(ordinary,k)
                               * comb(ones,i) * comb(twos,j))
    assert out[0] == 1 and sum(out.values()) == 0
    return out


def total(*classes):
    out = Counter()
    assert sum(c[0] for c in classes) == N
    for count, d, ones, twos in classes:
        for exponent, coeff in isolated(d, ones, twos).items():
            out[exponent] += count*coeff
    return out


A = total((N-4,N-1,4,0), (4,N-2,2,0))
B = total((N-3,N-1,2,1), (2,N-2,1,0), (1,N-3,0,0))


def enclose(poly, p):
    """Termwise bounds. A rounded power has error at most 2k units."""
    assert 0 < p < 1

    @cache
    def low(k):
        if k == 0:
            return SCALE
        if k == 1:
            return p.numerator*SCALE//p.denominator
        h = k//2
        return low(h)*low(k-h)//SCALE

    x = sum(c*low(k) for k,c in poly.items())
    error = sum(2*k*abs(c) for k,c in poly.items())
    low.cache_clear()
    return Q(x-error, SCALE), Q(x+error, SCALE)


def cuts(p, cap):
    """A common upper bound on non-singleton cuts in either host."""
    z = p**(2*N-4)
    b = 1-z + (N-2)*(1-p)*z**2/(2*p*(1-z))
    assert 0 < b < cap < 1
    poly = {k*(N-k)-2: comb(N,k) for k in range(2,N//2+1)}
    return enclose(poly,cap)[1]


def point(p, cap, allowance, digits, left, right):
    # p_B=p**(1-1/V). Tangent and chord bounds on the exponential.
    lo = p*(1+(1-p)/V)
    hi = p+(1-p)/V
    assert p < lo < hi < 1
    sa0, sa1 = enclose(A, p)
    sb0 = enclose(B, hi)[0]
    sb1 = enclose(B, lo)[1]
    assert min(sa0, sb0) > 0
    err = 2*cuts(p,cap)
    assert err < allowance
    lower = sb0-sa1-err
    upper = sb1-sa0+err
    assert left*Q(1,10**digits) < lower <= upper < right*Q(1,10**digits)
    assert left*right > 0
    # Control at the original common per-pair rate, without rescaling.
    common_lower = enclose(B,p)[0]-sa1-err
    assert common_lower > 0
    print(f'p_A={p}  {left} < 10^{digits} Delta < {right}  '
          f'cut error < {allowance}  original: A')


def trees():
    """Check the elementary bounds used at small p and at 1/2."""
    n = N
    L = n-2
    e0 = 3*comb(n-1,2)-4
    assert n**L < 2**(5000*(V-e0)//V)
    assert n**3 < 2**(L-2)
    assert n**2*2**3 <= 2**(L//2)
    assert 2*n**5*2**4 <= 2**L
    assert n**6 <= 2**L and L >= 12
    assert 2*n**2 <= 2**(2*n-8)
    assert (n-3)*(n-4) > 20*n
    print('Small p (2^-5000): A. Midpoint (1/2): B.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions must be enabled.')
    print(f'n={N}, shock counts {U} and {V}')
    trees()
    point(Q('0.9972'), Q('.942'), Q(5,10**21), 18, 8, 9)
    point(Q('0.9980'), Q('.875'), Q(6,10**53), 34, -23, -22)
    point(Q('0.9985'), Q('.801'), Q(5,10**91), 54, 15, 16)
    print('Equal total rate, s=1: A, B, A, B, A. At least four reversals.')
