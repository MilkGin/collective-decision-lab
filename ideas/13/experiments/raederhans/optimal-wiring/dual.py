"""Degree-four optimum on a closed probability interval.

Integer certificate. See dual.md for the inequalities, especially the
separate central Hessian check and trilinear interpolation error bounds.
"""
from functools import lru_cache
from math import isqrt
import json
from dtable import P0, C, CP, ROWS

P = 10**24
A, B = P0*10**16, 5115*10**20
KNOTS = tuple(t[0]*10**21 for t in ROWS)
KMIN, KMAX = 124*10**21, 138*10**21
CUT = 45*10**22
ERR = 40000


def up(a, b):
    return -((-a)//b)


@lru_cache(2**16)
def series(x):
    assert P//2 <= x <= P
    t = P*(P-x)//(P+x)
    tt = t*t//P
    v, total = t, 0
    for j in range(1, 65, 2):
        total += v//j
        v = v*tt//P
    return 2*total


@lru_cache(2**17)
def log_lo(x):
    assert 0 < x <= P
    k = P.bit_length()-x.bit_length()
    if (x << k) > P:
        k -= 1
    assert 0 <= k <= 80
    return k*series(P//2)+series(x << k)


def intercept(p):
    # c = C/10^8 + CP/10^6 * (p - midpoint)
    a = C*10**16 + CP*(2*p-A-B)//(2*10**6)
    return a, a+1


@lru_cache(8192)
def parameters(p):
    # Enclose F=z^4 and H=F(1+q)/(1-3q).
    z = (isqrt((4*P-3*p)*P**2//p)-P)//2
    f, g = z**4//P**3, up((z+1)**4, P**3)
    u, v = p*z*z//P**2, up(p*(z+1)**2, P**2)
    assert 3*v < P
    return f, g, f*(P+u)//(P-3*u), up(g*(P+v), P-3*v)


@lru_cache(2**15)
def knot(i, p):
    w = [x*10**16 for x in ROWS[i][1:]]
    v = w.copy()
    if not w[1]:
        f, g, h, j = parameters(p)
        w[1] = h + 7*(f-KNOTS[i])//20
        v[1] = j + up(7*(g-KNOTS[i]), 20)
    return w, v


@lru_cache(2**16)
def coeff(i, f, p):
    a, b = KNOTS[i:i+2]
    assert a <= f <= b
    l, u = knot(i, p)
    m, v = knot(i+1, p)
    return tuple(((x*(b-f)+y*(f-a))//(b-a), up(z*(b-f)+t*(f-a), b-a))
                 for x, y, z, t in zip(l, m, u, v))


def log_message(f, g, pa, pb):
    # Lower bound on x by enclosing its numerator and denominator.
    r, R = P-pb, P-pa
    h = pa if g >= f else pb
    D = r**4 + 2*pa*r*r*(f+g)+pa*pa*(g-f)**2
    x = (r*r+h*(g-f)+isqrt(D))//(2*R)
    return log_lo(min(P, max(r, x)))+ERR


def charge(i, f, F, a, pa, pb):
    """Upper endpoints with f_site in [f,F], -log x <= a, p in [pa,pb].
    Returns (all degrees, all degrees except four) in the modified band.
    """
    c = max(intercept(pa)[1], intercept(pb)[1])
    if i < 0:
        if f >= c or F == 0:
            return 0, 0
        if F >= c:
            return c-f, c-f
        L = log_lo(F)
        val = up((c-f)*min(a,L), L)
        return val, val
    L = log_lo(F)
    b = no4 = -P
    l, u = coeff(i, f, pb), coeff(i, F, pa)
    if f == F and pa == pb:
        v, w = l, u
    else:
        v, w = coeff(i, F, pb), coeff(i, f, pa)
    for d in range(3 if KNOTS[i] >= 115*10**21 else 4, 8):
        j = d-3
        lo = min(l[j][0],v[j][0])
        hi = max(u[j][1],w[j][1])
        bound = up((c-f)*P+d*a*hi-L*lo, P*d)
        if d == 7:
            bound = max(bound, up(a*hi,P))  # 1/d -> 0
        if d != 4:
            no4 = max(no4, bound)
        b = max(b, bound)
    return b, no4


@lru_cache(2**17)
def corner(i, j, f, g, p, central):
    h = charge(i, f, f, log_message(f,g,p,p), p, p)
    k = charge(j, g, g, log_message(g,f,p,p), p, p)
    value = max(h[0]+k[1],h[1]+k[0]) if central else h[0]+k[0]
    return value - (intercept(p)[0]-parameters(p)[1])//2


@lru_cache(2**15)
def curvature(i, f, h):
    """Upper bound on minus the pure f derivative of order two."""
    if i < 0:
        L = log_lo(h)
        return 8+3*P//L+2*P**4//(f*f*L*L)
    a, b = KNOTS[i:i+2]
    s = max(max(0, x-y) for x,y in zip(knot(i,A)[1], knot(i+1,B)[0]))
    return 4+P**2//(6*f*f)+up(2*s*(6*f+2*P), (b-a)*5*f)


def cover():
    cuts = (0,*KNOTS,CUT,P)
    spans = [(a,b,i if 0 <= i < len(KNOTS)-1 else -1)
             for i,(a,b) in enumerate(zip(cuts,cuts[1:]),-1)]
    todo = [(x,y,i,u,v,j,A,B,0,1 if x==u else 2)
            for x,y,i in spans for u,v,j in spans if x>=u]
    volume = coarse = interp = depth = 0
    while todo:
        x,y,i,u,v,j,a,b,d,m = todo.pop()
        assert d <= 56 and x < y and u < v and a < b, (x,y,i,u,v,j,a,b)
        depth = max(depth,d)
        lower_cap = (min(intercept(a)[0],intercept(b)[0])-parameters(a)[1])//2
        if (charge(i,x,y,log_message(y,u,a,b),a,b)[0] +
                charge(j,u,v,log_message(v,x,a,b),a,b)[0] < lower_cap):
            coarse += 1
            volume += (y-x)*(v-u)*(b-a)*m
            continue

        if min(x,u) > 0 and max(y,v) <= CUT:
            # On the central square only the 4,4 pair is discharged by hand.
            central = min(x,u) >= KMIN and max(y,v) <= KMAX
            E = (curvature(i,x,y)*(y-x)**2, curvature(j,u,v)*(v-u)**2, 1000*(b-a)**2)
            if all(8*P*corner(i,j,f,g,p,central)+sum(E)<0
                   for f in (x,y) for g in (u,v) for p in (a,b)):
                interp += 1
                volume += (y-x)*(v-u)*(b-a)*m
                continue
            # Bisect the term with greatest interpolation cost.
            axis = E.index(max(E))
        else:
            # Direct bounds only for clipped and boundary cells.
            widths = (y-x,v-u,4*(b-a))
            axis = widths.index(max(widths))
        if axis == 0:
            z = (x+y)//2
            todo.extend(((x,z,i,u,v,j,a,b,d+1,m),(z,y,i,u,v,j,a,b,d+1,m)))
        elif axis == 1:
            z = (u+v)//2
            todo.extend(((x,y,i,u,z,j,a,b,d+1,m),(x,y,i,z,v,j,a,b,d+1,m)))
        else:
            z = (a+b)//2
            todo.extend(((x,y,i,u,v,j,a,z,d+1,m),(x,y,i,u,v,j,z,b,d+1,m)))
    assert volume == P**2*(B-A)
    return dict(coarse=coarse, interpolation=interp, max_depth=depth)


def check():
    if not __debug__:
        raise RuntimeError("Enable assertions before verifying.")
    assert 9*P < 4*65*3**65
    assert 508*10**21 <= A < B <= 512*10**21
    assert abs(CP) < 10**6 and all(len(row)==6 for row in ROWS)
    assert (P0,C,CP) == (50870000,81948146,-59203)
    assert KNOTS[0]==35*10**21 and KNOTS[-1]==238*10**21
    assert KMIN in KNOTS and KMAX in KNOTS and 115*10**21 in KNOTS
    assert all(x<y for x,y in zip(KNOTS,KNOTS[1:]))
    assert (P-B)**3 > 115*10**21*P**2 and (P-B)**2 > KNOTS[-1]*P
    for p in (A,B):
        c,d=intercept(p)
        assert 8*P//10 < c < d < 85*P//100
        for i,t in enumerate(KNOTS):
            assert (ROWS[i][2]==0) == (KMIN<=t<=KMAX)
            l,u = knot(i,p)
            assert min(l)>0 and max(u)<P//2
    return dict(p_1e8=[P0,51150000],cover=cover())


if __name__ == '__main__':
    print(json.dumps(check(), sort_keys=True, indent=2))
