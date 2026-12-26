"""Exact adjacent-pair and independent-edge survival polynomials, standard library."""
from functools import cache
from itertools import combinations
from fractions import Fraction
import argparse
from math import comb, factorial
from pathlib import Path
import json


# Transition indices from Section 14. The first change can depend on k.
PAIR_CHANGES = {9:(63,92), 10:(78,155), 11:(97,238), 12:(119,346),
                13:(144,481), 14:(172,648)}
TOTAL_CHANGES = {6:(7,8,28), 7:(10,11,77), 8:(13,15,157), 9:(16,20,279),
                 10:(20,26,452), 11:(25,32,685), 12:(39,39,989),
                 13:(46,46,1374), 14:(54,54,1849)}


def polynomial(n, missing):
    """Root-component recursion. Rows by edge power, columns by shock power."""
    graph = set(combinations(range(n), 2)) - set(missing)
    deg = tuple(sum(v in e for e in graph) for v in range(n))
    m, N = len(graph), sum(comb(d, 2) for d in deg)
    # An ordered deletion of blocks gives at most n! 2^(n-1) terms
    # before expanding its product of at most m distinct cut factors.
    bits = (factorial(n) << (n-1+m)).bit_length()+1
    stride = N+1
    ordinary = {v for v, d in enumerate(deg) if d == n-1 and v != 0}

    @cache
    def component(state):
        # (vertex, remaining degree in the full host after marked edges)
        if len(state) == 1:
            return 1
        total = 1
        for flags in range(1, 1 << (len(state)-1)):
            stay, drop = [state[0]], []
            for j, item in enumerate(state[1:]):
                (drop if flags >> j & 1 else stay).append(item)
            # Work along the cut one vertex at a time. Group outcomes with
            # the same updated degrees in the retained set.
            current = {tuple(d for v, d in stay): 1}
            for u, du in drop:
                nbr = [i for i,(v,d) in enumerate(stay)
                       if (min(u,v), max(u,v)) in graph]
                choices = [(choice, k*stride + comb(du,2)-comb(du-k,2), (-1)**k)
                           for k in range(len(nbr)+1) for choice in combinations(nbr,k)]
                nxt = {}
                for ds, coef in current.items():
                    for choice, power, sign in choices:
                        new = list(ds)
                        inc = power
                        for i in choice:
                            new[i] -= 1
                            inc += new[i]
                        key = tuple(new)
                        nxt[key] = nxt.get(key,0) + ((sign*coef) << (bits*inc))
                current = nxt
            for ds, weight in current.items():
                fixed = [(v,d) for (v,_),d in zip(stay,ds) if v not in ordinary]
                free = sorted(d for (v,_),d in zip(stay,ds) if v in ordinary)
                key = tuple(fixed + list(zip(sorted(ordinary),free)))
                total -= weight * component(key)
        return total

    code = component(tuple(enumerate(deg)))
    component.cache_clear()
    half = 1 << (bits-1)
    out = []
    for _ in range(m+1):
        row = []
        for i in range(N+1):
            value = ((code+half) % (2*half))-half
            row.append(value)
            code = (code-value) >> bits
        out.append(row)
    assert not code and sum(map(sum,out)) == 1
    assert not any(map(any,out[:n-1]))
    return out


def edge_counts(rows):
    """Subset counts after s=y/(1+y), clearing (1+y)^m."""
    m = len(rows)-1
    return [[sum(col[i]*comb(m-i,k-i) for i in range(k+1))
             for col in zip(*rows)] for k in range(m+1)]


def bern(poly):
    """Coefficients of (1+x)^d poly(1/(1+x))."""
    d = len(poly)-1
    out = [0]*(d+1)
    for i,c in enumerate(poly):
        if c:
            for j in range(d-i+1):
                out[j] += c
                c = c*(d-i-j)//(j+1)
    return out


def diff(a,b,scaled):
    u, v = len(a)-1, len(b)-1
    assert v == u+1
    h, k = (v,u) if scaled else (1,1)
    out = [0]*(v*k+1)
    for i,r in enumerate(a):
        out[i*h] += r
    for i,r in enumerate(b):
        out[i*k] -= r
    return out


def hosts(n):
    return [polynomial(n, q) for q in (((0,1),(2,3)), ((0,1),(0,2)))]


def value(poly, p):
    result = 0
    for c in reversed(poly):
        result = result*p + c
    return result


HERE = Path(__file__).resolve().parent
# Lower endpoints of open crossing brackets in millionths of p_A, s=1.
TOTAL = {6:(220653,747849), 7:(175003,848811), 8:(158424,889276),
         9:(144561,911243), 10:(133127,925098), 11:(123734,934714),
         12:(115836,941847), 13:(109057,947397), 14:(103147,951867)}
PAIR = {9:(368431,541178), 10:(315891,635033), 11:(279204,689268),
        12:(249981,727330), 13:(226233,756229), 14:(206586,779197)}


def brackets(n, a, b, total):
    """Certify two open intervals in p_A units at edge survival one."""
    left, right = (TOTAL if total else PAIR)[n]
    u, v = len(a)-1, len(b)-1
    scale = 1 << 50
    for j, positive in [(left,True),(left+1,False),(right,False),(right+1,True)]:
        p = Fraction(j,10**6)
        q = p
        if total:
            lo, hi = 0, scale
            target = p**u
            while lo+1 < hi:
                mid = (lo+hi)//2
                if mid**v*target.denominator <= target.numerator*scale**v:
                    lo = mid
                else:
                    hi = mid
            q = Fraction(hi if positive else lo, scale)
        # By monotone coupling the chosen bound is adverse to the claim.
        assert (value(a,p)-value(b,q)) * (1 if positive else -1) > 0


def prefix(poly):
    """Descartes transform until the highest binomial degree dominates forever."""
    d = len(poly)-1
    terms = [(d-i,x) for i,x in enumerate(poly) if x]
    assert terms[0][1] > 0
    out = []
    for j in range(terms[0][0]+1):
        out.append(sum(x for _,x in terms))
        if j % 10 == 0 and terms[0][1] > sum(abs(x) for _,x in terms[1:]):
            # C(h,j)/C(h_max,j) is nonincreasing in j for h<h_max.
            break
        terms = [(h,x*(h-j)//(j+1)) for h,x in terms if h > j]
    return out


def two_changes(rows, n, total):
    """Bound variations in every positive mixture, including single rows."""
    turns = []
    for row in rows:
        nz = [i for i,x in enumerate(row) if x]
        assert row[nz[0]] > 0 and row[nz[-1]] > 0
        flips = [j for i,j in zip(nz,nz[1:]) if row[i]*row[j] < 0]
        assert len(flips) == 2
        turns.append(flips)
    bounds = [(min(indices), max(indices)) for indices in zip(*turns)]
    if total:
        first, last, second = TOTAL_CHANGES[n]
    else:
        first, second = PAIR_CHANGES[n]
        last = first
    assert bounds == [(first, last), (second, second)]
    assert bounds[0][1] < bounds[1][0]
    for direction,(lo,hi) in zip((1,-1),bounds):
        # In a transition band seek C[j+1] < h*C[j] in every row.
        # Reverse both signs for the second band.
        assert all(direction*row[lo-1] > 0 > direction*row[hi] for row in rows)
        for j in range(lo,hi-1):
            pairs = [(direction*r[j], direction*r[j+1]) for r in rows]
            lower = max([Fraction(0)]+[Fraction(y,x) for x,y in pairs if x>0])
            upper = min(Fraction(y,x) for x,y in pairs if x<0)
            factor = (lower+upper)/2
            assert factor > 0 and all(y < factor*x for x,y in pairs)
    return bounds


def certify(n, rows):
    """Check all edge-survival levels and both calibrations."""
    m = comb(n,2)-2
    u = n*comb(n-1,2)-4*(n-2)
    v = u+1
    for M, table in zip((u,v), rows, strict=True):
        assert len(table) == m+1 and all(len(r) == M+1 for r in table)
        assert not any(map(any,table[:n-1]))
        assert sum(map(sum,table)) == 1
    a, b = map(edge_counts,rows)
    if n >= 8:
        old = json.loads((HERE.parent/f'finite/n{n}.json').read_text())
        assert a[m] == old['matching'] and b[m] == old['adjacent']
    pair_rows, total_rows, gains = [], [], []
    for k in range(n-1, m+1):
        for row, size in [(a[k],u), (b[k],v)]:
            assert all(0 <= w <= comb(m,k)*comb(size,j) for j,w in enumerate(bern(row)))
        base = bern(diff(a[k],b[k],False))
        if n <= 8:
            assert min(base) >= 0 and max(base) > 0
        else:
            pair_rows.append(base)
        delta = diff(a[k],b[k],True)
        if n <= 5:
            scaled = bern(delta)
            assert min(scaled) >= 0 and (max(scaled) == 0) == (n == 4 and k == m)
            continue
        scaled = prefix(delta)
        if n == 8:
            assert scaled[14] < 1000*scaled[13]
        total_rows.append(scaled)
        if n <= 8:
            lower = (1+Fraction(2,3*v))/2
            assert lower**v < Fraction(1,2**u)
            aa, bb = value(a[k],Fraction(1,2)), value(b[k],lower)
            assert 0 < aa < bb
            gains.append(bb/aa-1)
    print(f'n={n}, k={n-1}..{m}, shock counts={u},{v}')
    if gains:
        floor = {6:140, 7:1051, 8:2078}[n]
        assert min(gains) > Fraction(floor, 10000)
        print('  equal total rate: minimum witness gain >', floor, '/ 10000')
    for total, seq in [(False,pair_rows),(True,total_rows)]:
        protocol = 'total' if total else 'pair'
        if seq:
            brackets(n,a[m],b[m],total)
            print(f'  {protocol}: two changes, transition bounds {two_changes(seq, n, total)}')
        else:
            exception = ' except for a tie at s=1' if total and n == 4 else ''
            print(f'  {protocol}: A strictly wins{exception}')


def pure(n):
    old = json.loads((HERE.parent/f'finite/n{n}.json').read_text())
    a,b = old['matching'],old['adjacent']
    assert value(a,Fraction(1,2)) < value(b,Fraction(1,2))
    for total in (False,True):
        rows = [prefix(diff(a,b,True))] if total else [bern(diff(a,b,False))]
        brackets(n,a,b,total)
        print(f'n={n}, s=1, total={total}, {two_changes(rows, n, total)}, last tested j={len(rows[0])-1}')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--subsets', type=Path, help='compare with s4.json through s8.json from subsets.cpp')
    parser.add_argument('--rebuild', type=int, choices=range(4,9), nargs='+',
                        help='also compare with root-component recursion (slow for 8)')
    args = parser.parse_args()
    data = json.loads((HERE/'coefficients.json').read_text())
    assert set(data) == {str(n) for n in range(4,12)}
    for n in range(4,15):
        if n >= 12:
            pure(n)
            continue
        rows = data[str(n)]
        if args.subsets and n <= 8:
            assert json.loads((args.subsets / f's{n}.json').read_text()) == rows
        if args.rebuild and n in args.rebuild:
            assert hosts(n) == rows
        certify(n, rows)
