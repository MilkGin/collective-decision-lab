"""Rational interval certificates for pair.md. Python 3 standard library only."""
from fractions import Fraction as F
from functools import lru_cache
import json

GRID = 1 << 96
# Lower endpoints in thousandths for degrees d=3 through d=12.
START = (732,581,486,422,380,346,319,297,278,261)


def floor_grid(a):
    return F((GRID*a.numerator)//a.denominator,GRID)


def ceil_grid(a):
    return -floor_grid(-a)


@lru_cache(None)
def bounds(d,p):
    """Least messages divided by r, at one rational parameter."""
    r = 1-p
    t = p*r**(d-2)
    assert p > F(1,d-1)
    Z = 1 + 3*t
    assert r*Z < 1 and Z**(d-1) <= 3
    Xlo = Ylo = F(1)
    Xhi = Yhi = ceil_grid(Z)
    for _ in range(32):
        Xlo,Ylo = floor_grid(1+t*Ylo**(d-1)),floor_grid(1+r*t*Xlo**d)
        Xhi,Yhi = ceil_grid(1+t*Yhi**(d-1)),ceil_grid(1+r*t*Xhi**d)
    assert 1 <= Xlo <= Xhi and 1 <= Ylo <= Yhi
    return r,t,Xlo,Ylo,Xhi,Yhi


def check_box(d,p0,p1):
    """Check an entire closed slab, including a nonzero interval of prices."""
    D = d+1
    r,t,X,Y,_,_ = bounds(d,p1)
    R,T,_,_,U,V = bounds(d,p0)
    # Lower and upper bounds on normalized messages are X,U and Y,V.
    x = r*X
    if (D+2)*R*U >= D or (d-1)*T*V**(d-2) >= 1:
        return False
    a = Y**d/(1-(d-1)*t*Y**(d-2))
    A = V**d/(1-(d-1)*T*V**(d-2))
    if R*A >= 1:
        return False
    lo = r*(X**d+d*t*a*X**(d-1))
    hi = R*(U**d+d*T*A*U**(d-1))
    if hi >= Y**d/U:
        return False
    b = (3*lo+Y**d/U)/4
    B = (hi+V**d/X)/2
    u,w = Y-1,V-1
    v,z = max(F(0),X-V),U-Y
    # Lower bounds on the three slope margins, after positive rescaling.
    return (1+(d-1)*r*a*u+r*r*X**D > 2*R*V**d+2*D*R*B*z
            and p0+r**3*X**D > R**2*(V**d+2*D*B*z+A*w)
            and Y**d+2*d*b*v > R*(2-x)*U**D+(1-x)*(D+1)*A*w)


def certificate(d,start):
    p0 = F(start,1000)
    p1 = next(F(i,1000) for i in range(start,1000)
              if 8*d*(1-F(i,1000))**(d-2) <= 1)
    stack = [(p0,p1,0)]
    total = F(0)
    count = depth = 0
    while stack:
        left,right,h = stack.pop()
        if check_box(d,left,right):
            total += right-left
            count += 1
            depth = max(depth,h)
        else:
            assert h < 30,(d,left,right)
            mid = (left+right)/2
            stack.extend(((left,mid,h+1),(mid,right,h+1)))
    assert total == p1-p0
    return dict(degree=d,start_milli=start,tail_milli=int(1000*p1),
                slabs=count,max_depth=depth)


def check():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    return [certificate(d,start) for d,start in enumerate(START,3)]


if __name__ == "__main__":
    print(json.dumps(check(),indent=2))
