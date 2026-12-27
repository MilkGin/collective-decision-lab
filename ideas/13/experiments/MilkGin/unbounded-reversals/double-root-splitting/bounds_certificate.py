"""Interval bounds (value, first and second derivative in a) for K_F(a).

This extends the interval Laplace coefficient computation to second-order
automatic differentiation so that the Lipschitz/convexity constants needed
for the explicit n0 in REPORT.md are certified rather than sampled.

Run:  python3 -B bounds_certificate.py
"""
import mpmath as mp
from mpmath import iv

mp.mp.dps = 100

# ----------------------------------------------------------------------
# Second-order interval jets in the variable a
# ----------------------------------------------------------------------

class Jet:
    __slots__ = ("v", "d1", "d2")

    def __init__(self, v, d1=None, d2=None):
        self.v = v if isinstance(v, iv.mpf) else iv.mpf(v)
        self.d1 = iv.mpf(0) if d1 is None else d1
        self.d2 = iv.mpf(0) if d2 is None else d2

    @staticmethod
    def conv(x):
        return x if isinstance(x, Jet) else Jet(x)

    def __add__(self, o):
        o = Jet.conv(o)
        return Jet(self.v + o.v, self.d1 + o.d1, self.d2 + o.d2)

    __radd__ = __add__

    def __neg__(self):
        return Jet(-self.v, -self.d1, -self.d2)

    def __sub__(self, o):
        return self + (-Jet.conv(o))

    def __rsub__(self, o):
        return Jet.conv(o) - self

    def __mul__(self, o):
        o = Jet.conv(o)
        return Jet(self.v * o.v,
                   self.d1 * o.v + self.v * o.d1,
                   self.d2 * o.v + iv.mpf(2) * self.d1 * o.d1 + self.v * o.d2)

    __rmul__ = __mul__

    def inv(self):
        if 0 in self.v:
            raise ZeroDivisionError("jet interval contains zero")
        v2 = self.v * self.v
        v3 = v2 * self.v
        return Jet(iv.mpf(1) / self.v,
                   -self.d1 / v2,
                   iv.mpf(2) * self.d1 * self.d1 / v3 - self.d2 / v2)

    def __truediv__(self, o):
        return self * Jet.conv(o).inv()

    def __rtruediv__(self, o):
        return Jet.conv(o) * self.inv()

    def __pow__(self, k):
        k = int(k)
        assert k >= 0
        v = self.v ** k
        if k == 0:
            return Jet(1)
        d1 = iv.mpf(k) * (self.v ** (k - 1)) * self.d1
        if k == 1:
            d2 = self.d2
        else:
            d2 = (iv.mpf(k) * (self.v ** (k - 1)) * self.d2
                  + iv.mpf(k * (k - 1)) * (self.v ** (k - 2)) * self.d1 * self.d1)
        return Jet(v, d1, d2)


def jexp(x):
    x = Jet.conv(x)
    e = iv.exp(x.v)
    return Jet(e, e * x.d1, e * (x.d2 + x.d1 * x.d1))


def jsqrt(x):
    x = Jet.conv(x)
    s = iv.sqrt(x.v)
    d1 = x.d1 / (iv.mpf(2) * s)
    d2 = x.d2 / (iv.mpf(2) * s) - x.d1 * x.d1 / (iv.mpf(4) * s ** 3)
    return Jet(s, d1, d2)


def jcontains(x, val):
    return val in Jet.conv(x).v


# ----------------------------------------------------------------------
# Jet version of interval_engine's formal epsilon series and K_F
# ----------------------------------------------------------------------

def zero_poly():
    return [Jet(0)]


def vadd(A, B):
    n = max(len(A), len(B))
    return [(A[i] if i < len(A) else Jet(0)) + (B[i] if i < len(B) else Jet(0))
            for i in range(n)]


def vscale(A, c):
    return [x * c for x in A]


def vmul(A, B):
    out = [Jet(0)] * (len(A) + len(B) - 1)
    for i, x in enumerate(A):
        for j, y in enumerate(B):
            out[i + j] = out[i + j] + x * y
    return out


def gavg(A):
    s = Jet(0)
    for k, cc in enumerate(A):
        if k % 2:
            continue
        m = 1
        for q in range(1, k, 2):
            m *= q
        s = s + cc * m
    return s


def shrink_jet(x):
    """A jet with the same value interval but zero derivatives, for coercions."""
    x = Jet.conv(x)
    return Jet(x.v)


def _pad(A, N):
    return list(A) + [zero_poly() for _ in range(N + 1 - len(A))]


def sadd(A, B, N):
    A, B = _pad(A, N), _pad(B, N)
    return [vadd(A[i], B[i]) for i in range(N + 1)]


def sscale(A, c, N):
    return [vscale(x, c) for x in _pad(A, N)]


def sshift(A, k, N):
    A = _pad(A, N)
    out = [zero_poly() for _ in range(N + 1)]
    for p in range(N + 1 - k):
        out[p + k] = A[p]
    return out


def smul(A, B, N):
    A, B = _pad(A, N), _pad(B, N)
    out = [zero_poly() for _ in range(N + 1)]
    for p in range(N + 1):
        for q in range(N + 1 - p):
            out[p + q] = vadd(out[p + q], vmul(A[p], B[q]))
    return out


def _series_one(N):
    out = [zero_poly() for _ in range(N + 1)]
    out[0] = [Jet(1)]
    return out


def lg_series(j, ajet, zjet, Kjet, N=6):
    c = (Jet(7) + Jet(2 * j)) / Jet(2) * ajet
    u = [zero_poly() for _ in range(N + 1)]
    u[1] = [Jet(0), Kjet]
    u[2] = [c]
    E = [zero_poly() for _ in range(N + 1)]
    term = _series_one(N)
    fact = 1
    for k in range(1, N + 1):
        term = smul(term, u, N)
        fact *= k
        E = sadd(E, sscale(term, Jet(iv.mpf(1) / iv.mpf(fact)), N), N)
    Q = sscale(E, -zjet, N)
    res = [zero_poly() for _ in range(N + 1)]
    power = _series_one(N)
    for m in range(1, N + 1):
        power = smul(power, Q, N)
        coeff = Jet(iv.mpf(1) / iv.mpf(m))
        if m % 2 == 0:
            coeff = -coeff
        res = sadd(res, sscale(power, coeff, N), N)
    return res


def amp_interval(Lser, ajet, zjet, Kjet):
    N = 6
    delta = [zero_poly() for _ in range(N + 1)]
    delta[1] = [Jet(0), Kjet]
    d2 = smul(delta, delta, N)
    F = sadd(sscale(delta, zjet, N),
             sscale(d2, -Jet(1) / (Jet(2) * ajet), N), N)
    F = sadd(F, Lser, N)
    for p in (0, 1):
        for coeff in F[p]:
            if not jcontains(coeff, 0):
                raise AssertionError(("coeff not small", p))
    G = [F[p + 2] for p in range(5)]
    g0 = G[0]
    C0 = g0[0]
    for k, cc in enumerate(g0):
        if k == 0:
            continue
        if k == 2:
            if not jcontains(cc, iv.mpf(-0.5)):
                raise AssertionError(("quadratic coefficient", k))
        elif not jcontains(cc, 0):
            raise AssertionError(("G0 coefficient", k))
    G1, G2, G3, G4 = G[1], G[2], G[3], G[4]
    I2 = gavg(vadd(G2, vscale(vmul(G1, G1), Jet(iv.mpf(1) / iv.mpf(2)))))
    t1 = vadd(G4, vmul(G1, G3))
    t2 = vscale(vmul(G2, G2), Jet(iv.mpf(1) / iv.mpf(2)))
    G1sq = vmul(G1, G1)
    t3 = vscale(vmul(G2, G1sq), Jet(iv.mpf(1) / iv.mpf(2)))
    t4 = vscale(vmul(G1sq, G1sq), Jet(iv.mpf(1) / iv.mpf(24)))
    J4 = gavg(vadd(vadd(vadd(t1, t2), t3), t4))
    return C0, I2, J4


def K_graph_jet(degs, edges, ajet, zjet):
    W = len(degs)
    r = zjet / (Jet(1) + zjet)
    J = Jet(1) / ajet + zjet * (Jet(1) + zjet)
    Kiv = Jet(1) / jsqrt(J)
    cache = {}

    def lg(j):
        if j not in cache:
            cache[j] = lg_series(j, ajet, zjet, Kiv, 6)
        return cache[j]

    def amp_L(L):
        return amp_interval(L, ajet, zjet, Kiv)

    Lden = sadd(lg(0), sscale(sshift(lg(0), 2, 6), Jet(-1), 6), 6)
    Cd, Id, Jd = amp_L(Lden)

    sumlg = [zero_poly() for _ in range(7)]
    for rr in degs:
        sumlg = sadd(sumlg, lg(int(rr)), 6)
    Lout = sadd(lg(0), sscale(sshift(lg(0), 2, 6), Jet(-(W + 1)), 6), 6)
    Lout = sadd(Lout, sshift(sumlg, 2, 6), 6)
    Co, Io, Jo = amp_L(Lout)
    A0o = jexp(Co - Cd)
    Kout = A0o * (Jo - Jet(W) * Io - Io * Id + Jet(W) * Id + Id * Id - Jd)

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

    Kspec = Jet(0)
    for (rv, spec), cnt in groups.items():
        L = sadd(lg(rv), sscale(sshift(lg(rv), 2, 6), Jet(-W), 6), 6)
        sumsp = [zero_poly() for _ in range(7)]
        for j in spec:
            sumsp = sadd(sumsp, lg(j), 6)
        L = sadd(L, sshift(sumsp, 2, 6), 6)
        C, I, Jc = amp_L(L)
        base = (Jet(1) + zjet) ** rv
        A0 = base * jexp(C - Cd)
        Kspec = Kspec + Jet(cnt) * A0 * (I - Id)

    return Kout + Kspec


# ----------------------------------------------------------------------
# Graph data and z(a) jet
# ----------------------------------------------------------------------

A0_DEG = [4] * 5 + [1] * 8
A0_EDGES = [
    (0, 1), (0, 2), (0, 3), (0, 4),
    (1, 2), (1, 3), (1, 4),
    (2, 3), (2, 4),
    (3, 4),
    (5, 6), (7, 8), (9, 10), (11, 12),
]
B_DEG = [5] + [3] * 7 + [2]
B_EDGES = [
    (0, 3), (0, 4), (0, 5), (0, 6), (0, 7),
    (1, 2), (1, 5), (1, 6),
    (2, 3), (2, 4),
    (3, 4),
    (5, 8), (6, 7), (7, 8),
]


def z_jet_over_a_interval(alo, ahi):
    """Enclose z(a), z'(a), z''(a) for all a in [alo, ahi] by interval formulas.

    We use z in [z(ahi), z(alo)] (z is strictly decreasing in a).
    """
    def z_of_a(a):
        z = mp.mpf("1.49")
        for _ in range(60):
            f = mp.log(z / (1 + z)) + a * (2 + z)
            A = 1 / (z * (1 + z)) + a
            z -= f / A
        return z

    zlo = iv.mpf(z_of_a(ahi))
    zhi = iv.mpf(z_of_a(alo))
    # widen slightly so endpoints are strictly enclosed
    zlo -= iv.mpf("1e-40")
    zhi += iv.mpf("1e-40")
    Z = iv.mpf([zlo.a, zhi.b])
    A = iv.mpf([alo, ahi])
    # z' = -(2+z) / (a + 1/(z(1+z)))
    denom = A + iv.mpf(1) / (Z * (iv.mpf(1) + Z))
    zp = -(iv.mpf(2) + Z) / denom
    # z'' = -[Fzz (z')^2 + 2 z'] / Fz, Fzz = -(1+2z)/(z^2(1+z)^2)
    Fzz = -(iv.mpf(1) + iv.mpf(2) * Z) / (Z * Z * (iv.mpf(1) + Z) ** 2)
    zpp = -(Fzz * zp * zp + iv.mpf(2) * zp) / denom
    ajet = Jet(A, iv.mpf(1), iv.mpf(0))
    zjet = Jet(Z, zp, zpp)
    return zjet, ajet


def main():
    iv.dps = 90
    alo, ahi = mp.mpf("0.145"), mp.mpf("0.150")
    NCHUNK = 40
    lo_v = hi_v = lo_d1 = hi_d1 = lo_d2 = hi_d2 = None
    zlo = zhi = zp_lo = zp_hi = zpp_lo = zpp_hi = None
    g_lo = g_hi = g1_lo = g1_hi = g2_lo = g2_hi = L_lo = L_hi = None
    for k in range(NCHUNK):
        c_lo = alo + (ahi - alo) * k / NCHUNK
        c_hi = alo + (ahi - alo) * (k + 1) / NCHUNK
        zjet, ajet = z_jet_over_a_interval(c_lo, c_hi)
        KA = K_graph_jet(A0_DEG, A0_EDGES, ajet, zjet)
        KB = K_graph_jet(B_DEG, B_EDGES, ajet, zjet)
        D = KB - KA
        Ljet = (Jet(1) + zjet) * jexp(-ajet * zjet)
        gjet = ((Ljet - Jet(1)) ** 2) * ((Ljet - Jet(2)) ** 2) * (Ljet + Jet(1))
        def hull(lo, hi, ivv):
            return (ivv.a if lo is None else min(lo, ivv.a),
                    ivv.b if hi is None else max(hi, ivv.b))
        lo_v, hi_v = hull(lo_v, hi_v, D.v)
        lo_d1, hi_d1 = hull(lo_d1, hi_d1, D.d1)
        lo_d2, hi_d2 = hull(lo_d2, hi_d2, D.d2)
        zlo, zhi = hull(zlo, zhi, zjet.v)
        zp_lo, zp_hi = hull(zp_lo, zp_hi, zjet.d1)
        zpp_lo, zpp_hi = hull(zpp_lo, zpp_hi, zjet.d2)
        L_lo, L_hi = hull(L_lo, L_hi, Ljet.v)
        g_lo, g_hi = hull(g_lo, g_hi, gjet.v)
        g1_lo, g1_hi = hull(g1_lo, g1_hi, gjet.d1)
        g2_lo, g2_hi = hull(g2_lo, g2_hi, gjet.d2)
    iv0 = lambda lo, hi: iv.mpf([lo, hi])
    def show(name, lo, hi, digits=20):
        print(name + " range:", mp.nstr(mp.mpf(lo), digits), mp.nstr(mp.mpf(hi), digits))
    show("z", zlo, zhi)
    show("z'", zp_lo, zp_hi)
    show("z''", zpp_lo, zpp_hi)
    show("delta=K_B-K_A", lo_v, hi_v)
    show("delta'", lo_d1, hi_d1)
    show("delta''", lo_d2, hi_d2)
    show("L", L_lo, L_hi)
    show("g=P(L)", g_lo, g_hi)
    show("g'", g1_lo, g1_hi)
    show("g''", g2_lo, g2_hi)


if __name__ == "__main__":
    main()