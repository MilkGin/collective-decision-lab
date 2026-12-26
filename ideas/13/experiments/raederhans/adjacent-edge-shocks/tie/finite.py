"""Strict enclosures for the critical-shock gap at right ties, 9 <= n <= 18."""
from decimal import Decimal, localcontext
from fractions import Fraction as F
from pathlib import Path
import json
import runpy

HERE = Path(__file__).resolve().parent
lib = runpy.run_path(str(HERE.parent/"uniform"/"slope.py"))
precision = 10**15


def bracket(a, b):
    # Only propose an interval. Endpoints are checked using integers below.
    with localcontext() as ctx:
        ctx.prec = 160
        lo, hi = precision//2, precision
        while hi-lo > 1:
            mid = (lo+hi)//2
            p = Decimal(mid)/precision
            if lib["value"](a,p) < lib["value"](b,p):
                lo = mid
            else:
                hi = mid
    return lo,hi


def evaluate(row, k):
    """Exact numerator of R at k/precision, and conditional mean triggers."""
    mass = deriv = 0
    for i, v in enumerate(reversed(row)):
        power = v*precision**i
        mass = k*mass+power
        deriv = k*deriv+(len(row)-1-i)*power
    assert mass > 0
    return mass, (len(row)-1-F(deriv,mass))*F(precision-k,precision)


def t_bounds(p):
    q = 1-p
    lo = sum(q**j/j for j in range(1,49))
    return lo,lo+q**49/(49*p)


def display(lo, hi, digits):
    scale = 10**digits
    a = int(lo*scale)
    assert a < lo*scale < hi*scale < a+1
    return f"{a//scale}.{a%scale:0{digits}}"


def test(n):
    a,b = lib["rows"](n) if n < 18 else json.loads((HERE.parent/"pivot"/"f18.json").read_text())
    assert len(a)+1 == len(b)
    lo, hi = bracket(a,b)
    al,ja_hi = evaluate(a,lo)
    ah,ja_lo = evaluate(a,hi)
    bl,jb_hi = evaluate(b,lo)
    bh,jb_lo = evaluate(b,hi)
    assert al*precision < bl and ah*precision > bh and precision//2 < lo
    p0,p1 = F(lo,precision), F(hi,precision)
    j0,j1 = jb_lo-ja_hi, jb_hi-ja_lo
    assert 0 < j0 < j1
    d0,d1 = j0/(1-p0)-1,j1/(1-p1)-1
    t0,t1 = t_bounds(p1)[0], t_bounds(p0)[1]
    s0,s1 = d0/((2*n-4)*t1*t1),d1/((2*n-4)*t0*t0)
    assert 0 < s0 < s1 and s1-s0 < F(1,10**7)
    print(n,display(p0,p1,8),display(n*p0**(2*n-4),n*p1**(2*n-4),6),
          display(d0,d1,5),display(s0,s1,5), flush=True)
    return s0,s1


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions must be enabled.")
    print("n  p2  c_n  K_A-K_B  normalized   (each number rounded down)")
    gaps = [test(n) for n in range(9,19)]
    assert all(x[1] < y[0] for x,y in zip(gaps,gaps[1:]))
