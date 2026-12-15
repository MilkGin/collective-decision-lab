"""Exact pairwise and uniform comparisons with degree four. Standard library only."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from math import prod, isqrt
import json

S = 10**22


def graph(weights, rows):
    """Repeated destination letters encode the complete multiset of neighbors."""
    assert set(weights) == set(rows)
    assert sum(weights[i]*len(rows[i]) for i in weights) == 4*sum(weights.values())
    assert all(3 <= len(row) <= 6 for row in rows.values())
    assert all(weights[i]*rows[i].count(j) == weights[j]*rows[j].count(i)
               for i in rows for j in rows)
    n = sum(weights.values())
    # One matching index per directed type pair. Repeated neighbors share a message.
    ids = {e: k for k, e in enumerate(sorted({(i, j) for i in rows for j in rows[i]}))}
    def inputs(i, omit=""):
        return tuple(ids[j, i] for j in rows[i].replace(omit, "", 1))
    return (tuple(inputs(i, j) for i, j in ids), tuple((weights[i], inputs(i)) for i in rows), n)


def build(name):
    """Construct and check a connected simple realization, including all counts."""
    if name == "R":
        weights, rows = {"R": 5}, {"R": "RRRR"}
    elif name == "T":
        weights, rows = dict(B=6, E=3), dict(B="EEE", E="BBBBBB")
    elif name == "F":
        weights = dict(A=20, B=6, Q=4, D=2, E=12)
        rows = dict(A="EEE", B="DEE", Q="QQQD", D="BBBQQ", E="AAAAAB")
    elif name == "G":
        weights = dict(A=40, B=12, C=4, D=4, E=24, F=1, G=4)
        rows = dict(A="EEE", B="DEE", C="DFGG", D="BBBCG", E="AAAAAB", F="CCCC", G="CCDG")
    elif name == "H":
        weights = dict(B=6, D=2, E=2, Q=4, F=3)
        rows = dict(B="DEE", D="BBBQQ", E="BBBBBB", Q="DFFF", F="QQQQ")
    else:
        assert name.startswith("L")
        k = int(name[1:])
        assert 1 <= k <= 9
        weights = dict(A=4, B=4, D=4, E=2)
        rows = dict(A="DDE", B="DEE", D="AAB11", E="AABBBB")
        for j in range(1, k+1):
            weights[str(j)] = 8*3**(j-1)
            rows[str(j)] = ("D" if j == 1 else str(j-1)) + 3*str(min(k, j+1))

    adj = {(x, i): set() for x, w in weights.items() for i in range(w)}
    def link(x, i, y, j):
        a, b = (x, i), (y, j)
        assert a != b and b not in adj[a]
        adj[a].add(b)
        adj[b].add(a)
    def complete(x, y):
        for i in range(weights[x]):
            for j in range(i+1 if x == y else 0, weights[y]):
                link(x, i, y, j)

    if name == "R":
        complete("R", "R")
    elif name == "T":
        complete("B", "E")
    elif name in ("F", "G", "H"):
        for i in range(weights.get("A", 0)):
            for j in range(3):
                link("A", i, "E", (3*i+j) % weights["E"])
        for i in range(weights["B"]):
            link("B", i, "D", i//3)
            for j in range(2):
                link("B", i, "E", (2*i+j) % weights["E"])
        if name == "G":
            complete("F", "C")
            for i in range(4):
                link("C", i, "G", i)
                link("C", i, "G", (i+1) % 4)
                link("D", i, "C", i)
                link("D", i, "G", i)
                if i % 2 == 0:
                    link("G", i, "G", i+1)
        else:
            complete("Q", "Q" if name == "F" else "F")
            for i in range(4):
                link("Q", i, "D", i//2)
    else:
        complete("B", "E")
        for i in range(4):
            link("A", i, "D", i)
            link("A", i, "D", (i+1) % 4)
            link("A", i, "E", i//2)
            link("B", i, "D", i)
        for j in range(1, k+1):
            for i in range(weights[str(j)]):
                if j == 1:
                    link("1", i, "D", i//2)
                else:
                    link(str(j), i, str(j-1), i//3)
        t = str(k)
        m = weights[t]
        for i in range(m):
            link(t, i, t, (i+1) % m)
            if i < m//2:
                link(t, i, t, i+m//2)
    seen = set()
    todo = [next(iter(adj))]
    while todo:
        v = todo.pop()
        if v not in seen:
            seen.add(v)
            todo.extend(adj[v]-seen)
    assert len(seen) == len(adj)
    for (x, _), nbrs in adj.items():
        assert Counter(y for y, _ in nbrs) == Counter(rows[x])
    return graph(weights, rows)


@lru_cache(None)
def model(name):
    return build(name)


@lru_cache(None)
def bracket(name, p):
    """Integer lower iterates and a directly checked strict supersolution."""
    arcs, sites, n = model(name)
    a, b = p.numerator, p.denominator
    q = b-a
    def image(z):
        return tuple((q*S**len(row)+a*prod(z[i] for i in row)) // (b*S**(len(row)-1))
                     for row in arcs)
    low = (q*S//b,)*len(arcs)
    for _ in range(120 if p >= F(1,2) else 1500):
        new = image(low)
        if low == new:
            break
        low = new
    # The floor alone is never used as an upper bound.
    mid = image(tuple(x+500 for x in low))
    high = tuple(x+500 for x in mid)
    assert max(high) < S and all(v < h for v,h in zip(image(high), high)), (name,p)
    assert all(q*S <= b*h and l <= h for l, h in zip(low, high))
    def score(z):
        return 1-sum(F(w*prod(z[i] for i in row), S**len(row)) for w,row in sites)/n
    return low, high, score(high), score(low)


def reg(p):
    """Bracket z^2+z+1=1/p for p>=1/3, then S_R=1-z^4."""
    assert F(1, 3) <= p < 1
    y = isqrt((4*p.denominator - 3*p.numerator)*S**2 // p.numerator)
    z = (y-S)//2
    return z, 1-F((z+1)**4, S**4), 1-F(z**4, S**4)


def early(a, b):
    """Monotonic endpoint separation for T versus R from 1/3 through 1/2."""
    if bracket("T", a)[2] > reg(b)[2]:
        return 1
    assert b-a > F(1, 10**6)
    mid = (a+b)/2
    return early(a, mid)+early(mid, b)


def derivative(name, a, b):
    """Bound S'_R from below and S'_name from above throughout [a,b]."""
    arcs, sites, n = model(name)
    lo, hi = bracket(name,b)[0], bracket(name,a)[1]
    assert max(hi)*10 < 7*S and F(1,2) <= a <= b <= F(51,100)
    u,v = b.numerator,b.denominator
    # Rounding up is safe. For each occurrence i multiply all other factors.
    def terms(row):
        return [prod(hi[j] for j in row[:k]+row[k+1:]) for k in range(len(row))]
    eqs = [(v*(S**len(r)-prod(lo[i] for i in r)), list(zip(r,terms(r))),
            v*S**(len(r)-1)) for r in arcs]
    y = [5*S]*len(arcs)
    for _ in range(40):
        y = [(c+u*sum(y[i]*x for i,x in row)+d-1)//d for c,row,d in eqs]
    upper = sum(F(w*sum(y[i]*x for i,x in zip(row,terms(row))), S**len(row))
                for w,row in sites)/n
    z = F(reg(b)[0], S)
    lower = 4*z**3/(b**2*(1+2*z))
    return lower-upper


def dec(name, a, b):
    margin = derivative(name,a,b)
    if margin > 0:
        return 1
    assert b-a > F(1,10**10)
    mid = (a+b)/2
    return dec(name,a,mid) + dec(name,mid,b)


def gap(name,p):
    return bracket(name,p)[2]-reg(p)[2], bracket(name,p)[3]-reg(p)[1]


def crossing(name,a,b):
    count = dec(name,a,b)
    assert gap(name,a)[0] > 0 > gap(name,b)[1]
    # Locate a crossing within a decimal interval of length 10^-12.
    step = 10**12
    l,h = int(a*step),int(b*step)
    assert F(l,step) == a and F(h,step) == b
    while h-l>1:
        mid = (l+h)//2
        x,y = gap(name,F(mid,step))
        if x>0:
            l=mid
        else:
            assert y<0
            h=mid
    assert gap(name, F(l,step))[0] > 0 > gap(name, F(h,step))[1]
    return {"order":model(name)[2], "domain":[str(a),str(b)],
            "interval":[l,h], "decreasing_cells":count}


def check():
    if not __debug__:
        raise RuntimeError("Keep assertions enabled.")
    out = {"early_cells": early(F(1,3), F(1,2)), "crossings": {}}
    for name in ("T","F","G","H","L2","L3","L4","L5","L7"):
        a,b = dict(L3=("0.5063","0.507"),L4=("0.5067","0.5068"),
                   L5=("0.50675","0.50678"),L7=("0.506758","0.50676")).get(name,("0.5","0.507"))
        out["crossings"][name] = crossing(name,F(a),F(b))
    # Consecutive certified wins cover the whole interval from .5 to .506759330133.
    frontier = F(1,2)
    for name in ("T", "F", "G", "H", "L2", "L3", "L4", "L5", "L7"):
        row = out["crossings"][name]
        assert F(row["domain"][0]) <= frontier
        new = F(row["interval"][0], 10**12)
        assert new > frontier
        frontier = new
    assert frontier == F("0.506759330133")

    # All table endpoints are strict. These are decimal enclosures, not rounded scores.
    assert model("R")[2] == 5
    values = {}
    for p in ("0.5", "0.503412873892", "0.505", "0.506", "0.50675"):
        data = {}
        for name in ("R", "T", "F", "G", "H", "L2", "L3", "L4", "L5", "L7"):
            lo, hi = bracket(name, F(p))[2:]
            k = int(lo * 10**15)
            assert F(k, 10**15) < lo <= hi < F(k+1, 10**15)
            data[name] = k
        values[p] = data
    assert values["0.5"]["F"] == 855017797457238
    assert values["0.5"]["G"] > values["0.5"]["F"] > values["0.5"]["T"]
    assert values["0.505"]["H"] > values["0.505"]["R"] > values["0.505"]["G"]
    # The 17-site witness dominates at the entire T vs R crossing bracket.
    q, r = [F(t, 10**12) for t in out["crossings"]["T"]["interval"]]
    assert bracket("H",q)[2] > max(bracket(name,r)[3] for name in ("R","T","F","G"))
    assert bracket("H",q)[2] - reg(r)[2] > F("0.0003101")
    assert gap("L4", F("0.50675"))[0] > F("0.000000018")
    out["score_floor_1e15"] = values
    return out


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
