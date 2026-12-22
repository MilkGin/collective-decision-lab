"""Verify the 18-vertex certificate or compare a rebuild with an older file."""
import argparse
from fractions import Fraction as F
import json
from math import comb, prod
from pathlib import Path
import runpy

here = Path(__file__).resolve().parent
old = runpy.run_path(str(here.parent/"uniform"/"roots.py"))
lib = old["library"]


def compare(n, data):
    if n <= 14:
        rows = json.loads((here.parent/"finite"/f"n{n}.json").read_text())
        assert data == [rows["matching"], rows["adjacent"]]
    else:
        file = here.parent/"uniform/m17.json" if n == 17 else here.parent/"reversals"/f"b{n}.json"
        assert data == json.loads(file.read_text())
    print(n, "all coefficients match")


def runs(arr):
    result = []
    for i,a in enumerate(arr):
        if a and (not result or a*result[-1][1] < 0):
            result.append((i,1 if a>0 else -1))
    return result


def slope(A,B):
    a,b = lib["powers"](A), lib["powers"](B)
    u = len(A)-1
    # Disconnections at eight shocks, counted directly on singleton cuts.
    def matching(k):
        return prod(range(1,k,2))
    num_a = 4*matching(16)
    num_b = 2*matching(16)+15*(16*matching(14)+comb(14,2)*matching(12))
    assert all(row[i] == comb(len(row)-1,i) for row in (a,b) for i in range(8))
    assert comb(u,8)-a[8] == num_a and comb(u+1,8)-b[8] == num_b
    print("eight shocks", num_a, num_b, num_b-num_a, flush=True)
    k = [(u-j)*a[j]-(j+1)*a[j+1] for j in range(u)]
    assert min(k) >= 0 and max(k) > 0
    d = [y-x-z for y,x,z in zip(b,a+[0],[0]+a,strict=True)]
    m = [x+y for x,y in zip(d+[0],[0]+d,strict=True)]
    N = [0,0]+k
    w = [0]*(len(N)+len(m)-1)
    terms = [(i,y) for i,y in enumerate(m) if y]
    for j,z in enumerate(N):
        if z:
            for i,y in terms:
                w[i+j] += (i-j)*y*z
    changes = runs(w)
    print("W", changes, flush=True)
    assert [s for i,s in changes] == [1,-1]
    val = lib["value"]
    assert val(w,F(2,5)) > 0 and 5**10*18 < 7**10
    def deriv(row):
        return [i*z for i,z in enumerate(row) if i]
    for p,sgn in ((F(4,5),-1),(F(9,10),1)):
        assert sgn*(val(A,p)*val(deriv(B),p)-val(B,p)*val(deriv(A),p)) > 0
    print("normalized gap decreases for p >= 5/7, ordinary ratio slopes -,+",
          flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions must be enabled.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n", nargs="?", type=int, choices=range(8,19), default=18)
    parser.add_argument("file", nargs="?", type=Path, default=here/"f18.json")
    args = parser.parse_args()
    data = json.loads(args.file.read_text())
    if args.n == 18:
        old["verify"](18, args.file)
        slope(*data)
    else:
        compare(args.n, data)
