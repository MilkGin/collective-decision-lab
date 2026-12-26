"""Adversarial checks, separate from both certificate readers and the weight code.

Requires NumPy, SciPy and SymPy. No floating-point result proves feasibility.
"""
from math import atan, ceil, floor, pi, sqrt, tan

import numpy as np
import sympy as sp
from scipy.fft import dst


def ensure(predicate, where):
    if not predicate:
        raise ArithmeticError(where)


def exact_tests():
    a, u, m = sp.symbols("a u m", real=True)
    w = a + u
    interp = (1-u)/(a+1) + u/(a+2)
    bound = (w+1)/((w+1)**2-sp.Rational(1, 3))
    rem = (bound-interp)*(a+1)*(a+2)*(3*(w+1)**2-1)
    ensure(sp.simplify(rem - (a*(1-3*u*(1-u))+3*u**3-4*u+2)) == 0, "rounding")
    shifts = [1-sqrt3/3 for sqrt3 in (sp.sqrt(3), -sp.sqrt(3))]
    den = [(m+t)**2-m for t in shifts]
    mean = sum((m+t)/v for t, v in zip(shifts, den))/2
    ensure(sp.simplify((1-m*mean)*sp.prod(den)-2*(3*m**2-3*m+2)/9) == 0,
           "two resolvents")
    # Forbidden test: n=5, N=4 and x=1/2. Sine basis and phases are exact.
    sine = sp.Matrix(3, 3, lambda i, j: sp.sin((i+1)*(j+1)*sp.pi/4)/sp.sqrt(2))
    amp = sine*sp.diag(sp.I, -1, -sp.I)*sine[:, 0]
    probs = [sp.simplify(v*sp.conjugate(v)) for v in amp]
    bad = 1-sp.Rational(5, 2)*(probs[0]+probs[1]*sp.Rational(7, 24)+probs[2]/6)
    ensure(bad == -sp.Rational(3, 32), "invalid path should fail")
    # For t=2*pi/3 and z_j=-1 the small-angle estimate cannot be extended.
    x = sp.Rational(3, 4)
    ensure(2+2*sp.cos(2*sp.pi/3) > 4*(x-1)**2/x, "unsafe arc")
    print("Exact identities passed. Invalid short path gives unused mass", bad)


def test_paths():
    sizes = set(range(1, 65)) | {100, 10**3, 10**4, 10**5, 10**6}
    for k in range(4, 121):
        z = floor(1/tan(pi/k)**2)
        sizes.update(j for j in (z-1, z, z+1) if j > 0)
    count, worst, maxerr = 0, (float("inf"),), 0.
    for n in sorted(sizes):
        N = ceil(pi/atan(1/sqrt(n)))
        alpha = pi/N
        grid = np.arange(1, N)
        x = np.unique(np.clip(np.r_[np.linspace(0., 1., 81),
                              np.geomspace(1e-26, .5, 42),
                              1-np.geomspace(1e-16, .5, 42),
                              np.array([.25, .5, .99999999, 1., 1.00000001, 2., 5.])/n,
                              np.nextafter(0., 1.), np.nextafter(1., 0.)], 0, 1))
        ph = (2*np.arcsin(np.sqrt(x)))[:, None]*grid
        state = sqrt(2/N)*np.sin(grid*alpha)*np.exp(1j*ph)
        r = np.abs(dst(state, type=1, norm="ortho", axis=1))**2
        # Difference of cosines in product form is better scaled at the origin.
        w = n*np.sin((grid+1)*alpha/2)*np.sin((grid-1)*alpha/2)/np.cos(alpha)
        w[0], w[-1] = 0, n
        z = np.floor(w)
        u = w-z
        harmonic = r@((1-u)/(z+1)+u/(z+2))
        slack = 1-n*x*harmonic
        err = max(np.max(abs(r.sum(axis=1)-1)), np.max(abs(r@(w/n)-x)))
        maxerr = max(maxerr, err)
        idx = np.argmin(slack)
        worst = min(worst, (float(slack[idx]), n, float(x[idx])))
        ensure(err < 1e-11 and np.min(slack) > 0, ("path", n, err, worst))
        count += len(x)
    print(f"Valid paths: {len(sizes)} sizes, {count} sampled points")
    print("Smallest sampled slack, n, x:", worst)
    print(f"Largest normalization or normalized first-moment defect: {maxerr:.4g}")


if __name__ == "__main__":
    exact_tests()
    test_paths()
