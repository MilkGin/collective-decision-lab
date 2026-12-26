"""Rational endpoint checks for TIE, ROOT, LOCAL, TRANSFER. Run with assertions."""
from fractions import Fraction as F
from math import factorial, isqrt
from pathlib import Path
import runpy

E = runpy.run_path(str(Path(__file__).resolve().parents[1]/"uniform"/"constants.py"))["exp_upper"]
n = 10**24
Y, y = 55, 56                    # lower and upper bounds at the first n
eps = F(1,10**8)
T, h = F(".52"), F(".53")         # in units log(n)/n
t = F(".51")*y/n


def basic():
    assert E(F(Y,4))**4 < n and n*E(F(-y,4))**4 < 1
    assert 10*E(F("-2.303")) < 1
    assert (Y-F("2.303"))/2 > F(".479")*Y
    assert F(n,2*n-4) < F(".51")
    assert F(".51")*(1+F(1,Y)) < T
    assert E(T*y/n)*T < h
    assert (1+2*F(".51")/(F(".479")*Y))/F(".479")**2 < 5
    assert F(1,n) < F(".479")*Y/(2*n)
    assert 1800*y*2*t < eps
    print("common bounds OK")


def root():
    assert 1-E(F("-1.09")) > F(".66")
    assert F("1.1")*(1-F(1,n)) > F("1.09")
    assert F("1.1")/(1-1/E(F("1.1"))) > F("1.64")
    assert F("1.1")*E(F("-1.1"))/(1-E(F("-1.1"))) < F(".55")
    assert F("1.26")*E(F("-1.09")/2) < F(".74")
    for alpha in (F("1.26"), F(".74")):
        assert alpha*E(1+F(".025")-alpha) < 1
    assert F("1.64")*E(1+F(".1")-F("1.64")) < 1
    assert 2/(1-E(F("-.025"))) < isqrt(n)
    assert F(1,1)/(1-F(10,n))*10*2 < 21
    assert 20+F(200)/(1-F(10,n)) < 300
    assert 11*300+300 < 5000
    assert 13*n*2*n**2 < n**4
    k = 301*y
    assert 1+F(10)/(1-F(10,n))+11*E(F("-1.09"))/(1-E(F("-1.09"))) < 18
    # For d log(pi)/d theta, both terms subtracted from 1 are nonnegative.
    # The second is <= 1 by the geometric sum.
    assert F(10)/(1-F(10,n))+1 < 13
    assert 12*E(1000*F(k,n)) < 14
    assert 1000*E(1000*F(k,n)) < 1100
    assert 2*100**2*F(n,n-1)+1000*100+12*11*1100+(
        14*100*14+30*14**2)*F(n,n-1) < 5*10**5
    assert E(10**6*F(k*k,n)) < 2
    assert 14*(E(1)-1) < 25
    assert (1-E(F("-1.1")))*(1-E(-1)) > F(".41")
    assert (1-E(F("-1.5")))*(1-E(F("-1.4"))) > F(".57")
    assert F(".55")*(E(1)-1) < 1
    assert F(".44")*(E(F("1.4"))-1) < F("1.4")
    assert 10**6*F(k**2,n) < F(".001")
    assert 11**2 + F(".55")*11+F(".55")**2 <= 130
    assert 11**4+6*11**3+7*11**2+11 < (300-130)**2
    assert 11+F(".55")*10**2 <= 66
    assert (1+F("8.2"))*F("0.001")+F("8.2") < 10
    assert F("8.2")**2 > 66
    assert (300*F("8.2")+1300)*10**6+10**7 < 4*10**9
    assert F("2.5")*4*10**9 + F("2.5")**2*4*10**8*10 < 4*10**10
    assert F("2.5")*4*10**8 == 10**9
    assert E(F("-.1"))*(1+F(1,300*Y))**3 < F(".91")
    assert F(10**5*k**3,n**2) < F(".09")
    assert 1000*(1-E(F("-1.09"))) > 600
    print("root moments OK")


def local():
    assert 2*T*E(2*1800*y*y*T/n) < F("1.1")
    assert 21*34*(F(1,Y)+2*h) < 780
    assert 21*2*(F(1,Y)+2*h) < 50
    assert 780/(1-F(11,n)) < 1000
    assert 2*n**10*F(1000*y,isqrt(n))**35 < 1
    assert E(561*T*y/n) < F("1.001")
    assert (F("1.001")*780*E(780*F(y,n))*(1+800*F(y,n))+F(1,n)) < 800
    b = 9*Y
    assert 22+F(21*800,b) <= 60
    assert 60*(F(1,Y)+2*h)+(2+F(4,b))*h*20/Y + 40*T*T/b < 70
    assert 70+F(2*25**2+1,b) < 80
    assert (F(2,Y)*h+h*h)*60+(1+F(4,b))*20*h*h + (
        2+(T+h)*y)*20*T*T/b < 200
    assert E(T*y/n)*(1+800*F(y,n)) < 1+1000*F(y,n)
    assert (2*70+F(6,b)+F(200*y,n)) < 150
    assert 2*22*42+4*24**2*F(y,Y*b) < 5000
    assert 20*(F(1,Y)+2*T) < 22 and 20*(2*T/Y+T**2) < 6
    assert 2*22+2*22**2*F(y,n)+400*F(1,Y*n) < 45
    assert 200+F(1000*50**2,b)+50*150+2500+F(2*50**3+1,b) < 20000
    assert 2*T*(1+F(1,b))/Y+4*T**2 < 2
    assert 2*h*32*2+16*F((1800*y)**2*y,n)<70
    assert h**2+(1+F(1,n))*70+4*F(1,Y)+F(16,b*b) < 80
    assert (80+6*(h**2+F(16,b*b)))/(1-F(6,n)) < 100
    assert 64*h+F(33,Y) < 40
    assert 100+45+F(11200+240+40400,b) < 300
    print("local expansion, including the derivative, OK")


def transfer():
    assert 10+F(".55") < 12
    assert F("1.7")/(1-E(F("-1.7")))*E(1000*F(301*y,n)) < F("2.1")
    assert 22*(11+600*Y)+10 < 25*600*Y
    assert F("5.4")*(F("2.7")+4*Y)+F("1.7") < F("5.5")*4*Y
    for r,V,h in ((25,180,6),(5,5,1),(2,F(".85"),1),(6,F(".85")*F("4.5")**2,F("4.5"))):
        assert r**2 > 2*(V+h*r*F(375,isqrt(n))/3)
    for L,mean,log_tail,bound in ((4,F("2.1"),F("3.6"),13), (600,12,F("5.2"),3000)):
        assert L*Y > mean*E(1+log_tail)
        assert L*log_tail > bound+1+F(".2") and 21**5<n
    assert 30**2 > 20*F(121,4)+6 and 60**2 > 20*F(625,4)+181
    assert F("2.2")**2>F("2.7")**2/2+F(".85")+F(1,n)
    assert 6**2>F("5.5")**2/2+F(".85")*F("4.5")**2+F(1,n)
    assert 2*30 < 80 and 2*100+F(33*80+1,600*Y) < 300
    assert 2*(11+5)+F(2*30,40) < 50
    assert 50+F(60,40) < 100
    assert 2*6+F(33*5+1,4*Y) < 13
    assert 26**2 < 13*Y
    assert 2*(F("2.7")+2+F("2.2")/26) < 10
    assert F("5.5")+6+F(6,26) < 12
    assert F(".15")*n > 2600*y
    assert 1+F("2.303")+F("4.5")+F(".25")+4*t < (1-F(".55")/F(".94"))*Y
    assert y*E(F("-4.5")) < F(".94")
    assert (F(".5")/F(".51")-F(".94"))*n > y
    assert F(".13")*n > 250*y
    assert E(2)/(1-F(28,n))**2 < 10
    phi = lambda i: (3*i*i+6*i)//2
    for r,limit in ((2,600),(4,1200)):
        assert E(r*t*phi(1200)) < F("1.01")
        A = 12*E(r*(F(".75")+3*t))
        assert A*phi(1202)/phi(1201)/1202 < F(".25")
        assert F("1.01")*r*270 + r*phi(1201)*A**1201/factorial(1201)/F(".75") < limit
    assert 1369*F(".51")-1249 < -250
    assert 8*(80*3+F(25**2+100,4*Y)) < 10**5
    assert F(".51")*(100+F(500,600*Y))+10**5*F(y,isqrt(n)) < 60
    assert F(".51")*(12+F(17,4*Y))+10**5*F(y,isqrt(n)) < 7
    assert 375**2 >= 2500*y and 27**2 >= 13*y
    assert F(60*600*y**2*375,isqrt(n)) < F(".043")
    assert F(7*4*y**2*27,isqrt(n)) < F(".0000024")
    assert 2*E(F(".086"))<F("2.99")
    assert 30 + F(80+200+101+200,9*Y**2) + F(12,Y) < 40
    print("two cutoffs and transfer OK")


def final_bound():
    L, b = 4*y, 9*y
    sqrt_n = isqrt(n)
    k = 301*y
    eta = F(7*L*y*27,sqrt_n)
    local_err = F(1500*b*b*y,n)
    score_err = 40*b*y
    assert (4*10**10)**2*F(k**5,n*n) < F(".0015")**2
    assert F(10**9*k**2,n) < F(3,10**7)
    assert F(10*27*5,sqrt_n)*F("2.3") < F(1,10**7)
    assert F(3,10**7)*26+F(80**2,n) < F(9,10**6)
    assert 8*F(".0015")+F(26,10**7) < F(".013")
    assert F("2.2")/(1-F(10,n)) < F("2.3")
    assert F("1.01")*F("2.3")+(score_err+1)/F(sqrt_n) < F("2.5")
    assert F("3.1")*eta*14*L*F("2.3") < F(".054")
    assert F("1.1")*14*L*score_err/sqrt_n < F(".004")
    assert (1+F("2.5")*sqrt_n)*local_err < F(".054")
    assert 3*F(".043")*310*600*y/sqrt_n < F(2,10**6)
    assert F(1500*(1800*y)**2*y,n)<F(1,10**8)
    assert F(".014")+F(".054")*2+F(".004")+F(".0001") < F(".135")
    # a increasing, u decreasing. Endpoint inequalities.
    def ulo(x):
        return x/(E(x)-1)
    def uhi(x):
        return x*E(-x)/(1-E(-x))
    c1,c2 = F("1.5"),F("1.7")
    assert F(1,1)/(F(".479")*Y) < F(".039")
    assert F(".961")**2 > F(".92")
    assert c1+uhi(c1) < F("1.94")
    assert c2+ulo(c2) > F("2.07")
    assert ulo(10) > F(".00045")
    assert ulo(c1)*(F(".92")*F(".06")-2*F(".039")**2)>F(".00002")
    assert ulo(10)*F(".92")*F(".07")>F(".00002")
    assert ulo(c2)>F(".37") and uhi(c1)<F(".44")
    assert F(".00002")/(F(".92")*F(".37"))<F(".00006")
    assert 2/(F(".479")*Y-1)**2 + F(".00006") < F(".004")
    c1,c2=F("1.58"),F("1.60")
    assert c1+uhi(c1)<F("1.996") and c2+ulo(c2)>F("2.001")
    assert ulo(c2)>F(".40") and uhi(c1)<F(".42")
    assert F(".42")*F(".004") < F(".002")
    neg = F(".4")*F("1.996")*F(".58")-F("1.001")*F(".002")
    assert neg > F(".46")
    assert 2*F(".51")*F(".039")**2 < F(".002")
    assert F(".92")*F(".46")-F(".002")**2-2*F(".039")**2-F(".135") > F(".28")
    assert F(".00006")*56**2 < F(".19")
    assert (c1+ulo(c1))*F(".58")/c2>F(".70")
    assert (c2+uhi(c2))*F(".60")/c1<F(".80")
    assert (2/F(".51")**2-F(".19"))/F(".80")>8
    assert (2/(F(".479")-F(1,Y))**2+F(".19"))/F(".70")<16
    assert F("1.5936242600")+uhi(F("1.5936242600")) < 2
    assert F("1.5936242601")+ulo(F("1.5936242601")) > 2
    assert 40+F("1.01")*800 < 850 and 850*F(y,n)<F(".01")
    assert F(".28")/F("1.01")>F(".27")
    assert F(".27")*F(2*n-4,n)*F(".479")**2 > F(".12")
    print("gap error < .00002, slope error < .135; at a right tie slope < -.28")
    print("n >= 10^24: 8 < log(n)^2 (c_inf - c_n) < 16")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions must be enabled.")
    basic()
    root()
    local()
    transfer()
    final_bound()
