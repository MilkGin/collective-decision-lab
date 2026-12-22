"""Exact brackets for target reliability. Output is the checked CSV on stdout."""
from fractions import Fraction
import json
from pathlib import Path

SCALE = 1 << 52


def at(poly, k):
    """Horner at k/2^52. Only the return division uses Fraction."""
    x = poly[-1]
    for j, a in enumerate(reversed(poly[:-1]), 1):
        x = x*k + (a << (52*j))
    return Fraction(x, SCALE**(len(poly)-1))


def invert(poly, r):
    lo, hi = 0, SCALE
    while lo+1 < hi:
        mid = (lo+hi)//2
        if at(poly, mid) < r:
            lo = mid
        else:
            hi = mid
    assert at(poly, lo) < r <= at(poly, hi)
    return lo, hi


def rounded(lo, hi, digits=10):
    """Verify that the entire enclosing interval rounds to the same decimal."""
    base = 10**digits
    assert lo <= hi and round(base*lo) == round(base*hi)
    z = round(base*lo)
    return ('-' if z < 0 else '') + f'{abs(z)//base}.{abs(z)%base:0{digits}d}'


def rows():
    for n in range(9,15):
        data = json.loads((Path(__file__).resolve().parents[1]/'finite'/f'n{n}.json').read_text())
        a, b = data['matching'], data['adjacent']
        u, v = len(a)-1, len(b)-1
        assert data['n'] == n and v == u+1 and sum(a) == sum(b) == 1
        for r in map(Fraction, ['0.9', '0.99', '0.999']):
            x, y = invert(a, r)
            s, t = invert(b, r)
            lo, hi = at(b, x), at(b, y)
            assert y < s and hi < r
            # The larger tolerable intensity has the smaller value of exp(-Lambda).
            if y**u * SCALE < s**v:
                better = 'A'
            else:
                assert t**v < x**u * SCALE
                better = 'B'
            yield (str(n), rounded(r,r,3),
                   rounded(Fraction(x,SCALE),Fraction(y,SCALE)),
                   rounded(Fraction(s,SCALE),Fraction(t,SCALE)),
                   rounded(Fraction(s-y,SCALE),Fraction(t-x,SCALE)),
                   rounded(lo-r,hi-r), rounded(1-r,1-r,3), rounded(1-hi,1-lo),
                   better)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    print('n,target,p_A,p_B,p_B_minus_p_A,R_B_at_p_A_minus_target,fail_A_at_p_A,fail_B_at_p_A,greater_total_intensity_tolerance')
    for row in rows():
        print(','.join(row))
