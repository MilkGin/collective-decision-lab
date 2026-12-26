"""Check both derivative bounds for n=12..31. See LEFT.md."""
from pathlib import Path
import runpy
from math import comb

tree_polynomials = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                                        'first_crossing.py'))['tree_polynomials']


def transformed(h):
    """Integer coefficients of (2+2t)^d h(t/(2+2t))."""
    d = len(h)-1
    out = [0]*len(h)
    for i, c in enumerate(h):
        if not c:
            continue
        w = c << (d-i)
        for j in range(d-i+1):
            out[i+j] += w
            w = w*(d-i-j)//(j+1)
    return out


def check(n):
    e = 3*comb(n-1, 2)-5
    u = n*comb(n-1, 2)-4*(n-2)
    a,b,j = tree_polynomials(n)
    assert a[0] == 8 and b[0] == j[0] == 0
    for toggle in (0,1):
        h = [0]*(max(len(a),len(b),len(j))-1)
        for k,w in enumerate(a[1:],1):
            h[k-1] -= (u+toggle)*k*w
        for sign, poly in ((1,b),(-1,j)):
            for k,w in enumerate(poly[1:],1):
                h[k-1] += sign*(u*k-toggle*e)*w
        t = transformed(h)
        assert t[0] >= 0 and min(t[1:]) > 0, (n,toggle,t[0],min(t[1:]))
        assert (t[0] == 0) == (toggle == 1 and n == 12)
    print(n, 'both derivative tests passed, degree',len(h)-1)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions must be enabled.')
    for size in range(12,32):
        check(size)
    print('Both protocols, all 40 polynomials passed.')
