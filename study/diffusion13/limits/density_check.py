"""Integer certificate for the two-variable edge inequality in density.tex.

All logarithms below are *negative* natural logarithms. Unit P represents 1.
No floating point, sampled grid, or external numerical library is used.
"""
from fractions import Fraction as F
from functools import lru_cache

P = 10**6 * 2**40
C = 82 * P // 100
HIGH = (855208 * P // 10**6 - P + C) // 2
LOW = HIGH - P // 10**6
ERR = 10000


def series(x):
    """Return a lower bound for -P ln(x/P), error less than 200."""
    assert P // 2 <= x <= P
    t = P * (P-x) // (P+x)
    z = t*t // P
    v = t
    total = 0
    for j in range(1, 45, 2):
        total += v // j
        v = v*z // P
    return 2*total


LOG_TWO = series(P // 2)
assert P*9 < 4*45*3**45  # arctanh tail after order 43 is below one unit


@lru_cache(None)
def log_lo(x):
    """Lower bound in units of 1/P. Adding ERR gives an upper bound."""
    assert 0 < x <= P
    k = P.bit_length() - x.bit_length()
    if x << k > P:
        k -= 1
    assert 0 <= k < 49
    return k*LOG_TWO + series(x << k)


def failure(x, y):
    """Compute x*(2y-1) exactly for a corner of a dyadic square."""
    f, rem = divmod(x*(2*y-P), P)
    assert rem == 0
    return f


@lru_cache(None)
def corner(x, y):
    """Rounded-up Q at corners of interior squares, in units of 1/P."""
    f, g = failure(x, y), failure(y, x)
    assert 0 < f < C and 0 < g < C
    return (2 + (C-f)*(log_lo(x)+ERR)//log_lo(f)
            + (C-g)*(log_lo(y)+ERR)//log_lo(g))


def coarse(x, y, w):
    """One side of Q. Handles f=0 and f>=c without taking invalid logs."""
    f, a = failure(x, y), failure(x+w, y+w)
    if f >= C:
        return 0
    if a >= C:
        return C-f  # f <= x, so (-ln x)/(-ln f) <= 1
    return 1 + (C-f)*(log_lo(x)+ERR)//log_lo(a)


def curvature(x, y, w):
    """Sum of upper bounds for the two pure negative second derivatives.

    This bound is unscaled, for the first summand only. Two integer divisions
    are rounded upwards. The other summand uses the transposed square.
    """
    f, a = failure(x, y), failure(x+w, y+w)
    if not f or a >= C:
        return None
    ll, hh = log_lo(a), log_lo(f)+ERR
    t = max(0, (C+a)*hh - 2*(C-a)*P)
    n1 = (log_lo(x)+ERR)*t*(P**2*f*f+4*x*x*(x+w)**2)
    n2 = 2*max(0, (C-f)*P-f*ll)*P**2
    return 2 + n1//(x*x*f*f*ll**3) + n2//(x*x*ll**2)


def special(x, y, w):
    """Force f>0.13>g, x^4<f<x^3 and y^6<g<y^5 on the whole box."""
    a, b = 2*y-P, 2*x-P
    return (x*a > P**2*13//100 > (y+w)*(b+2*w)
            and (x+w)**3 < P**2*a and x*x > P*(a+2*w)
            and (y+w)**5 < P**4*b and y**4 > P**3*(b+2*w))


def cover():
    stack = [(P//2, P//2, P//2, 0)]
    easy = curved = high = area = depth = 0
    while stack:
        x, y, w, d = stack.pop()
        if x > y:  # reflection covers this square
            continue
        limit = HIGH if special(x, y, w) else LOW
        if coarse(x, y, w)+coarse(y, x, w) <= limit:
            easy += 1
        else:
            t, u = curvature(x, y, w), curvature(y, x, w)
            if t is not None and u is not None:
                q = max(corner(x+i, y+j) for i in (0, w) for j in (0, w))
                if 8*(limit-q)*P >= (t+u)*w*w:
                    curved += 1
                else:
                    t = None
            if t is None or u is None:
                assert d < 20 and w % 2 == 0
                b = w//2
                stack.extend((x+i, y+j, b, d+1) for i in (0, b) for j in (0, b))
                continue
        high += limit == HIGH
        area += w*w*(1 if x == y else 2)
        depth = max(depth, d)
    assert area == P*P//4
    return dict(coarse=easy, interpolation=curved, special=high, max_depth=depth)


def check():
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled.")
    boxes = cover()
    # A rational supersolution for the failure messages of a (3,6) cover.
    x, y = F(56150763, 10**8), F(65764541, 10**8)
    assert (1+y**5)/2 <= x and (1+x**2)/2 <= y
    lower = 1-(2*x**3+y**6)/3
    upper = 1-F(C, P)+2*F(HIGH, P)-F(HIGH-LOW, 2*P)
    assert F(85500772, 10**8) < lower < upper == F(85520750, 10**8)
    assert upper-lower < F(1, 5000)
    # The positive root of z^2+z-1 is greater than 0.61803.
    z = F(61803, 100000)
    assert z*z+z < 1 and 1-z**4 < F(855, 1000) < lower
    return dict(cover=boxes, supersolution=[str(x), str(y)],
                achieved_bound=str(lower), lower_strict="0.85500772",
                upper="0.85520750", width_less_than="1/5000")


if __name__ == "__main__":
    import json
    print(json.dumps(check(), indent=2, sort_keys=True))
