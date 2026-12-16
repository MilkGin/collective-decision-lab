"""Finite obstruction to four-regular optimality. No external data or packages."""
from fractions import Fraction as F
from functools import lru_cache
from math import isqrt, prod
from string import ascii_uppercase

D_ROWS = "DTV AXY CRP ESK AFW EFM ICZ IDQ HBL HJU GJN BGO".split()
E_ROWS = "GXUMLZ JVZOWN BKLQWN HUQOPM FDVSPR ACRSYT EIKTYX".split()
S = 10**22
H = 10
START = F("0.506759330133")
STOP = F("0.506762964")


def model():
    """Check the simple connected core and construct the message indices."""
    adj = [set() for _ in range(45)]
    for i, text in enumerate(D_ROWS + E_ROWS, 26):
        assert len(set(text)) == len(text) == (3 if i < 38 else 6)
        for letter in text:
            j = ascii_uppercase.index(letter)
            adj[i].add(j)
            adj[j].add(i)
    stubs = [2 if 26 <= i < 38 else 0 for i in range(45)]
    assert [len(v)+s for v, s in zip(adj, stubs)] == [3]*26+[5]*12+[6]*7
    assert sum(map(len, adj))+sum(stubs) == 4*len(adj)
    seen, stack = {0}, [0]
    while stack:
        for j in adj[stack.pop()]:
            if j not in seen:
                seen.add(j)
                stack.append(j)
    assert len(seen) == len(adj)
    edges = [(i, j) for i, a in enumerate(adj) for j in sorted(a)]
    pairs = {pair: t for t, pair in enumerate(edges)}
    # Index -1 is the common upper bound on the incoming stub messages.
    incoming = [tuple(pairs[j, i] for j in sorted(a))+(-1,)*stubs[i]
                for i, a in enumerate(adj)]
    return [(i, pairs[j, i]) for i, j in edges], incoming


ARCS, SITES = model()


def root(p):
    """Scaled regular message rounded down."""
    return (isqrt((4*p.denominator-3*p.numerator)*S**2//p.numerator)-S)//2


def ceildiv(x, y):
    return (x+y-1)//y


@lru_cache(None)
def core(p):
    """Upper bounds on the sum of site failures and the 12 outgoing messages."""
    u, v = p.numerator, p.denominator
    z = root(p)+1
    den = [S**(len(row)-1) for row in SITES]

    def products(x):
        return [prod(x[i] for i in row) for row in SITES]

    x = [(v-u)*S//v]*len(ARCS)+[z]
    # This loop only proposes an upper vector. Verify it independently below.
    for _ in range(110):
        vals = products(x)
        y = [((v-u)*S*den[i]*x[j]+u*vals[i]*S)//(v*den[i]*x[j])
             for i, j in ARCS]+[z]
        if x == y:
            break
        x = y
    x = [t+500 for t in x[:-1]]+[z]
    vals = products(x)
    assert all((v-u)*S*den[i]*x[j]+u*vals[i]*S < v*t*den[i]*x[j]
               for t, (i, j) in zip(x, ARCS))
    assert all((v-u)*S <= t*v <= S*v for t in x)
    total = sum(ceildiv(value, m) for value, m in zip(vals, den))
    out = [ceildiv((v-u)*S*den[i]*z+u*vals[i]*S, v*den[i]*z)
           for i in range(26, 38)]
    return total, out


def lower(a, b):
    """Lower bound on the total survival excess for all p in [a,b]."""
    total, out = core(a)
    z = root(b)
    assert max(out) < z
    q = b.numerator*z*z//(b.denominator*S)
    assert 0 < 3*q < S
    extra = 0
    for t in out:
        x = [(z-t)*S//z]+[0]*H
        y = [0]*H
        for _ in range(68):
            # x[0] fixed. The last entry of y is the common leaf-edge deficit.
            # Descending x and ascending y implement a simultaneous update.
            for i in reversed(range(H)):
                x[i+1] = q*(S**3-(S-x[i])*(S-y[i])**2)//S**3
            for i in range(H-1):
                y[i] = q*(S**3-(S-y[i+1])**3)//S**3
            y[-1] = x[-1]
        extra += 2*sum(3**i * (z**4 * (S**4-(S-x[i])*(S-y[i])**3)//S**7)
                       for i in range(H))
    return 45*z**4//S**3-total+extra


def interval(a, b):
    v = lower(a, b)
    if v > 0:
        return 1, v
    assert b-a > F(1, 10**16)
    c = (a+b)/2
    n, u = interval(a, c)
    m, w = interval(c, b)
    return n+m, min(u, w)


def check():
    if not __debug__:
        raise RuntimeError("Keep assertions enabled")
    assert H >= 2 and START <= STOP
    order = 45+24*(3**H-1)//2
    endpoint = lower(STOP, STOP)
    cells, margin = interval(START, STOP)
    assert endpoint > 0 and margin > 0
    return dict(order=order, cells=cells, total_excess_floor=margin,
                endpoint_floor=endpoint, scale=S, start=str(START), stop=str(STOP))


if __name__ == "__main__":
    print(check())
