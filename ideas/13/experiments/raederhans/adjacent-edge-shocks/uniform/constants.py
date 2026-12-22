"""Rational checks for TAIL.md. No floating point or external libraries."""
from functools import cache
from fractions import Fraction as Q


@cache
def exp_upper(x):
    """Upper bound for exp(x) when |x| <= 32, rounded up to 40 decimals."""
    x = Q(x)
    assert abs(x) <= 32
    term = total = Q(1)
    for j in range(1, 141):
        term *= abs(x)/j
        total += term
    val = 1/total if x < 0 else total + term*abs(x)/(141-abs(x))
    scale = 10**40
    return Q(-(-val*scale//1), scale)


E = exp_upper


def ranges():
    n, y = 3500, Q("8.161")
    assert E(Q("8.16")) < n and E(-y)*n < 1
    assert E(Q("3.48")) < 4*Q("8.16") and 4*y*E(Q("4.66")) < n
    assert E(Q("-5.86"))*350 < 1
    t, z = Q(".00084"), Q(".00934")
    assert 4*y/n < z and Q("5.86")/(2*n-4) < t
    assert 4*y*(y-Q("3.48"))/(2*n-4)*E(t) < Q(".022")
    assert Q(".022")/(2*(1-z)) < Q(".012")
    assert 1/(1-z) < Q("1.01")
    assert E(Q("-.694"))*2 < 1
    m = n-1
    # Giant component argument and lower bound for L.
    rate = Q(".988")*10
    assert Q(".694") - rate*3*m/(16*n) < -1
    assert E(-rate*m/(2*n)) < Q(".0072")
    assert Q(".694")/n + Q(".0072")/Q(".9928") < Q(".009")
    # Maximum degree. Ratios decrease after division by n^(-.05).
    assert 5*E(1+15*t+Q(".1"))*4*n/(2*n-4) < 31
    assert Q(n, 4*n-8) < Q(".251") and E(1+15*t) < 3
    assert 31*y*y*E(-Q(".95")*Q("8.16")) < 1
    assert 3*E(-Q(".749")*Q("4.66")+Q(".05")*y) < 1
    assert Q(".01")*(2*n-4)/n > Q(".0199")
    assert n*n*E(-Q(".0109")*n/2)**2 < Q(1, 10**8)
    assert E(2)+Q(1, 10**8) < 8
    # Large cuts. After factoring f L, the coefficient of c is negative.
    slope = Q("1.01")/n - Q(".988")*(Q(".09")*(Q(m,n))**2-Q(5,n*n))
    assert slope*10 + Q(".694") + Q(".009") < -Q(".1")
    assert E(-30) < Q(1, 10**8)
    # Small cuts, including the factorial sum in (5).
    assert E(3*t)/2 < Q(".51")
    assert E(Q(".051")*y)*10/n < Q(".51")
    assert (Q(n,10)+2)/(2*n-4) <= Q(".051")
    assert E(t) + E(3*t)/Q(".49") < 6
    assert E(-rate*Q(".9")*m/n) < Q(".0002")
    assert Q(".988")*(Q(".8")*m-1)/n > Q(".789")
    assert Q(".988")*(2-Q(11,n))-Q("1.01") > Q(".962")
    assert 20*E(1+12*t-Q("7.89"))/Q(".9998") < Q(".022")
    for j in (1, 2):
        series = 8*10**(2-j)*E(12*t-Q("9.62"))/Q(".9998")**2/Q(".978")
        assert series+Q(1,10**8) < Q(".006")/10**(j-1)
    # The derivative for each retained edge and the singleton bounds.
    assert rate*(n-7)/n > Q("9.85")
    assert (16/Q(".9998")+Q(".012"))*E(Q("-9.85")) < Q(".001")
    assert 4*z*Q(".001") < Q(".0001")
    assert 8*Q(".022")*E(4*t)*Q(".001") < Q(".0002")
    assert Q("1.0002")/(1-z)**4 < Q("1.039")
    loss = Q(".022")/(1-z)*(4*E(4*t)+(2+Q(8,n))*E(Q(".2")+4*t))
    assert loss < Q(".144")
    assert (1-Q(".144"))*(Q(".9999")-Q(1,10**8)) > Q(".855")
    assert Q("1.039")+2*Q(".006") < Q("1.06")
    assert Q(".855")-6*Q(".0006") > Q(".845")
    assert 6*Q(".0006") < Q(".004")
    assert E(2*t) < Q("1.002") and E(3*t) < Q("1.005")
    assert Q((n-3)*(n+1),n*n) > Q(".999")
    assert Q("1.06")*Q("1.005") < Q("1.07")
    print("Tail estimates (1)-(8) passed.")


def polynomial(x, c):
    lo, hi = Q(".845"), Q("1.06")
    return (-lo*(1+Q(".999")*x*x)+2*hi*Q("1.002")*x
            + (2*hi*x*x-4*lo*x)/c
            + Q(".004")*Q("1.005")*(1+8*x+8*x*x)
            + Q("1.07")*(8*x+12*x*x)/3500)


def signs():
    assert 2*Q("1.06")*Q("2.33") > 4*Q(".845")
    for a,b,c,bound in [("2.33","2.48",23,"-.04"),
                        ("2.48","2.60",18,"-.19"),
                        ("2.60",None,10,"-.13")]:
        if b:
            assert c*E(2*Q(b)) < 3500
        x = Q(a)
        f = polynomial(x,c)
        l, r = polynomial(x-1,c), polynomial(x+1,c)
        assert l+r-2*f < 0 and r-l < 0 and f < Q(bound)
        print(f"(9) at lambda={a}, c={c} is {f}, decreasing and concave.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions must be enabled.")
    ranges()
    signs()
