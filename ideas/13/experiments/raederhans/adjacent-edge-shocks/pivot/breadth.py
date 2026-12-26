"""Rational checks for BFS.md. All inequalities use exact fractions."""
from fractions import Fraction as F
from math import factorial
from pathlib import Path
import runpy

E = runpy.run_path(str(Path(__file__).resolve().parents[1]/"uniform"/"constants.py"))["exp_upper"]
n = 10**7
y0, y1 = F("16.118"), F("16.119")
c, x, t = F("1.1"), F(".125"), F(".000000841")
b, v, v2, v3, v4 = map(F, ("1.65", "1.000005", "1.000012", "1.000024", "1.000044"))
g, a, delta, beta = map(F, ("1.000001", ".00000031", ".0000031", "1.000001"))
r = 1/(1-a)


def rescale():
    assert E(y0) < n and n*E(-y1) < 1
    assert c*E(F("-.096")) < 1 and 2*E(F("-.694")) < 1
    assert 2/(y0-F(".096")) < x and (y1+F(".694"))/(2*n-4) < t
    assert (y0+F(".694"))/(2-F(4,n)) < F(".522")*y0
    assert E(t) < g and (E(t)-1)/t < beta
    for j, cap in enumerate((v,v2,v3,v4),1):
        assert 1+8*t*(b**j-1) < cap
    assert c*b*b*E(4*t)/n < a
    assert 2*beta*c*t*b*v*E(4*t)*r*r < delta and r*r-1 < 2*delta
    j = 500
    assert j*t < F(".5")
    rho = ((1-delta)/r)**j
    assert rho*(1-F(22,n))/(1+F(1,n)+F(j,(j-8)**2)) > F(".996")
    assert F(".996")*(1-F(2,n)) > F(".997")**2
    print("t, ratios and conditional dispersion OK")


def comparison():
    sig, z = F("4.02"), c/n
    assert c*(b**2*x+2*beta*b*v) < sig
    k, err = F(".99999967"), F(".00105")
    assert 1-2*b/n >= k and err**2*n >= 4*b**2
    assert k-F("1.5")*x-err > F(".81")
    assert k-err*(k-x)/(k-F("1.5")*x) > F(".9988")
    assert 1-4*beta*c*t*b*v-z*(1+2*beta*t)*(2*b*v2+b**4*x)/F(".81") > F(".99999")
    assert 2*delta*sig*b*v+z*(1+2*beta*t)*5*b**4*x < F(".00005")
    assert F(".99999")*F(".81")-F(".00005")/F(".997") > F(".80")
    assert F(".99999")*F(".9988")-F(".00005")/F(".997") > F(".998")
    assert 4*v2/n < F(".00002")*F(".80")**2
    assert 2*sig**2*v2**2/n*r**4 < F(".00001") and v**4 < F("1.0001")
    assert F(n**3,(n-1)*(n-2)*(n-3)) < beta
    err2 = g**3*r**4-(1-delta)**4
    assert err2 < F(".000017")
    distinct = err2*(c*(x+2*beta*v))**2*beta*(v4*v2**2+v2**4)
    conflicts = 4*b*v*beta*v4*v2**2*(beta*c)**2/n*r**4
    assert distinct+conflicts < F(".0006")
    assert beta**3*(v3*v**3+v2**3/n)*(1+a)*r**4 < F("1.0001")
    assert 2*(1-delta)**2*(1-F(8,n-1))*(1-F(6,n)) > F("1.999")
    # Substitute the mean degree, then decrease in c and in x.
    k, d, A, B = F(".99998")*F(".996"), F(".049"), F("1.0001"), F("1.999")
    assert k*(F(".998")-x)**2-A*x**2 > 0 and A > B*x
    # Coefficient of c is negative: constant and linear terms together
    # are negative throughout, and the quadratic term is negative too.
    assert k*F(".998")**2-A+max(0,B-2*k*F(".998"))*x < 0 and k < A
    assert 2*k*F(".998")*(c+d) > B*c and k*(c+d) < A*(1+c+d)
    assert k*(F(".998")-x)**2*(c+d) - A*(1+c+d)*x*x - F(".00061") - c*(A-B*x) > F(".012")
    print("mixed comparison and final margin > .012 OK")


def excluded():
    assert E(F(".1"))*E(2+42*t+F(".52")*c+(2+y1)/n)*c < 16
    assert (F(".5")/F(".522")-F(".94"))*n > y1
    assert y1*E(F("-2.85")) < F(".94")
    assert F("3.85") < (F(".97")-F(".72"))*y0
    assert F(".522")/2*(F(".1")+F(1,n)) < F(".03")
    assert F(".94")*F(".72") > F(".67")
    assert 10*E(F("-2.303")) < 1
    for u, L in ((F(".1"), F("2.303")), (1,0)):
        assert u*(1+L-(1-F(".261")*(u+F(1,n)))*y0) < -F(".67")
    assert 4*t+7*y1 < F(".01")*n
    assert F(".66")-F(".52")*c > F(".08")
    assert 2*n**2*E(-20)**10 < F(".012")*F(".99")/x**2
    print("exceptional graphs OK")


def queue():
    assert F(".9")/F(".5625") <= F("1.6")
    assert F(".9")-F(2,n) > F(".89") and 1-E(F("-.89")) > F(".5625")
    assert E(F("-.89")) < F(".5") and E(1)*F(".5625") > 1
    assert 2*(10*y1+1) < F(".94")*n/y1 and 10*y0 > 100
    assert 2*E(2) < 100
    assert E(F(".69")) < 2 and 4*y1 < F(".14")*n
    assert 2*n**2/n**10 + F(1,n**3) < F(".5")
    # Truncated moment: X is bounded in mean by mu. For X>20 sum
    # the majorant by ratios; at D one can bound the point mass by a tail.
    for j, mu in ((1,F("1.6")), (2, F(1))):
        phi = lambda i: (3*i*i+i)//2
        assert E(j*t*phi(20)) < F("1.01")
        B = mu*E(j*(F(".75")+t/2))
        assert B*phi(22)/phi(21)/22 < F(".25")
        tail = j*phi(21)*B**21/factorial(21)/F(".75")
        assert F("1.01")*j*(F("1.5")*mu**2+2*mu)+tail < 9
    emax = E(c)
    assert emax/(emax-1)**2 > F(".6")
    assert F("-.11")/(2*F(".94")**2) > -F(".07")
    for C, log_hi, log_lo in ((F(".94"),F(".04349"),F(".02650")),
                               (c,F(".20068"),F(".11706"))):
        assert C*E(-log_hi) < F(".9")
        assert (1-E(-C)) > E(log_lo)*(1-1/E(F(".9")))
        assert (F(".9")-C)/2+(C+F("1.05"))*log_hi/2-log_lo < -F(".0013")
    assert 2*(a+delta)/(1-delta)+18*t+(y1+10)/n < F(".0001")
    assert E(-10) < F(".0001")
    print("queue, moments and degree tilt OK")


def concentration():
    # Full window, complete host conditioned only on connectivity.
    assert 10*E(F("-2.303")) < 1 and y1/(2*n-4) < t
    assert E(F(1,12)) < F("1.1") and E(F(-1,12))*11 > 10
    assert F(1,24)-F(11,576) > F(1,45)
    assert F(1,2)*(y0-F("2.303")) > F("6.9")
    assert 11+F(121,2) < 73 and F(73,n) < F(".01")
    assert (1-E(F("-.99")))*E(1) > 1
    assert 11 < 12*(1-E(-F(".99")*11))
    assert F(11,2)+F(121,4)+73 < 110
    assert E(-c)+E(F("-.41")) < 1
    assert 12*E(2) < 100
    assert E(F(".18")) < F("1.2") and 7*F(".18") > F("1.25")
    r0 = 1/(1-F(28,n))
    assert 10*b*b*E(4*t) < 28 and 20*beta*b*b*E(4*t)*r0**2 < 55
    assert 55/(1-55*t) < 56 and 28*r0 < 5*F("6.9")
    assert 50/(1-F(10,n)) < 55
    phi = lambda i: (3*i*i+6*i)//2
    assert E(2*t*phi(220)) < F("1.2")
    for j,limit in ((1,325),(2,649)):
        B = 12*E(j*(F(".75")+3*t))
        assert B*phi(222)/phi(221)/222 < F(".25")
        assert F("1.2")*j*(F("1.5")*144+F("4.5")*12) + j*phi(221)*B**221/factorial(221)/F(".75") < limit
    assert 325+649+F("2.5") < 980
    assert (1+F("2.303")+F("2.85")+F(".25")) < (1-F(".56")/F(".94"))*y0
    assert 448*F(".522")*y1+y1+166 < F(".01")*n
    assert y1 < F(".01")*n
    assert 1428*F(".522")*y1 + 221+y1 < 1000*y0
    assert 10**8*E(F("-18.421")) < 1
    assert F(10**8,4500)-F("18421") > 3702 and 3*E(-2) < 1
    print("conditional mean-degree tails on [1.1,10] OK")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions must be enabled.")
    rescale()
    comparison()
    excluded()
    queue()
    concentration()
