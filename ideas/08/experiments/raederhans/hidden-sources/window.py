"""Check the second window with Python 3.10+. New search nodes use NumPy and SciPy.

window.csv contains witnesses. Positions are in thousandths. Paired shifts
carry masses in billionths. Forecast levels are in millionths on successive
0.05-wide cells starting at h-6.5. All comparisons use exact arithmetic.
"""
import csv
from fractions import Fraction as F
from itertools import accumulate
from pathlib import Path

GRID, MASS, LEVEL, DENS = 1000, 10**9, 10**6, 10**15
CUT, EDGE, STEP = 10 * GRID, 6500, 5
ONE = DENS * GRID * LEVEL**2


def normal_table():
    """Pointwise bounds on phi at midpoint nodes. Machin, then repeated squaring."""
    def atan_recip(n):
        return sum(F((-1)**j, (2*j+1)*n**(2*j+1)) for j in range(40))
    pi = 16*atan_recip(5) - 4*atan_recip(239)
    scale = 10**36
    c = 398942280401432677939946059934381868
    # Alternating remainder < 20/(81*5**81) < 10**(-55).
    assert 2*(pi + F(1, 10**55))*c*c < scale**2
    assert 2*(pi - F(1, 10**55))*(c+1)**2 > scale**2
    low, high = [], []
    denom = (8*GRID**2) << 64
    for j in range(CUT):
        # (1-t/N)^N <= exp(-t) <= (1+t/N)^(-N), N = 2**64.
        num = (2*j+1)**2
        l = scale*(denom-num)//denom
        u = -((-scale*denom)//(denom+num))
        for _ in range(64):
            l = (l*l)//scale
            u = -((-u*u)//scale)
        low.append(l*c*DENS//scale**2)
        high.append(-((-u*(c+1)*DENS)//scale**2))
    lower = [0]*CUT + low[::-1] + low + [0]*CUT
    upper = list(accumulate(high[::-1]+high, initial=0))
    cdf = [0]*(3*CUT) + upper + [upper[-1]]*(3*CUT)
    return lower, cdf


def lower_bound(h, pairs, density, single_denominator=None):
    beta = sum(w for _, w in pairs)
    scale = single_denominator or MASS
    assert 0 < beta < scale
    if single_denominator is None:
        assert 2*beta <= MASS
    else:
        assert len(pairs) == 1
    assert all(0 <= t and h+t <= CUT and w > 0 for t, w in pairs)
    terms = [(2*CUT-h-t, 2*CUT-h+t, w) for t, w in pairs]
    s = 0
    for j in range(-CUT, CUT):
        p = (scale-beta)*density[2*CUT+j]
        q = sum((density[a+j]+density[b+j])*w for a, b, w in terms)
        if p+q:
            s += p*q//(p+q)
    # Integral bound is 6 for the hidden prior, 8 for a single list.
    return F(s, scale*DENS*GRID) - F(8 if single_denominator else 6, 8*GRID**2)


def upper_bound(h, levels, cdf):
    assert len(levels) == 260 and all(0 <= x <= LEVEL for x in levels)
    right = levels[130:]
    assert right == sorted(right) and all(x >= y for x, y in zip(right, levels[129::-1]))
    # Differences of neighboring cell heights telescope with the CDF.
    f = [LEVEL//2] + levels + [LEVEL]
    def jumps(cost):
        return [(4*CUT-EDGE+50*j, x-y)
                for j, (x, y) in enumerate(zip(cost, cost[1:])) if x != y]
    a = jumps([x*x for x in f])
    b = jumps([(LEVEL-x)**2 for x in f])
    def cost(jump, shift):
        return sum(w*cdf[j-shift] for j, w in jump)
    endpoint = cdf[-1]*LEVEL**2
    peak = 0
    for t in range(0, 16*GRID+1, STEP):
        peak = max(peak, endpoint+cost(a, -h-t), cost(b, t)+cost(b, -t))
    # Two midpoint errors, two normal tails, then linear interpolation.
    pad = F(1, 2*GRID**2) + F(1, 10**20) + F(2*STEP**2, 8*GRID**2)
    return max(F(1, 4) + F(1, 10**7), F(peak, ONE)+pad)


def outward(x, up=False):
    n = x * 10**7
    k = -((-n.numerator)//n.denominator) if up else n.numerator//n.denominator
    return f"{k//10**7}.{k%10**7:07d}"


def candidates(h):
    """Search for feasible witnesses. Only the integer checks decide the bounds."""
    import os
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    from scipy.optimize import minimize
    from scipy.special import ndtr
    import numpy as np

    x = np.arange(-12, 14, .05)
    shifts = np.unique(np.rint(np.r_[np.arange(0, h+1.2, .025),
                                      h+np.arange(-.02, .12, .005)]*GRID).astype(int))
    shifts = shifts[shifts >= 0]

    def gaussian(means):
        return np.exp(-.5*(x-means[:, None])**2)*.05/np.sqrt(2*np.pi)
    base = gaussian(np.array([0.]))[0]
    pair = gaussian(h+shifts/GRID) + gaussian(h-shifts/GRID)

    def lower_objective(z):
        p = (1-z.sum())*base
        q = z@pair
        f = q/(p+q)
        return -(p@f), base@(f*f)-pair@((1-f)**2)
    z = np.zeros(len(shifts))
    z[np.argmin(abs(shifts/GRID-h))] = .41
    out = minimize(lower_objective, z, jac=True, method="SLSQP",
                   bounds=[(0, .5)]*len(z), options={"ftol": 1e-13, "maxiter": 350},
                   constraints={"type": "ineq", "fun": lambda z: .5-z.sum(),
                                "jac": lambda z: -np.ones(len(z))})
    weights = np.maximum(out.x, 0)
    weights /= max(1, 2*weights.sum())
    pairs = [(int(t), int(w*MASS)) for t, w in zip(shifts, weights) if w > 1e-7]
    if not pairs or sum(w for _, w in pairs) > MASS//2:
        pairs = [(round(h*GRID), MASS//2)]

    n = 130
    s = np.arange(0, 11.5, .025)
    edges = np.arange(-n, n+1)*.05

    def cells(y):
        return np.diff(ndtr(edges[None, :]-y[:, None]), axis=1)
    a = cells(-s-h)
    b = cells(-s)+cells(s)
    a0 = .25*ndtr(-6.5+s+h)+ndtr(-6.5-s-h)
    b0 = .25*(ndtr(-6.5+s)+ndtr(-6.5-s))
    eye = np.eye(n)
    order = np.vstack([np.hstack([-eye[:, ::-1], eye]),
                       np.hstack([np.zeros((n-1, n)), np.diff(eye, axis=0)])])
    order = np.column_stack([order, np.zeros(len(order))])

    def constraints(z):
        f = z[:-1]
        return np.r_[z[-1]-a0-a@(f**2), z[-1]-b0-b@((1-f)**2), order@z]

    def jac(z):
        f = z[:-1]
        mat = np.vstack([-2*a*f, 2*b*(1-f)])
        return np.vstack([np.column_stack([mat, np.ones(len(mat))]), order])

    initial = np.r_[.5+.5*ndtr((edges[1:]-.025)*max(h, .1)-.6), .35]
    coef = np.zeros(len(initial))
    coef[-1] = 1
    result = minimize(lambda z: (z[-1], coef), initial, jac=True, method="SLSQP",
                      bounds=[(0, 1)]*len(initial), options={"ftol": 1e-10, "maxiter": 200},
                      constraints={"type": "ineq", "fun": constraints, "jac": jac})
    levels = np.rint(np.clip(result.x[:-1], 0, 1)*LEVEL).astype(int)
    levels[n:] = np.maximum.accumulate(np.maximum(levels[n:], levels[n-1::-1]))
    return pairs, list(map(int, levels))


def query(h, q, rows, density, cdf):
    """Enclose off-grid inputs by monotonicity, including signed h."""
    from math import isqrt
    r = 1-q
    root = isqrt(2*10**36)
    plateau = (6-4*F(root+1, 10**18), 6-4*F(root, 10**18))
    floor = F(1, 4)
    top = max(floor, 2*q*r/(1+q))
    saved = {int(t): (prior, levels) for t, prior, levels in rows}

    def node(t):
        if t <= 0:
            return *plateau, top
        if t >= 4000:
            # Upper Mills bound with phi evaluated half a grid step to the left.
            j = min(t, CUT)
            i = 4*CUT+j
            tail = F((cdf[i]-cdf[i-1])*GRID, DENS*j)
            return floor, floor+3*tail/4, floor
        if t in saved:
            prior, forecast = saved[t]
            pairs = [tuple(map(int, item.split("/"))) for item in prior.split()]
            levels = list(map(int, forecast.split()))
        else:
            pairs, levels = candidates(t/GRID)
        lo = lower_bound(t, pairs, density)
        hi = upper_bound(t, levels, cdf)
        # Two equal shares with correction (z,-z), as a single disclosed list.
        single = max(lower_bound(t, [(s, q.numerator)], density, q.denominator)
                     for s in (0, t, max(pairs, key=lambda x: x[1])[0]))
        return max(floor, lo), min(hi, plateau[1]), max(floor, single)

    left = h*GRID//1
    right = -((-h*GRID)//1)
    a = node(left)
    b = node(right) if left != right else a
    assert floor <= b[0] <= a[1] and floor <= b[2] <= min(top, a[1])
    print(f"h = {h}, q = {q}, grid nodes = {left}/{GRID}, {right}/{GRID}")
    for name, lo, hi in (("hidden", b[0], a[1]), ("list", b[2], min(top, a[1]))):
        print(f"{name:7s}  [{outward(r*lo)}, {outward(r*hi, True)}]")


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--h", type=F, help="signed distance, e.g. 0.837 (new nodes use NumPy and SciPy)")
    parser.add_argument("--q", type=F, help="source accuracy, default 0.70 with --h")
    args = parser.parse_args()
    if args.q is not None and (args.h is None or not F(1, 2) < args.q < 1):
        parser.error("--q needs --h and an accuracy strictly between 1/2 and 1")
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    density, cdf = normal_table()
    with Path(__file__).with_name("window.csv").open(encoding="ascii", newline="") as fh:
        rows = list(csv.reader(fh))[1:]
    assert [int(r[0]) for r in rows] == list(range(125, 1001, 125))+list(range(1250, 3001, 250))
    if args.h is not None:
        query(args.h, args.q or F(7, 10), rows, density, cdf)
        return
    print("h       hidden/r lower upper         q=.70 hidden lower upper")
    for raw_h, prior, forecast in rows:
        h = int(raw_h)
        pairs = [tuple(map(int, t.split("/"))) for t in prior.split()]
        lo = lower_bound(h, pairs, density)
        hi = upper_bound(h, list(map(int, forecast.split())), cdf)
        assert F(1, 4) < lo <= hi < F(344, 1000)
        assert hi-lo < F(141, 10**7)
        print(f"{h/GRID:5.3f}   {outward(lo)}  {outward(hi, True)}    "
              f"{outward(3*lo/10)}  {outward(3*hi/10, True)}")


if __name__ == "__main__":
    main()
