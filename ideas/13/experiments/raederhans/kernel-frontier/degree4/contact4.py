"""Exact side conditions for the degree-four edge certificate.

The derivative identities and the degree bound of the cleared polynomials
are derived in dual.md. This module checks the numerical inequalities and
the two contact identities. All numbers here are integers or Fractions.
"""
from fractions import Fraction as R
from hashlib import sha256
import json

TABLE_SHA256 = 'b876a1938a5499dfa9075cdcdd564f56386f572d9bfcd989ab67a297ee655f9e'


def table_hash(p0,c,cp,rows):
    data = json.dumps([p0,c,cp,rows],separators=(',',':')).encode('ascii')
    digest = sha256(data).hexdigest()
    assert digest == TABLE_SHA256, 'degree-table digest'
    return digest


def identities(scale, cap_twice, h_numerator):
    """Verify the multi-affine residuals on a tensor grid of two nodes per axis."""
    for f in (126*scale//1000,134*scale//1000):
        for c in (80*scale//100,85*scale//100):
            assert cap_twice(c,f)==c-f, 'contact value'
        for q in (180*scale//1000,187*scale//1000):
            # E_f(F,F)=0 iff H(1-3q)=F(1+q).
            assert h_numerator(f,q)==f*(scale+q), 'contact gradient'


def center_and_interpolation(scale, lo, hi, cut, slope, price_curvature):
    """Prove bounds on the box itself, without sampling a stationary point."""
    pa,pb=R('.508'),R('.512')
    ra,rb=1-pb,1-pa
    assert (lo,hi,cut)==(R('.124'),R('.138'),R('.45'))
    assert slope==R('0.35')
    assert scale==10**24

    # z solves p(1+z+z^2)=1. The row below bounds all four quantities
    # separately. Tensor boxes are sufficient, no monotonicity assumed here.
    za,zb=R('.596'),R('.604')
    assert pb*(1+za+za**2)<1<pa*(1+zb+zb**2)
    fa,fb=R('.126'),R('.134')
    qa,qb=R('.180'),R('.187')
    assert lo<fa<za**4<zb**4<fb<hi
    assert qa<pa*za**2<pb*zb**2<qb<R(1,3)
    am,ap=R('.31'),R('.38')
    assert fa*(1+qa)/(1-3*qa)+slope*(fa-hi)>am
    assert fb*(1+qb)/(1-3*qb)+slope*(fb-lo)<ap

    # Message curvature, both orientations. U>=r. For x<=1 the factors
    # r/x and 1-r/x have product <=1/4. a_ff <= 0 <= a_gg.
    h=R('1.05')
    assert pb/ra<h and rb+cut*h<1 and ra>h*cut
    assert h*pb/ra<R('1.2')
    assert h**2*(R(1,4)+pb)/ra**2<4
    u=R('.699')
    assert ra**2+4*pa*lo>u**2
    cross=R('1.65')
    assert h**2*(rb+h*(hi-lo))/u**3<cross
    # E_ff includes a nonpositive term A*a_ff - 2*slope*a_f.
    diag=-am/(4*hi**2)+ap*cross-2*slope/(4*hi)
    off=2*ap*cross+2*slope*h/u
    assert diag < -4 and 0<off<R('2.4') and diag+off<R('-1.6')

    # Parameter derivatives. We bound -z' from both sides and then z''.
    m,M=R('1.7'),R('1.8')
    assert m<1/(pb**2*(1+2*zb)) and 1/(pa**2*(1+2*za))<M
    assert 2*m/pb-2*M**2/(1+2*za)>0 and 2*M/pa<8
    assert 4*zb**3*M<R('1.6')
    assert 12*zb**2*M**2+4*zb**3*8<22
    assert za**2-2*pb*zb*M>R('-.8') and zb**2-2*pa*za*m<0
    assert -4*zb*M > -9 and 2*pb*(M**2+zb*8)<9
    v=R('2.71')
    assert (1+qb)/(1-3*qb)<v
    assert 4/(1-3*qb)**2<21 and 24/(1-3*qb)**3<284
    assert R('1.6')*v+fb*21*R('.8')<7
    assert 22*v+2*R('1.6')*21*R('.8')+fb*(284*R('.8')**2+21*9)<170
    assert 7+slope*R('1.6')<9 and 170+slope*22<210
    hp,hpp=R('4.2'),R('17.3')
    assert 1/ra**2<hp and 2/ra**3<hpp
    assert 2*cut-ra < rb
    assert (rb+h*hp*cut**2)/ra<3
    assert (1+(hp**2+h*hpp)*cut**2+3**2)/ra<36
    assert (1+hp*cut+3)/2<3 and (hpp*cut+36)/2<22
    assert 3/ra<7 and 22/ra+(3/ra)**2<85
    # exp(1)>1/ra, exp(3.36)>1/.035, exp(10/13)<1/.45.
    from math import factorial
    def trunc(x):
        return sum(x**j/factorial(j) for j in range(17))
    assert trunc(R(1))>1/ra
    assert trunc(R('3.36'))>1/R('.035')
    x=R(10,13)
    assert trunc(x)+x**17/factorial(17)/(1-x/18)<1/cut
    inside=210*R('1.12')+2*9*7+R(85,2)
    outside=2*R('1.3')*7+85
    assert 2*max(inside,outside)+11<price_curvature==1000
    return dict(center_diagonal_upper='-4',center_mixed_abs_upper='2.4',
                center_eigenvalue_upper='-1.6',K_p=price_curvature)
