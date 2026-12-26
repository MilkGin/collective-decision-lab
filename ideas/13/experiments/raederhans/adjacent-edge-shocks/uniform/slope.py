"""Check the derivative of the rescaled gap using integer arithmetic."""
from fractions import Fraction as Q
from pathlib import Path
import json
import runpy
from math import prod

HERE = Path(__file__).resolve().parent
OLD = runpy.run_path(str(HERE.parent/"reversals"/"roots.py"))
powers, value = OLD["powers"], OLD["value"]


def rows(n):
    if n <= 14:
        data = json.loads((HERE.parent/"finite"/f"n{n}.json").read_text())
        return data["matching"], data["adjacent"]
    loc = HERE/"m17.json" if n == 17 else HERE.parent/"reversals"/f"b{n}.json"
    return json.loads(loc.read_text())


def derivative(a):
    return [i*x for i,x in enumerate(a) if i]


def check(n):
    A, B = rows(n)
    a,b = powers(A), powers(B)
    u = len(a)-1
    k = [(u-j)*a[j]-(j+1)*a[j+1] for j in range(u)]
    assert min(k) >= 0 and max(k) > 0
    d = [x-y-z for x,y,z in zip(b,a+[0],[0]+a,strict=True)]
    m = [x+y for x,y in zip(d+[0],[0]+d,strict=True)]
    den = [0,0]+k
    # x(M' N - M N'), where x=(1-p)/p. No division of coefficients.
    terms = [(i,c) for i,c in enumerate(m) if c]
    w = [0]*(len(den)+len(m)-1)
    for j,y in enumerate(den):
        if y:
            for i,c in terms:
                w[i+j] += (i-j)*y*c
    changes = []
    for i,c in enumerate(w):
        if c:
            sign = 1 if c>0 else -1
            if not changes or changes[-1][1] != sign:
                changes.append((i,sign))
    assert [s for i,s in changes] == [1,-1]
    if n == 17:
        assert -d[7] == prod(range(1,14,2))
        assert value(w,Q(2,5)) > 0
        assert (5**n)*n**2 < 7**n
        for p,sgn in ((Q(4,5),-1),(Q(9,10),1)):
            assert sgn*(value(A,p)*value(derivative(B),p) -
                        value(B,p)*value(derivative(A),p)) > 0
    print(n, changes, flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions must be enabled.")
    for n in range(9,18):
        check(n)
