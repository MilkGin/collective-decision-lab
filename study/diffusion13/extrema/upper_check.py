"""Two-cone supporting line, graph witnesses and a finite positive example.

Only Fraction and integer comparisons certify strict inequalities. The
exceptional equality (5,6) follows symbolically from the definition of U.
"""
from collections import Counter
from fractions import Fraction as F
from math import isqrt
import json


def reduced_log(z):
    assert 1 <= z <= 2
    x = (z-1)/(z+1)
    lo = 2*sum(x**i/i for i in range(1, 81, 2))
    return lo, lo+2*x**81/(81*(1-x*x))


LN2 = reduced_log(F(2))


def log_bounds(z):
    """Outward rational interval for ln(z)."""
    z = F(z)
    assert z > 0
    if z < 1:
        lo, hi = log_bounds(1/z)
        return -hi, -lo
    power = 0
    while z > 2:
        z /= 2
        power += 1
    lo, hi = reduced_log(z)
    return lo+power*LN2[0], hi+power*LN2[1]


def terms(s, d):
    a = F(1, 2**s)
    b = F(3, 4)**d/2
    failure = a+b-a*b
    gain = (F(d, 4)-F(s, 2)-a*b*(1+F(d, 3))
            - (1+F(s, 2)-a)/2**(d+1))
    return failure, gain


def constants():
    fail, neg = terms(5, 6)
    B = -neg
    assert B > 1 and fail == F(30791, 262144)
    L, L_hi = log_bounds(1/fail)
    k, K = LN2
    j, J = log_bounds(F(4, 3))
    e, E = 1/(4*J)-1/(2*k), 1/(4*j)-1/(2*K)
    r, R = 3/(2*J), 3/(2*j)
    assert 0 < e <= E and 6*E*J < B
    u = (9*e+r*B)/(E*L_hi+B)
    U = (9*E+R*B)/(e*L+B)
    theta, Theta = (r-U)/E, (R-u)/e
    assert F('4.977368022') < u <= U < F('4.977368023')
    assert F('1.603070796') < theta <= Theta < F('1.603070797')
    assert F('0.232') < theta/(2*U*K) <= Theta/(2*u*k) < F('0.233')
    # The defining identities at the two contact points must enclose zero.
    assert 9+theta*B-U*L_hi <= 0 <= 9+Theta*B-u*L
    assert r-Theta*E-U <= 0 <= R-theta*e-u
    lambda_lo = (B-6*J*E)/(L_hi+6*J)
    lambda_hi = (B-6*j*e)/(L+6*j)
    assert F('0.20181') < lambda_lo <= lambda_hi < F('0.20182')
    return B, L, u, U, theta, Theta, e, E


def supporting_line():
    B, L, u, U, theta, Theta, e, E = constants()
    z = F('0.232')
    entropy = (-z*log_bounds(z)[1]-(1-z)*log_bounds(1-z)[1]
               -(1-z)*LN2[1])
    assert entropy > F('0.009')
    # The derivative of entropy minus (1-z) ln 2 is ln(2(1-z)/z).
    assert 2*(1-F('0.233')) > F('0.233')
    assert F(3, 4)**15/2 <= F(1, 128)
    assert log_bounds(F(127, 128))[0] > -F('0.008')
    comparisons = []
    for s in range(1, 7):
        for d in range(15):
            if (s, d) == (5, 6):
                continue
            failure, gain = terms(s, d)
            log_hi = log_bounds(1/failure)[1]
            slack = F(3*d, 2)-max(theta*gain, Theta*gain)-U*log_hi
            assert slack > F('0.007'), (s, d)
            comparisons.append((slack, s, d))
    lower, s, d = min(comparisons)
    assert (s, d) == (6, 8)
    return dict(strict_cases=len(comparisons), equality=[5, 6],
                smallest_certified_slack_at=[s, d],
                slack_floor_millionths=int(lower*10**6),
                U_floor_billionths=int(u*10**9))


def arm_masks(s, d):
    """Check a single left arm from edge states, with an external active h."""
    # First s bits are tips, the next one the direct edge, then d pairs.
    edges = s+1+2*d
    tip_mask = (1 << s)-1
    from_u = sum(1 << (s+1+2*i) for i in range(d))
    disconnected = missed_u = missed_targets = 0
    for mask in range(1 << edges):
        tips = mask & tip_mask
        direct = mask & (1 << s)
        u_open, h_open = mask & from_u, (mask >> 1) & from_u
        link = direct or (u_open & h_open)
        disconnected += not (tips and link)
        active = tips or link
        missed_u += not active
        reached = h_open | (u_open if active else 0)
        missed_targets += d-reached.bit_count()
    states = 1 << edges
    a, b = F(1, 2**s), F(3, 4)**d/2
    assert F(disconnected, states) == terms(s, d)[0]
    assert F(missed_u, states) == a*b
    assert F(missed_targets, states) == d*(F(1, 4)+a*b/3)
    return states


def distances(g, roots):
    q = list(roots)
    dist = dict.fromkeys(q, 0)
    for v in q:
        for w in g[v]:
            if w not in dist:
                q.append(w)
                dist[w] = dist[v]+1
    return dist


def histogram(g, marks, affected):
    """Every affected open neighborhood is a star forest with isolated marked tips.

    For roots seeing no mark in either layout only the unmarked ball is
    relevant. Recording each component of the neighbor graph includes the
    triangle edges that a degree/count test alone would miss.
    """
    def record(v):
        neighbors = g[v]
        unseen = set(neighbors)
        components = []
        while unseen:
            start = unseen.pop()
            comp = [start]
            for x in comp:
                new = unseen & g[x]
                unseen.difference_update(new)
                comp.extend(new)
            degrees = sorted((len(neighbors & g[x]), x in marks) for x in comp)
            size = len(comp)
            assert [d for d, tag in degrees] == [1]*(size-1)+[size-1]
            components.append(tuple(degrees))
        return (v in marks, tuple(sorted(components)))

    return Counter(record(v) for v in affected)


def cross_graph(s, d, M):
    """Realize the heterogeneous right side by shifts and verify both layouts."""
    assert 0 <= 6*M < d
    width = d+6
    n = 2*width*(1+M)
    ell = 1+isqrt(n-1)
    t = 6
    g, A, B = [], set(), set()

    def vertex():
        g.append(set())
        return len(g)-1

    def edge(u, v):
        assert u != v and v not in g[u]
        g[u].add(v)
        g[v].add(u)

    def pendant(u):
        v = vertex()
        edge(u, v)
        return v

    h, y, w = vertex(), vertex(), vertex()
    for other in [y, w]:
        v = h
        for _ in range(t+1):
            v = pendant(v)
        edge(v, other)
    for _ in range(ell):
        A.add(pendant(pendant(y)))
        B.add(pendant(pendant(w)))

    large = [[pendant(y) for _ in range(width)] for _ in range(2)]
    small = [[pendant(y) for _ in range(width*M)] for _ in range(2)]
    for i in range(width):
        for shift in range(d-6*M):
            edge(large[0][i], large[1][(i+shift) % width])
    for side in (0, 1):
        for i, v in enumerate(small[side]):
            for shift in range(6):
                edge(v, large[1-side][(i+shift) % width])
    for side in (0, 1):
        for group, tips, degree in ((large[side], s, d), (small[side], 5, 6)):
            for v in group:
                assert len(g[v]) == degree+1
                u = pendant(h)
                for _ in range(degree):
                    edge(pendant(u), h)
                for _ in range(tips):
                    A.add(pendant(u))
                    B.add(pendant(v))
    assert len(distances(g, [h])) == len(g)
    assert distances(g, A)[h] == 2 and distances(g, B)[h] > t
    affected = (A | B) | {w for v in A | B for w in g[v]}
    assert histogram(g, A, affected) == histogram(g, B, affected)
    assert sum(map(len, g))//2-len(g)+1 == 3*width*(d+6*M)
    return len(g)


def positive_example():
    """An implicit finite block with strictly positive surplus."""
    B, L, u, U, theta, Theta, e, E = constants()
    s, eta = 10**11, F(1, 10**6)
    k, K = LN2
    j, J = log_bounds(F(4, 3))
    d = 1+int(s*k/J)
    assert (d-1)*J < s*k <= s*K <= d*j
    M = int(e*s*k/(B+eta))
    assert M <= e*s*k/(B+eta) <= E*s*K/(B+eta) < M+1
    big = 2*(d+6)
    n = big*(M+1)
    ell = 1+isqrt(n-1)
    assert min(ell, n-1, d-6*M, s) >= 1000
    error = F(3, 4)**1000
    # One failed external h, one failed y, and up to six failed large
    # neighbors. The left indicators for tips never need h.
    left_loss = (7*M+d+1)*error
    right_loss = (F(7, 2)*M+1+F(s, 2))*7*error
    large_ab_loss = (1+F(d, 3))*error
    surplus = big*(F(d, 4)-F(s, 2)-B*M-left_loss-right_loss-large_ab_loss)
    surplus -= F(3, 2)*(16+4*ell)
    assert surplus > 0
    # Failure on the large arm is bounded by 2*2^(-s).
    upper = (9*M+F(3*d, 2))/(L*M+(s-1)*k)
    assert U < upper < F('4.977369')
    return dict(s=s, d=d, M=M, surplus_lower_floor=int(surplus),
                ratio_upper_ceiling_billionths=int(upper*10**9)+1)


def check():
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled.")
    cases = [(4, 8, 1), (8, 13, 2), (13, 23, 3)]
    states = sum(arm_masks(s, d) for s, d in
                 [(1, 0), (2, 1), (3, 3), (5, 6)])
    return dict(line=supporting_line(), arm_masks=states,
                graph_orders=[cross_graph(*case) for case in cases],
                finite=positive_example())


if __name__ == "__main__":
    print(json.dumps(check(), indent=2, sort_keys=True))
