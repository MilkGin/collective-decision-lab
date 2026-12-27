"""Outward-rounded interval arithmetic certificates for direction 13.

The module uses mpmath.iv (not floating point error estimates) to enclose:
  * the solution z(a) of log(z/(1+z)) = -a(2+z),
  * the second-order Laplace coefficient K_F(a), and
  * the exact finite-n ratio S_{G_F}(e^{-a/n}) / F_n(a).

Callers are responsible for setting mpmath.iv.dps high enough.  The scripts
use 90 decimal digits for the K_F certificates and 420 digits for n = 160
(or 380 digits for n <= 320) in the finite-n certificates.
"""
from fractions import Fraction
from math import comb
from mpmath import iv


# ----------------------------------------------------------------------
# Small interval-polynomial helpers: a polynomial in v has interval
# coefficients represented as a list [c0, c1, ...].
# ----------------------------------------------------------------------

def _zero():
    return [iv.mpf(0)]


def vadd(A, B):
    n = max(len(A), len(B))
    return [(A[i] if i < len(A) else iv.mpf(0)) + (B[i] if i < len(B) else iv.mpf(0))
            for i in range(n)]


def vscale(A, c):
    return [x * c for x in A]


def vmul(A, B):
    out = [iv.mpf(0)] * (len(A) + len(B) - 1)
    for i, x in enumerate(A):
        for j, y in enumerate(B):
            out[i + j] += x * y
    return out


def gavg(A):
    """Gaussian expectation of a polynomial in v, E[v^m] = (m-1)!! for even m."""
    s = iv.mpf(0)
    for k, cc in enumerate(A):
        if k % 2:
            continue
        m = 1
        for q in range(1, k, 2):
            m *= q
        s += cc * iv.mpf(m)
    return s


def _pad(A, N):
    return list(A) + [[iv.mpf(0)] for _ in range(N + 1 - len(A))]


def sadd(A, B, N):
    A, B = _pad(A, N), _pad(B, N)
    return [vadd(A[i], B[i]) for i in range(N + 1)]


def sscale(A, c, N):
    return [vscale(x, c) for x in _pad(A, N)]


def sshift(A, k, N):
    A = _pad(A, N)
    out = [[iv.mpf(0)] for _ in range(N + 1)]
    for p in range(N + 1 - k):
        out[p + k] = A[p]
    return out


def smul(A, B, N):
    A, B = _pad(A, N), _pad(B, N)
    out = [[iv.mpf(0)] for _ in range(N + 1)]
    for p in range(N + 1):
        for q in range(N + 1 - p):
            out[p + q] = vadd(out[p + q], vmul(A[p], B[q]))
    return out


def _series_one(N):
    out = [[iv.mpf(0)] for _ in range(N + 1)]
    out[0] = [iv.mpf(1)]
    return out


# ----------------------------------------------------------------------
# z(a), a(z), and L(a)
# ----------------------------------------------------------------------

def a_interval(z):
    return iv.log(iv.mpf(1) + iv.mpf(1) / z) / (iv.mpf(2) + z)


def L_interval(z):
    a = a_interval(z)
    return (iv.mpf(1) + z) * iv.exp(-a * z)


def solve_z_interval(Ltarget=2, bits=260):
    """Return enclosures (Z, A) of the positive z and a with L(a)=Ltarget.

    Uses exact rational bisection: every midpoint is converted to an
    outward-rounded interval, so all sign decisions are certified.
    """
    target = iv.mpf(Ltarget)

    def evalF(fr):
        z = iv.mpf(fr.numerator) / iv.mpf(fr.denominator)
        return L_interval(z) - target

    lo, hi = Fraction(1, 1), Fraction(2, 1)
    # L(a(z)) is increasing in z on this range.
    assert evalF(lo).b < 0, evalF(lo)
    assert evalF(hi).a > 0, evalF(hi)
    for _ in range(bits):
        mid = (lo + hi) / 2
        Fmid = evalF(mid)
        if Fmid.a > 0:
            hi = mid
        elif Fmid.b < 0:
            lo = mid
        else:
            raise RuntimeError("interval straddles zero; increase iv.dps")
    Z = iv.mpf([(iv.mpf(lo.numerator) / iv.mpf(lo.denominator)).a,
                (iv.mpf(hi.numerator) / iv.mpf(hi.denominator)).b])
    return Z, a_interval(Z)


# ----------------------------------------------------------------------
# Interval second-order Laplace coefficient K_F(a)
# ----------------------------------------------------------------------

def lg_series(j, aiv, ziv, Kiv, N=6):
    """Formal eps-series of log((1-r exp(K v eps + (7/2+j) a eps^2))/(1-r))."""
    c = (iv.mpf(7) + iv.mpf(2 * j)) / iv.mpf(2) * aiv
    u = [[iv.mpf(0)] for _ in range(N + 1)]
    u[1] = [iv.mpf(0), Kiv]
    u[2] = [c]
    # E = exp(u) - 1
    E = [[iv.mpf(0)] for _ in range(N + 1)]
    term = _series_one(N)
    fact = 1
    for k in range(1, N + 1):
        term = smul(term, u, N)
        fact *= k
        E = sadd(E, sscale(term, iv.mpf(1) / iv.mpf(fact), N), N)
    Q = sscale(E, -ziv, N)
    # log(1+Q) = sum (-1)^{m+1} Q^m / m
    res = [[iv.mpf(0)] for _ in range(N + 1)]
    power = _series_one(N)
    for m in range(1, N + 1):
        power = smul(power, Q, N)
        coeff = iv.mpf(1) / iv.mpf(m)
        if m % 2 == 0:
            coeff = -coeff
        res = sadd(res, sscale(power, coeff, N), N)
    return res


def amp_interval(Lser, aiv, ziv, Kiv):
    """Return Gaussian coefficients (C0, I2, J4) of the local amplitude.

    The formal exponent is F/T = z*delta/T - delta^2/(2aT) + L/T with
    delta = eps*K*v and T = eps^2.  C0, I2, J4 are respectively the eps^0,
    eps^2, eps^4 coefficients after multiplying by exp(-v^2/2).
    """
    N = 6
    delta = [[iv.mpf(0)] for _ in range(N + 1)]
    delta[1] = [iv.mpf(0), Kiv]
    d2 = smul(delta, delta, N)
    F = sadd(sscale(delta, ziv, N),
             sscale(d2, -iv.mpf(1) / (iv.mpf(2) * aiv), N), N)
    F = sadd(F, Lser, N)
    for p in (0, 1):
        for coeff in F[p]:
            assert 0 in coeff, (p, coeff)
    G = [F[p + 2] for p in range(5)]  # eps^0 ... eps^4
    g0 = G[0]
    C0 = g0[0]
    for k, cc in enumerate(g0):
        if k == 0:
            continue
        if k == 2:
            assert iv.mpf(-0.5) in cc, (k, cc)
        else:
            assert 0 in cc, (k, cc)
    G1, G2, G3, G4 = G[1], G[2], G[3], G[4]
    I2 = gavg(vadd(G2, vscale(vmul(G1, G1), iv.mpf(1) / iv.mpf(2))))
    if True:
        t1 = vadd(G4, vmul(G1, G3))
        t2 = vscale(vmul(G2, G2), iv.mpf(1) / iv.mpf(2))
        G1sq = vmul(G1, G1)
        t3 = vscale(vmul(G2, G1sq), iv.mpf(1) / iv.mpf(2))
        t4 = vscale(vmul(G1sq, G1sq), iv.mpf(1) / iv.mpf(24))
        J4 = gavg(vadd(vadd(vadd(t1, t2), t3), t4))
    return C0, I2, J4


def K_graph_interval(degs, edges, aiv, ziv):
    """Outward-rounded enclosure of K_F(a) for a simple graph F."""
    W = len(degs)
    r = ziv / (iv.mpf(1) + ziv)
    J = iv.mpf(1) / aiv + ziv * (iv.mpf(1) + ziv)
    Kiv = iv.mpf(1) / iv.sqrt(J)
    cache = {}

    def lg(j):
        if j not in cache:
            cache[j] = lg_series(j, aiv, ziv, Kiv, 6)
        return cache[j]

    def amp_L(L):
        return amp_interval(L, aiv, ziv, Kiv)

    # Denominator: (1 - eps^2) * lg(0) = (n-1)/n * lg(0) after multiplying by n.
    Lden = sadd(lg(0), sscale(sshift(lg(0), 2, 6), iv.mpf(-1), 6), 6)
    Cd, Id, Jd = amp_L(Lden)

    # Ordinary vertex: (1 -(W+1) T) lg(0) + T sum_u lg(r_u).
    sumlg = [[iv.mpf(0)] for _ in range(7)]
    for rr in degs:
        sumlg = sadd(sumlg, lg(int(rr)), 6)
    Lout = sadd(lg(0), sscale(sshift(lg(0), 2, 6), iv.mpf(-(W + 1)), 6), 6)
    Lout = sadd(Lout, sshift(sumlg, 2, 6), 6)
    Co, Io, Jo = amp_L(Lout)
    A0o = iv.exp(Co - Cd)
    Kout = A0o * (Jo - iv.mpf(W) * Io - Io * Id + iv.mpf(W) * Id
                  + Id * Id - Jd)

    # Special vertices, grouped by (degree, multiset of non-neighbour degree sums).
    adj = [set() for _ in range(W)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    groups = {}
    for vv in range(W):
        rv = int(degs[vv])
        spec = tuple(sorted(int(rv) + int(degs[u])
                            for u in range(W) if u != vv and u not in adj[vv]))
        key = (rv, spec)
        groups[key] = groups.get(key, 0) + 1

    Kspec = iv.mpf(0)
    for (rv, spec), cnt in groups.items():
        L = sadd(lg(rv), sscale(sshift(lg(rv), 2, 6), iv.mpf(-W), 6), 6)
        sumsp = [[iv.mpf(0)] for _ in range(7)]
        for j in spec:
            sumsp = sadd(sumsp, lg(j), 6)
        L = sadd(L, sshift(sumsp, 2, 6), 6)
        C, I, Jc = amp_L(L)
        base = (iv.mpf(1) + ziv) ** rv
        A0 = base * iv.exp(C - Cd)
        Kspec = Kspec + iv.mpf(cnt) * A0 * (I - Id)

    return Kout + Kspec


# ----------------------------------------------------------------------
# Exact finite-n ratio S_G(e^{-a/n}) / F_n(a), in interval arithmetic
# ----------------------------------------------------------------------

def _frac_iv(fr):
    return iv.mpf(fr.numerator) / iv.mpf(fr.denominator)


def z_interval_for_L_exact(Lfr, bits=900):
    """Rational-bisection interval certificate for L(a)=Lfr; Lfr a Fraction."""
    target = _frac_iv(Lfr)

    def evalF(fr):
        z = _frac_iv(fr)
        return L_interval(z) - target

    lo, hi = Fraction(1, 2), Fraction(3, 1)
    while evalF(lo).b > 0:
        lo /= 2
    while evalF(hi).a < 0:
        hi *= 2
    assert evalF(lo).b < 0 and evalF(hi).a > 0
    for _ in range(bits):
        mid = (lo + hi) / 2
        F = evalF(mid)
        if F.a > 0:
            hi = mid
        elif F.b < 0:
            lo = mid
        else:
            raise RuntimeError(("straddle", F))
    Z = iv.mpf([_frac_iv(lo).a, _frac_iv(hi).b])
    A = a_interval(Z)
    return Z, A


def _poly_power_linear_iv(n, c):
    coeff = []
    cpow = iv.mpf(1)
    for k in range(n + 1):
        val = iv.mpf(comb(n, k)) * cpow
        if k % 2:
            val = -val
        coeff.append(val)
        cpow = cpow * c
    return coeff


def _mul_linear_iv(poly, c):
    q = [iv.mpf(0)] * (len(poly) + 1)
    for i, x in enumerate(poly):
        q[i] += x
        q[i + 1] -= x * c
    return q


def _expect_iv(poly, expfac):
    s = iv.mpf(0)
    for k, coef in enumerate(poly):
        s += coef * expfac[k]
    return s


def exact_ratio_interval(deg, edges, aiv, n):
    """Enclosure of S_{G_F}(e^{-a/n}) / F_n(a) for integer n.

    Expands every product in powers of Y=exp(X) and uses
    E[Y^k] = exp(k^2 a/(2n)); finite, exact, then outward rounded.
    """
    W = len(deg)
    cbase = iv.exp(iv.mpf(-2) * aiv + iv.mpf(7) * aiv / (iv.mpf(2) * n))
    c = [cbase * iv.exp(iv.mpf(j) * aiv / iv.mpf(n))
         for j in range(2 * max(deg) + 3)]
    maxlen = n + 2 * max(deg) + 4
    expfac = [iv.exp(iv.mpf(k * k) * aiv / (iv.mpf(2) * n))
              for k in range(maxlen)]
    EF = _expect_iv(_poly_power_linear_iv(n - 1, c[0]), expfac)
    pO = _poly_power_linear_iv(n - 1 - W, c[0])
    for r in deg:
        pO = _mul_linear_iv(pO, c[r])
    EO = _expect_iv(pO, expfac)
    adj = [set() for _ in deg]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    S = iv.mpf(n - W) * EO
    for vv, rv in enumerate(deg):
        p = _poly_power_linear_iv(n - W, c[rv])
        for u in range(W):
            if u != vv and u not in adj[vv]:
                p = _mul_linear_iv(p, c[rv + deg[u]])
        S += _expect_iv(p, expfac)
    return S / EF, EF