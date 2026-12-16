"""Certify continuous regular-tree windows by outward integer intervals.

See regular.md for the theorem, stationary identities and proof rules.
All coordinates are exact rationals or intervals. No external libraries.
"""
from functools import lru_cache
from fractions import Fraction
from math import prod
import json


P = 1 << 96


def ceil(a, b):
    return -((-a)//b)


@lru_cache(maxsize=2**14)
def series(x):
    """Lower bound for -P log(x/P), P/2 <= x <= P, loss below 400 units."""
    assert P//2 <= x <= P
    t = (P-x)*P//(P+x)
    t2 = t*t//P
    v = t
    total = 0
    for j in range(1, 65, 2):
        total += v//j
        v = v*t2//P
    return 2*total


@lru_cache(maxsize=2**16)
def neglog(x):
    assert 0 < x <= P
    k = P.bit_length()-x.bit_length()
    if (x << k) > P:
        k -= 1
    return k*series(P//2)+series(x << k)


ERR = 400*P.bit_length()


class I:
    """Closed interval [lo/P, hi/P]. All operations round outwards."""
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi=None):
        self.lo = lo
        self.hi = lo if hi is None else hi
        assert self.lo <= self.hi

    def __add__(a, b):
        return I(a.lo+b.lo, a.hi+b.hi)

    def __sub__(a, b):
        return I(a.lo-b.hi, a.hi-b.lo)

    def __mul__(a, b):
        if a.lo >= 0 and b.lo >= 0:
            return I(a.lo*b.lo//P, ceil(a.hi*b.hi, P))
        u = (a.lo*b.lo, a.lo*b.hi, a.hi*b.lo, a.hi*b.hi)
        return I(min(u)//P, ceil(max(u), P))

    def __truediv__(a, b):
        assert b.lo > 0
        return I(a.lo*P//(b.hi if a.lo >= 0 else b.lo),
                 ceil(a.hi*P, b.lo if a.hi >= 0 else b.hi))

    def neglog(self):
        return I(neglog(self.hi), neglog(self.lo)+ERR)

    def magnitude(self):
        return max(abs(self.lo), abs(self.hi))

    def union(self, other):
        return I(min(self.lo, other.lo), max(self.hi, other.hi))

    def decimal_bounds(self, n=15):
        return [self.lo*10**n//P, ceil(self.hi*10**n, P)]


ONE, TWO = I(P), I(2*P)


@lru_cache(maxsize=2048)
def root(p, d):
    """Enclose the unique root of p*(1+...+z^(d-2))=1 below one."""
    a, b = p.numerator, p.denominator
    assert 0 < a < b < a*(d-1) and d >= 3
    lo, hi = 0, P
    while hi-lo > 1:
        x = (lo+hi)//2
        if a*(P**(d-1)-x**(d-1)) < b*P**(d-2)*(P-x):
            lo = x
        else:
            hi = x
    return I(lo, hi)


@lru_cache(maxsize=4096)
def endpoint(d, value):
    z = root(value, d)
    p = I((P*value)//1, -((-P*value)//1))
    y = prod([z]*(d-1), start=ONE)
    f = y*z
    D = I(d*P)
    q = p*prod([z]*(d-2), start=ONE)
    h = f/(ONE-D*q/(ONE+q))
    c = f+h*f.neglog()
    cap = TWO*(c-f)/D
    assert 0 < f.lo <= f.hi < c.lo <= c.hi < P
    assert f.neglog().lo > P
    return p, y, f, c, cap


@lru_cache(maxsize=8192)
def parameters(d, left, right):
    # The center, failure, intercept parameter c and cap all decrease in p.
    a, b = endpoint(d, left), endpoint(d, right)
    return tuple(x.union(y) for x, y in zip(a, b))


def coarse(x, f, c):
    """Upper bound on (c−f)_+ (-log x)/(-log f) in fixed point."""
    if f.lo >= c.hi or f.hi == 0:
        return 0
    if f.hi == P or neglog(f.hi) == 0:
        return c.hi-f.lo
    return min(c.hi-f.lo, ceil((c.hi-f.lo)*(neglog(x.lo)+ERR), neglog(f.hi)))


def derivatives(f, c):
    L = f.neglog()
    h = (c-f)/L
    hp = (h/f-ONE)/L
    hpp = (hp+hp-h/f)/f/L
    return h, hp, hpp


def hessian(s, t, p, c, mixed=False):
    """Hessian in (s,t), optionally with the gradient's two parameter columns."""
    x, y = ONE-p*(ONE-s), ONE-p*(ONE-t)
    f, g = x*t, y*s
    if not (f.lo > 0 and g.lo > 0 and max(f.hi,g.hi) < c.lo):
        return None
    a, b = x.neglog(), y.neglog()
    h, u, U = derivatives(f, c)
    k, v, V = derivatives(g, c)
    dx, dy = p/x, p/y
    ps, pt = p*s, p*t
    ss = a*U*pt*pt - TWO*dx*u*pt + h*dx*dx + b*V*y*y
    tt = b*V*ps*ps - TWO*dy*v*ps + k*dy*dy + a*U*x*x
    st = a*U*pt*x + b*V*ps*y + p*((a-ONE)*u+(b-ONE)*v)
    if not mixed:
        return ss, tt, st
    # Treat p and c as independent throughout their enclosing rectangle.
    X, Y = s-ONE, t-ONE
    F, G = X*t, Y*s
    A, B = (ONE-s)/x, (ONE-t)/y
    sp = (A*u+a*U*F)*pt + a*u*t - u*F*dx - h/x/x + (B*v+b*V*G)*y + b*v*Y
    tp = (B*v+b*V*G)*ps + b*v*s - v*G*dy - k/y/y + (A*u+a*U*F)*x + a*u*X
    L, M = f.neglog(), g.neglog()
    W, Z = a/f/L/L, b/g/M/M
    sc = W*pt-dx/L+Z*y
    tc = Z*ps-dy/M+W*x
    return ss, tt, st, sp, tp, sc, tc


def signed(v):
    return v.lo > 0 or v.hi < 0


def mid(x):
    return I((x.lo+x.hi)//2)


def grad(s, t, p, c):
    x, y = ONE-p*(ONE-s), ONE-p*(ONE-t)
    f, g = x*t, y*s
    a, b = x.neglog(), y.neglog()
    L, M = f.neglog(), g.neglog()
    h, k = (c-f)/L, (c-g)/M
    u, v = (h/f-ONE)/L, (k/g-ONE)/M
    return a*u*p*t-h*p/x+b*v*y, b*v*p*s-k*p/y+a*u*x


def exclude(s, t, p, c):
    """Mean-value test on fixed linear combinations of the two partials."""
    ss, tt, st, sp, tp, sc, tc = hessian(s, t, p, c, mixed=True)
    S, T, R, C = mid(s), mid(t), mid(p), mid(c)
    ds, dt, dp, dc = s-S, t-T, p-R, c-C
    gs, gt = grad(S, T, R, C)
    if signed(gs+ss*ds+st*dt+sp*dp+sc*dc) or signed(gt+st*ds+tt*dt+tp*dp+tc*dc):
        return True
    # Two rows of a fixed adjugate. The test is valid for arbitrary
    # constant weights, even when the Hessian could be singular.
    for m, n in ((mid(tt), I(0)-mid(st)), (I(0)-mid(st), mid(ss))):
        value = (m*gs+n*gt + (m*ss+n*st)*ds + (m*st+n*tt)*dt
                 + (m*sp+n*tp)*dp + (m*sc+n*tc)*dc)
        if signed(value):
            return True
    return False


def classify(s, t, p, center, fstar, c, cap):
    """Retire by value, nonzero partial, or concavity on the box hull."""
    x, y = ONE-p*(ONE-s), ONE-p*(ONE-t)
    f, g = x*t, y*s
    if coarse(x, f, c)+coarse(y, g, c) < cap.lo:
        return 1
    if min(f.lo, g.lo) == 0 or max(s.hi, t.hi) >= P or max(f.hi, g.hi) >= c.lo:
        return 0
    a, b = x.neglog(), y.neglog()
    U, V = s.neglog(), t.neglog()
    L, M = a+V, b+U
    h, k = (c-f)/L, (c-g)/M
    if signed(b*(k-g)/s/M-p*(V*h+a*f)/x/L) or signed(a*(h-f)/t/L-p*(U*k+b*g)/y/M):
        return 2
    if exclude(s, t, p, c):
        return 2
    H = hessian(s.union(center), t.union(center), p, c)
    if H is not None:
        ss, tt, st = H
        if ss.hi < 0 and tt.hi < 0 and ss.hi*tt.hi > st.magnitude()**2:
            return 3
    return 0


def check_case(d, left, right=None, ratio=3):
    """Cover the whole p interval and both orientations of each message pair."""
    left = Fraction(left)
    right = left if right is None else Fraction(right)
    assert left <= right and ratio > 0
    todo = [(0, P, 0, P, left, right, 0)]
    depth = volume = 0
    counts = [0]*4
    while todo:
        i, j, k, l, pa, pb, n = todo.pop()
        depth = max(depth, n)
        assert n <= 48 and i <= k and j-i == l-k > 0
        if (pb-pa)*ratio*P > j-i:
            pm = (pa+pb)/2
            todo.extend(((i, j, k, l, pa, pm, n+1), (i, j, k, l, pm, pb, n+1)))
            continue
        kind = classify(I(i, j), I(k, l), *parameters(d, pa, pb))
        if not kind:
            a, b = (i+j)//2, (k+l)//2
            for x, y in ((i, a), (a, j)):
                for u, v in ((k, b), (b, l)):
                    # Retain one of each pair related by (s,t) -> (t,s).
                    if x <= u:
                        todo.append((x, y, u, v, pa, pb, n+1))
            continue
        counts[kind] += 1
        volume += (j-i)*(l-k)*(1 if i == k else 2)*(pb-pa if pb != pa else 1)
    assert volume == P**2*(right-left if right != left else 1) and counts[3]
    result = dict(d=d, p=[str(left), str(right)], depth=depth,
                  direct=counts[1], gradient=counts[2], hessian=counts[3])
    if left == right:
        _, _, f, _, cap = endpoint(d, left)
        result.update(success_1e15=(ONE-f).decimal_bounds(), charge_1e15=cap.decimal_bounds())
    return result


def curvature_check():
    """Change of sign, not a claim about a unique or global phase boundary."""
    result = {}
    for value, positive in (("0.511456", True), ("0.511457", False)):
        p, y, _, c, _ = endpoint(4, Fraction(value))
        ss, tt, st = hessian(y, y, p, c)
        eigen = ss-st
        assert (eigen.lo > 0 if positive else eigen.hi < 0)
        result[value] = eigen.decimal_bounds()
    return result


def check():
    if not __debug__:
        raise RuntimeError("Enable assertions before verifying.")
    # Tail bound for 2*atanh(t), 0 <= t <= 1/3, from exponent 65 onward.
    assert 9*P < 4*65*3**65
    controls = curvature_check()
    # Extra point runs report decimal enclosures at selected parameters.
    runs = [check_case(d, "0.5") for d in range(5, 9)]
    runs += [check_case(3, "0.70"), check_case(4, "0.512")]
    windows = [(3, "0.699", "0.85"), (4, "0.5115", "0.75"),
               (5, "0.402", "0.66"), (6, "0.331", "0.61"),
               (7, "0.281", "0.56"), (8, "0.244", "0.55")]
    runs += [check_case(*window) for window in windows]
    return dict(curvature_1e15=controls, windows=runs)


if __name__ == "__main__":
    print(json.dumps(check(), sort_keys=True, indent=2))
