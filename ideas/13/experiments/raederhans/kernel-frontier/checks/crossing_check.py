"""Exact algebra and independent scalar stress tests for asymmetric.tex.

Run with Python 3 and SymPy, assertions enabled. Numerical checks are
illustrations only. The crossing and optimality arguments are analytic.
"""
from math import exp, expm1, log, sqrt
import sympy as sp


def algebra():
    # Derive A,Q from u = exp(-w); d/dw at fixed c.
    u,w,c=sp.symbols('u w c', positive=True)
    D=lambda f: sp.diff(f,w)-u*sp.diff(f,u)
    U=(1/u-1)/w
    V=(1-u)/(c-u)
    A=U-V
    h=(c-u)/w
    Q=h/(1-u)
    H=U*(1/u-1-2*A)
    assert sp.cancel(-D(h)/u-Q*A)==0
    assert sp.cancel((1/u-1)*D(A)-A*(1+A)-H)==0
    assert sp.cancel((1/u-1)*D(Q)/Q+1+A)==0

    # E, Z and b are the scalar coordinates in the crossing proof.
    y,E,b=sp.symbols('y E b', positive=True)
    x=y/(1+y)
    Z=2+E/(1+b)
    U=(1+y)*(1+b)
    dot_w=y*Z/((1+y)*(1+E))
    dot_U=(y*Z+1-U)*U*dot_w/(y*Z)
    dot_Z=(y*Z+1)*dot_w/y-Z

    def G(y,E,b):
        x=y/(1+y)
        return x*(1+2/E)-1-1/(1+E)-(2*x*E*b/(1+b)+(3-2*x/E)*b)/(1+E)

    g=G(y,E,b)
    assert sp.cancel(dot_U/U+dot_Z/(Z-2)-x-g)==0
    assert sp.cancel(G(y,y,b)+(2*x*y*b/(1+b)+(3-2*x/y)*b)/(1+y))==0
    M=2*y/(1+y*b)-2*y*E/(1+b)+y*E*(3*(1+y)-2*E)-3*(1+y)+2*y/E
    base=2*(y-E)*(E**2+E+1)/E
    assert sp.cancel((g-G(1/y,1/E,y*b))*(1+y)*(1+E)-base-b*M)==0
    assert sp.cancel(M.subs(y,1)-2*(1-E)*((1-E)**2*b+E**2-E+1)/(E*(b+1)))==0
    assert sp.cancel(M.subs(y,E)-(E-1)*(E+1)**2-2*E**2*(E-1)*b**2/((1+b)*(1+E*b)))==0
    assert sp.cancel(sp.diff(M,y)-(2/(1+y*b)**2-2*E/(1+b)+E*(3+6*y-2*E)-3+2/E))==0
    dot_b=dot_U/(y+1)-x*(1+b)
    dot_G=sp.diff(g,y)*y+sp.diff(g,E)*E*g+sp.diff(g,b)*dot_b
    assert sp.cancel(dot_G.subs({y:1,E:1})-(2*b**3+10*b**2+12*b+3)/(4*(1+b)))==0
    print("PASS exact algebra of A, Q, G, crossing difference, M, and critical slope")


def bisect(f, left, right):
    assert f(left)*f(right)<=0
    positive=f(right)>0
    for _ in range(72):
        mid=(left+right)/2
        z=f(mid)
        if z==0:
            return mid
        if (z>0)==positive:
            right=mid
        else:
            left=mid
    return (left+right)/2


def pair(c,critical):
    def u(y):
        def residual(w):
            return expm1(w)/w-expm1(w)/(c*exp(w)-1)-y
        return exp(-bisect(residual,-log(c)+1e-11,50.))

    if c<=critical:
        return u(1),u(1)
    def q(z):
        return (c-z)/((1-z)*(-log(z)))
    def error(v):
        return log(q(u(exp(-v)))/q(u(exp(v))))-v
    v=bisect(error,.0001,16.)
    return u(exp(v)),u(exp(-v))


def survival(lam,z):
    """Direct bivariate Poisson equations for intensity ratio exp(2*z)."""
    ratio=exp(2*z)
    a=lam*(1+1/ratio)/2
    b=lam*(1+ratio)/2
    if a*b<=1:
        return 0.
    lo,hi=0.,1.
    for _ in range(65):
        q=(lo+hi)/2
        if -expm1(a*expm1(-b*q))>q:
            lo=q
        else:
            hi=q
    return (ratio*lo-expm1(-b*lo))/(1+ratio)


def stress():
    W=bisect(lambda w:expm1(w)*(exp(w)-3)-2*w,log(3),log(4))
    F=exp(-W)
    lamstar=W/(1-F)
    cstar=F+F*W/(1-lamstar*F)
    print("c* = %.12f, lambda* = %.12f"%(cstar,lamstar))
    prev=float("inf")
    print("price       mean         optimum      best on 2001-point ratio grid")
    for c in (.01,.3,.7,.9,cstar,cstar+1e-4,.91,.93,.97,.99,.999,.99999):
        s,t=pair(c,cstar)
        a=-log(t)/(1-s)
        b=-log(s)/(1-t)
        lam=2*a*b/(a+b)
        assert lam<prev
        prev=lam
        val=1-(b*t+a*s)/(a+b)
        z=.5*log(b/a)
        direct=survival(lam,z)
        grid=max(survival(lam,j/200) for j in range(2001))
        assert abs(direct-val)<1e-11
        assert grid<val+1e-11 and grid>val-2e-5
        if c>cstar:
            assert direct>survival(lam,0)
        print("%.8f  %.9f  %.9f  %.9f"%(c,lam,val,grid))
    print("PASS numerical checks of pair realization and budget selection")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    algebra()
    stress()
