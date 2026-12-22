"""Rational checks for SWAP.md and EXCEPTIONS.md (common-per-pair model)."""
from fractions import Fraction as F
from pathlib import Path
import runpy

E = runpy.run_path(str(Path(__file__).resolve().parents[1]/"uniform"/"constants.py"))["exp_upper"]
n = 10_000
y0, y1 = F("9.21"), F("9.211")
t, x, c = F(".00185"), F(".203"), F(1, 2)
B, v, v2, v3, v4 = map(F, ("1.65", "1.01", "1.026", "1.052", "1.095"))
g, a, delta, b = map(F, ("1.002", ".00014", ".00085", "1.001"))


def parameters():
    assert E(y0) < n and n*E(-y1) < 1
    assert E(F(".69")) < 2 and 2*E(F("-.694")) < 1
    assert 20*E(-3*(1-F(2,n))) < 1
    assert 100*E(-F("2.208")*(1-F(2,10**7))) < 11
    assert 2*y1/n < t and 2/(y0+F(".69")) < x
    ct = F(".000249")
    assert c*(y1+F(".694"))/(2*n-4) < ct
    assert E(t) < g and (E(t)-1)/t < b and E(4*t) < F("1.008")
    assert E(c) < B
    for j, limit in enumerate((v, v2, v3, v4), 1):
        assert 1+8*t*(B**j-1) < limit
    assert c*B**2*E(4*t)/n < a
    assert 2*b*ct*B*v*E(4*t)/(1-a)**2 < delta
    assert 1/(1-a)**2-1 < 2*delta
    assert ((1-a)*(1-delta))**40 > F(".96")
    assert 40 < c/t
    assert F(".96")*(1-F(".0022"))/(1+F(1,n)+F(".04")) > F(".92")
    assert F(".92")*(1-F(2,n)) > F(".958")**2
    print("parameters, empty-graph ratios and degree variance OK")


def quadratic():
    ct, z = F(".000249"), c/n
    eps = F("1.945")
    assert c*(B**2*x+2*b*B*v) < eps
    assert 2*B/n + B*F(2,100) < F(".034")
    assert F(".966")-F("1.5")*x > F(".66")
    k0 = F(".99967")
    assert 1-2*B/n >= k0 and k0-F(".033")*(k0-x)/(k0-F("1.5")*x) > F(".961")
    assert 1-4*b*ct*B*v-z*(1+2*b*t)*(2*B*v2+B**4*x)/F(".66") > F(".997")
    assert 2*delta*eps*B*v+z*(1+2*b*t)*5*B**4*x < F(".007")
    assert F(".997")*F(".66")-F(".007")/F(".958") > F(".65")
    assert F(".997")*F(".961")-F(".007")/F(".958") > F(".950")
    assert 4*v2/n < F(".002")*F(".65")**2
    assert 2*eps**2*v2**2/n/(1-a)**4 < F(".001")
    print("row and edge norms OK")


def residual():
    assert F(n**3, (n-1)*(n-2)*(n-3)) < b
    assert g**3/(1-a)**4-(1-delta)**4 < F(".01")
    distinct = F(".01")*(c*(x+2*b*v))**2*b*(v4*v2**2+v2**4)
    conflicts = 4*B*v*b*v4*v2**2*(b*c)**2/n/(1-a)**4
    assert distinct+conflicts < F(".03")
    assert b**3*(v3*v**3+v2**3/n)*(1+a)/(1-a)**4 < F("1.09")
    assert 2*(1-delta)**2*(1-F(8,n-1))*(1-F(6,n)) > F("1.98")
    # The coefficient of mu-1 in (12) is positive. The lower bound
    # after setting mu=2-2/n decreases in x=1/(nt).
    k = F(".998")*F(".92")
    assert k*(F(".950")-x)**2-v**4*x**2 > 0
    assert 2*k*(F(".950")-x)*(1-F(2,n)) > F(".99")
    assert F("1.09") > F("1.98")*x
    margin = (k*(F(".950")-x)**2*(1-F(2,n))-2*v**4*x**2
              -F(".031")-c*(F("1.09")-F("1.98")*x))
    assert margin > F(".05")
    print("mixed comparison OK, lower bound >", margin*10**5//1, "/ 100000")


def exceptional():
    # Trees with bounded Prüfer counts. n^2 / k! is decreasing under
    # k >= .24 n/log n. We use k >= sqrt(n) and k! >= 2^(k-1).
    assert F(".24")*100 > y1
    assert 2*n**2 < 2**100
    assert F(n**2, 2**99) < F(".0001")
    assert (1-F(2,n))*(1-F(3,n))/2-F(".0001") > F(".48")
    assert v**2/(2*(1-a)) < F(".52")
    assert 8*E(F(".5"))*E(4*(E(F(".25"))-1)) < 42
    assert E(3+42*t+F(".26")+(2+y1)/n)*c < 16
    # Brackets for high Prüfer counts. log 10 < 2.303.
    assert 10*E(F("-2.303")) < 1
    assert (y0+F("2.303"))/(2-F(4,n)) < F(".65")*y0
    for q, alpha, cut, rate in (("2", ".24", "3.65", ".39"), (".65", ".76", "2.5", ".5")):
        q, alpha, cut, rate = map(F, (q, alpha, cut, rate))
        assert (F(".5")/q-alpha)*n > y1
        assert y1*E(-cut) < alpha
        assert 1+cut < (F(".899")-rate)*y0
    # i between .1n and .75n, and up to n in the lower t range.
    assert 4*E(F("-.3")) < 3
    for u, log_inv, fac in ((F(".1"), F("2.303"), 1),
                            (F(".75"), F(".3"), 1), (F(1), 0, F(".75"))):
        assert u*(1+log_inv-(1-fac*(u+F(1,n)))*y0) < -F(".38")
    assert F(".38")*n > 15*y1 and (2*n+16)*2*y1/n+F(1,n**13) < 5*y0
    assert 4*t+7*y1 < F(".01")*n
    assert F(".09")-F(".01")-F(".052") > F(".02")
    assert F(".38")-F(".01")-F(".26") > F(".02")
    # A trees with k > .75 n. 1.5 log(n)/n < t <= 2 log(n)/n.
    assert 30*E(4*t+8*y1/n) < 31
    assert F(".52")*E(6*y1/n)/n < F(".001")
    assert F(".05")*F(".99")*(F("1.5")*y0)**2 > (31+1)*E(F(".001")-F(".72")*y0)
    assert 2*n**2*E(-20)**10 < F(".001")
    assert F(".05")*F(".99")/x**2 > F(".001")
    print("excluded graphs and final margin OK")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions must be enabled.")
    parameters()
    quadratic()
    residual()
    exceptional()
