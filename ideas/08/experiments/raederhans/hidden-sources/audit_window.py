"""Independent diagnostics for the two-scale argument, with q = 3/4.

No data files or project modules. The TV and risk comparisons below use
floating point. They are stress tests, not certified intervals or proofs.
"""
from fractions import Fraction as F
from itertools import product
from math import erf, exp, fsum, pi, sqrt

Q = 0.75


def binomial(m):
    """Normalized probabilities computed from a mode to avoid underflow."""
    a = [0.0]*(m+1)
    center = 3*(m+1)//4
    a[center] = 1.0
    for j in range(center, 0, -1):
        a[j-1] = a[j]*j/(3*(m+1-j))
    for j in range(center, m):
        a[j+1] = a[j]*3*(m-j)/(j+1)
    z = fsum(a)
    return [p/z for p in a]


def convolve(x, y, step):
    result = [0.0]*(len(x)+step*(len(y)-1))
    for i, px in enumerate(x):
        if px:
            for j, py in enumerate(y):
                result[i+step*j] += px*py
    return result


def rounded_normal(m):
    # Clip to 0,...,2m. The target is the same for both configurations.
    mu, sd = 1.5*m, sqrt(0.75*m)
    prev = -1.0
    for k in range(2*m+1):
        nxt = erf((k+0.5-mu)/(sqrt(2)*sd)) if k < 2*m else 1.0
        yield (nxt-prev)/2
        prev = nxt


def lattice(l):
    m = l**3
    target = list(rounded_normal(m))
    out = []
    for reserve in [0, l]:
        # Swap two pairs for a singleton and a triple, preserving m and n.
        counts = convolve([1.0], binomial(m-2*reserve), 2)
        counts = convolve(counts, binomial(reserve), 1)
        counts = convolve(counts, binomial(reserve), 3)
        assert len(counts) == len(target) and abs(fsum(counts)-1) < 1e-12
        assert abs(fsum(counts[1::2]) - (1-0.5**(2*reserve))/2) < 1e-12
        out.append(fsum(abs(p-t) for p, t in zip(counts, target))/2)
    return out


def add_shape(total, m, sizes, weight):
    law = binomial(m-len(sizes))
    for size in sizes:
        law = convolve(law, [1-Q, Q], size)
    assert len(total) == len(law)
    for k, p in enumerate(law):
        total[k] += weight*p


def unequal(ell):
    # At m=12 ell^2, n=2m-3 ell, no noise, h is exactly 1.
    m = 12*ell**2
    n = 2*m - 3*ell
    p = [0.0]*(n+1)
    add_shape(p, m, [n-m+1], 1/3)
    add_shape(p, m, [m//2+1, m//2-3*ell+1], 2/3)
    assert abs(fsum(p)-1) < 1e-12
    return fsum(x*y/(x+y) for x, y in zip(p, reversed(p)) if x+y)/2


def gaussian_target():
    # At the right endpoint the two means are 0 and 2 versus the single 0.
    def phi(x):
        return exp(-x*x/2)/sqrt(2*pi)
    def integrand(x):
        a = phi(x)/2
        b = (phi(x)+phi(x-2))/2
        return a*b/(a+b)
    return (1-Q)*fsum(integrand(j/1000) for j in range(-12000, 12001))/1000


def identities():
    # Condition on nonordinary bits, including the first report of each.
    q = F(3, 4)
    for m, n, eps in product((36, 120), (201, 250), (0, F(1, 8), F(7, 16))):
        e, a = n-m, 1-2*eps
        for b in product((0, 1), repeat=3):
            shares = (F(1, 2), F(1, 5), 0)
            extra = (e//2+1, e//5-1, 4)
            s = q+sum(p*(z-q) for p, z in zip(shares, b))
            center = eps*n+a*(q*m+e*s)
            other = n-sum(extra)-len(b)
            actual = eps*n+a*(other*q+sum((1+x)*z for x, z in zip(extra, b)))
            shift = sum((1+x-e*p)*(z-q) for x, p, z in zip(extra, shares, b))
            assert actual == center+a*shift
            reflected = eps*n+a*(q*m+e*(F(1, 2)-s))
            assert n-center == reflected-a*((4*q-1)*m-n)/2


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions.")
    identities()
    print("96 conditional mean and reflection checks, exact fractions")
    print("m       TV all pairs    TV with singleton reserve")
    values = []
    for l in (4, 8, 16, 32):
        x, y = lattice(l)
        print(f"{l**3:6}  {x:.9f}     {y:.9f}")
        assert x > .49999
        values.append(y)
    assert all(a > b for a, b in zip(values, values[1:])) and values[-1] < .002
    target = gaussian_target()
    print(f"two-list prior, h=1, limiting raw risk {target:.10f}")
    errors = []
    for ell in (4, 8, 16, 32, 64):
        risk = unequal(ell)
        errors.append(abs(risk-target))
        print(f"{12*ell**2:6}  {risk:.10f}     |difference| {errors[-1]:.10f}")
    assert all(a > b for a, b in zip(errors, errors[1:])) and errors[-1] < .001


if __name__ == "__main__":
    main()
