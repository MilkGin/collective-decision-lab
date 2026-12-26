"""Exact checks for the tree comparison in LEFT.md. Python standard library."""
from fractions import Fraction as Q
from math import comb, factorial
from pathlib import Path
from runpy import run_path

E = run_path(str(Path(__file__).with_name("constants.py")))["exp_upper"]


def constants():
    # Diffuse degree sequences. See equations (3)-(8).
    assert E(Q("4.605")) < 100 and E(Q("-4.606"))*100 < 1
    assert Q("6.92")**50 > 100**21 and Q("6.9")**50 < 100**21
    assert Q(42,100)*2 < 1-1/Q("6.9")
    A, U, J, K = map(Q, ("1.424","2.51","1.08",".538"))
    assert 1+Q("5.92")/14 < A and Q("5.92")**2/14 < U
    assert 1-Q(14,98)-1/(Q(".98")*Q("9.21"))-3*Q(".0692") > K
    assert E(8*Q(".09212"))/(2*Q(".99")*Q(".98")) < J
    slope = K*K-Q(".02")*(A*A+U/2)-J*A**4/100**2
    assert slope > Q(".223")
    assert Q(".223")*Q("9.21")**2*Q(".95")-2*A**4-J*A**6 > 0
    assert (15/Q(".14"))**2/factorial(15) < Q(".0001")
    assert Q(".98")*Q(".99")-Q(".0001") > Q(".95")
    assert Q(".97")*Q(".96")/E(Q(".06")*Q("4.606"))*(1-E(-Q("1.72")*Q("4.605"))) > Q(".69")
    # Concentrated sequences, n >= 500.
    assert E(Q("6.214")) < 500 and E(Q("-6.215"))*500 < 1
    t = Q(".025")
    assert 2*Q("6.215")/500 < t
    for u in (Q(".14"), Q(".75")):
        # 1 - log(un) + (un+1)y/n <= -15 y/(un)
        assert E(1-(1-u-Q(1,500)-15/(500*u))*Q("6.214")) < u
    assert E(4*t)/2 < Q(".56")
    assert E(Q(".146")*Q("6.215"))/70 < Q(".56")
    assert E(t)+E(3*t)/Q(".44") < 4
    assert Q("1.5")*(E(3*t)+E(6*t)/Q(".44")) < 6
    assert Q(4)+Q(32,500)+Q(1,500**12) < 5
    # Near-star remainder.
    assert E(1+13*t) < 10*Q(".55")
    assert 4*E(1+(-Q(".5")+Q(6,500))*Q("6.214")) < Q(".55")
    b = Q(".55")
    near = sum((1+4*j)*E(t*j*(j+3))/factorial(j) for j in range(10))
    near += b**10*(41/(1-b)+4*b/(1-b)**2)
    assert near < 30
    assert 30+Q(1,500) < Q(".69")*500
    print("Diffuse bound and n >= 500 tail constants passed.")


# Positive fixed-point upper bounds. Use p_0^n = n^(-2) to keep powers short.
S = 10**22


def ceildiv(a,b):
    return (a+b-1)//b


def root(n):
    lo, hi = 0, S
    target = S**n
    while lo+1 < hi:
        k = (lo+hi)//2
        if k**n*n*n < target:
            lo = k
        else:
            hi = k
    assert lo**n*n*n < target <= hi**n*n*n
    return hi, ceildiv(S*S,lo)


def table(x,n):
    row = [S]
    for _ in range(n):
        row.append(ceildiv(row[-1]*x,S))
    return row


def power(x,k):
    res = S
    while k:
        if k%2:
            res = ceildiv(res*x,S)
        x = ceildiv(x*x,S)
        k //= 2
    return res


def moments(n,r,g):
    # The entry for a>=5 is merged into the coefficient of rho^5.
    coef = [S,0,0,0,0,0]
    val = S
    for a in range(1, (n-2)//2+1):
        val = ceildiv(val*g[a-1+r],S)
        coef[min(5,a)] += ceildiv(val-S,factorial(a))
    return coef


def evaluate(coef,a,b):
    v = 0
    for w in reversed(coef):
        v = w+ceildiv(v*a,b)
    return v


def finite(n):
    p0,g0 = root(n)
    p,g = table(p0,n),table(g0,n)
    ordinary,special = (moments(n,r,g) for r in (0,1))
    total = 0
    L = n-2
    for z in range(L-14*n//100):
        k = L-z
        b0 = evaluate(ordinary,z,n-1)
        b1 = evaluate(special,z,n-1)
        extra = power(b0,n-5)*power(b1,4)
        centre = (n-4)*S+ceildiv(4*z*g[k],L)
        q,rem = divmod(1+k*z+comb(z,2),n)
        num = comb(L,z)*(n-1)**z*p[rem]*extra*centre
        total += ceildiv(num,S**3*n**(2*q))
    assert total*100 < 69*n*n*S, n
    return Q(total,n*n*S)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions must be enabled.")
    constants()
    upper,n = max((finite(n),n) for n in range(100,500))
    print("n=100..499: largest normalized upper bound", upper, "at", n)
