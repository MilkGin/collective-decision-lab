"""Optional symbolic cross-check using SymPy. No numerical fitting."""
import sympy as S


def check():
    if not __debug__:
        raise RuntimeError("Keep assertions enabled")
    f=S.symbols('f', positive=True)
    W=(1-f)*(1-3*f)/(2*f**2)
    c=f+f*W/(1-f*W/(1-f))
    U=(1/f-1)/W
    Up=(1/f-U)/W
    Ap=Up+f*(1-c)/(c-f)**2
    Hp=Up*(1/f-3)+U*(1/f-2*Ap)
    assert S.cancel(c-(8*f**2-5*f+1)/(5*f-1))==0
    assert S.cancel((Hp/Ap-1)/2-(2*f**2+3*f-1)/(2*f*(3*f-1)))==0
    # h' normalized to one. Recompute the full local expansion including
    # the symmetric displacement k*v**2, then optimize over k.
    h=1-f
    h2=-2/(1-f)
    h3=(3*h2/f-3/f**2+2*h/f**3)/W
    h4=(4*h3/f-6*h2/f**2+8/f**3-6*h/f**4)/W
    v,k=S.symbols("v k")
    def poly(t):
        return h+t+h2*t**2/2+h3*t**3/6+h4*t**4/24
    t=k*v**2-v
    s=k*v**2+v
    expr=S.Poly((1-f-s)*poly(t)+(1-f-t)*poly(s),v)
    assert S.cancel(expr.nth(2))==0
    q=expr.nth(4)
    assert S.cancel(q.diff(k,2)+8)==0
    opt=S.cancel(q.diff(k).subs(k,0)/8)
    expected=2*(f**3+11*f*f-7*f+1)/(3*f*(1-f)**2*(1-3*f)**2)
    assert S.cancel(q.subs(k,opt)-expected)==0
    # Independent log-slope identity for arbitrary c and w, with u=e^(-w).
    u,w,C=S.symbols("u w C")
    def diff(x):
        return x.diff(w)-u*x.diff(u)
    U=(1/u-1)/w
    A=U-(1-u)/(C-u)
    Q=(C-u)/(w*(1-u))
    H=U*(1/u-1-2*A)
    assert S.cancel((1/u-1)*diff(A)-A**2-A-H)==0
    assert S.cancel((1/u-1)*diff(Q)/Q+1+A)==0
    print("PASS contact constants, inverse slopes and reduced quartic, SymPy",S.__version__)


if __name__=="__main__":
    check()
