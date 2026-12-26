"""Generate candidates by linear programming. Only verify.py decides validity."""
import json
import sys
from pathlib import Path

import numpy as np
from numpy.polynomial import Chebyshev as Cheb
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, hstack

DEN = 10**8
SCALE = 10**14


def rows(n, d, tests):
    size = d-2
    j = np.arange(1, n)
    data, cols, ptr, offsets = [], [], [0], []
    xs = np.array([u for r, u in tests])/DEN
    ts = np.polynomial.chebyshev.chebvander(2*xs-1, size-1)
    for (r, _), x, t in zip(tests, xs, ts):
        if r < n:
            data.extend(t)
            cols.extend(range((r-1)*size, r*size))
            offsets.append(0)
        else:
            b = 1.
            if r == n:
                a = -(n-j)*x/n
            elif r == n+1:
                a = -j*(1-x)/n
            else:
                a = ((n*j*(n-j))/((n+1)*(j+1)))*(x*x*(1-x))
                b = 1.-n*x+n*n*x*x/(n+1)
            data.extend(np.outer(a, t).ravel())
            cols.extend(range((n-1)*size))
            offsets.append(b)
        ptr.append(len(data))
    return csr_matrix((data, cols, ptr), shape=(len(tests), (n-1)*size)), offsets


def polynomials(n, coeffs):
    x = Cheb([.5, .5], domain=[0, 1])
    a = b = x*0+1
    p = 1-n*x+(n*n/(n+1))*x*x
    for j, row in enumerate(coeffs, 1):
        f = Cheb(row, domain=[0, 1])
        yield f
        a = a - ((n-j)/n)*x*f
        b = b - (j/n)*(1-x)*f
        p = p + (n*j*(n-j)/((n+1)*(j+1)))*x*x*(1-x)*f
    yield from (a, b, p)


def search(n, d, count=40):
    grid = np.rint(DEN*(.5-.5*np.cos(np.linspace(0, np.pi, count+1))))
    tests = [(r, int(u)) for r in range(1, n+3) for u in grid]
    for step in range(35):
        g, h = rows(n, d, tests)
        cost = np.r_[np.zeros(g.shape[1]), -1.]
        mat = hstack([-g, np.ones((len(tests), 1))], format='csr')
        lp = linprog(cost, A_ub=mat, b_ub=h, bounds=(None, None), method='highs-ipm',
                     options=dict(primal_feasibility_tolerance=1e-9,
                                  dual_feasibility_tolerance=1e-9,
                                  ipm_optimality_tolerance=1e-10))
        if not lp.success:
            raise RuntimeError(lp.message)
        if lp.fun > 0:
            weights = -lp.ineqlin.marginals
            active = [[r, u, round(w*SCALE)] for (r, u), w in zip(tests, weights)
                      if round(w*SCALE) > 0]
            return dict(n=n, d=d, den=DEN, lower=active)
        coeffs = lp.x[:-1].reshape(n-1, d-2)
        extra = []
        for r, f in enumerate(polynomials(n, coeffs), 1):
            for z in f.deriv().roots():
                if np.isreal(z) and 0 < z.real < 1 and f(z.real) < -lp.fun*.2:
                    extra.append((r, round(z.real*DEN)))
        if not extra:
            a = [[round(t*SCALE) for t in row] for row in coeffs]
            return dict(n=n, d=d, scale=SCALE, upper=a)
        tests.extend(extra)
    raise RuntimeError("no candidate after refinement")


if __name__ == "__main__":
    for item in sys.argv[1:]:
        n, d, *extra = map(int, item.split(","))
        cert = search(n, d, *extra)
        print(n, d, "upper" if "upper" in cert else "lower", flush=True)
        with Path(f"{d}_{n}.json").open("x", encoding="utf-8") as output:
            json.dump(cert, output)
